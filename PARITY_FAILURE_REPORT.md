# Parity Failure Report

## Summary

| Issue | Root cause | Production impact | Test impact | Certification impact |
|---|---|---|---|---|
| Missing `voltarget_v1` export | Clean-HEAD `backtests/ALRM_AUDIT_RUNNER.py` lacks the symbol imported by two parity tests. | None to the live signal runner; audit/backtest only. | Test collection fails in `test_model_parity.py` and `test_runner_parity.py`. | Does not alter the certified model, but prevents clean reproducibility/parity validation. |
| DMA aggregation mismatch | Audit runner defaults to `DataFrame.mean(..., skipna=True)` at clean HEAD; extracted/locked DMA uses `skipna=False`. Partial rolling-window scores are therefore averaged differently. | No direct production impact; live runner’s DMA path uses `skipna=False`. | After resolving import and call-signature errors, parity mismatches unless the audit copy uses locked aggregation semantics. | Historical backtest parity is unreliable until aligned; changing early-window output can change audit calculations and must be validated as a test-harness correction, not a production-model change. |
| OPTION_AC floor mismatch | Clean-HEAD audit runner uses floor 0.25; bound source and signal-runner lineage use 0.10. The observed parity difference was 0.15, matching the floor difference. | The production lineage is 0.10; the failing import is not a live execution failure. An unbound source import can nevertheless select 0.25 during offline evaluation. | Clean-HEAD parity fails; the dirty worktree’s coordinated 0.10 model and runner pass. | Material: an unqualified parity pass could certify or reproduce the wrong lineage. The 0.25 file/hash must remain identified as protected historical evidence. |

## Verification evidence

- Clean `HEAD` collection fails with `ImportError: cannot import name
  'voltarget_v1' from backtests.ALRM_AUDIT_RUNNER`.
- `models/voltarget_v1.py` exists; missing file, dependency, and module-path
  issues were not indicated.
- In an isolated review copy, adding the export and updating test call
  signatures exposed a DMA difference of `0.5945566700978867` until the
  aggregation semantics were aligned.
- With DMA aligned, the OPTION_AC comparison produced a maximum difference
  of `0.15`, equal to the 0.25 versus 0.10 floor difference.
- In the current dirty worktree, the coordinated audit runner, bound 0.10
  source, and updated tests pass the full suite: **59 passed, 1 warning**.
  That is not a clean-checkout result. The complete intended commit has not
  been assembled and tested from a clean tree as one reproducible set.

## Required classification

The VOLTARGET export is a backtest/audit harness omission. The DMA mismatch
is an audit implementation drift, not a production model change. The
OPTION_AC mismatch is a lineage-selection error in the parity setup: source
and runner must both be explicitly bound to the 0.10 artifact, while the
committed 0.25 evidence remains recoverable and identified. Until the
combined patch passes from a clean checkout, parity is **NOT VERIFIED for a
binding commit**.
