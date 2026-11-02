# ============================================================
# ALRM_SIGNAL_RUNNER.py
# ============================================================
# ALRM V3
#
# Production Model: OPTION_AC_V1
# Shadow Model:     DMA_V1 (monitoring only; no capital)
# IWM Monitoring:   OPTION_AC_V1, DMA_V1, VOLTARGET_V1 (descriptive only)
#
# Assets: SPX, NDX, BTC, ETH, SOL
#
# Signal timing:
#   Calculate using the latest completed daily close.
#   The resulting signal is intended for the NEXT execution
#   session, not for capturing the already-completed session.
#
# IMPORTANT:
#   Keep the CSV inputs restricted to completed daily bars.
#   Verify strategy calculations against the frozen backtest
#   implementation before live deployment.
# ============================================================

import json
import hashlib
import os
import csv
import sys
from datetime import datetime, UTC
from pathlib import Path

import numpy as np
import pandas as pd

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.voltarget_v1 import voltarget_v1

if __package__:
    from .data_freshness import (
        EASTERN,
        Freshness,
        check_freshness,
        expected_data_as_of,
    )
else:
    from data_freshness import (
        EASTERN,
        Freshness,
        check_freshness,
        expected_data_as_of,
    )

# ============================================================
# PATHS
# ============================================================

CODE_DIR = Path(__file__).resolve().parent
ROOT_DIR = CODE_DIR.parent

OUTPUT_JSON = ROOT_DIR / "current_signal.json"
LOG_DIR = ROOT_DIR / "logs"
HISTORY_FILE = LOG_DIR / "signal_history_v2.csv"
LEGACY_HISTORY_FILE = LOG_DIR / "signal_history.csv"
CRYPTO_VALIDATION_FILE = ROOT_DIR / "data" / "crypto_validation.json"

ASSET_ORDER = ("SPX", "NDX", "IWM", "BTC", "ETH", "SOL")

DATA_FILES = {
    "SPX": ROOT_DIR / "data" / "raw_spx.csv",
    "NDX": ROOT_DIR / "data" / "raw_ndx.csv",
    "BTC": ROOT_DIR / "data" / "raw_btc.csv",
    "ETH": ROOT_DIR / "data" / "raw_eth.csv",
    "SOL": ROOT_DIR / "data" / "raw_sol.csv",
}
IWM_DATA_FILE = ROOT_DIR / "data" / "raw_iwm.csv"
DEFAULT_IWM_SHADOW_START_DATE = "2026-10-25"
IWM_SHADOW_START_DATE = os.environ.get(
    "ALRM_IWM_SHADOW_START_DATE",
    DEFAULT_IWM_SHADOW_START_DATE,
).strip()

# Optional UTC calendar date to exclude.
# Set ALRM_EXCLUDE_BAR_DATE=YYYY-MM-DD in GitHub Actions.
EXCLUDE_BAR_DATE = os.environ.get(
    "ALRM_EXCLUDE_BAR_DATE",
    "",
).strip()

# ============================================================
# LOCKED PARAMETERS -- DO NOT RETUNE HERE
# ============================================================

OAC_DMA_WINDOW = 200
OAC_VOL_WINDOW = 40
OAC_TARGET_VOL = 0.20
OAC_FLOOR = 0.10

DMA_WINDOWS = (100, 150, 200, 250)
DMA_VOL_WINDOW = 40
DMA_TARGET_VOL = 0.20
DMA_LOWER = 0.05
DMA_UPPER = 0.10
DMA_DEADBAND = 0.05

CRYPTO = {"BTC", "ETH", "SOL"}

PRODUCTION_MODEL = "OPTION_AC_V1"
SHADOW_MODEL = "DMA_V1"
IWM_MONITORING_MODELS = ("OPTION_AC_V1", "DMA_V1", "VOLTARGET_V1")
IWM_MONITORING_DECISION = "OWNER_DECISION_009"


def iwm_shadow_is_active(now: datetime, start_date: str) -> bool:
    if not start_date:
        return False
    try:
        start = pd.Timestamp(start_date).date()
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "ALRM_IWM_SHADOW_START_DATE must be a valid YYYY-MM-DD date"
        ) from exc
    if start.isoformat() != start_date:
        raise ValueError(
            "ALRM_IWM_SHADOW_START_DATE must be a YYYY-MM-DD date"
        )
    return now.astimezone(EASTERN).date() >= start


def parse_boundary_date(name: str, value: str) -> str | None:
    if not value:
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{name} must be a YYYY-MM-DD date") from exc
    if parsed.isoformat() != value:
        raise ValueError(f"{name} must be a YYYY-MM-DD date")
    return value


def classify_period(now: datetime, freeze_day: str | None) -> str:
    if freeze_day is None:
        return "HISTORICAL"
    freeze_date = datetime.strptime(freeze_day, "%Y-%m-%d").date()
    return (
        "FORWARD"
        if now.astimezone(EASTERN).date() > freeze_date
        else "HISTORICAL"
    )


