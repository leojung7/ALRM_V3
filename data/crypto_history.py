from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import os
from typing import Callable

import numpy as np
import pandas as pd


CRYPTO_ASSETS = ("BTC", "ETH", "SOL")
CRYPTO_COLUMNS = ("Date", "Open", "High", "Low", "Close", "Volume")
PRICE_COLUMNS = ("Open", "High", "Low", "Close")


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if isinstance(df.columns, pd.MultiIndex):
        fields = set(CRYPTO_COLUMNS) | {"Adj Close"}
        df.columns = [
            next(
                (str(part) for part in column if str(part) in fields),
                str(column[0]),
            )
            for column in df.columns
        ]
    return df.loc[:, ~df.columns.duplicated()].copy()


def _date_labels(values: pd.Series) -> tuple[pd.Series, list[str]]:
    parsed = pd.to_datetime(values, errors="coerce", utc=True)
    invalid = [
        str(value)
        for value, valid in zip(values, parsed.notna())
        if not valid
    ]
    labels = parsed.dt.normalize().dt.tz_localize(None)
    return labels, invalid


def _canonicalize(
    source: pd.DataFrame,
    completed_through: date,
) -> tuple[pd.DataFrame, list[dict], list[str]]:
    if source is None or source.empty:
        return pd.DataFrame(columns=CRYPTO_COLUMNS), [
            {"code": "empty_download", "dates": []}
        ], []

    df = _flatten_columns(source)
    if "Date" not in df.columns:
        df = df.reset_index()
        if "Date" not in df.columns:
            for possible in ("Datetime", "index"):
                if possible in df.columns:
                    df = df.rename(columns={possible: "Date"})
                    break

    if "Date" not in df.columns:
        return pd.DataFrame(columns=CRYPTO_COLUMNS), [
            {"code": "missing_date_column", "dates": []}
        ], []

    missing_columns = [
        column for column in CRYPTO_COLUMNS[1:]
        if column not in df.columns
    ]
    if missing_columns:
        return pd.DataFrame(columns=CRYPTO_COLUMNS), [
            {
                "code": "missing_ohlcv_columns",
                "dates": [],
                "columns": missing_columns,
            }
        ], []

    labels, invalid_dates = _date_labels(df["Date"])
    df = df.loc[:, list(CRYPTO_COLUMNS)].copy()
    df["Date"] = labels

    errors = []
    if invalid_dates:
        errors.append({
            "code": "invalid_dates",
            "dates": invalid_dates,
        })

    valid_date_rows = df["Date"].notna()
    dated = df.loc[valid_date_rows].copy()
    dated["Date"] = dated["Date"].dt.strftime("%Y-%m-%d")

    duplicate_dates = sorted(
        dated.loc[dated["Date"].duplicated(keep=False), "Date"].unique()
    )
    if duplicate_dates:
        errors.append({
            "code": "duplicate_dates",
            "dates": duplicate_dates,
        })

    for column in CRYPTO_COLUMNS[1:]:
        dated[column] = pd.to_numeric(dated[column], errors="coerce")

    completed_labels = completed_through.isoformat()
    future_dates = sorted(
        dated.loc[dated["Date"] > completed_labels, "Date"].unique()
    )
    completed = dated.loc[dated["Date"] <= completed_labels].copy()

    numeric = completed.loc[:, list(CRYPTO_COLUMNS[1:])].to_numpy(
        dtype=float
    )
    finite_rows = np.isfinite(numeric).all(axis=1)
    positive_prices = (
        completed.loc[:, list(PRICE_COLUMNS)].to_numpy(dtype=float) > 0
    ).all(axis=1)
    prices = completed.loc[:, list(PRICE_COLUMNS)].to_numpy(dtype=float)
    open_prices, high_prices, low_prices, close_prices = prices.T
    valid_ranges = (
        (high_prices >= np.maximum(open_prices, close_prices))
        & (high_prices >= low_prices)
        & (low_prices <= np.minimum(open_prices, close_prices))
        & (completed["Volume"].to_numpy(dtype=float) >= 0)
    )
    invalid_rows = ~(finite_rows & positive_prices & valid_ranges)
    if invalid_rows.any():
        errors.append({
            "code": "invalid_ohlc_rows",
            "dates": sorted(completed.loc[invalid_rows, "Date"].unique()),
        })

    return (
        completed.loc[~invalid_rows].reset_index(drop=True),
        errors,
        future_dates,
    )


def _validate_accepted(path: Path, completed_through: date) -> tuple[
    pd.DataFrame, list[dict]
]:
    if not path.is_file():
        return pd.DataFrame(columns=CRYPTO_COLUMNS), []
    try:
        source = pd.read_csv(path)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        return pd.DataFrame(columns=CRYPTO_COLUMNS), [
            {"code": "unreadable_accepted_history", "dates": [], "detail": str(exc)}
        ]

    accepted, errors, future_dates = _canonicalize(source, completed_through)
    if future_dates:
        errors.append({
            "code": "future_dates_in_accepted_history",
            "dates": future_dates,
        })
    return accepted, errors


