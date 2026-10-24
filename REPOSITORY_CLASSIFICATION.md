# Repository classification

**Inventory date:** 2026-10-23  
**Scope:** 195 files in the current working tree at inventory time, excluding
`.git`, Python caches, pytest cache, virtual environments, and dependency
directories. This is classification only. No file was moved, deleted, or
archived.

Files with cross-cutting roles are assigned to the primary purpose below;
overlap is called out explicitly. Paths not listed as exact exceptions fall
under their stated directory pattern.

| Classification | Paths / file families | Reason |
|---|---|---|
| **A. PRODUCTION** | `models/option_ac_v1.py`; `signals/ALRM_SIGNAL_RUNNER.py`; `data/raw_{spx,ndx,btc,eth,sol}.csv`; `data/update_market_data.py`; `config/**`; `current_signal.json` | Certified production implementation, signal generation, market inputs, and configuration. The signal runner is dual production/monitoring code and is also referenced under SHADOW. |
| **B. GOVERNANCE** | `OWNER_DECISION_RECORD_008.md`; `OWNER_DECISION_RECORD_009.md`; `BASELINE_VALIDATION_CRITERIA*.md`; `freeze/OWNER_DECISION_RECORD_*.md`; `freeze/*amendment*.json`; `freeze/HOLDOUT_POLICY.md`; `freeze/holdout_access_log.csv`; `research/trial_registry.csv`; `research/trial_registry_schema.md`; `research/trial_registry.append_log.jsonl`; `research/REGISTRY_RECONCILIATION.md`; `research/registry_tools.py`; `research/reconcile_registry.py` | Owner decisions, boundaries, append-only trial governance, criteria, and provenance controls. |
| **C. CERTIFICATION** | `backtests/**`; `reports/g6/**`; `reports/ws1/**`; `reports/ws5/**`; `reports/ws5_owner_auth_004/**`; `reports/certification/**`; `reports/audit_out/**`; `reports/walkforward/**`; `validation/**`; `freeze/**` except the separately labeled governance/operations paths; `WS5_RESULTS.md`; `VALIDATION_REPORT.md`; `DSR_VALIDATION_REPORT.md`; `FREEZE_READINESS_REPORT.md`; `FINAL_PRE_FREEZE_BLOCKERS.md`; `HOLDOUT_CONTROLS_REPORT.md`; `SIGMA_*.md`; `REPRODUCIBILITY.md`; `docs/WS1_AUDIT_NOTES.md`; `docs/WS5_RUNBOOK.md` | Test harnesses and retained certification, validation, lock, snapshot, and freeze evidence. `reports/audit_out/**` and `reports/walkforward/**` are referenced by registry reconciliation and are not classified as archive candidates. |
| **D. OPERATIONS** | `.github/workflows/**`; `logs/**`; `reports/SHADOW_MONITOR_REPORT.py`; `reports/shadow_monitor/**`; `docs/WS2_SHADOW_OPERATIONS.md`; `IWM_DEPLOYMENT_REPORT.md`; `MONITORING_*.md`; `POST_*_INTEGRITY_REPORT.md`; `POST_PUSH_VERIFICATION_CHECKLIST.md`; `PRE_MERGE_INTEGRITY_REPORT.md`; `REGISTRY_UPDATE_REPORT.md`; `OPEN_ITEMS_REGISTER.md`; `REPOSITORY_CLASSIFICATION.md`; `ARCHIVE_PLAN.md`; `data/update_market_data.py` | Scheduled workflow, monitoring operations, integrity reporting, deployment and runbook artifacts. Data updater is also production ingestion. |
| **E. SHADOW** | `models/dma_v1.py`; `models/voltarget_v1.py`; `models/blend_dma_oac.py`; `signals/VOLTARGET_V1.py`; `tests/**`; `MONITORING_MATRIX.md`; `DMA_FORWARD_OBSERVATION_PLAN.md`; `VOLTARGET_MONITORING_PLAN.md`; `docs/WS2_SHADOW_OPERATIONS.md`; IWM-monitoring sections of `signals/ALRM_SIGNAL_RUNNER.py` and `reports/SHADOW_MONITOR_REPORT.py` | Non-production monitoring models, shadow tests and plans. The runner/report also have primary operational/production roles. |
| **F. ARCHIVE_CANDIDATE** | **None designated.** | Existing analysis outputs are referenced in registry reconciliation, and certification/governance materials are protected. No file has established archive-safe status. See `ARCHIVE_PLAN.md`. |

## Protected certification assets

Never classify the following as ARCHIVE_CANDIDATE, move, rename, archive, or
delete:

- OPTION_AC_V1, DMA_V1, VOLTARGET_V1 model sources and certified
  implementation bindings.
- Signal runner, WS5 harness, original candidate lock and amendments.
- Trial registry, registry append history, registry reconciliation and
  schema.
- All owner decisions and governance records.
- All amendments, validation reports, criteria v1/v2, snapshot manifests,
  holdout controls/logs, WS1/WS5/G6/freeze evidence, and repository commit
  identity records.
- `models/option_ac_v1.py`, including the committed BEAR_FLOOR=0.25 source
  divergence identified by the provenance record; the known divergence is
  retained as certification evidence and must not be edited or archived.

## Inventory limitations

The working tree contains uncommitted modifications and untracked artifacts.
Classification reflects paths and current inventory, not approval to commit
or deploy any of them. No cleanup operation is authorized.

