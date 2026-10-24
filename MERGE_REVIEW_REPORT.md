# Review-Only Merge Report

**Target:** clean `main` at `7bce6e63f1c301fc46a72d95a01766a7d112fc0c`  
**Source:** `feature/iwm-shadow-activation`  
**Final status: BLOCKED — REVIEW MERGE ABORTED**

The no-commit/no-ff merge applied without conflicts in an isolated temporary
worktree. It was not attempted against the dirty main worktree.

The clean baseline initially failed test collection on the missing
`voltarget_v1` export. After testing the narrow export repair and current
parity-test call signatures in the isolated review copy, parity validation
also exposed a DMA aggregation mismatch and an OPTION_AC floor mismatch
(0.25 committed source versus 0.10 certified binding). The latter is
protected certification evidence and was not changed.

The review merge was aborted. No merge remains active; no commit, push, or
tag was created. The feature branch remains separate and unverified for
deployment. See `TEST_ENVIRONMENT_AUDIT.md`.
