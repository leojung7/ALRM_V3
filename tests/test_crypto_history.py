from datetime import date
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data.crypto_history import merge_crypto_history


def bars(dates):
    return pd.DataFrame({
        "Date": dates,
        "Open": [10.0] * len(dates),
        "High": [12.0] * len(dates),
        "Low": [9.0] * len(dates),
        "Close": [11.0] * len(dates),
        "Volume": [100.0] * len(dates),
    })


def test_overlap_merge_preserves_accepted_day_omitted_by_provider(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_btc.csv"
    accepted = bars(["2026-10-30", "2026-10-31", "2026-11-01"])
    accepted.to_csv(accepted_path, index=False)
    provider = bars(["2026-10-31", "2026-11-02"])

    result = merge_crypto_history(
        "BTC",
        provider,
        accepted_path,
        output_path,
        date(2026, 11, 1),
    )

    assert result["status"] == "VALID"
    assert result["ignored_incomplete_or_future_dates"] == ["2026-11-02"]
    merged = pd.read_csv(accepted_path)
    assert merged["Date"].tolist() == [
        "2026-10-30",
        "2026-10-31",
        "2026-11-01",
    ]
    assert pd.read_csv(output_path)["Date"].tolist() == merged["Date"].tolist()


def test_unresolved_missing_date_fails_and_preserves_accepted_file(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_eth.csv"
    accepted = bars(["2026-10-30", "2026-10-31"])
    accepted.to_csv(accepted_path, index=False)
    original = accepted_path.read_bytes()

    result = merge_crypto_history(
        "ETH",
        bars(["2026-10-31", "2026-11-02"]),
        accepted_path,
        output_path,
        date(2026, 11, 1),
    )

    assert result["status"] == "INVALID"
    missing = next(
        error for error in result["errors"]
        if error["code"] == "missing_calendar_dates"
    )
    assert missing["dates"] == ["2026-11-01"]
    assert accepted_path.read_bytes() == original
    assert pd.read_csv(output_path)["Date"].tolist() == [
        "2026-10-30",
        "2026-10-31",
    ]


def test_duplicate_dates_are_rejected_without_replacing_history(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_sol.csv"
    accepted = bars(["2026-10-30", "2026-10-31"])
    accepted.to_csv(accepted_path, index=False)
    original = accepted_path.read_bytes()

    result = merge_crypto_history(
        "SOL",
        bars(["2026-11-01", "2026-11-01"]),
        accepted_path,
        output_path,
        date(2026, 11, 1),
    )

    assert result["status"] == "INVALID"
    duplicate = next(
        error for error in result["errors"]
        if error["code"] == "duplicate_dates"
    )
    assert duplicate["dates"] == ["2026-11-01"]
    assert accepted_path.read_bytes() == original


def test_invalid_ohlc_row_reports_date_and_preserves_history(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_sol.csv"
    accepted = bars(["2026-10-30", "2026-10-31"])
    accepted.to_csv(accepted_path, index=False)
    original = accepted_path.read_bytes()
    provider = bars(["2026-11-01"])
    provider.loc[0, "High"] = 8.0

    result = merge_crypto_history(
        "SOL",
        provider,
        accepted_path,
        output_path,
        date(2026, 11, 1),
    )

    assert result["status"] == "INVALID"
    invalid = next(
        error for error in result["errors"]
        if error["code"] == "invalid_ohlc_rows"
    )
    assert invalid["dates"] == ["2026-11-01"]
    assert accepted_path.read_bytes() == original
