# IWM Deployment Review

**Branch:** `feature/iwm-shadow-activation`  
**Branch commit:** `8896a48af0e964e1568953a207f9f97fb9d4c3e9`  
**Status: PREPARED; NOT MERGED OR VERIFIED**

## Branch scope

The branch diff from `main` contains:

| Path | Purpose |
|---|---|
| `.github/workflows/daily_signals.yml` | IWM activation and workflow wiring |
| `data/update_market_data.py` | IWM market-data ingestion |
| `signals/ALRM_SIGNAL_RUNNER.py` | IWM monitoring and history support |
| `tests/test_iwm_shadow.py` | Synthetic activation and persistence tests |
| `IWM_SHADOW_OPERATIONS.md` | Operational documentation |

No branch changes modify OPTION_AC_V1 model logic, candidate locks, registry
history, certified parameters, production routing, or WS5 logic.

## Date reconciliation

The workflow, runner default, activation test, and operations document now
use 2026-10-25. The feature branch's date changes are uncommitted.

## Validation and deployment

The branch's IWM test module passes: **4 passed**. No scheduled live workflow
run has been observed. The branch is not merged or deployed, and IWM remains
**PREPARED / NOT VERIFIED**. No capital allocation or production routing is
authorized.