def governance_hash(iwm_start_date: str | None, freeze_day: str | None) -> str:
    inputs = {
        "ALRM_IWM_SHADOW_START_DATE": iwm_start_date,
        "ALRM_FREEZE_DAY": freeze_day,
    }
    canonical = json.dumps(inputs, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def enforce_boundary_immutability(
    history_path: Path,
    iwm_start_date: str | None,
    freeze_day: str | None,
) -> None:
    if not history_path.is_file():
        return
    history = pd.read_csv(history_path)
    for column, current in (
        ("ALRM_IWM_SHADOW_START_DATE", iwm_start_date),
        ("ALRM_FREEZE_DAY", freeze_day),
    ):
        if column not in history.columns:
            continue
        recorded = {
            str(value).strip()
            for value in history[column].dropna()
            if str(value).strip()
            and str(value).strip() != "UNKNOWN_PRE_SCHEMA"
        }
        if len(recorded) > 1:
            raise RuntimeError(
                f"Recorded boundary {column} is inconsistent in signal history"
            )
        if recorded and current != next(iter(recorded)):
            raise RuntimeError(
                f"{column} is immutable after first activation; "
                f"recorded={next(iter(recorded))!r}, configured={current!r}"
            )


def update_global_freshness_status(
    output: dict,
    asset: str,
    freshness_status: str,
) -> None:
    if asset == "IWM":
        return
    if freshness_status in {"STALE_FIRST", "DATA_INVALID"}:
        output["status"] = "PARTIAL_STALE"
        output["signals_actionable"] = False
    elif freshness_status == "DATA_PENDING":
        if output["status"] != "PARTIAL_STALE":
            output["status"] = "PARTIAL_PENDING"
        output["signals_actionable"] = False
    elif freshness_status == "BEAR_FLOOR" and output["status"] == "OK":
        output["status"] = "BEAR_FLOOR_OVERRIDE"


def crypto_validation_result(
    asset: str,
    data_path: Path,
) -> tuple[dict, list[dict]]:
    if not CRYPTO_VALIDATION_FILE.is_file():
        return {}, [{
            "code": "validation_report_missing",
            "dates": [],
        }]

    try:
        report = json.loads(
            CRYPTO_VALIDATION_FILE.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        return {}, [{
            "code": "validation_report_unreadable",
            "dates": [],
            "detail": str(exc),
        }]

    if not isinstance(report, dict) or not isinstance(
        report.get("assets"),
        dict,
    ):
        return {}, [{
            "code": "validation_report_schema_invalid",
            "dates": [],
        }]

    asset_report = report["assets"].get(asset)
    if not isinstance(asset_report, dict):
        return {}, [{
            "code": "asset_validation_status_missing",
            "dates": [],
        }]

    reported_errors = asset_report.get("errors", [])
    if not isinstance(reported_errors, list) or any(
        not isinstance(error, dict) for error in reported_errors
    ):
        reported_errors = [{
            "code": "asset_validation_errors_invalid",
            "dates": [],
        }]
    errors = list(reported_errors)
    status = asset_report.get("status")
    if status == "PENDING":
        warnings = asset_report.get("warnings")
        completed_through = report.get("completed_through")
        pending_warning_is_valid = (
            isinstance(warnings, list)
            and len(warnings) == 1
            and isinstance(warnings[0], dict)
            and warnings[0].get("code")
            == "newest_completed_day_provider_lag"
            and warnings[0].get("provider") == "yahoo/yfinance"
            and warnings[0].get("dates") == [completed_through]
            and isinstance(warnings[0].get("exchange_corroboration"), dict)
            and isinstance(
                warnings[0]["exchange_corroboration"].get("binance"),
                dict,
            )
            and (
                (
                    warnings[0]["exchange_corroboration"]["binance"].get(
                        "status"
                    ) == "CONFIRMED"
                    and warnings[0]["exchange_corroboration"]["binance"].get(
                        "date"
                    ) == completed_through
                    and warnings[0]["exchange_corroboration"]["binance"].get(
                        "completed"
                    ) is True
                )
                or (
                    warnings[0]["exchange_corroboration"]["binance"].get(
                        "status"
                    ) == "HTTP_451"
                    and warnings[0]["exchange_corroboration"]["binance"].get(
                        "http_status"
                    ) == 451
                )
            )
            and isinstance(
                warnings[0]["exchange_corroboration"].get("kraken"),
                dict,
            )
            and warnings[0]["exchange_corroboration"]["kraken"].get(
                "status"
            ) == "CONFIRMED"
            and warnings[0]["exchange_corroboration"]["kraken"].get(
                "date"
            ) == completed_through
            and warnings[0]["exchange_corroboration"]["kraken"].get(
                "completed"
            ) is True
        )
        if errors or not pending_warning_is_valid:
            errors.append({
                "code": "pending_validation_report_invalid",
                "dates": (
                    [completed_through]
                    if isinstance(completed_through, str)
                    else []
                ),
            })
    elif status != "VALID" and not errors:
        errors.append({
            "code": "asset_validation_failed",
            "dates": [],
        })

    expected_hash = asset_report.get("output_sha256")
    if not data_path.is_file():
        errors.append({
            "code": "accepted_csv_missing",
            "dates": [],
        })
    elif (
        not expected_hash
        or hashlib.sha256(data_path.read_bytes()).hexdigest()
        != expected_hash
    ):
        errors.append({
            "code": "accepted_csv_hash_mismatch",
            "dates": [],
        })
    return asset_report, errors


def find_previous_valid_exposures(
    asset: str,
    history_path: Path,
) -> tuple[float, float] | None:
    if not history_path.is_file():
        return None
    history = pd.read_csv(history_path)
    required = {"asset", "production_exposure", "shadow_exposure"}
    missing = required - set(history.columns)
    if missing:
        raise RuntimeError(
            f"Signal history for {asset} is missing columns "
            f"{sorted(missing)}"
        )
    records = history[history["asset"] == asset]
    for _, row in records.iloc[::-1].iterrows():
        production = pd.to_numeric(row["production_exposure"], errors="coerce")
        shadow = pd.to_numeric(row["shadow_exposure"], errors="coerce")
        if np.isfinite(production) and np.isfinite(shadow):
            return float(production), float(shadow)
    return None


def previous_valid_exposures(asset: str, history_path: Path) -> tuple[float, float]:
    if not history_path.is_file():
        raise RuntimeError(
            f"Cannot carry forward {asset}: no prior signal history exists"
        )
    exposures = find_previous_valid_exposures(asset, history_path)
    if exposures is not None:
        return exposures
    raise RuntimeError(
        f"Cannot carry forward {asset}: no prior valid exposure pair exists"
    )


def stale_carry_forward(asset: str, history_path: Path) -> dict:
    production, shadow = previous_valid_exposures(asset, history_path)
    return {
        "production_exposure": production,
        "shadow_exposure": shadow,
        "state": "STALE",
        "signal_generation": "WITHHELD",
        "production_signal": "MISSING",
        "shadow_signal": "MISSING",
    }


SIGNAL_HISTORY_COLUMNS = [
    "timestamp", "asset", "production_model", "production_signal",
    "production_exposure", "shadow_model", "shadow_signal",
    "shadow_exposure", "asset_scope", "as_of", "freshness_status", "state",
    "signal_generation", "stale_count", "expected_as_of", "data_sha256",
    "runner_sha256", "ALRM_IWM_SHADOW_START_DATE", "ALRM_FREEZE_DAY",
    "PERIOD_TYPE", "governance_hash", "iwm_voltarget_model",
    "iwm_voltarget_exposure", "iwm_option_ac_sha256", "iwm_dma_sha256",
    "iwm_voltarget_sha256", "monitoring_only", "owner_decision",
]

LEGACY_SIGNAL_HISTORY_COLUMNS = [
    "timestamp", "asset", "production_model", "production_signal",
    "production_exposure", "shadow_model", "shadow_signal",
    "shadow_exposure", "as_of",
]


def ensure_signal_history_file(history_path: Path) -> None:
    history_path.parent.mkdir(parents=True, exist_ok=True)
    if history_path.is_file() and history_path.stat().st_size > 0:
        return

    temporary_path = history_path.with_name(history_path.name + ".tmp")
    pd.DataFrame(columns=SIGNAL_HISTORY_COLUMNS).to_csv(
        temporary_path,
        index=False,
    )
    os.replace(temporary_path, history_path)


def upgrade_history_schema(history_path: Path) -> None:
    if not history_path.is_file():
        return
    with history_path.open("r", newline="", encoding="utf-8") as existing:
        old_columns = next(csv.reader(existing), [])
    if old_columns == SIGNAL_HISTORY_COLUMNS:
        return
    if not old_columns or not set(old_columns) <= set(SIGNAL_HISTORY_COLUMNS):
        raise RuntimeError(
            "Existing signal_history_v2.csv has an incompatible schema"
        )
    archive_name = (
        "signal_history_v2_pre_iwm_matrix.csv"
        if "ALRM_IWM_SHADOW_START_DATE" in old_columns
        else "signal_history_v2_pre_directive.csv"
    )
    archive_path = history_path.with_name(archive_name)
    original_bytes = history_path.read_bytes()
    if archive_path.exists() and archive_path.read_bytes() != original_bytes:
        raise RuntimeError(
            f"Existing pre-directive archive does not match source: {archive_path}"
        )
    if not archive_path.exists():
        archive_path.write_bytes(original_bytes)
    history = pd.read_csv(history_path)
    for column in SIGNAL_HISTORY_COLUMNS:
        if column not in history:
            if column == "state":
                history[column] = history.get(
                    "freshness_status", pd.Series("", index=history.index)
                ).map({
                    "FRESH": "ACTIVE",
                    "BEAR_FLOOR": "BEAR_FLOOR",
                    "FAIL_CLOSED": "STALE",
                }).fillna("LEGACY_UNVERIFIED")
            elif column == "signal_generation":
                history[column] = "LEGACY_UNVERIFIED"
            elif column in {
                "ALRM_IWM_SHADOW_START_DATE",
                "ALRM_FREEZE_DAY",
                "governance_hash",
            }:
                history[column] = "UNKNOWN_PRE_SCHEMA"
            elif column == "PERIOD_TYPE":
                history[column] = "HISTORICAL"
            else:
                history[column] = ""
    exposure_columns = ("production_exposure", "shadow_exposure")
    for column in exposure_columns:
        history[column] = history[column].where(
            history[column].notna(),
            "UNKNOWN_PRE_SCHEMA",
        )
    history = history[SIGNAL_HISTORY_COLUMNS]
    history_path.with_name(history_path.name + ".tmp").write_text(
        history.to_csv(index=False),
        encoding="utf-8",
        newline="",
    )
    os.replace(history_path.with_name(history_path.name + ".tmp"), history_path)


# ============================================================
# DATA LOADER
# ============================================================

def load_close(path: Path) -> pd.Series:
    """
    Load a daily close-price series.

    Supported date columns:
        date, datetime, timestamp

    Supported price columns:
        close, adj close, adj_close, price, value

    Duplicate dates retain the last row in file order.
    Missing or invalid prices are removed.

    If ALRM_EXCLUDE_BAR_DATE is configured, rows on that
    UTC calendar date are excluded before strategy calculations.
    """

    path = Path(path).resolve()

    print(f"[DATA] Loading input: {path}")
    print(f"[DATA] Current directory: {Path.cwd()}")
    print(f"[DATA] File exists: {path.is_file()}")
    print(f"[DATA] Parent exists: {path.parent.is_dir()}")

    if path.parent.is_dir():
        print(
            "[DATA] Parent contents:",
            sorted(p.name for p in path.parent.iterdir()),
        )

    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}; "
            f"cwd={Path.cwd()}; "
            f"parent_exists={path.parent.is_dir()}"
        )

    if path.stat().st_size == 0:
        raise ValueError(f"Input file is empty: {path}")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError(f"Input file contains no rows: {path}")

    # Case-insensitive column matching.
    cols = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    date_col = next(
        (
            cols[name]
            for name in ("date", "datetime", "timestamp")
            if name in cols
        ),
        None,
    )

    if date_col is None:
        raise ValueError(
            f"No recognized date column in {path}. "
            f"Columns={list(df.columns)}"
        )

    # Prefer adjusted close when available.
    close_col = next(
        (
            cols[name]
            for name in (
                "adj close",
                "adj_close",
                "close",
                "price",
                "value",
            )
            if name in cols
        ),
        None,
    )

    if close_col is None:
        raise ValueError(
            f"No recognized close-price column in {path}. "
            f"Columns={list(df.columns)}"
        )

    dates = pd.to_datetime(
        df[date_col],
        errors="coerce",
        utc=True,
    )

    # Normalize timestamps to UTC-naive timestamps.
    dates = dates.dt.tz_convert(None)

    prices = pd.to_numeric(
        df[close_col],
        errors="coerce",
    )

    series = pd.Series(
        prices.to_numpy(dtype=float),
        index=pd.DatetimeIndex(dates),
        name="close",
    )

    # Remove invalid timestamps and non-finite/non-positive prices.
    valid = (
        ~series.index.isna()
        & np.isfinite(series.to_numpy())
        & (series.to_numpy() > 0)
    )

    series = series.iloc[np.flatnonzero(valid)]

    if series.empty:
        raise ValueError(
            f"No valid close prices remain in {path}"
        )

    # Sort before exclusion and duplicate handling.
    series = series.sort_index(kind="stable")

    # Keep the last row in original file order for duplicate dates.
    # Stable sorting preserves file order for identical timestamps.
    series = series[
        ~series.index.duplicated(keep="last")
    ]

    if EXCLUDE_BAR_DATE:
        try:
            exclude_date = pd.Timestamp(
                EXCLUDE_BAR_DATE,
                tz="UTC",
            ).tz_localize(None)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "ALRM_EXCLUDE_BAR_DATE must be a valid "
                f"YYYY-MM-DD date; got {EXCLUDE_BAR_DATE!r}"
            ) from exc

        if exclude_date != exclude_date.normalize():
            raise ValueError(
                "ALRM_EXCLUDE_BAR_DATE must represent "
                "a UTC calendar date."
            )

        before = len(series)

        series = series[
            series.index.normalize() != exclude_date
        ]

        removed = before - len(series)

        print(
            f"[DATA] {path.name}: excluded UTC date "
            f"{EXCLUDE_BAR_DATE}; removed {removed} rows"
        )

    if series.empty:
        raise ValueError(
            f"No valid close prices remain after date exclusion: {path}"
        )

    if not series.index.is_monotonic_increasing:
        raise ValueError(
            f"Dates are not sorted in {path}"
        )

    minimum_history = max(
        max(DMA_WINDOWS),
        OAC_DMA_WINDOW,
    ) + 1

    if len(series) < minimum_history:
        raise ValueError(
            f"Insufficient history in {path}: "
            f"{len(series)} rows; "
            f"minimum required={minimum_history}"
        )

    print(
        f"[DATA] {path.name}: rows={len(series)}, "
        f"first={series.index[0].date()}, "
        f"latest={series.index[-1].date()}, "
        f"close={series.iloc[-1]:.6f}"
    )

    return series


