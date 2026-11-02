from datetime import date, datetime, time, timezone
from urllib.error import HTTPError

from data import exchange_corroboration as exchanges


def test_exchange_daily_bars_must_match_date_and_be_complete(monkeypatch):
    day = date(2026, 11, 1)
    start = datetime.combine(day, time.min, tzinfo=timezone.utc)
    start_seconds = int(start.timestamp())
    start_ms = start_seconds * 1000
    next_ms = start_ms + exchanges.DAY_MS

    def fake_get_json(url, params):
        if "binance.com" in url:
            assert params["startTime"] == start_ms
            return [[
                start_ms,
                "100",
                "110",
                "90",
                "105",
                "250",
                next_ms - 1,
            ]]
        assert params["since"] == start_seconds
        return {
            "error": [],
            "result": {
                "XXBTZUSD": [[
                    start_seconds,
                    "100",
                    "110",
                    "90",
                    "105",
                    "102",
                    "250",
                    100,
                ]],
                "last": start_seconds,
            },
        }

    monkeypatch.setattr(exchanges, "_get_json", fake_get_json)
    result = exchanges.corroborate_completed_bar(
        "BTC",
        day,
        now=datetime(2026, 11, 2, 1, tzinfo=timezone.utc),
    )

    assert result["binance"]["status"] == "CONFIRMED"
    assert result["kraken"]["status"] == "CONFIRMED"
    assert result["binance"]["date"] == "2026-11-01"
    assert result["kraken"]["date"] == "2026-11-01"
    assert result["binance"]["completed"] is True
    assert result["kraken"]["completed"] is True


def test_exchange_candles_for_current_utc_day_are_not_confirmed(monkeypatch):
    day = date(2026, 11, 1)
    start = datetime.combine(day, time.min, tzinfo=timezone.utc)
    start_seconds = int(start.timestamp())
    start_ms = start_seconds * 1000
    next_ms = start_ms + exchanges.DAY_MS

    def fake_get_json(url, _params):
        if "binance.com" in url:
            return [[
                start_ms,
                "100",
                "110",
                "90",
                "105",
                "250",
                next_ms - 1,
            ]]
        return {
            "error": [],
            "result": {
                "XXBTZUSD": [[
                    start_seconds,
                    "100",
                    "110",
                    "90",
                    "105",
                    "102",
                    "250",
                    100,
                ]],
                "last": start_seconds,
            },
        }

    monkeypatch.setattr(exchanges, "_get_json", fake_get_json)
    result = exchanges.corroborate_completed_bar(
        "BTC",
        day,
        now=datetime(2026, 11, 1, 23, 59, tzinfo=timezone.utc),
    )

    assert result["binance"]["status"] == "NOT_COMPLETED"
    assert result["kraken"]["status"] == "NOT_COMPLETED"


def test_binance_http_451_is_reported_as_specific_status(monkeypatch):
    def unavailable(*_args, **_kwargs):
        raise HTTPError(
            "https://api.binance.com/api/v3/klines",
            451,
            "Unavailable For Legal Reasons",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(exchanges, "_get_json", unavailable)
    result = exchanges._binance_bar(
        "BTC",
        date(2026, 11, 1),
        now=datetime(2026, 11, 2, 1, tzinfo=timezone.utc),
    )

    assert result["status"] == "HTTP_451"
    assert result["http_status"] == 451


def test_other_binance_http_errors_do_not_use_451_status(monkeypatch):
    def unavailable(*_args, **_kwargs):
        raise HTTPError(
            "https://api.binance.com/api/v3/klines",
            429,
            "Too Many Requests",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(exchanges, "_get_json", unavailable)
    result = exchanges._binance_bar(
        "BTC",
        date(2026, 11, 1),
        now=datetime(2026, 11, 2, 1, tzinfo=timezone.utc),
    )

    assert result["status"] == "UNAVAILABLE"
    assert result["status"] != "HTTP_451"
