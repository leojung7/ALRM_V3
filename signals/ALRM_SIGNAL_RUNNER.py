# ============================================================
# ALRM_SIGNAL_RUNNER.py
# ============================================================
# ALRM V3
#
# Production Model: OPTION_AC_V1
# Shadow Model:     DMA_V1 (monitoring only; no capital)
#
# Core assets: SPX, NDX, BTC, ETH, SOL
# Shadow-only asset: IWM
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
import os
from datetime import date, datetime, UTC
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd


# ============================================================
# PATHS
# ============================================================

CODE_DIR = Path(__file__).resolve().parent
ROOT_DIR = CODE_DIR.parent

OUTPUT_JSON = ROOT_DIR / "current_signal.json"
LOG_DIR = ROOT_DIR / "logs"
HISTORY_FILE = LOG_DIR / "signal_history.csv"

DATA_FILES = {
    "SPX": ROOT_DIR / "data" / "raw_spx.csv",
    "NDX": ROOT_DIR / "data" / "raw_ndx.csv",
    "BTC": ROOT_DIR / "data" / "raw_btc.csv",
    "ETH": ROOT_DIR / "data" / "raw_eth.csv",
    "SOL": ROOT_DIR / "data" / "raw_sol.csv",
}
IWM_DATA_FILE = ROOT_DIR / "data" / "raw_iwm.csv"
IWM_SHADOW_START_DATE = os.environ.get(
    "ALRM_IWM_SHADOW_START_DATE",
    "2026-10-23",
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
EASTERN = ZoneInfo("America/New_York")


def active_asset_files(now: datetime, iwm_start_date: str) -> dict:
    assets = dict(DATA_FILES)
    if not iwm_start_date:
        return assets
    try:
        start_date = date.fromisoformat(iwm_start_date)
    except ValueError as exc:
        raise ValueError(
            "ALRM_IWM_SHADOW_START_DATE must be a YYYY-MM-DD date"
        ) from exc
    if start_date.isoformat() != iwm_start_date:
        raise ValueError(
            "ALRM_IWM_SHADOW_START_DATE must be a YYYY-MM-DD date"
        )
    if now.astimezone(EASTERN).date() >= start_date:
        assets["IWM"] = IWM_DATA_FILE
    return assets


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
    ).mean(axis=1)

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
            "as_of": data["as_of"],
        })

    df = pd.DataFrame(rows)

    if HISTORY_FILE.exists():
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


# ============================================================
# MAIN
# ============================================================

def main() -> None:

    timestamp = datetime.now(
        UTC
    ).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )

    output = {
        "timestamp": timestamp,
        "system": "ALRM_V3",
        "version": "production-option-ac-shadow-dma",
        "production_model": PRODUCTION_MODEL,
        "shadow_model": SHADOW_MODEL,
        "shadow_capital_authorized": False,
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
    print("-" * 76)

    for asset, path in active_asset_files(
        datetime.now(UTC),
        IWM_SHADOW_START_DATE,
    ).items():

        print(f"\n[ENGINE] Processing {asset}")

        from pathlib import Path
        import os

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

        ppy = 365 if asset in CRYPTO else 252

        production_series = option_ac_v1(
            close,
            ppy,
        )

        shadow_series = dma_v1(
            close,
            ppy,
        )

        prod_value = float(
            production_series.iloc[-1]
        )

        shadow_value = float(
            shadow_series.iloc[-1]
        )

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

        as_of = close.index[-1].strftime(
            "%Y-%m-%d"
        )

        output["assets"][asset] = {
            "production_model": PRODUCTION_MODEL,
            "production_signal": signal_label(
                prod_value
            ),
            "production_exposure": round(
                prod_value,
                4,
            ),
            "shadow_model": SHADOW_MODEL,
            "shadow_signal": signal_label(
                shadow_value
            ),
            "shadow_exposure": round(
                shadow_value,
                4,
            ),
            "shadow_capital_authorized": False,
            "as_of": as_of,
        }

        print(
            f"{asset:<4} | "
            f"As-of={as_of} | "
            f"Prod={prod_value:.4f} "
            f"({signal_label(prod_value):<8}) | "
            f"Shadow={shadow_value:.4f} "
            f"({signal_label(shadow_value)})"
        )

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