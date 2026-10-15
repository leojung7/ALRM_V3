# ============================================================
# VOLTARGET V1  (LOCKED RULE, signal-timing fix only)
# ============================================================
# Rule (unchanged):  exposure = min(1, 20% / 40-day realised vol), no trend filter, no leverage
# Frozen parameters: VOL_WINDOW=40, VOL_TARGET=0.20, MAX_EXPOSURE=1.00, TRADING_DAYS=252
#
# Scope: EQUITY calendars only (252 bars/year). Data with weekend bars is rejected.
#
# What changed vs the previous file (rule and parameters are identical):
#   * "exposure" is now the target to HOLD NEXT SESSION (decided at the latest close).
#     The old file reported exposure.iloc[-1], i.e. the position already applied to the
#     latest session (one day stale for live use). That old value is still available as
#     "exposure_applied_today" for reconciliation.
#   * Banner/self-test say V1 (the old self-test said "V2").
#   * Single source of truth: voltarget_target() returns the UNLAGGED series; a backtest
#     harness should apply its own single 1-bar lag (position = target.shift(1)).
#   * Guards: weekend bars (7-day data) and too-short / NaN-ended series raise.
# ============================================================

import numpy as np
import pandas as pd

VOL_WINDOW = 40
VOL_TARGET = 0.20
MAX_EXPOSURE = 1.00
TRADING_DAYS = 252


def _check_equity_calendar(df):
    idx = df.index
    if isinstance(idx, pd.DatetimeIndex) and len(idx) >= 60:
        if (idx[-60:].dayofweek >= 5).mean() > 0.10:
            raise ValueError(
                "Weekend bars detected (7-day market). VOLTARGET V1 is locked for "
                "equity calendars (252 bars/year) only."
            )


def voltarget_target(close):
    """Unlagged target exposure decided at the close of each bar.
    0 until VOL_WINDOW returns exist (same as the locked version)."""
    returns = close.pct_change()
    realized_vol = returns.rolling(VOL_WINDOW).std() * np.sqrt(TRADING_DAYS)
    target = (VOL_TARGET / realized_vol).clip(upper=MAX_EXPOSURE).fillna(0.0)
    return target, realized_vol


def voltarget_signal(df):
    if "close" not in df.columns:
        raise ValueError("DataFrame must contain 'close'")
    _check_equity_calendar(df)

    close = df["close"].astype(float)
    if len(close) < VOL_WINDOW + 2:
        raise ValueError(f"Need at least {VOL_WINDOW + 2} rows")
    if np.isnan(close.iloc[-1]):
        raise ValueError("Latest close is NaN")

    target, realized_vol = voltarget_target(close)

    next_session = float(target.iloc[-1])          # hold this next session
    applied_today = float(target.iloc[-2])         # what was applied to the latest session

    as_of = None
    if isinstance(df.index, pd.DatetimeIndex):
        as_of = str(df.index[-1].date())

    return {
        "model": "VOLTARGET",
        "version": "V1",
        "signal": "RISK_ON" if next_session > 0 else "RISK_OFF",
        "exposure": round(next_session, 4),                 # NEXT-session target
        "exposure_applied_today": round(applied_today, 4),  # old 'exposure' semantics
        "price": round(float(close.iloc[-1]), 2),
        "realized_vol": round(float(realized_vol.iloc[-1]), 4),
        "as_of": as_of,
    }


# ============================================================
# SELF TEST
# ============================================================
if __name__ == "__main__":
    np.random.seed(42)
    idx = pd.bdate_range("2020-01-01", periods=500)
    prices = pd.Series(100 * np.cumprod(1 + np.random.normal(0.001, 0.03, 500)), index=idx)
    df = pd.DataFrame({"close": prices})

    # reconcile against the previous implementation's logic
    rv = prices.pct_change().rolling(VOL_WINDOW).std() * np.sqrt(TRADING_DAYS)
    old_exposure = (VOL_TARGET / rv).clip(upper=MAX_EXPOSURE).shift(1).fillna(0)

    result = voltarget_signal(df)
    assert abs(result["exposure_applied_today"] - round(float(old_exposure.iloc[-1]), 4)) < 1e-9

    print()
    print("=" * 60)
    print("VOLTARGET V1 TEST")
    print("=" * 60)
    for k, v in result.items():
        print(f"{k}: {v}")
    print("reconciliation with previous logic: OK")
