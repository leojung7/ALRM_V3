# PRE-MERGE INTEGRITY REPORT

**Captured before review merge:** 2026-10-23  
**Purpose:** Read-only identity snapshot before reviewing
`feature/iwm-shadow-activation`.  
**No merge, commit, push, tag, registry change, model change, or lock change is
included in this report.**

## Repository state

| Field | Value |
|---|---|
| Current branch | `main` |
| Current HEAD | `7bce6e63f1c301fc46a72d95a01766a7d112fc0c` |
| Reviewed feature commit | `8896a48af0e964e1568953a207f9f97fb9d4c3e9` |
| Merge base | `7bce6e63f1c301fc46a72d95a01766a7d112fc0c` |
| Working tree | Dirty; pre-existing modified and untracked files are present. A review merge will be isolated from this worktree. |

## Protected artifact identities

| Artifact | Path | SHA-256 |
|---|---|---|
| Certified production implementation | `models/option_ac_v1.py` | `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` |
| Signal runner (current worktree before review merge) | `signals/ALRM_SIGNAL_RUNNER.py` | `35c0e96e61a375401c2573b71080c2d5619cade3b0d23d93d06e54bd3902ecd0` |
| WS5 harness | `backtests/ws5_harness.py` | `253431626e4588bf0cef9139a480d52965aadab66ef44aa4dc2e0d986fc9301c` |
| Original candidate lock | `reports/ws5/candidates.lock.json` | `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed` |
| Owner-authorized WS5 lock copy | `reports/ws5_owner_auth_004/candidates.lock.json` | `f57edc207b2ae071812e6caf94a03e064412a84f69c13f21690855c50ac6ebba` |
| Trial registry | `research/trial_registry.csv` | `d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388` |
| Owner Decision 001 | `freeze/OWNER_DECISION_RECORD_001.md` | `f921a0dd3d728738bde684a6085d43bfdf30e31d095c3d7e286992b620f6ec46` |
| Owner Decision 005 | `freeze/OWNER_DECISION_RECORD_005.md` | `5e59976189dd302b616849ce35dd4f2994a3880b624d25c7ab0227eb433e42f7` |
| Owner Decision 008 | `OWNER_DECISION_RECORD_008.md` | `0dd349ca6ab77118caa95f7e1f32aabafad7ed9a4349b46ec0564d4b13681fc8` |
| Owner Decision 009 (IWM scope record) | `freeze/OWNER_DECISION_RECORD_009.md` | `5282e5e1f9d3320b83eebb0480c8f9390f8a7114723ab2092ab70a638f240418` |
| Sigma lock amendment 001 | `freeze/sigma_lock_amendment_001.json` | `931534f9dc9abef94e473da96ed867a2e53e56f6f8edac3931c2f0989f4e5a6f` |
| Implementation binding amendment 001 | `freeze/implementation_binding_amendment_001.json` | `1170b407bfabd93e7b8bc4065a19eb123385b88065a94b813018503dcb728003` |
| Panel amendment 001 | `freeze/panel_amendment_001.json` | `9ffa2095644cfe254054ea2eed118a306f7333d587e0751f011436a5ff3d02a2` |
| Baseline validation report (including later addendum) | `VALIDATION_REPORT.md` | `2ad2e4dcbc7beb84e2bddff40bc1e5321e4b1c352f5d3416c646539dbe1c03ac` |
| Criteria v1 | `BASELINE_VALIDATION_CRITERIA.md` | `355da5f8f23dda96747f028624de9bc981fa89bc45bce0e39ecd4de0e81e2e6` |
| Criteria v2 | `BASELINE_VALIDATION_CRITERIA_v2.md` | `02fe39c3c25990b5ec343fab9b49760d612f2e15d175c23b7daefe0ef2442b4f` |
| Frozen snapshot manifest 001 | `freeze/frozen_snapshot_manifest_001.json` | `47e290239e54d549d9012fcdb7258d1b4ace69f06713195f3fc63957d5f11a33` |
| Selection-input hash manifest | `reports/ws5_owner_auth_004/inputs.sha256.json` | `afff1c507fc3521de27b11c786ac46d2c85c9890f958b07151db94f95983bdc3` |
| WS5 decision artifact | `reports/ws5_owner_auth_004/decision.json` | `5b77bbafa252701eec52b25df6ce066fee609e41c39f10f58b97eec8bea3b810` |
| WS5 integrity artifact | `reports/ws5_owner_auth_004/integrity.json` | `22ce567639eb30265b0a1dc20db0217d34260f7da4486aa3b89d4f7ab85fad47` |

The frozen manifest is hash-only. No holdout rows were opened for this
inventory. At capture time the holdout access log was header-only with zero
records.

## Test baseline

Two pre-merge runs were made:

- Current dirty main worktree: 59 passed, 0 failed, 1
  `PytestReturnNotNoneWarning` from `tests/test_runner_parity.py::test_close`.
- Clean detached checkout at the recorded HEAD: collection stopped with 2
  import errors (`voltarget_v1` missing from `backtests.ALRM_AUDIT_RUNNER` in
  `tests/test_model_parity.py` and `tests/test_runner_parity.py`). No tests
  completed in this clean checkout.

Both used `python -m pytest -q`. The dirty tree includes uncommitted changes,
so its passing count does not establish a clean-commit baseline. The clean
checkout result is the applicable pre-merge comparison for the isolated merge
review. Post-merge review results are recorded separately in
`POST_MERGE_INTEGRITY_REPORT.md`.

## Decision gate

FORWARD_MONITOR_START_DATE is not set, and Owner Decision Record 008 is
explicitly unsigned and contains an unresolved start-date placeholder.
Therefore forward monitoring calculations, alerts, and permanent forward
storage remain BLOCKED. This report authorizes none of those operations.

### Subsequent owner decision

This is the pre-merge capture. Owner Decisions 009A and 010 subsequently set
`FORWARD_MONITOR_START_DATE = 2026-10-25` and signed/dated Decision 008 by
reference, with the drawdown alert threshold intentionally left open. The
historical capture above is not the current configuration; no monitoring has
been activated.
