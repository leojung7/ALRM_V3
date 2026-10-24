# WS5 Pre-Execution Remediation — Owner Decisions 004

## Execution boundary

WS1 and WS5 were not run. No Freeze Day was authorized or initiated. No real
holdout rows were parsed, analyzed, or evaluated. Episode and panel checks read
only primary rows dated through 2023-01-31. Snapshot work hashed whole-file
bytes only, as authorized. The original lock was not edited.

The primary hurdle remains N = 250, variance = 1x, expected maximum Sharpe
1.554260.

## Remediation table

| Item | Status | Evidence and SHA-256 |
|---|---|---|
| 0 — Registry search for evaluated OPTION_AC floor 0.25 | DONE — no evaluated 0.25 configuration found; no N change | `research/trial_registry.csv` — `D333015B8A5BE1797D880778CF814A4C200B8B5E0D67C985A85FE8C886D54388`; `reports/trial_registry.csv` — `6E3E80E529F69AA8A40D03C2D6ED0AEC4D571174EE93FDD725E5EC4873070BF3`; `reports/ws1/WS1_LIMITED_RESULTS.md` — `A0DA4369FE9B9EBDBE902FCAC297724F27716E6C8CB4474E603C2B558121A963` |
| 1 — Bind production OPTION_AC implementation at floor 0.10 | DONE | `models/option_ac_v1.py` — `8453A1D2DA028F9C9E8B24E0F8ED98019D2B4C62690991F8595DDCCA626865E0`; `freeze/implementation_binding_amendment_001.json` — `1170B407BFABD93E7B8BC4065A19EB123385B88065A94B813018503DCB728003`; committed divergence is `models/option_ac_v1.py` at commit `2be3187f4da27a8941d89771d77f30e1cf2dc91e`, SHA-256 `0E2A1D4D297BFA307E40F1956A7385BE8D3B3305C7CAE33847D018C3D7DDE71D`, `BEAR_FLOOR=0.25`, explicitly unadopted |
| 2 — Recover and bind harness version | DONE — exact recorded version recovered; diff contains no exposure, episode-detection, scoring, or gate logic changes | Recorded source: commit `0eae8a23ce9900cd536614fa65e9e13629d52aef`, SHA-256 `6F47A6D14FDDFFBC6F31331C7B3DF2592B292CF7CD21A39390B3086EF53AF75DC`; amended `backtests/ws5_harness.py` — `253431626E4588BF0CEF9139A480D52965AADAB66EF44AA4DC2E0D986FC9301C`; binding and hunk classifications recorded in the implementation amendment above |
| 3 — Reserve the 2025 crypto episode and recount panel episodes | DONE | `freeze/panel_amendment_001.json` — `9FFA2095644CFE254054EA2EED118A306F7333D587E0751F011436A5FF3D02A2`; amended panel hash `fb5aee17d0771b79b4a38698fc82609cbbab689d1384a35f8ffdcc3f3a1a2e8f` |
| 4 — Hash-only frozen snapshot manifest | DONE | `freeze/frozen_snapshot_manifest_001.json` — `47E290239E54D549D9012FCDB7258D1B4ACE69F06713195F3FC63957D5F11A33`; all 10 primary/secondary input file hashes and sizes rechecked |
| 5 — S1–S7 gating classification and verification | DONE — S5 deferred as directed; raw S2 result remains FAIL under the approved limitation | Existing evidence hashes and classification details are in the S1–S7 table below |
| 6 — Re-verification | DONE | 52 tests passed; registry verification passed with 23 rows and unique IDs; synthetic guard tests passed; real access log remains header-only; original lock SHA-256 unchanged at `4B18556C6B85637DDA92DD032E55A2BBFA4852658F0C448473BF58E8CBFB6EED` |

## Stress-panel update

The entire crypto episode 2025-10-01 through 2025-11-15 was removed from the
selection panel, not truncated or deleted, and reserved for one evaluation only
after candidate freeze. No replacement episode was added. The episode was in
the panel while holdout-era data was already known; holdout blindness cannot be
claimed for it.

Counts use the existing detector with `sigma_horizon=20` and `sigma_win=60`.
Only source rows through 2023-01-31 were parsed. Qualifying counts exclude
`gap` episodes, matching the existing WS5 episode gate. Observation counts are
lower bounds from that selection-only slice.

