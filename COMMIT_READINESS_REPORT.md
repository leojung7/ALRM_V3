# Commit Readiness

**Status: NOT SAFE TO COMMIT**

- Current branch: `main`
- Current `HEAD`: `7bce6e63f1c301fc46a72d95a01766a7d112fc0c`
- Tracked paths modified: 13
- Untracked paths: 60 (status entries, including directories)
- Deleted paths: 0
- Review merge: aborted; no active merge
- Clean-checkout tests: not passing
- Decision 008: signed/date recorded by reference; drawdown alert threshold intentionally open
- Decision 009: owner-authorized by Decision 010; registry recording pending
- Protected OPTION_AC_V1 evidence: working file differs from committed 0.25 source
- IWM deployment: not merged or live-verified

Do not commit, push, or tag until the mandatory gates pass and protected
evidence is preserved. Recommended commit message after approval:

`ops: finalize operations transition preparation and monitoring governance`

## Current main-worktree paths

Modified tracked paths:

```text
.github/workflows/daily_signals.yml
.gitignore
backtests/ALRM_AUDIT_RUNNER.py
backtests/ALRM_WALKFORWARD.py
data/update_market_data.py
models/option_ac_v1.py
reports/SHADOW_MONITOR_REPORT.py
requirements.txt
signals/ALRM_SIGNAL_RUNNER.py
tests/test_causality.py
tests/test_model_parity.py
tests/test_reproducibility.py
tests/test_runner_parity.py
```

Untracked paths (60 status entries):

```text
ARCHIVE_PLAN.md
BASELINE_VALIDATION_CRITERIA.md
BASELINE_VALIDATION_CRITERIA_v2.md
CERTIFICATION_PROTECTION_REPORT.md
COMMIT_READINESS_REPORT.md
DECISION_008_STATUS.md
DECISION_009_STATUS.md
DMA_FORWARD_OBSERVATION_PLAN.md
DSR_VALIDATION_REPORT.md
FINAL_PRE_FREEZE_BLOCKERS.md
FORWARD_MONITORING_CONFIGURATION.md
FREEZE_READINESS_REPORT.md
HOLDOUT_CONTROLS_REPORT.md
IWM_DEPLOYMENT_REPORT.md
IWM_DEPLOYMENT_REVIEW.md
MERGE_REVIEW_REPORT.md
MONITORING_MATRIX.md
MONITORING_PLAN.md
OPEN_ITEMS_REGISTER.md
OWNER_DECISION_RECORD_008.md
OWNER_DECISION_RECORD_009.md
OWNER_DECISION_RECORD_010.md
POST_MERGE_INTEGRITY_REPORT.md
POST_PUSH_VERIFICATION_CHECKLIST.md
PRE_MERGE_INTEGRITY_REPORT.md
REGISTRY_UPDATE_REPORT.md
REPOSITORY_CLASSIFICATION.md
REPRODUCIBILITY.md
ROOT_CAUSE_REPORT.md
SIGMA_DECISION_PACKAGE.md
SIGMA_LOCK_VALIDATION.md
TEST_ENVIRONMENT_AUDIT.md
VALIDATION_REPORT.md
VOLTARGET_MONITORING_PLAN.md
WS5_RESULTS.md
backtests/dsr_audit.py
backtests/ws5_harness.py
data/ws5_owner_auth_004/
docs/WS1_AUDIT_NOTES.md
docs/WS2_SHADOW_OPERATIONS.md
docs/WS5_RUNBOOK.md
freeze/
reports/g6/
reports/trial_registry.csv
reports/ws1/
reports/ws5/
reports/ws5_owner_auth_004/
research/
signals/data_freshness.py
tests/test_data_freshness.py
tests/test_dsr.py
tests/test_governance_controls.py
tests/test_holiday_expiry.py
tests/test_iwm_monitoring_matrix.py
tests/test_neff.py
tests/test_registry.py
tests/test_validation_framework.py
tests/test_ws5_harness.py
validation/
verify_g6.py
```

Deleted paths: **none**.
