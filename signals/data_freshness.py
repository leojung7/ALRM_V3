from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from calendar import isleap
import sys
from zoneinfo import ZoneInfo


EASTERN = ZoneInfo("America/New_York")
HOLIDAY_COVERAGE_YEARS = 10
HOLIDAY_WARNING = "Holiday calendar expires within 12 months."


@dataclass(frozen=True)
class Freshness:
    status: str
    stale_count: int
    expected_as_of: date


def _observed(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    next_month = date(year + (month == 12), month % 12 + 1, 1)
    last = next_month - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _easter_sunday(year: int) -> date:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def _market_holidays(year: int) -> set[date]:
    holidays = set()
    for y in (year - 1, year, year + 1):
        holidays.add(_observed(date(y, 1, 1)))
        holidays.add(_observed(date(y, 12, 25)))
        if y >= 2022:
            holidays.add(_observed(date(y, 6, 19)))
    holidays.update({
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _easter_sunday(year) - timedelta(days=2),
        _last_weekday(year, 5, 0),
        _observed(date(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
    })
    return holidays


def holiday_calendar_coverage_end(today: date | None = None) -> date:
    if today is None:
        today = datetime.now(timezone.utc).date()
    return date(today.year + HOLIDAY_COVERAGE_YEARS, 12, 31)


def holiday_calendar_is_current(
    today: date | None = None,
    coverage_end: date | None = None,
    emit_warning: bool = True,
) -> bool:
    if today is None:
        today = datetime.now(timezone.utc).date()
    if coverage_end is None:
        coverage_end = holiday_calendar_coverage_end(today)
    one_year_later = date(today.year + 1, today.month, today.day)
    if today.month == 2 and today.day == 29 and not isleap(today.year + 1):
        one_year_later = date(today.year + 1, 2, 28)
    current = coverage_end >= one_year_later
    if not current and emit_warning:
        print(HOLIDAY_WARNING, file=sys.stderr)
    return current


def _is_equity_session(day: date, today: date | None = None) -> bool:
    if today is None:
        today = datetime.now(timezone.utc).date()
    coverage_end = holiday_calendar_coverage_end(today)
    if day > coverage_end:
        raise ValueError(
            f"Holiday calendar coverage ends at {coverage_end.isoformat()}; "
            f"cannot classify {day.isoformat()}"
        )
    return day.weekday() < 5 and day not in _market_holidays(day.year)


def _expected_equity_as_of(now: datetime) -> date:
    local = now.astimezone(EASTERN)
    expected = local.date()
    if local.time() < time(16, 15):
        expected -= timedelta(days=1)
    while not _is_equity_session(expected, local.date()):
        expected -= timedelta(days=1)
    return expected


def expected_data_as_of(asset: str, now: datetime) -> date:
    if now.tzinfo is None:
        raise ValueError("now must include a timezone")
    if asset.upper() in {"BTC", "ETH", "SOL"}:
        return now.astimezone(timezone.utc).date() - timedelta(days=1)
    return _expected_equity_as_of(now)


def check_freshness(asset: str, as_of: str | date, now: datetime | None = None) -> Freshness:
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must include a timezone")
    observed = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of

    if asset.upper() in {"BTC", "ETH", "SOL"}:
        expected = expected_data_as_of(asset, now)
        if observed > expected:
            return Freshness("STALE_FIRST", 1, expected)
        stale_count = max(0, (expected - observed).days)
    else:
        if not holiday_calendar_is_current(now.astimezone(timezone.utc).date()):
            raise RuntimeError(HOLIDAY_WARNING)
        expected = expected_data_as_of(asset, now)
        if observed > expected:
            return Freshness("STALE_FIRST", 1, expected)
        stale_count = sum(
            1
            for offset in range(1, (expected - observed).days + 1)
            if _is_equity_session(
                observed + timedelta(days=offset),
                now.astimezone(timezone.utc).date(),
            )
        )

    status = (
        "FRESH" if stale_count == 0
        else "STALE_FIRST" if stale_count == 1
        else "BEAR_FLOOR"
    )
    return Freshness(status, stale_count, expected)
