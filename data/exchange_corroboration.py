from datetime import date, datetime, time, timedelta, timezone
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DAY_MS = 86_400_000
DAY_SECONDS = 86_400

BINANCE_SYMBOLS = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "SOL": "SOLUSDT",
}

KRAKEN_PAIRS = {
    "BTC": "XBTUSD",
    "ETH": "ETHUSD",
    "SOL": "SOLUSD",
}


def _utc_start(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _valid_ohlc(
    open_price: float,
    high: float,
    low: float,
    close: float,
    volume: float,
) -> bool:
    return (
        all(
            value > 0
            for value in (open_price, high, low, close)
        )
        and high >= max(open_price, close)
        and high >= low
        and low <= min(open_price, close)
        and volume >= 0
    )


def _get_json(url: str, params: dict) -> object:
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"User-Agent": "ALRM_V3 crypto data validation"},
    )
    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def _failure(status: str, detail: str) -> dict:
    return {"status": status, "detail": detail}


def _binance_bar(
    asset: str,
    day: date,
    now: datetime,
) -> dict:
    symbol = BINANCE_SYMBOLS[asset]
    start_ms = int(_utc_start(day).timestamp() * 1000)
    next_ms = start_ms + DAY_MS
    if now < _utc_start(day) + timedelta(seconds=DAY_SECONDS):
        return _failure("NOT_COMPLETED", "UTC daily candle is still open")
    try:
        rows = _get_json(
            "https://api.binance.com/api/v3/klines",
            {
                "symbol": symbol,
                "interval": "1d",
                "startTime": start_ms,
                "endTime": next_ms,
                "limit": 3,
            },
        )
    except HTTPError as exc:
        if exc.code == 451:
            return {
                "status": "HTTP_451",
                "http_status": exc.code,
                "detail": str(exc),
            }
        return _failure("UNAVAILABLE", str(exc))
    except (OSError, TimeoutError, URLError, ValueError) as exc:
        return _failure("UNAVAILABLE", str(exc))

    if not isinstance(rows, list):
        return _failure("INVALID_RESPONSE", "Expected a kline list")

    row = next(
        (
            candidate
            for candidate in rows
            if isinstance(candidate, list)
            and candidate
            and candidate[0] == start_ms
        ),
        None,
    )
    if row is None:
        return _failure("MISSING", f"No {day.isoformat()} daily candle")
    if len(row) < 7:
        return _failure("INVALID_RESPONSE", "Kline row has too few fields")
    try:
        close_ms = int(row[6])
        open_price, high, low, close, volume = (
            float(row[index]) for index in (1, 2, 3, 4, 5)
        )
    except (TypeError, ValueError) as exc:
        return _failure("INVALID_RESPONSE", str(exc))

    if close_ms != next_ms - 1:
        return _failure(
            "NOT_COMPLETED",
            "Candle close time does not cover the full UTC day",
        )
    if not _valid_ohlc(open_price, high, low, close, volume):
        return _failure("INVALID_OHLCV", "Invalid Binance OHLCV values")

    return {
        "status": "CONFIRMED",
        "date": day.isoformat(),
        "completed": True,
        "symbol": symbol,
    }


def _kraken_bar(
    asset: str,
    day: date,
    now: datetime,
) -> dict:
    pair = KRAKEN_PAIRS[asset]
    start_seconds = int(_utc_start(day).timestamp())
    try:
        result = _get_json(
            "https://api.kraken.com/0/public/OHLC",
            {"pair": pair, "interval": 1440, "since": start_seconds},
        )
    except (OSError, TimeoutError, URLError, ValueError) as exc:
        return _failure("UNAVAILABLE", str(exc))

    if not isinstance(result, dict):
        return _failure("INVALID_RESPONSE", "Expected an OHLC response")
    if result.get("error"):
        return _failure(
            "INVALID_RESPONSE",
            f"Kraken returned errors: {result['error']}",
        )
    data = result.get("result")
    if not isinstance(data, dict):
        return _failure("INVALID_RESPONSE", "Missing Kraken result object")

    rows = next(
        (
            value for key, value in data.items()
            if key != "last" and isinstance(value, list)
        ),
        None,
    )
    if rows is None:
        return _failure("INVALID_RESPONSE", "Missing Kraken candle list")
    row = next(
        (
            candidate
            for candidate in rows
            if isinstance(candidate, list)
            and candidate
            and candidate[0] == start_seconds
        ),
        None,
    )
    if row is None:
        return _failure("MISSING", f"No {day.isoformat()} daily candle")
    if len(row) < 8:
        return _failure("INVALID_RESPONSE", "OHLC row has too few fields")
    try:
        open_price, high, low, close, volume = (
            float(row[index]) for index in (1, 2, 3, 4, 6)
        )
    except (TypeError, ValueError) as exc:
        return _failure("INVALID_RESPONSE", str(exc))

    completed_at = _utc_start(day) + timedelta(seconds=DAY_SECONDS)
    if now < completed_at:
        return _failure("NOT_COMPLETED", "UTC daily candle is still open")
    if not _valid_ohlc(open_price, high, low, close, volume):
        return _failure("INVALID_OHLCV", "Invalid Kraken OHLCV values")

    return {
        "status": "CONFIRMED",
        "date": day.isoformat(),
        "completed": True,
        "pair": pair,
    }


def corroborate_completed_bar(
    asset: str,
    day: date,
    now: datetime | None = None,
) -> dict:
    if asset not in BINANCE_SYMBOLS or asset not in KRAKEN_PAIRS:
        raise ValueError(f"Unsupported crypto asset for corroboration: {asset}")
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must include a timezone")
    now = now.astimezone(timezone.utc)
    return {
        "binance": _binance_bar(asset, day, now),
        "kraken": _kraken_bar(asset, day, now),
    }
