# Holdout Controls Report

**Selection period:** through 2023-12-31  
**Holdout period:** 2024-01-01 onward  
**Recorded holdout accesses since the log was established:** 0  
**WS5:** Not run

## Verification

| Control | Result | Evidence |
|---|---|---|
| Selection boundary recorded | PASS | `freeze/HOLDOUT_POLICY.md`; selection data dates must be no later than 2023-12-31 |
| Holdout start recorded | PASS | `freeze/HOLDOUT_POLICY.md`; 2024-01-01 |
| Access logging | PASS (synthetic sandbox) | `tests/test_governance_controls.py` verifies an allowed frozen-candidate attempt is logged and later attempts are denied |
| Unauthorized access detection | PASS (synthetic sandbox) | Sandbox probe without a frozen candidate is logged as DENIED; runner date-boundary rejection also logs a DENIED attempt |
| Holdout data accessed during this verification | NO | Production `freeze/holdout_access_log.csv` contains only its header; no holdout file or value was opened in this verification |
| WS5 tuning path blocks holdout values | PASS | Loader checks date-only columns against cutoff and rejects before loading price columns; `input_hashes` uses the same guard |
| Current locked stress panel within selection period | FAIL | `reports/ws5/candidates.lock.json` includes 2025-10-01 through 2025-11-15, which crosses the holdout boundary |

The logging test used temporary synthetic files only. It did not write to the
production access log or access actual holdout data. The access helper requires
a candidate-freeze reference for an authorized attempt. Every future actual
holdout access attempt must be logged in `freeze/holdout_access_log.csv`.

## Conclusion

The holdout guard and access logger are verified as fail-closed controls. No
holdout values were read during this verification; the empty access log
establishes no recorded access since logging was established, not that the
historical holdout was never previously observed.
However, the existing locked stress panel explicitly references a 2025 crypto
window. The runner refuses this panel before loading data. WS5 cannot proceed
until the owner-approved selection-only stress panel and a corresponding new
lock are resolved. The holdout is protected from this point forward and may
not represent a pristine historical holdout.
