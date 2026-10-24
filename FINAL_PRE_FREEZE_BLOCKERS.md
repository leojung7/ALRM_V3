# ALRM V3 Pre-Sigma Readiness and Blocker Record

**Repository state: READY_FOR_SIGMA_DECISION**  
**S2 governance classification: DOCUMENTED LIMITATION — owner approved**
**Selected parameters: `sigma_horizon = 20`, `sigma_win = 60`**

## A. Completed Infrastructure

- Freshness, extended holiday-calendar, stale-state, history metadata,
  registry/DSR/N_eff, source-validation, freeze-package, candidate-lock, and G6
  evidence infrastructure are present.
- WS5 harness computes 1x/2x/4x transaction-cost results. Synthetic test
  coverage verifies 2x/4x turnover-cost scaling and output metric columns; no
  WS5 performance evaluation was run.
- Pinned Python/dependencies and S7 reproducibility evidence are recorded.
- Freeze manifest includes hashes for the canonical primary panel. Production
  `data_hash` remains null because no production snapshot was created.

## B. Completed Governance

- Primary hashed datasets are designated the canonical ALRM V3 historical
  research dataset; secondary datasets remain references for monitoring and
  validation.
- Historical primary records must not be modified solely because a reference
  source differs.
- The S2 disposition is DOCUMENTED LIMITATION, approved by the owner. The raw
  S2 assessment remains FAIL; tolerances and validation methodology are
  unchanged.
- The candidate lock remains fixed at C0 plus 15 candidates. A WS5 winner
  requires a documented 12-month shadow phase before Freeze-Day promotion;
  immediate promotion is prohibited.
- The original candidate-lock hash remains preserved. The owner-approved
  `sigma_horizon = 20` amendment is in `freeze/sigma_lock_amendment_001.json`;
  `sigma_win = 60` is unchanged.
- Original WS1 is retired as infeasible. WS1-LIMITED hurdle analysis is
  complete; see `reports/ws1/WS1_LIMITED_RESULTS.md`. WS5 awaits owner review.

## C. Validation Findings

Core raw S2 results: SPX FAIL (2 violations, 5 active primary gaps); NDX FAIL
(551, 6); BTC FAIL (777, 8); ETH FAIL (878, 8); SOL FAIL (525, 8). IWM remains
INCONCLUSIVE in its separate same-vendor IWM/^RUT sensitivity comparison.
Independent validation established disagreement, not equivalence, for NDX,
BTC, ETH, and SOL; it did not establish a definitive cause.

Full details are in `validation/VALIDATION_SUMMARY.md`,
`validation/S2_DISCREPANCY_REPORT.md`, `validation/S2_CAUSE_ASSESSMENT.md`, and
`freeze/S2_LIMITATION_STATEMENT.md`.

## D. Candidate Lock Status

- Baseline C0; 15 candidates; 16 total.
- Lock audit PASS: unique IDs, lock hash matches, registered content matches,
  mutation rejection verified.
- Lock hash:
  `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`.
- No definitions or lock contents were changed.

## E. Registry Status

- Registry integrity PASS: 23 rows, unique IDs.
- Registry N = **18 structural lower bound**; not equal to lock total 16 and not
  asserted as exact historical N.
- Registry N_eff = **8 structural lower bound**; not an empirical
  return-correlation estimate.
- `INCOMPLETE_RETURNS=True` remains for OPTION_AC, DMA, VOLTARGET, V8.1, AAII,
  and unexecuted WS5 candidates. No returns were fabricated or reconstructed.
- Exact N/N_eff and DSR results remain unavailable.

See `research/REGISTRY_RECONCILIATION.md` and `research/neff_report.json`.

## F. Remaining Risks

- Owner approval of the S2 documented-limitation classification is pending.
- Raw G6 remains FAIL due to S2 even though the governance decision proposes to
  carry S2 as a documented limitation.
- Historical return streams and exact historical trial counts remain
  incomplete.
- Production frozen data and non-null `data_hash` are not available.
- Any future WS5 winner must complete 12 months of shadow operation before
  Freeze-Day promotion review.
- IWM remains inactive; its INCONCLUSIVE result affects IWM shadow activation.

## G. Remaining Decisions

1. Owner review of `reports/ws1/WS1_LIMITED_RESULTS.md` before any WS5
   authorization or execution.
3. Before Freeze-Day review, approve/freeze the production data vintage,
   populate and verify `data_hash`, satisfy the shadow-period requirement if
   applicable, and obtain explicit Freeze-Day authorization.

## H. Repository State

**READY_FOR_SIGMA_DECISION** — The owner approved the S2 DOCUMENTED LIMITATION
and selected `sigma_horizon = 20`, `sigma_win = 60`. Original WS1 is retired;
WS1-LIMITED is complete and awaits review. Raw S2/G6 remain FAIL. WS5 must wait
for owner review and separate authorization. Freeze Day remains unauthorized
and undeclared.
***

No historical WS1 performance audit or WS5 was run. WS1-LIMITED hurdle
calculations were performed; IWM shadow mode was not activated.
`ALRM_IWM_SHADOW_START_DATE` and `ALRM_FREEZE_DAY` remain unset.

## Subsequent operations-date update

The preceding blocker assessment reflects its original capture. Owner
Decisions 009A and 010 later fixed the forward/IWM monitoring start date to
2026-10-25. The Freeze Day boundary remains unset and unauthorized. This
operations-date update does not alter the historical validation evidence.