| Asset | Observations (lower bound) | Panel episodes | Qualifying episodes | Label |
|---|---:|---:|---:|---|
| SPX | 23,684 | 7 | 7 | PASS_SAMPLE_THRESHOLD |
| NDX | 9,209 | 4 | 4 | PASS_SAMPLE_THRESHOLD |
| BTC | 2,858 | 4 | 3 | PASS_SAMPLE_THRESHOLD |
| ETH | 1,709 | 2 | 2 | ANECDOTAL |
| SOL | 826 | 1 | 1 | ANECDOTAL |

All amended panel windows were complete in the parsed selection data. ETH and
SOL remain below the three-episode threshold; their episode evidence is
anecdotal.

## S1–S7 classification

| Item | Classification | Verification status | Evidence |
|---|---|---|---|
| S1 — Execution consistency | GATES_WS5 | PASS — recorded evidence plus bound implementation guard verified | `reports/g6/s1_execution_stress_report.json`, SHA-256 `3728640780A042A6ED39DCC1CFD72EA022F8BB0FCA5405AF4A332B3DDA5AEB7A`; implementation amendment and synthetic tests |
| S2 — Independent-source validation | GATES_WS5 | FAIL — prior comparison result remains FAIL; owner-approved DOCUMENTED LIMITATION is retained | `reports/g6/s2_independent_source_validation.json`, SHA-256 `8967A450EF83530DF902452800C2BF18A2027501B3ADDFA021701762F45AEFF9`; its primary and secondary source hashes match the hash-only manifest. Differences were reported without source correction. |
| S3 — Volatility-unit audit | GATES_WS5 | PASS — recorded evidence verified | `reports/g6/s3_parameter_units_audit.json`, SHA-256 `3752033F24E3FDCC7003F3DF4FE64230B77FFEE2C7741D08C73A293A51213B99` |
| S4 — Stress-panel integrity | GATES_WS5 | PASS — amended selection-panel coverage and episode counts verified without holdout rows | `freeze/panel_amendment_001.json`, SHA-256 `9FFA2095644CFE254054EA2EED118A306F7333D587E0751F011436A5FF3D02A2` |
| S5 — Effective-asset/basket evidence | GATES_FREEZE_DAY_ONLY | INCONCLUSIVE — deferred; not run | `reports/g6/asset_dependence_report.json`, SHA-256 `CDE3E588F988EB18577A54E7D5E0602571DB6FEFC9B382DBCE45CAFB637F310D`; existing structural report is not treated as effective-asset/basket evidence |
| S6 — Look-ahead | GATES_WS5 | PASS — recorded audit plus current synthetic regression suite verified | `reports/g6/s6_lookahead_audit.json`, SHA-256 `43BC8C460722A4EF08D73CC77EA655C366487166EDACA59003D4B164D0265444` |
| S7 — Reproducibility | GATES_WS5 | PASS — recorded evidence, pinned runtime/dependencies, and full tests verified | `reports/g6/s7_reproducibility.json`, SHA-256 `BAD6DD5649586B918C49A38DDDDC58BF4CC16073203254AFB2D11FF433BE122C`; Python 3.14.5; `pip check` clean |

The aggregate historical G6 report remains raw FAIL because S2's source
comparison failed its thresholds. That raw result is not rewritten. S2 remains
an owner-approved documented limitation, not a newly asserted source
equivalence.

## Re-verification

- Full suite: `python -m pytest -q` — **52 passed**, 1
  `PytestReturnNotNoneWarning`.
- Targeted synthetic tests: bound implementation passes; exact committed 0.25
  source fails the hash guard; synthetic holdout row is denied before price
  loading and logged — **3 passed**.
- Registry: `python -m research.registry_tools verify` — **23 rows; unique IDs**.
- Hash-only manifest: **10/10** primary and secondary files match recorded
  SHA-256 and size.
- Real `freeze/holdout_access_log.csv`: header only; **zero records**.
- Original `reports/ws5/candidates.lock.json`: SHA-256 unchanged at
  `4B18556C6B85637DDA92DD032E55A2BBFA4852658F0C448473BF58E8CBFB6EED`.
- No WS1, WS5, holdout evaluation, or Freeze-Day action was performed.

## Final status

**READY_FOR_WS5_AUTHORIZATION** — remediation and evidence verification are
complete, with the previously approved S2 limitation disclosed and S5 deferred
to basket reporting/Freeze Day. This status is readiness only: it is not WS5
authorization, and no WS5 authorization record was created.
