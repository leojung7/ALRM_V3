# ALRM V3 Owner Decision Record 009

**Decision date:** 2026-10-23  
**Status:** Recorded  
**Purpose:** IWM monitoring only

This decision sets the IWM monitoring scope independently of the unsigned
draft Owner Decision Record 008. It supersedes that draft's proposed
baseline-only IWM scope; it does not sign or otherwise approve Record 008.

## Authorized monitoring matrix

For IWM, the descriptive monitoring matrix consists of:

- `OPTION_AC_V1` — certified production baseline, monitored without IWM
  production routing or capital allocation.
- `DMA_V1` — shadow model.
- `VOLTARGET_V1` — monitoring only.

The frozen model files are:

| Model | Path | SHA-256 |
|---|---|---|
| OPTION_AC_V1 | `models/option_ac_v1.py` | `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` |
| DMA_V1 | `models/dma_v1.py` | `d38bb36cfdfb42292dc1bd80ad79f1d76c36ac514cf3bacb18a453268cc6f84f` |
| VOLTARGET_V1 | `models/voltarget_v1.py` | `09e30b89ccd314d503061c36a7ca8b429394405a037cd9390771f52eea7790f6` |

## Restrictions

- No capital allocation or production routing for IWM.
- No parameter changes, model selection, or promotion logic.
- IWM monitoring results are descriptive only and must not be used to change
  production, parameters, model selection, or certification without a
  separate owner decision and registry review.
- This monitoring scope does not modify N or N_eff. It does not register a
  candidate trial.
- OPTION_AC_V1 remains the certified production baseline:
  `FLOOR_EXPOSURE=0.10`, `sigma_horizon=20`, `sigma_win=60`, lock /
  signal-runner lineage.
- DMA_V1 remains shadow. VOLTARGET_V1 remains monitoring only.
- Freeze Day remains unauthorized.

Implementation is tracked in `signals/ALRM_SIGNAL_RUNNER.py`,
`reports/SHADOW_MONITOR_REPORT.py`, and `docs/WS2_SHADOW_OPERATIONS.md`.
IWM output is marked `IWM_SHADOW_ONLY`, monitoring-only, non-actionable, and
without capital authorization. The runner records all three model
exposures plus their file hashes.
