# OWNER DECISION RECORD 009
# Operations transition and forward observation

**Status: OWNER-APPROVED; GOVERNANCE REGISTRY RECORDING PENDING**
**Decision date:** 2026-10-23  
**Owner signature/authorization reference:** Owner Decision 010, dated
2026-10-23

This operations-transition record complements the existing IWM monitoring
scope recorded in `freeze/OWNER_DECISION_RECORD_009.md`. It does not change
that scope or authorize production routing. Owner Decision Record 008 is
separately approved by reference to Owner Decision 010.

## Certified state and purpose

Production remains OPTION_AC_V1, floor exposure 0.10, sigma_horizon 20, and
sigma_win 60, on the certified lock / signal-runner lineage. WS5 remains
INCOMPLETE. No candidate is promoted, no replacement is approved, and Freeze
Day is unauthorized.

The purpose is limited to approved IWM monitoring, forward-observation
infrastructure, DMA_V1 forward observation only if separately authorized by
signed Record 008, VOLTARGET_V1 descriptive monitoring, and repository
inventory. This is not WS1, WS5, Freeze Day, model replacement/promotion,
parameter optimization, new candidate generation, or a new trial.

## Forward-monitor activation gate

`FORWARD_MONITOR_START_DATE = 2026-10-25`

Forward monitoring is **BLOCKED** unless all conditions hold:

1. The owner-supplied date is 2026-10-25 and matches the Decision 008 shadow
   start date.
3. `OWNER_DECISION_RECORD_008.md` is signed and dated; its drawdown alert
   threshold remains intentionally unset by owner confirmation.
4. Registry integrity passes.

Until then, prepare documents only. Enable no forward storage, alerts, or
forward monitoring calculations; append nothing to the registry. No
performance statistic may be computed for dates before the approved start.
Historical prices before that date may only be used as model-input history.

## Governance and monitoring matrix

If activated by a later signed decision, record OPTION_AC_V1, DMA_V1, and
VOLTARGET_V1 model paths and SHA-256 hashes. The research-asset matrix is:

| Asset | OPTION_AC_V1 | DMA_V1 | VOLTARGET_V1 |
|---|---|---|---|
| SPX | Production baseline | Shadow observation | Monitoring only |
| NDX | Production baseline | Shadow observation | Monitoring only |
| BTC | Production baseline | Shadow observation | Monitoring only |
| ETH | Production baseline | Shadow observation | Monitoring only |
| SOL | Production baseline | Shadow observation | Monitoring only |
| IWM | Monitoring only | Monitoring only | Monitoring only |

IWM uses no capital or production routing, switching, rankings, promotion
decisions, certification conclusions, or parameter updates. IWM evidence
cannot alter production, parameters, selection, or certification without a
separate owner decision and registry review. IWM monitoring does not modify N
or N_eff. Existing specific owner authorization is recorded in
`freeze/OWNER_DECISION_RECORD_009.md`; operational deployment remains
UNVERIFIED until a scheduled live workflow run is observed.

## Repository protection rules

No certification evidence may be rewritten, moved, renamed, archived, or
deleted. The protected asset list is recorded in
`REPOSITORY_CLASSIFICATION.md`; it includes the certified models, runner,
WS5 harness and locks, registry, owner decisions, amendments, validation
reports, snapshot manifests, holdout controls, and criteria v1/v2. The
committed `models/option_ac_v1.py` BEAR_FLOOR=0.25 divergence is also
protected certification evidence and must remain untouched.

## Decision 008 shadow rule

DMA_V1 forward observation is NOT AUTHORIZED unless Record 008 is complete,
signed, dated, recorded, and registry integrity passes. If authorized later,
the exact review rules are:

- At least 12 months of forward data for both models.
- Both models experience at least 2 qualifying drawdown episodes under the
  existing harness definition.
- DMA_V1 forward maximum drawdown is lower.
- DMA_V1 minus OPTION_AC_V1 forward Sharpe point estimate is at least zero,
  with CI reported.
- Results are not carried by one asset or period, and no asset is
  ANECDOTAL.
- Hash and replay integrity checks pass.

Meeting all conditions only opens a formal evaluation; it never switches the
production model automatically. At 24 months after the authorized start date,
the owner decides whether to continue or close the comparison.

## Prohibitions and registry

Do not use the sealed interval 2024-01-01 through start-date-minus-one for
performance analysis, reconstruct pre-start performance from
`signal_history.csv`, relax criteria v1/v2, change the 2-asset limit, or
promote any monitoring model. Append governance/monitoring entries only after
this record is signed, dated, and integrity-verified. IWM activation must be
marked PENDING VERIFICATION until a live workflow run is observed. No
registry change is authorized by this unsigned draft.

## Sign-off

Owner: ____________________  Date: ____________________
