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

    def unexpected_corroboration(_asset, _missing_day):
        raise AssertionError("Invalid OHLCV must not enter pending state")

    result = merge_crypto_history(
        "SOL",
        provider,
        accepted_path,
        output_path,
        date(2026, 11, 1),
        corroborate_missing_day=unexpected_corroboration,
    )

    assert result["status"] == "INVALID"
    invalid = next(
        error for error in result["errors"]
        if error["code"] == "invalid_ohlc_rows"
    )
    assert invalid["dates"] == ["2026-11-01"]
    assert accepted_path.read_bytes() == original


def confirmed_exchange_bars(day="2026-11-01"):
    return {
        provider: {
            "status": "CONFIRMED",
            "date": day,
            "completed": True,
        }
        for provider in ("binance", "kraken")
    }


def binance_451_with_kraken_confirmation(day="2026-11-01"):
    return {
        "binance": {
            "status": "HTTP_451",
            "http_status": 451,
            "detail": "HTTP Error 451: Unavailable For Legal Reasons",
        },
        "kraken": {
            "status": "CONFIRMED",
            "date": day,
            "completed": True,
        },
    }


def test_newest_day_gap_with_exchange_corroboration_is_pending(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_btc.csv"

    def corroborate(asset, missing_day):
        assert asset == "BTC"
        assert missing_day == date(2026, 11, 1)
        return confirmed_exchange_bars()

    result = merge_crypto_history(
        "BTC",
        bars(["2026-10-30", "2026-10-31", "2026-11-02"]),
        accepted_path,
        output_path,
        date(2026, 11, 1),
        corroborate_missing_day=corroborate,
    )

    assert result["status"] == "PENDING"
    assert result["errors"] == []
    assert result["warnings"][0]["code"] == (
        "newest_completed_day_provider_lag"
    )
    assert result["warnings"][0]["dates"] == ["2026-11-01"]
    expected_dates = ["2026-10-30", "2026-10-31"]
    assert pd.read_csv(accepted_path)["Date"].tolist() == expected_dates
    assert pd.read_csv(output_path)["Date"].tolist() == expected_dates


def test_newest_day_gap_with_binance_451_and_kraken_confirmation_is_pending(
    tmp_path,
):
    result = merge_crypto_history(
        "BTC",
        bars(["2026-10-30", "2026-10-31"]),
        tmp_path / "accepted.csv",
        tmp_path / "raw_btc.csv",
        date(2026, 11, 1),
        corroborate_missing_day=lambda _asset, _day: (
            binance_451_with_kraken_confirmation()
        ),
    )

    assert result["status"] == "PENDING"
    corroboration = result["warnings"][0]["exchange_corroboration"]
    assert corroboration["binance"]["status"] == "HTTP_451"
    assert corroboration["binance"]["http_status"] == 451
    assert corroboration["kraken"]["status"] == "CONFIRMED"


def test_pending_merge_preserves_previous_accepted_dates(tmp_path):
    accepted_path = tmp_path / "accepted.csv"
    output_path = tmp_path / "raw_btc.csv"
    bars(["2026-10-28", "2026-10-29", "2026-10-30", "2026-10-31"]).to_csv(
        accepted_path,
        index=False,
    )

    result = merge_crypto_history(
        "BTC",
        bars(["2026-10-30", "2026-10-31", "2026-11-02"]),
        accepted_path,
        output_path,
        date(2026, 11, 1),
        corroborate_missing_day=lambda _asset, _day: confirmed_exchange_bars(),
    )

    expected_dates = [
        "2026-10-28",
        "2026-10-29",
        "2026-10-30",
        "2026-10-31",
    ]
    assert result["status"] == "PENDING"
    assert pd.read_csv(accepted_path)["Date"].tolist() == expected_dates
    assert pd.read_csv(output_path)["Date"].tolist() == expected_dates


def test_newest_day_gap_without_both_exchange_bars_is_invalid(tmp_path):
    def corroborate(_asset, _missing_day):
        evidence = confirmed_exchange_bars()
        evidence["kraken"] = {
            "status": "MISSING",
            "date": "2026-11-01",
            "completed": False,
        }
        return evidence

    result = merge_crypto_history(
        "ETH",
        bars(["2026-10-30", "2026-10-31"]),
        tmp_path / "accepted.csv",
        tmp_path / "raw_eth.csv",
        date(2026, 11, 1),
        corroborate_missing_day=corroborate,
    )

    assert result["status"] == "INVALID"
    assert result["warnings"] == []
    assert result["errors"][0]["code"] == "exchange_corroboration_failed"


def test_pending_rejects_binance_disagreement_or_other_unavailability(
    tmp_path,
):
    for binance_status in ("MISSING", "UNAVAILABLE", "INVALID_OHLCV"):
        evidence = confirmed_exchange_bars()
        evidence["binance"] = {
            "status": binance_status,
            "date": "2026-11-01",
            "completed": False,
            "http_status": 429 if binance_status == "UNAVAILABLE" else None,
        }
        result = merge_crypto_history(
            "BTC",
            bars(["2026-10-30", "2026-10-31"]),
            tmp_path / f"accepted_{binance_status}.csv",
            tmp_path / f"raw_{binance_status}.csv",
            date(2026, 11, 1),
            corroborate_missing_day=lambda _asset, _day: evidence,
        )
        assert result["status"] == "INVALID"
        assert result["errors"][0]["code"] == "exchange_corroboration_failed"


def test_pending_rejects_kraken_disagreement_even_when_binance_is_451(
    tmp_path,
):
    evidence = binance_451_with_kraken_confirmation()
    evidence["kraken"] = {
        "status": "MISSING",
        "date": "2026-11-01",
        "completed": False,
    }
    result = merge_crypto_history(
        "BTC",
        bars(["2026-10-30", "2026-10-31"]),
        tmp_path / "accepted.csv",
        tmp_path / "raw_btc.csv",
        date(2026, 11, 1),
        corroborate_missing_day=lambda _asset, _day: evidence,
    )

    assert result["status"] == "INVALID"
    assert result["errors"][0]["code"] == "exchange_corroboration_failed"


def test_historical_gap_is_never_classified_as_pending(tmp_path):
    def unexpected_corroboration(_asset, _missing_day):
        raise AssertionError("Historical gaps must not query pending providers")

    result = merge_crypto_history(
        "SOL",
        bars(["2026-10-30", "2026-11-01"]),
        tmp_path / "accepted.csv",
        tmp_path / "raw_sol.csv",
        date(2026, 11, 1),
        corroborate_missing_day=unexpected_corroboration,
    )

    assert result["status"] == "INVALID"
    missing = next(
        error for error in result["errors"]
        if error["code"] == "missing_calendar_dates"
    )
    assert missing["dates"] == ["2026-10-31"]


def test_duplicate_on_latest_gap_prevents_pending_classification(tmp_path):
    provider = bars([
        "2026-10-30",
        "2026-10-31",
        "2026-10-31",
    ])

    def unexpected_corroboration(_asset, _missing_day):
        raise AssertionError("Duplicate input must not enter pending state")

    result = merge_crypto_history(
        "BTC",
        provider,
        tmp_path / "accepted.csv",
        tmp_path / "raw_btc.csv",
        date(2026, 11, 1),
        corroborate_missing_day=unexpected_corroboration,
    )

    assert result["status"] == "INVALID"
    assert any(
        error["code"] == "duplicate_dates"
        for error in result["errors"]
    )


def test_additional_continuity_gap_prevents_pending_classification(tmp_path):
    def unexpected_corroboration(_asset, _missing_day):
        raise AssertionError("Multiple gaps must not enter pending state")

    result = merge_crypto_history(
        "BTC",
        bars(["2026-10-30"]),
        tmp_path / "accepted.csv",
        tmp_path / "raw_btc.csv",
        date(2026, 11, 1),
        corroborate_missing_day=unexpected_corroboration,
    )

    assert result["status"] == "INVALID"
    missing = next(
        error for error in result["errors"]
        if error["code"] == "missing_calendar_dates"
    )
    assert missing["dates"] == ["2026-10-31", "2026-11-01"]
