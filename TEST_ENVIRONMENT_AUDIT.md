# Test Environment Audit

## Repository state comparison

The dirty worktree is not equivalent to clean `HEAD`. Its audit runner
contains an uncommitted VOLTARGET export and a DMA aggregation change; its
parity tests use the audit runner's current two-argument API. The clean
checkout lacks the export and retains older parity-test calls. Additional
test and support files are untracked in the dirty worktree.

This explains why a dirty-worktree pass is not evidence that clean `HEAD`
passes. The root worktree currently passes its full suite (59 passed, one
pre-existing pytest return-value warning).

## Clean-checkout findings

1. The original clean checkout fails during collection because
   `voltarget_v1` is not exported by `backtests.ALRM_AUDIT_RUNNER`.
2. After applying the narrow export in an isolated review copy and aligning
   the parity-test call signatures, DMA parity still differs unless the
   audit runner's aggregation behavior is also changed.
3. After the DMA adjustment, OPTION_AC parity differs by 0.15 because the
   clean committed model source uses the protected 0.25 floor, while the
   certified signal-runner lineage uses 0.10. This is the documented source
   divergence, not a dependency or filesystem path failure.
4. A separate isolated run that copied an untracked freshness test also
   failed to import the untracked `signals.data_freshness` helper. These
   files are not part of the clean-HEAD suite and must be included together
   if that extra test is intended to become tracked.

## Classification and disposition

- **Repository-state difference:** YES.
- **Dirty files masking clean-checkout failures:** YES.
- **Dependency issue:** No evidence; the available test environment runs the
  dirty suite.
- **Path issue:** No evidence for the VOLTARGET import.
- **Production-affecting:** The import error is not production-affecting.
- **Clean-checkout suite:** **NOT PASSING** under the protected 0.25 committed
  source evidence and current parity-test assumptions.

Do not change the protected model source or claim clean-checkout readiness.
The parity contract must be reconciled with the certified 0.10 binding while
preserving the committed 0.25 evidence before this gate can pass.
