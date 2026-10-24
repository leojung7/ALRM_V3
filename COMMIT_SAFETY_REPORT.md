# Commit Safety Classification

**Repository:** `main` at `7bce6e63f1c301fc46a72d95a01766a7d112fc0c`  
**Scope:** All 13 modified tracked paths. This is a readiness assessment, not
commit authorization.

| Tracked path | Classification | Reason |
|---|---|---|
| `.github/workflows/daily_signals.yml` | NEEDS_OWNER_DECISION | Changes Python runtime, IWM date, persistent history restoration/updates, and optional freeze-day boundary. It changes scheduled operational behavior and is not live-verified. |
| `.gitignore` | NOT_SAFE_TO_COMMIT | Removes the `current_signal.json` ignore rule, allowing generated runtime output to be accidentally tracked. No need for this change is documented. |
| `backtests/ALRM_AUDIT_RUNNER.py` | NEEDS_OWNER_DECISION | Mixes path portability with VOLTARGET export, OAC floor binding, and DMA aggregation changes. The latter change parity output; commit only as an explicitly reviewed, tested audit-harness correction. |
| `backtests/ALRM_WALKFORWARD.py` | SAFE_TO_COMMIT | Diff is limited to repository-relative path handling for input/output files; no model formulas, parameters, or metrics changed. Still requires ordinary test inclusion in a later authorized commit. |
| `data/update_market_data.py` | NEEDS_OWNER_DECISION | Adds IWM required ingestion and optional Russell reference-data ingestion. This affects scheduled external-data behavior and must be committed only with the reviewed IWM deployment unit. |
| `models/option_ac_v1.py` | NEEDS_OWNER_DECISION | Working version exactly matches the owner-approved 0.10 hash, but replacing the path’s committed 0.25 source must be coordinated with the binding amendment and parity tests. Do not commit it alone or erase the 0.25 evidence identity. |
| `reports/SHADOW_MONITOR_REPORT.py` | NEEDS_OWNER_DECISION | Changes report input schema and adds IWM/multi-model descriptive outputs. It is coupled to the unverified IWM signal/history changes. |
| `requirements.txt` | NEEDS_OWNER_DECISION | Replaces three floating dependencies with a full CPython 3.14.5 environment pin set. Platform/runtime scope and deployment compatibility need an explicit environment review. |
| `signals/ALRM_SIGNAL_RUNNER.py` | NEEDS_OWNER_DECISION | Extensive operational runner changes: IWM matrix, history schema, hashes/governance metadata, and date gating. This is not a model parameter change, but it is a production signal surface and deployment is not verified. |
| `tests/test_causality.py` | NEEDS_OWNER_DECISION | New tests import untracked WS5 harness code. The test and its required implementation dependencies must be reviewed as a complete unit; this report does not authorize WS5. |
| `tests/test_model_parity.py` | NEEDS_OWNER_DECISION | Changes parity call signatures to match the modified audit runner. It must land atomically with that runner and the explicit 0.10 binding, then pass on a clean checkout. |
| `tests/test_reproducibility.py` | NEEDS_OWNER_DECISION | New tests import untracked DSR and WS5 harness modules. Dependencies and intended certification scope must be included and clean-tested together. |
| `tests/test_runner_parity.py` | NEEDS_OWNER_DECISION | Adjusts runner API calls and adds live-runner comparisons. It currently passes only with coordinated dirty-worktree code; clean-checkout lineage parity remains unverified. |

## Grouping constraints

- `models/option_ac_v1.py`, `backtests/ALRM_AUDIT_RUNNER.py`,
  `tests/test_model_parity.py`, and `tests/test_runner_parity.py` form one
  parity/binding unit. Do not commit any of these independently.
- The workflow, market-data updater, signal runner, monitor report, and IWM
  tests form an IWM deployment unit. Do not deploy or describe as active
  without successful scheduled-run evidence.
- The current dirty full-suite pass (59 passed, one warning) is not a
  substitute for a clean-checkout run of the exact proposed commit contents.

No tracked modification is authorized for commit by this report.