def _missing_dates(history: pd.DataFrame, completed_through: date) -> list[str]:
    if history.empty:
        return [completed_through.isoformat()]

    existing = set(history["Date"])
    first = date.fromisoformat(min(existing))
    expected = pd.date_range(first, completed_through, freq="D")
    return [
        day.strftime("%Y-%m-%d")
        for day in expected
        if day.strftime("%Y-%m-%d") not in existing
    ]


def _write_csv_atomic(path: Path, df: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    df.loc[:, list(CRYPTO_COLUMNS)].to_csv(temporary, index=False)
    os.replace(temporary, path)


def merge_crypto_history(
    asset: str,
    downloaded: pd.DataFrame,
    accepted_path: Path,
    output_path: Path,
    completed_through: date,
    corroborate_missing_day: Callable[[str, date], dict] | None = None,
) -> dict:
    accepted, accepted_errors = _validate_accepted(
        accepted_path,
        completed_through,
    )
    incoming, incoming_errors, ignored_future_dates = _canonicalize(
        downloaded,
        completed_through,
    )

    errors = accepted_errors + incoming_errors
    if errors:
        merged = accepted
    else:
        accepted_by_date = accepted.set_index("Date")
        incoming_by_date = incoming.set_index("Date")
        merged = pd.concat(
            [accepted_by_date, incoming_by_date.loc[
                ~incoming_by_date.index.isin(accepted_by_date.index)
            ]],
        ).sort_index()
        merged.update(incoming_by_date)
        merged = merged.reset_index()

    accepted_dates = set(accepted["Date"])
    merged_dates = set(merged["Date"])
    removed_dates = sorted(accepted_dates - merged_dates)
    if removed_dates:
        errors.append({
            "code": "accepted_dates_removed",
            "dates": removed_dates,
        })

    gaps = _missing_dates(merged, completed_through)
    warnings = []
    exchange_corroboration = None
    pending = False
    completed_label = completed_through.isoformat()
    incoming_dates = set(incoming["Date"])
    pending_candidate = (
        not errors
        and gaps == [completed_label]
        and completed_label not in incoming_dates
        and corroborate_missing_day is not None
    )
    if pending_candidate:
        exchange_corroboration = corroborate_missing_day(
            asset,
            completed_through,
        )
        binance = (
            exchange_corroboration.get("binance")
            if isinstance(exchange_corroboration, dict)
            else None
        )
        kraken = (
            exchange_corroboration.get("kraken")
            if isinstance(exchange_corroboration, dict)
            else None
        )
        binance_confirms = (
            isinstance(binance, dict)
            and binance.get("status") == "CONFIRMED"
            and binance.get("date") == completed_label
            and binance.get("completed") is True
        )
        binance_blocked_by_451 = (
            isinstance(binance, dict)
            and binance.get("status") == "HTTP_451"
            and binance.get("http_status") == 451
        )
        kraken_confirms = (
            isinstance(kraken, dict)
            and kraken.get("status") == "CONFIRMED"
            and kraken.get("date") == completed_label
            and kraken.get("completed") is True
        )
        pending = (
            (binance_confirms or binance_blocked_by_451)
            and kraken_confirms
        )
        if pending:
            warnings.append({
                "code": "newest_completed_day_provider_lag",
                "dates": gaps,
                "provider": "yahoo/yfinance",
                "exchange_corroboration": exchange_corroboration,
            })
        else:
            errors.append({
                "code": "exchange_corroboration_failed",
                "dates": gaps,
                "providers": exchange_corroboration,
            })
    elif gaps:
        errors.append({
            "code": "missing_calendar_dates",
            "dates": gaps,
        })

    valid = not errors and not pending
    if valid or pending:
        _write_csv_atomic(accepted_path, merged)
        _write_csv_atomic(output_path, merged)
    elif accepted_path.is_file():
        _write_csv_atomic(output_path, accepted)
    else:
        _write_csv_atomic(
            output_path,
            pd.DataFrame(columns=CRYPTO_COLUMNS),
        )

    latest = (
        str(merged["Date"].max())
        if not merged.empty
        else None
    )
    provider_dates = list(incoming["Date"]) + ignored_future_dates
    return {
        "asset": asset,
        "status": "VALID" if valid else "PENDING" if pending else "INVALID",
        "completed_through": completed_through.isoformat(),
        "accepted_as_of": latest,
        "provider_latest_date": (
            max(provider_dates)
            if provider_dates
            else None
        ),
        "ignored_incomplete_or_future_dates": ignored_future_dates,
        "errors": errors,
        "warnings": warnings,
    }


def utc_completed_through(now: datetime | None = None) -> date:
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must include a timezone")
    return now.astimezone(timezone.utc).date() - timedelta(days=1)