# ============================================================
# DMA V1
# ============================================================

def apply_deadband(
    exposure: pd.Series,
    band: float,
) -> pd.Series:
    """
    Stateful deadband.

    Retains the previous exposure unless the change in the
    proposed exposure reaches the specified threshold.

    Keep this behavior aligned with the frozen backtest.
    """

    values = exposure.to_numpy(dtype=float)
    output = np.zeros(len(values), dtype=float)

    current = np.nan

    for i, value in enumerate(values):

        if not np.isfinite(value):
            continue

        if not np.isfinite(current):
            current = value

        elif abs(value - current) >= band:
            current = value

        output[i] = current

    return pd.Series(
        output,
        index=exposure.index,
        name="DMA_V1_exposure",
    )


def dma_v1(
    close: pd.Series,
    ppy: int,
) -> pd.Series:
    """
    DMA_V1 exposure.

    Parameters are frozen.
    """

    scores = []

    for window in DMA_WINDOWS:

        moving_average = close.rolling(
            window=window,
            min_periods=window,
        ).mean()

        score = (
            (
                close / moving_average
                - 1.0
                + DMA_LOWER
            )
            / DMA_UPPER
        ).clip(lower=0.0, upper=1.0)

        scores.append(score)

    trend = pd.concat(
        scores,
        axis=1,
    ).mean(axis=1, skipna=False)

    volatility = (
        close.pct_change()
        .rolling(
            window=DMA_VOL_WINDOW,
            min_periods=DMA_VOL_WINDOW,
        )
        .std()
        * np.sqrt(ppy)
    )

    volatility_scale = (
        DMA_TARGET_VOL / volatility
    ).clip(lower=0.0, upper=1.0)

    exposure = (
        trend * volatility_scale
    ).fillna(0.0)

    exposure = exposure.replace(
        [np.inf, -np.inf],
        np.nan,
    ).fillna(0.0)

    exposure = exposure.clip(
        lower=0.0,
        upper=1.0,
    )

    return apply_deadband(
        exposure,
        DMA_DEADBAND,
    )


