# DMA_V1 forward observation plan

**Authorization status: NOT AUTHORIZED.** Owner Decision Record 008 is signed
and dated, with the drawdown alert threshold intentionally unset.
`FORWARD_MONITOR_START_DATE = 2026-10-25` is owner-set; the date and signature
do not activate monitoring. Under the operations transition gate, this file
is planning documentation only; no forward calculations, alerts, or storage
are enabled.

## Frozen implementation identity

- Path: `models/dma_v1.py`
- SHA-256: `d38bb36cfdfb42292dc1bd80ad79f1d76c36ac514cf3bacb18a453268cc6f84f`
- Decision 008 comparison baseline: `models/option_ac_v1.py`, SHA-256
  `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0`

## Exact review rules if later authorized

All conditions must hold before opening a formal replacement evaluation:

1. At least 12 months of forward shadow observations for both models.
2. Both models have at least 2 qualifying drawdown episodes under the
   existing harness definition.
3. DMA_V1 forward maximum drawdown is lower than OPTION_AC_V1's.
4. Forward Sharpe difference DMA_V1 minus OPTION_AC_V1 is >= 0, with CI
   reported.
5. Results are not carried by one asset or period; no asset used is
   ANECDOTAL.
6. Hash and signal-runner replay checks pass.

Passing opens a formal evaluation only and never triggers an automatic
production switch. A short-window lead triggers nothing. At 24 months after
the owner-approved start date, the owner decides whether to continue or close.
