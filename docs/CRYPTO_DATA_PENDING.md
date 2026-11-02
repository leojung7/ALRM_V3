# Crypto newest-day provider lag

`DATA_PENDING` is a narrow status for a delayed Yahoo/yfinance daily bar. It
does not relax accepted-history continuity or make signals actionable.

The downloader may classify a crypto history as pending only when:

- The sole missing UTC date is the last completed UTC day.
- Yahoo/yfinance has no row for that date.
- The accepted and incoming rows have no other continuity, duplicate-date,
  date, or OHLCV validation errors.
- Kraken returns a valid, completed daily candle whose UTC date matches the
  missing date, and Binance either confirms the same candle or returns HTTP
  451 specifically.

For a pending result, the validator preserves prior accepted bars and accepts
only the contiguous, validated Yahoo/yfinance history before the missing date.
Exchange candles corroborate that the day traded; they are not merged into
ALRM history. OPTION_AC_V1, DMA_V1, and VOLTARGET_V1 outputs are calculated
from the accepted history and displayed under `monitoring_model_outputs` with
its actual `as_of` date. Canonical production and shadow signal fields remain
`MISSING`, and the pending row is omitted from the legacy signal history.

The output uses `freshness_status: "DATA_PENDING"` and
`signal_generation: "PENDING"`. It sets `signals_actionable`,
`production_routing`, and `capital_authorized` to `false`, marks the asset
monitoring-only, and includes the dated provider-lag warning and both
corroboration results. Binance disagreement, any Binance error other than
HTTP 451, Kraken disagreement or unavailability, a missing date that is no
longer the newest completed UTC date, an additional gap, or any other
validation error remains `DATA_INVALID` and withholds model outputs.

Implementation surfaces: [`crypto_history.py`](../data/crypto_history.py),
[`exchange_corroboration.py`](../data/exchange_corroboration.py), and
[`ALRM_SIGNAL_RUNNER.py`](../signals/ALRM_SIGNAL_RUNNER.py).