# ============================================================
# OPTION_AC V1
# ============================================================

def option_ac_v1(
    close: pd.Series,
    ppy: int,
) -> pd.Series:
    """
    OPTION_AC_V1 production exposure.

    Parameters are frozen.
    """

    dma = close.rolling(
        window=OAC_DMA_WINDOW,
        min_periods=OAC_DMA_WINDOW,
    ).mean()

    volatility = (
        close.pct_change()
        .rolling(
            window=OAC_VOL_WINDOW,
            min_periods=OAC_VOL_WINDOW,
        )
        .std()
        * np.sqrt(ppy)
    )

    raw_exposure = (
        OAC_TARGET_VOL / volatility
    ).clip(lower=0.0, upper=1.0)

    # Preserve the original strategy rule:
    # Above DMA: max(floor, volatility-scaled exposure).
    # Otherwise: floor exposure.
    exposure = pd.Series(
        np.where(
            close > dma,
            np.maximum(
                OAC_FLOOR,
                raw_exposure,
            ),
            OAC_FLOOR,
        ),
        index=close.index,
        dtype=float,
        name="OPTION_AC_V1_exposure",
    )

    exposure = exposure.replace(
        [np.inf, -np.inf],
        np.nan,
    ).fillna(OAC_FLOOR)

    return exposure.clip(
        lower=OAC_FLOOR,
        upper=1.0,
    )


def iwm_monitoring_exposures(
    close: pd.Series,
    ppy: int,
) -> dict[str, float]:
    """Calculate the authorized IWM monitoring matrix without routing."""
    return {
        "OPTION_AC_V1": float(option_ac_v1(close, ppy).iloc[-1]),
        "DMA_V1": float(dma_v1(close, ppy).iloc[-1]),
        "VOLTARGET_V1": float(voltarget_v1(close, "IWM", ppy).iloc[-1]),
    }


