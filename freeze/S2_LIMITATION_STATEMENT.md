# S2 Canonical Source and Limitation Statement

**Governance classification:** DOCUMENTED_LIMITATION  
**Approval status:** Approved by owner on 2026-10-23  
**Repository readiness:** READY_FOR_SIGMA_DECISION  
**Freeze Day:** Not authorized or declared  
**Evidence date:** 2026-10-23

## Validation finding

Independent-source comparisons were performed for SPX, NDX, BTC, ETH, SOL, and
IWM. Under the existing S2 thresholds and comparison method, the core
comparisons remain FAIL for SPX, NDX, BTC, ETH, and SOL; IWM remains
INCONCLUSIVE. NDX, BTC, ETH, and SOL have significant return divergences. The
validation did not establish a definitive cause for the divergences. No source
was adjudicated as erroneous, and no tolerance or comparison methodology was
changed.

The raw machine-readable validation result remains `FAIL`; the owner-approved
governance disposition treats S2 as a documented limitation rather than an
open blocker.
Secondary sources remain reference datasets for validation and monitoring.
They are not replacements for the canonical historical research input.

## Canonical primary research datasets

The owner accepts the hashed Yahoo primary files as the official ALRM V3
research datasets. They are not retroactively adjusted solely due to
secondary-source disagreement. These SHA-256 values identify the exact files
reviewed:

| Asset | Canonical file | SHA-256 |
|---|---|---|
| SPX | `data/raw_spx.csv` | `536b3aebc898716651b23b883fab499a3b2ab079ccf765b6865cdf939c6ead05` |
| NDX | `data/raw_ndx.csv` | `84a26c0b46daa1a4e6903382b910d6d4fbf69645f4b6ce958b2c52636b32e3f7` |
| BTC | `data/raw_btc.csv` | `3e570f32e1d07c4764a2725d360784b96931aceeced4541f96920cb04536d1b9` |
| ETH | `data/raw_eth.csv` | `cd5f785acb9bffaeaf3e35a588848281cec19c0ea51bdc92bd69892a745cd650` |
| SOL | `data/raw_sol.csv` | `5a48339c5ad2495821b50f5f31d7e3cb5e21c8218959e85e4b31837bc129d9f2` |

This designation records dataset identity and historical research authority; it
does not assert that the files are a production-frozen snapshot. The freeze
manifest's `data_hash` remains null until an approved production snapshot is
created.

## Residual-risk containment

- Any WS5 winner must complete a full 12-month shadow phase before it can be
  considered for Freeze-Day promotion.
- Immediate Freeze-Day promotion after WS5 is prohibited.
- WS5 evaluation must report both 2x and 4x friction stress results. The
  existing harness computes those metrics; synthetic tests verify their
  turnover-cost scaling. No WS5 evaluation was run for this decision.
- The candidate lock remains C0 plus 15 candidates (16 total); candidate
  definitions and parameters are unchanged.
- S6 look-ahead remains PASS (320/320 exact matches); S7 reproducibility
  remains PASS.
- The owner selected `sigma_horizon = 20` with `sigma_win = 60`. The previous
  sigma-horizon lock is superseded by OWNER_DECISION_RECORD_001; its original
  hash is preserved, and the amendment is recorded separately.
- Original WS1 is retired as infeasible; historical-return recovery is not
  authorized. WS1-LIMITED completed as an expected-maximum-Sharpe hurdle
  analysis using an owner-specified hypothetical variance basis; it did not
  produce historical DSR point estimates. WS5 and Freeze-Day authorization
  remain ungranted.

The harness's `Freeze Candidate` label is not Freeze-Day authorization and
cannot waive the mandatory shadow period. Promotion remains subject to this
limitation statement and a separately reviewed shadow record spanning at least
12 months.

## Related evidence

- Raw validation and per-source hashes: `validation/validation_report.json`
- Detailed divergence evidence: `validation/S2_DISCREPANCY_REPORT.md`
- Cause uncertainty and top-20 tables: `validation/S2_CAUSE_ASSESSMENT.md`
- Candidate lock audit: `freeze/candidate_lock_audit.json`
- S6 evidence: `reports/g6/s6_lookahead_audit.json`
- S7 evidence: `reports/g6/s7_reproducibility.json`
