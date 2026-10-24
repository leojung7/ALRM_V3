# POST-MERGE-IN-WORKTREE VALIDATION REPORT

**Review outcome:** Merge aborted after validation failure. No merged working
tree is retained; there is no post-merge commit.

## Validation results

| Run | Location | Pass | Fail | Warnings / outcome |
|---|---|---:|---:|---|
| Before merge, current dirty main worktree | `C:\Model\ALRM_V3` | 59 | 0 | 1 pre-existing `PytestReturnNotNoneWarning` in `test_runner_parity.py::test_close` |
| Before merge, clean detached main checkout | `C:\Model\ALRM_V3_iwm_review` | 0 | 2 collection errors | Missing `voltarget_v1` import from `backtests.ALRM_AUDIT_RUNNER` in `test_model_parity.py` and `test_runner_parity.py` |
| After no-commit review merge | isolated review worktree | 0 | 2 collection errors | Same two import errors; no tests collected |

Command: `python -m pytest -q`. Since the post-merge run failed, the required
`git merge --abort` was executed. No merge commit was created.

## Integrity after abort

| Artifact | Path | SHA-256 after abort |
|---|---|---|
| Production implementation | `models/option_ac_v1.py` | `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` |
| Signal runner (main dirty worktree) | `signals/ALRM_SIGNAL_RUNNER.py` | `35c0e96e61a375401c2573b71080c2d5619cade3b0d23d93d06e54bd3902ecd0` |
| WS5 harness | `backtests/ws5_harness.py` | `253431626e4588bf0cef9139a480d52965aadab66ef44aa4dc2e0d986fc9301c` |
| Original candidate lock | `reports/ws5/candidates.lock.json` | `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed` |
| Registry | `research/trial_registry.csv` | `d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388` |
| Main HEAD | Git commit | `7bce6e63f1c301fc46a72d95a01766a7d112fc0c` |

The above artifact hashes match the pre-merge record. Main remains dirty with
the same pre-existing changes; the IWM feature branch remains at
`8896a48af0e964e1568953a207f9f97fb9d4c3e9`. The review worktree was removed
after abort. Registry integrity remains unchanged, with 23 rows. N and
structural N_eff remain 18 and 8. The holdout access log remains empty.

## Operational gate

No forward start date was supplied. Decision 008 is unsigned. Forward
calculations, alerts, and persistent forward storage remain disabled.

### Subsequent owner decision

This is the post-abort historical capture. Owner Decisions 009A and 010
subsequently set `FORWARD_MONITOR_START_DATE = 2026-10-25` and signed/dated
Decision 008 by reference, with the drawdown alert threshold intentionally
left open. No monitoring has been activated.