def crypto_monitoring_exposures(
    close: pd.Series,
    asset: str,
    ppy: int,
) -> dict[str, float]:
    return {
        "OPTION_AC_V1": float(option_ac_v1(close, ppy).iloc[-1]),
        "DMA_V1": float(dma_v1(close, ppy).iloc[-1]),
        "VOLTARGET_V1": float(
            voltarget_v1(close, asset, ppy).iloc[-1]
        ),
    }


# ============================================================
# SIGNAL LABELS
# ============================================================

def signal_label(exposure: float) -> str:
    """
    Preserve the existing signal-label convention.
    This label is not a substitute for the numeric exposure.
    """

    if exposure <= OAC_FLOOR:
        return "RISK_OFF"

    return "RISK_ON"


# ============================================================
# SIGNAL HISTORY
# ============================================================

def append_signal_history(
    timestamp: str,
    output: dict,
) -> None:
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = []
    model_files = output.get("iwm_monitoring_matrix", {}).get(
        "model_files", {}
    )

    for asset, data in output["assets"].items():
        rows.append({
            "timestamp": timestamp,
            "asset": asset,
            "production_model": data["production_model"],
            "production_signal": data["production_signal"],
            "production_exposure": data["production_exposure"],
            "shadow_model": data["shadow_model"],
            "shadow_signal": data["shadow_signal"],
            "shadow_exposure": data["shadow_exposure"],
            "asset_scope": data["asset_scope"],
            "as_of": data["as_of"],
            "freshness_status": data["freshness_status"],
            "state": data["state"],
            "signal_generation": data["signal_generation"],
            "stale_count": data["stale_count"],
            "expected_as_of": data["expected_as_of"],
            "data_sha256": data["data_sha256"],
            "runner_sha256": data["runner_sha256"],
            "ALRM_IWM_SHADOW_START_DATE":
                output["ALRM_IWM_SHADOW_START_DATE"] or "",
            "ALRM_FREEZE_DAY": output["ALRM_FREEZE_DAY"] or "",
            "PERIOD_TYPE": output["PERIOD_TYPE"],
            "governance_hash": output["governance_hash"],
            "iwm_voltarget_model": data.get("iwm_voltarget_model", ""),
            "iwm_voltarget_exposure":
                data.get("iwm_voltarget_exposure", ""),
            "iwm_option_ac_sha256":
                model_files.get("OPTION_AC_V1", {}).get("sha256", "")
                if asset == "IWM" else "",
            "iwm_dma_sha256":
                model_files.get("DMA_V1", {}).get("sha256", "")
                if asset == "IWM" else "",
            "iwm_voltarget_sha256":
                model_files.get("VOLTARGET_V1", {}).get("sha256", "")
                if asset == "IWM" else "",
            "monitoring_only": data.get("monitoring_only", False),
            "owner_decision": data.get("owner_decision", ""),
        })

    df = pd.DataFrame(rows, columns=SIGNAL_HISTORY_COLUMNS)

    if HISTORY_FILE.exists():
        upgrade_history_schema(HISTORY_FILE)
        df.to_csv(
            HISTORY_FILE,
            mode="a",
            index=False,
            header=False,
        )
    else:
        df.to_csv(
            HISTORY_FILE,
            index=False,
        )

    legacy_rows = [
        {
            "timestamp": timestamp,
            "asset": asset,
            "production_model": data["production_model"],
            "production_signal": data["production_signal"],
            "production_exposure": data["production_exposure"],
            "shadow_model": data["shadow_model"],
            "shadow_signal": data["shadow_signal"],
            "shadow_exposure": data["shadow_exposure"],
            "as_of": data["as_of"] or "",
        }
        for asset, data in output["assets"].items()
        if data.get("freshness_status") != "DATA_PENDING"
    ]
    legacy_df = pd.DataFrame(
        legacy_rows,
        columns=LEGACY_SIGNAL_HISTORY_COLUMNS,
    )
    if LEGACY_HISTORY_FILE.exists():
        legacy_columns = list(pd.read_csv(LEGACY_HISTORY_FILE, nrows=0).columns)
        if legacy_columns != LEGACY_SIGNAL_HISTORY_COLUMNS:
            raise RuntimeError(
                "Existing signal_history.csv has an incompatible schema"
            )
        legacy_df.to_csv(
            LEGACY_HISTORY_FILE,
            mode="a",
            index=False,
            header=False,
        )
    else:
        legacy_df.to_csv(
            LEGACY_HISTORY_FILE,
            index=False,
        )


# ============================================================
# OUTPUT
# ============================================================

