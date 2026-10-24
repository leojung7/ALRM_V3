# Open items register

| Item | State | Evidence / action needed |
|---|---|---|
| `FORWARD_MONITOR_START_DATE` | SET; NOT ACTIVE | Owner Decision 009A/010 fixes the date at 2026-10-25; Decision 008 now carries the same date. No monitoring is activated. |
| Owner Decision Record 008 | SIGNED; GOVERNANCE RECORDING PENDING | Dated 2026-10-23; start date 2026-10-25; drawdown alert threshold intentionally OPEN, no alert configured. |
| Operations transition Record 009 | OWNER-APPROVED; REGISTRY RECORDING PENDING | Owner Decision 010 provides authorization dated 2026-10-23; governance event still needs an approved append-only location and registry review. |
| IWM deployment | BLOCKED / not live verified | Review merge aborted after clean-suite collection errors. No push or scheduled run. |
| Production `data_hash` | OPEN | `freeze/freeze_manifest.json` has null production data hash. |
| Frozen snapshot gap | OPEN | Existing hash-only manifest does not establish the required production-frozen data snapshot. |
| Independent-source validation | OPEN / inconclusive | `reports/g6/s2_independent_source_validation.json` and validation evidence retain unresolved S2 discrepancies; do not correct source data. |
| S2 | UNVERIFIED | Documented limitation and discrepancy review remain. |
| S5 | UNVERIFIED | Effective-asset/basket evidence remains outstanding. |
| S7 | UNVERIFIED | Reproducibility evidence remains unverified. |
| G6 | UNVERIFIED | G6 is not complete while required S-items remain unverified. |
| Freeze-Day readiness | NOT READY | Freeze Day remains unauthorized; prerequisite evidence and separate authorization are required. |
| Drawdown alert threshold | OPEN ITEM | Decision 008 contains placeholder `[OWNER TO SET X%]`; no threshold or alert is configured. |
| Registry update | PREPARED_NOT_APPENDED | Owner signature and approved governance-entry location required. Registry currently 23 rows, unchanged. |

`READY_FOR_OPERATIONS_TRANSITION` is not asserted. It would not mean
certification complete, Freeze-Day ready, or Freeze Day authorized.
