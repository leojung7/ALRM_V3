# Root Cause Report: Clean-Checkout VOLTARGET Import

**Status: READY_TO_FIX**  
**Scope:** Test/audit environment only. No production model logic was changed.

## Finding

`tests/test_model_parity.py` and `tests/test_runner_parity.py` import
`voltarget_v1` from `backtests.ALRM_AUDIT_RUNNER`. The clean `main` version of
that module has no `voltarget_v1` symbol. The extracted model exists at
`models/voltarget_v1.py`, and the registry contains `VOLTARGET_V1`; this is a
missing audit-runner export/registration, not a missing model file.

The current dirty worktree contains a `voltarget_v1` function in
`backtests/ALRM_AUDIT_RUNNER.py`, which is why the targeted parity tests
collect and pass there. That function is not committed at `HEAD`.

## Classification

| Cause class | Finding |
|---|---|
| Missing import/export | **YES** — the audit-runner module does not export `voltarget_v1` at clean `HEAD`. |
| Missing registration | **YES** — no function binding is present in that module. |
| Missing model file | **NO** — `models/voltarget_v1.py` exists. |
| Path issue | **NO evidence** — import resolves the expected audit-runner path. |
| Dependency issue | **NO evidence** — targeted tests run with installed dependencies. |
| Test-only / audit-only | **YES** — collection failure is in parity tests importing the audit runner. |
| Production issue | **NO** — live signal generation does not import the backtest audit runner. |

## Affected surfaces

- `backtests/ALRM_AUDIT_RUNNER.py` — missing clean-HEAD export.
- `tests/test_model_parity.py` — imports the missing export.
- `tests/test_runner_parity.py` — imports the missing export.

The missing export has a narrow implementation in the dirty worktree, but a
clean-checkout verification also exposed separate parity failures described
in `TEST_ENVIRONMENT_AUDIT.md`. Therefore the narrow import finding is
resolved diagnostically, but the entire clean-checkout gate is not yet PASS.
