# IWM DEPLOYMENT REPORT

**Status: BLOCKED — NOT DEPLOYED / NOT LIVE VERIFIED**  
**Review branch:** `feature/iwm-shadow-activation`  
**Branch commit:** `8896a48af0e964e1568953a207f9f97fb9d4c3e9`

## Review scope

The branch diff from main commit `7bce6e63f1c301fc46a72d95a01766a7d112fc0c`
contains five files:

- `.github/workflows/daily_signals.yml` — IWM activation environment and
  ingestion/run wiring.
- `data/update_market_data.py` — IWM data ingestion.
- `signals/ALRM_SIGNAL_RUNNER.py` — IWM monitoring hook and history output.
- `tests/test_iwm_shadow.py` — synthetic coverage.
- `IWM_SHADOW_OPERATIONS.md` — operations documentation.

No changes are present in the candidate lock, registry, frozen model sources,
WS5 harness, or certification reports. The production model logic/parameters
are not changed in this branch. The change is limited to the owner-approved
IWM monitoring surface.

## Review merge and validation

A detached review worktree was created at the main HEAD. The specified
`git merge --no-commit --no-ff feature/iwm-shadow-activation` completed
without conflicts. The pre-merge full suite in that clean checkout failed
during collection with two existing import errors: `voltarget_v1` is not
exported by `backtests.ALRM_AUDIT_RUNNER` for
`tests/test_model_parity.py` and `tests/test_runner_parity.py`.

The full suite after the review merge had the identical two collection
errors. Per the stop rule, `git merge --abort` was run. The review worktree
returned to clean main HEAD and was removed. No merge commit, push, or tag was
created.

## Gate decision

The branch content passes the allowed-change review, but full-suite
validation fails at collection in the clean baseline and after the merge.
Therefore the merge gate is **BLOCKED**. The branch is not merged or
deployed. The existing dirty main worktree was not used as the merge target
and was not cleaned or reverted.

The forward-monitor start date remains a placeholder and Owner Decision 008
remains unsigned. No forward monitoring, alerts, persistent forward storage,
or forward calculations were enabled.

## Superseding status — Owner Decision 010

The statements above describe the earlier review state. Owner Decisions 009A
and 010 now fix the forward-monitor start date at 2026-10-25, and Decision 008
is signed and dated by reference with its drawdown alert threshold
intentionally unset. The branch remains unmerged and IWM deployment remains
unverified.

## Required integrity references

Pre-merge artifact identities are recorded in
`PRE_MERGE_INTEGRITY_REPORT.md`. Final post-abort identities and test results
are recorded in `POST_MERGE_INTEGRITY_REPORT.md`.
