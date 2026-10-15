# VOLTARGET V1 LOCK RECORD

## Status

Model: VOLTARGET
Version: V1
Status: LOCKED
Lock Date: 2026-10-14

## Frozen Parameters

VOL_WINDOW = 40
VOL_TARGET = 0.20
MAX_EXPOSURE = 1.00
TRADING_DAYS = 252

## Model Rule

Exposure = min(1.00, 0.20 / RealizedVol40)

No leverage.
No trend filter.
No discretionary overrides.

## Execution

Signals are computed using the close of session t.

Target exposure is intended for session t+1.

Backtests must apply:

position = target.shift(1)

## Certified Scope

Approved:
- Equity Indexes
- 252-trading-day calendars

Not Approved:
- Cryptocurrencies
- 24/7 markets
- Weekend-traded assets
- Leveraged portfolios

## Validation

PASS - Signal generation
PASS - Volatility calculation
PASS - Exposure constraints
PASS - Equity calendar validation
PASS - Signal timing correction
PASS - Reconciliation test

Result:
reconciliation with previous logic: OK

Historical behavior unchanged.
Only live signal timing was corrected.

## Known Limitations

1. Uses realized volatility only.
2. No trend filter.
3. No explicit crash protection.
4. May react slowly to sudden volatility shifts.
5. Certified only for equity calendars.

## Change Control

The following require VOLTARGET V2:

- VOL_WINDOW changes
- VOL_TARGET changes
- MAX_EXPOSURE changes
- Execution changes
- Calendar changes
- Trend filters
- Risk filters
- Leverage

## Certification Decision

VOLTARGET V1

Status: LOCKED

Scope: Equity Markets Only

Execution: Next-Session Target Exposure

APPROVED FOR PRODUCTION MONITORING
