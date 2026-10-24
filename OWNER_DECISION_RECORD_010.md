# ALRM V3 Owner Decision Record 010

**Decision date:** 2026-10-23  
**Authorization source:** Owner instruction supplied in this session

## Operations transition disposition

Certification remains complete with OPTION_AC_V1 as production at
FLOOR_EXPOSURE=0.10, sigma_horizon=20, and sigma_win=60. WS5 is INCOMPLETE;
no candidate is promoted and no production replacement is approved. DMA_V1
remains observation-only, VOLTARGET_V1 remains monitoring-only, and IWM
deployment remains pending live verification.

Repository inventory/classification, documentation cleanup, archive
planning, test-environment repair, IWM deployment preparation, and governance
record completion are authorized.

Freeze Day, WS1, WS5, production model or parameter changes, candidate
promotion/replacement, holdout evaluation, registry append, commit, push, and
tag are not authorized by this decision.

## Mandatory pre-commit gates

Before any commit:

1. Resolve clean-checkout test failures.
2. Reconcile forward-monitoring dates to
   `FORWARD_MONITOR_START_DATE = 2026-10-25`.
3. Complete and sign/date Owner Decision Records 008 and 009.
4. Record `research/trial_registry.csv` as canonical and
   `reports/trial_registry.csv` as a noncanonical duplicate.
5. Preserve protected certification evidence.

The recommended commit message is:

`ops: finalize operations transition preparation and monitoring governance`

## Forward-monitoring boundary

The owner-fixed start date is 2026-10-25. This decision authorizes preparation
only; it does not activate monitoring or storage. No pre-start return-based
metric, performance summary, ranking, or promotion evidence is authorized.