def write_json_atomic(
    output_path: Path,
    payload: dict,
) -> None:
    """
    Write to a temporary file and atomically replace the
    previous JSON file after a successful write.
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = output_path.with_suffix(
        output_path.suffix + ".tmp"
    )

    try:
        with open(
            temporary_path,
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                payload,
                file,
                indent=2,
                allow_nan=False,
            )
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        os.replace(
            temporary_path,
            output_path,
        )

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def validate_signal_output(
    output: dict,
    expected_assets: tuple[str, ...],
) -> None:
    assets = output.get("assets")
    if not isinstance(assets, dict):
        raise ValueError("Signal output is missing its assets object")
    if tuple(assets) != expected_assets:
        raise ValueError(
            "Signal output asset order mismatch: "
            f"expected {expected_assets}, got {tuple(assets)}"
        )

    required_fields = (
        "production_model",
        "production_signal",
        "production_exposure",
        "shadow_model",
        "shadow_signal",
        "shadow_exposure",
        "signals_actionable",
        "freshness_status",
        "state",
        "signal_generation",
    )
    for asset in expected_assets:
        record = assets[asset]
        if not isinstance(record, dict):
            raise ValueError(f"Signal output for {asset} is not an object")
        missing_fields = [
            field for field in required_fields if field not in record
        ]
        if missing_fields:
            raise ValueError(
                f"Signal output for {asset} is missing fields: "
                f"{missing_fields}"
            )
        production_signal = record["production_signal"]
        shadow_signal = record["shadow_signal"]
        allowed_signals = {"RISK_ON", "RISK_OFF", "MISSING"}
        if (
            production_signal not in allowed_signals
            or shadow_signal not in allowed_signals
        ):
            raise ValueError(
                f"Signal output for {asset} has an invalid signal label"
            )
        if not isinstance(record["signals_actionable"], bool):
            raise ValueError(
                f"Signal output for {asset} has invalid actionability"
            )
        is_withheld = record["signal_generation"] == "WITHHELD"
        is_pending = record["signal_generation"] == "PENDING"
        if is_withheld and not (
            record.get("freshness_status")
            in {"STALE_FIRST", "DATA_INVALID"}
            and record.get("state") == "STALE"
            and production_signal == "MISSING"
            and shadow_signal == "MISSING"
            and record["signals_actionable"] is False
        ):
            raise ValueError(
                f"Signal output for {asset} has inconsistent withheld state"
            )
        if is_pending:
            model_outputs = record.get("monitoring_model_outputs")
            model_names = {
                "OPTION_AC_V1",
                "DMA_V1",
                "VOLTARGET_V1",
            }
            if not (
                record.get("freshness_status") == "DATA_PENDING"
                and record.get("state") == "PENDING"
                and record["signals_actionable"] is False
                and record.get("production_routing") is False
                and record.get("capital_authorized") is False
                and record.get("monitoring_only") is True
                and isinstance(model_outputs, dict)
                and set(model_outputs) == model_names
                and isinstance(record.get("validation_warnings"), list)
                and bool(record["validation_warnings"])
            ):
                raise ValueError(
                    f"Signal output for {asset} has inconsistent pending state"
                )
            for model_name, model_output in model_outputs.items():
                if (
                    not isinstance(model_output, dict)
                    or model_output.get("signal") not in allowed_signals
                    or not isinstance(model_output.get("exposure"), (int, float))
                    or not np.isfinite(model_output["exposure"])
                    or not 0 <= model_output["exposure"] <= 1
                ):
                    raise ValueError(
                        f"Pending monitoring output for {asset}/{model_name} "
                        "is invalid"
                    )
        if (
            record.get("freshness_status") == "DATA_INVALID"
            and not record.get("data_validation_errors")
        ):
            raise ValueError(
                f"Signal output for {asset} is DATA_INVALID without "
                "validation errors"
            )
        if not is_withheld and not is_pending and (
            production_signal == "MISSING" or shadow_signal == "MISSING"
        ):
            raise ValueError(
                f"Signal output for {asset} has a missing signal "
                "without a withheld state"
            )


# ============================================================
# MAIN
# ============================================================

def main() -> None:

    now = datetime.now(UTC)
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    runner_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    iwm_start = parse_boundary_date(
        "ALRM_IWM_SHADOW_START_DATE",
        IWM_SHADOW_START_DATE,
    )
    freeze_day = parse_boundary_date(
        "ALRM_FREEZE_DAY",
        os.environ.get("ALRM_FREEZE_DAY", "").strip(),
    )
    ensure_signal_history_file(HISTORY_FILE)
    enforce_boundary_immutability(HISTORY_FILE, iwm_start, freeze_day)
    period_type = classify_period(now, freeze_day)
    boundary_hash = governance_hash(iwm_start, freeze_day)
    iwm_model_files = {
        name: {
            "path": f"models/{filename}",
            "sha256": hashlib.sha256(
                (ROOT_DIR / "models" / filename).read_bytes()
            ).hexdigest(),
        }
        for name, filename in (
            ("OPTION_AC_V1", "option_ac_v1.py"),
            ("DMA_V1", "dma_v1.py"),
            ("VOLTARGET_V1", "voltarget_v1.py"),
        )
    }

    output = {
        "timestamp": timestamp,
        "system": "ALRM_V3",
        "version": "production-option-ac-iwm-monitoring-matrix",
        "production_model": PRODUCTION_MODEL,
        "shadow_model": SHADOW_MODEL,
        "shadow_capital_authorized": False,
        "production_routing": False,
        "capital_authorized": False,
        "status": "OK",
        "signals_actionable": True,
        "runner_sha256": runner_sha256,
        "ALRM_IWM_SHADOW_START_DATE": iwm_start,
        "ALRM_FREEZE_DAY": freeze_day,
        "PERIOD_TYPE": period_type,
        "governance_hash": boundary_hash,
        "iwm_monitoring_matrix": {
            "models": list(IWM_MONITORING_MODELS),
            "owner_decision": IWM_MONITORING_DECISION,
            "model_files": iwm_model_files,
            "monitoring_only": True,
            "capital_authorized": False,
            "production_routing": False,
            "parameter_changes": False,
        },
        "signal_timing": (
            "Latest completed daily close; "
            "intended for next execution session"
        ),
        "assets": {},
    }

    print()
    print("=" * 76)
    print("ALRM V3 DAILY SIGNALS")
    print("=" * 76)
    print(f"Generated: {timestamp}")
    print("Production: OPTION_AC_V1")
    print("Shadow:     DMA_V1 (no capital)")
    print(f"Repository root: {ROOT_DIR}")
    print(f"UTC exclusion date: {EXCLUDE_BAR_DATE or '(disabled)'}")
    print(f"IWM shadow start date: {IWM_SHADOW_START_DATE or '(not activated)'}")
    print("-" * 76)

    expected_asset_order = tuple(
        asset
        for asset in ASSET_ORDER
        if asset != "IWM" or iwm_shadow_is_active(now, iwm_start or "")
    )
    asset_paths = {**DATA_FILES, "IWM": IWM_DATA_FILE}
    assets_to_process = {
        asset: asset_paths[asset]
        for asset in expected_asset_order
    }

    for asset, path in assets_to_process.items():

        print(f"\n[ENGINE] Processing {asset}")

        if asset == "IWM" and not path.is_file():
            expected = expected_data_as_of(asset, now)
            missing = Freshness("STALE_FIRST", 1, expected)
            carried = stale_carry_forward(asset, HISTORY_FILE)
            output["assets"][asset] = {
                "production_model": PRODUCTION_MODEL,
                "production_signal": carried["production_signal"],
                "production_exposure": carried["production_exposure"],
                "shadow_model": SHADOW_MODEL,
                "shadow_signal": carried["shadow_signal"],
                "shadow_exposure": carried["shadow_exposure"],
                "shadow_capital_authorized": False,
                "asset_scope": "IWM_SHADOW_ONLY",
                "signals_actionable": False,
                "iwm_voltarget_model": "VOLTARGET_V1",
                "iwm_voltarget_exposure": None,
                "monitoring_only": True,
                "owner_decision": IWM_MONITORING_DECISION,
                "as_of": None,
                "freshness_status": missing.status,
                "state": carried["state"],
                "signal_generation": carried["signal_generation"],
                "stale_count": missing.stale_count,
                "expected_as_of": missing.expected_as_of.isoformat(),
                "data_sha256": None,
                "runner_sha256": runner_sha256,
            }
            print(
                "[FRESHNESS] IWM: input file unavailable; "
                "shadow signals withheld"
            )
            continue

        if asset in CRYPTO:
            validation, validation_errors = crypto_validation_result(
                asset,
                path,
            )
            crypto_pending = (
                validation.get("status") == "PENDING"
                and not validation_errors
            )
            if crypto_pending:
                report_cutoff = validation.get("completed_through")
                current_cutoff = expected_data_as_of(
                    asset,
                    now,
                ).isoformat()
                if report_cutoff != current_cutoff:
                    validation_errors.append({
                        "code": "pending_cutoff_mismatch",
                        "dates": [
                            value
                            for value in (report_cutoff, current_cutoff)
                            if isinstance(value, str)
                        ],
                    })
                    crypto_pending = False
            if validation_errors:
                expected = expected_data_as_of(asset, now)
                as_of = validation.get("accepted_as_of")
                if as_of:
                    try:
                        stale_count = check_freshness(
                            asset,
                            as_of,
                            now,
                        ).stale_count
                    except (TypeError, ValueError) as exc:
                        validation_errors.append({
                            "code": "invalid_accepted_as_of",
                            "dates": [str(as_of)],
                            "detail": str(exc),
                        })
                        as_of = None
                        stale_count = 1
                else:
                    stale_count = 1

                previous_exposures = find_previous_valid_exposures(
                    asset,
                    HISTORY_FILE,
                )
                if previous_exposures is None:
                    carried = {
                        "production_exposure": None,
                        "shadow_exposure": None,
                    }
                else:
                    carried = {
                        "production_exposure": previous_exposures[0],
                        "shadow_exposure": previous_exposures[1],
                    }
                data_sha256 = (
                    hashlib.sha256(path.read_bytes()).hexdigest()
                    if path.is_file()
                    else None
                )
                update_global_freshness_status(
                    output,
                    asset,
                    "DATA_INVALID",
                )
                output["assets"][asset] = {
                    "production_model": PRODUCTION_MODEL,
                    "production_signal": "MISSING",
                    "production_exposure": carried["production_exposure"],
                    "shadow_model": SHADOW_MODEL,
                    "shadow_signal": "MISSING",
                    "shadow_exposure": carried["shadow_exposure"],
                    "shadow_capital_authorized": False,
                    "asset_scope": "ALRM_V3",
                    "signals_actionable": False,
                    "iwm_voltarget_model": "",
                    "iwm_voltarget_exposure": None,
                    "monitoring_only": False,
                    "owner_decision": "",
                    "as_of": as_of,
                    "freshness_status": "DATA_INVALID",
                    "state": "STALE",
                    "signal_generation": "WITHHELD",
                    "stale_count": stale_count,
                    "expected_as_of": expected.isoformat(),
                    "data_sha256": data_sha256,
                    "runner_sha256": runner_sha256,
                    "data_validation_errors": validation_errors,
                }
                for error in validation_errors:
                    print(
                        f"[CRYPTO VALIDATION] {asset}: {error}",
                        file=sys.stderr,
                    )
                continue
        else:
            validation = {}
            crypto_pending = False

        print("\n========== SPX PATH DIAGNOSTICS ==========")
        print("Working directory:", os.getcwd())
        print("Runner location:", Path(__file__).resolve())
        print("Path supplied to load_close:", repr(path))
        print("Resolved input path:", Path(path).resolve())
        print("File exists:", Path(path).is_file())
        print("Parent directory exists:", Path(path).parent.is_dir())

        data_dir = Path("/home/runner/work/ALRM_V3/ALRM_V3/data")
        print("Data directory contents:")
        if data_dir.is_dir():
            for item in sorted(data_dir.iterdir()):
                print(" ", item.name, item.stat().st_size, "bytes")
        else:
            print("DATA DIRECTORY DOES NOT EXIST")

        print("==========================================\n")

        close = load_close(path)
        as_of = close.index[-1].strftime("%Y-%m-%d")
        freshness = check_freshness(asset, as_of, now)
        freshness_status = (
            "DATA_PENDING" if crypto_pending else freshness.status
        )
        data_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        update_global_freshness_status(
            output,
            asset,
            freshness_status,
        )

        ppy = 365 if asset in CRYPTO else 252
        asset_bootstrap = (
            freshness.status == "STALE_FIRST"
            and not crypto_pending
            and find_previous_valid_exposures(asset, HISTORY_FILE) is None
        )
        if asset_bootstrap:
            print(
                f"[BOOTSTRAP] {asset}: no prior valid exposure pair; "
                "generating the initial signal from available market data"
            )

        if (
            freshness.status == "STALE_FIRST"
            and not asset_bootstrap
            and not crypto_pending
        ):
            carried = stale_carry_forward(asset, HISTORY_FILE)
            update_global_freshness_status(output, asset, freshness.status)
            output["assets"][asset] = {
                "production_model": PRODUCTION_MODEL,
                "production_signal": carried["production_signal"],
                "production_exposure": carried["production_exposure"],
                "shadow_model": SHADOW_MODEL,
                "shadow_signal": carried["shadow_signal"],
                "shadow_exposure": carried["shadow_exposure"],
                "shadow_capital_authorized": False,
                "asset_scope": "IWM_SHADOW_ONLY" if asset == "IWM" else "ALRM_V3",
                "signals_actionable": False,
                "iwm_voltarget_model":
                    "VOLTARGET_V1" if asset == "IWM" else "",
                "iwm_voltarget_exposure": None,
                "monitoring_only": asset == "IWM",
                "owner_decision":
                    IWM_MONITORING_DECISION if asset == "IWM" else "",
                "as_of": as_of,
                "freshness_status": freshness.status,
                "state": carried["state"],
                "signal_generation": carried["signal_generation"],
                "stale_count": freshness.stale_count,
                "expected_as_of": freshness.expected_as_of.isoformat(),
                "data_sha256": data_sha256,
                "runner_sha256": runner_sha256,
                "data_validation_errors": [],
            }
            print(
                f"[FRESHNESS] {asset}: stale_count={freshness.stale_count}; "
                "new signals withheld"
            )
            continue

        pending_model_outputs = None
        pending_warnings = []
        if crypto_pending:
            matrix = crypto_monitoring_exposures(
                close,
                asset,
                ppy,
            )
            prod_value = matrix["OPTION_AC_V1"]
            shadow_value = matrix["DMA_V1"]
            voltarget_value = matrix["VOLTARGET_V1"]
            pending_model_outputs = {
                name: {
                    "exposure": round(value, 4),
                    "signal": signal_label(value),
                }
                for name, value in matrix.items()
            }
            pending_warnings = validation["warnings"]
        elif freshness.status == "BEAR_FLOOR":
            prod_value = OAC_FLOOR
            shadow_value = OAC_FLOOR
            voltarget_value = None
        elif asset == "IWM":
            matrix = iwm_monitoring_exposures(close, ppy)
            prod_value = matrix["OPTION_AC_V1"]
            shadow_value = matrix["DMA_V1"]
            voltarget_value = matrix["VOLTARGET_V1"]
        else:
            production_series = option_ac_v1(close, ppy)
            shadow_series = dma_v1(close, ppy)
            prod_value = float(production_series.iloc[-1])
            shadow_value = float(shadow_series.iloc[-1])
            voltarget_value = None

        if not (
            np.isfinite(prod_value)
            and np.isfinite(shadow_value)
        ):
            raise ValueError(
                f"Non-finite exposure for {asset}"
            )

        prod_value = float(
            np.clip(prod_value, 0.0, 1.0)
        )

        shadow_value = float(
            np.clip(shadow_value, 0.0, 1.0)
        )

        output["assets"][asset] = {
            "production_model": PRODUCTION_MODEL,
            "production_signal": (
                "MISSING" if crypto_pending else signal_label(prod_value)
            ),
            "production_exposure": (
                None if crypto_pending else round(prod_value, 4)
            ),
            "shadow_model": SHADOW_MODEL,
            "shadow_signal": (
                "MISSING" if crypto_pending else signal_label(shadow_value)
            ),
            "shadow_exposure": (
                None if crypto_pending else round(shadow_value, 4)
            ),
            "shadow_capital_authorized": False,
            "production_routing": False,
            "capital_authorized": False,
            "asset_scope": (
                "CRYPTO_DATA_PENDING_MONITORING_ONLY"
                if crypto_pending
                else "IWM_SHADOW_ONLY" if asset == "IWM" else "ALRM_V3"
            ),
            "signals_actionable": asset != "IWM" and not crypto_pending,
            "iwm_voltarget_model":
                "VOLTARGET_V1" if asset == "IWM" else "",
            "iwm_voltarget_exposure": (
                round(voltarget_value, 4)
                if voltarget_value is not None
                else None
            ),
            "monitoring_only": asset == "IWM" or crypto_pending,
            "owner_decision":
                IWM_MONITORING_DECISION if asset == "IWM" else "",
            "as_of": as_of,
            "freshness_status": freshness_status,
            "state": (
                "PENDING"
                if crypto_pending
                else "BOOTSTRAP" if asset_bootstrap else "ACTIVE"
            ),
            "signal_generation": (
                "PENDING"
                if crypto_pending
                else "BOOTSTRAP" if asset_bootstrap else "GENERATED"
            ),
            "stale_count": freshness.stale_count,
            "expected_as_of": freshness.expected_as_of.isoformat(),
            "data_sha256": data_sha256,
            "runner_sha256": runner_sha256,
            "data_validation_errors": [],
            "validation_warnings": pending_warnings,
            "monitoring_model_outputs": pending_model_outputs,
        }

        if crypto_pending:
            print(
                f"[DATA_PENDING] {asset}: model outputs are monitoring-only; "
                "signals are non-actionable and no routing/capital is allowed"
            )
        elif asset == "IWM":
            voltarget_text = (
                f"{voltarget_value:.4f}"
                if voltarget_value is not None
                else "unavailable"
            )
            print(
                f"IWM  | As-of={as_of} | MONITORING ONLY | "
                f"OPTION_AC_V1={prod_value:.4f} | "
                f"DMA_V1={shadow_value:.4f} | "
                f"VOLTARGET_V1={voltarget_text} | "
                "no capital / no routing"
            )
        else:
            print(
                f"{asset:<4} | "
                f"As-of={as_of} | "
                f"Prod={prod_value:.4f} "
                f"({signal_label(prod_value):<8}) | "
                f"Shadow={shadow_value:.4f} "
                f"({signal_label(shadow_value)})"
            )

    validate_signal_output(output, expected_asset_order)
    write_json_atomic(
        OUTPUT_JSON,
        output,
    )

    append_signal_history(
        timestamp,
        output,
    )

    print("-" * 76)
    print(f"Output updated: {OUTPUT_JSON}")
    print(f"History updated: {HISTORY_FILE}")
    print("No production/shadow model routing was changed.")
    print()


if __name__ == "__main__":
    main()