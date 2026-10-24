# IWM Shadow Operations

Owner Decision 005 approves IWM shadow monitoring only. The daily workflow
activates IWM on `2026-10-23` (New York date) through
`ALRM_IWM_SHADOW_START_DATE`. IWM market data is downloaded and validated as a
required input. The signal runner applies the certified `OPTION_AC_V1`
production baseline alongside the existing `DMA_V1` shadow comparison.
`shadow_capital_authorized` remains false; no production routing or model
parameters change.

IWM is written to `current_signal.json` and `logs/signal_history.csv`. The
shadow monitor summarizes every asset in signal history, so IWM appears after
the first successful run on or after the activation date. If IWM data cannot
be downloaded or validated, the daily workflow fails rather than reporting
successful monitoring without IWM.

IWM is not added to the WS5 candidate universe or trial registry. This
activation does not authorize WS5 execution, production replacement, capital
allocation, or Freeze Day.
