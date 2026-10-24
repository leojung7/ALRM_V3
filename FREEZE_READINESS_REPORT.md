# ALRM V3 Freeze-Day Readiness Report

> **Current status as of 2026-10-23: NOT READY FOR FREEZE DAY.** This report
> supersedes the pre-execution readiness statements below. Owner Decision 005
> confirms the certified production baseline and approves IWM shadow
> monitoring, but it does not approve any WS5 candidate, production
> replacement, or Freeze Day. Freeze Day remains unauthorized.

## Current determination

**Freeze-Day readiness: NOT READY.** Owner Decision 005 establishes the
authoritative production lineage and parameters, but the existing WS5 run
does not select or qualify a candidate, material integrity evidence remains
unverified, and a production-frozen data snapshot has not been established.
This is an evidence/readiness determination only, not authorization to execute
Freeze Day.

### Owner decision recorded

- Certified production: `OPTION_AC_V1`, lock / signal-runner lineage.
- Certified floor exposure: `0.10`.
- Certified parameters: `sigma_horizon = 20`, `sigma_win = 60`.
- IWM shadow monitoring: approved, shadow-only.
- No WS5 candidate is approved for promotion or production replacement.
- Current production baseline: unchanged.
- Freeze Day: not authorized.
- Full decision: `freeze/OWNER_DECISION_RECORD_005.md`.

### Readiness findings

| Area | Status | Evidence and impact |
|---|---|---|
| Production lineage and configuration | **MET** | Decision 005 affirms the certified lock / signal-runner lineage, floor 0.10, and sigma values 20/60. The implementation binding is recorded in `freeze/implementation_binding_amendment_001.json`. |
| WS5 candidate outcome | **NOT MET** | The one authorized run recorded `selected: null`, outcome `INCOMPLETE`, and all 15 candidates as Inconclusive. The owner has explicitly approved no candidate for promotion. See `reports/ws5_owner_auth_004/decision.json` and `WS5_RESULTS.md`. |
| Run integrity / G6 | **NOT MET** | The run’s `integrity.json` marks G6, S2, S5, and S7 UNVERIFIED. S5 evidence was deferred; the run does not establish complete basket/effective-asset evidence. |
| Frozen production data snapshot | **NOT MET** | `freeze/freeze_manifest.json` has `data_hash: null`. `freeze/frozen_snapshot_manifest_001.json` is hash-only identity evidence and does not itself establish the production-frozen snapshot required for Freeze Day. |
| S2 source limitation | **DOCUMENTED LIMITATION** | Owner acceptance does not alter raw source-validation findings. They remain a material limitation to disclose and carry through any future readiness decision; see `freeze/S2_LIMITATION_STATEMENT.md` and validation reports. |
| IWM shadow authorization | **APPROVED; CODE CONFIGURED; RUN NOT YET EVIDENCED** | The workflow is configured to activate IWM shadow monitoring from 2026-10-25, with IWM ingestion, signal generation, history logging, and reporting wired in. The updated code has not yet been deployed or confirmed in a scheduled run, so no monitoring continuity or duration is established. |
| Holdout | **PROTECTED; NOT A FREEZE-DAY PASS** | Holdout access log is header-only at this assessment. The holdout is not authorized for evaluation by Decision 005 and is not represented as a pristine historical holdout. |
| Freeze-Day authorization | **NOT AUTHORIZED** | Decision 005 explicitly leaves Freeze Day to a separate owner decision. |

### Required before a future Freeze-Day decision

1. Resolve the recorded WS5 integrity gaps with the required evidence. Do not
   reinterpret UNVERIFIED as PASS. Any additional evaluation requires its own
   authorization and must not access the holdout without explicit
   authorization under the holdout policy.
2. Establish and verify the actual production-frozen data snapshot and
   populate a non-null `data_hash` in the freeze manifest. The hash-only
   manifest is not a substitute.
3. Deploy the approved IWM shadow configuration and, if shadow evidence is
   required for the proposed Freeze-Day scope, separately establish its
   start, continuity, and required duration. Code configuration and approval
   alone are not evidence that a shadow period occurred.
4. Preserve and disclose the accepted S2 limitation, the unaudited historical
   selection, and all other limitations in the decision package.
5. Obtain a separate explicit Freeze-Day owner decision. No item in Decision
   005 constitutes that authorization.

No candidate promotion or production replacement is eligible under Decision
005. If a future decision proposes promoting a WS5 winner, the previously
recorded 12-month shadow requirement for a WS5 winner applies; no winner or
such shadow phase is established by the current record.

## Historical readiness record

The pre-execution material below documents earlier governance and setup
findings. Its former `READY_FOR_SIGMA_DECISION` status is historical and must
not be interpreted as current Freeze-Day readiness.

**Repository state: READY_FOR_SIGMA_DECISION**  
**S2 governance classification: DOCUMENTED LIMITATION — owner approved**  
**Selected parameters: `sigma_horizon = 20`, `sigma_win = 60`**  
**WS1-LIMITED completed; WS5 awaits owner review; Freeze Day remains unauthorized**

**Primary WS5 hurdle:** N=250, 1.0x variance; expected maximum Sharpe = 1.554260.
All other N/variance combinations are sensitivity analyses.

Required reporting: N_eff=8 and N=10, 18, 25, 50, 100, 250, each at 0.5x,
1.0x, and 2.0x variance. WS5 disclosure: "Conditional on documented structural
lower bounds (N ≥ 18, N_eff ≥ 8) and reported N sensitivity through N = 250.
Historical selection was not auditable. This is not an audited
multiple-testing correction." No empirical cross-trial Sharpe variance exists;
WS1-LIMITED uses documented sensitivity assumptions only. The holdout is
protected from this point forward and may not represent a pristine historical
holdout.

## A. Completed Infrastructure

- Freshness/holiday handling, stale-state handling, signal-history metadata,
  registry/DSR/N_eff tooling, source-validation tooling, freeze-package
  generation, candidate-lock audit, and G6 evidence-generation tooling are
  present.
- WS5 harness exposes 1x, 2x, and 4x transaction-cost metrics. Synthetic tests
  verify that 2x and 4x deductions scale with turnover and that metric columns
  are emitted. No market-data WS5 evaluation was run.
- Pinned environment and reproducibility evidence are recorded; the S7
  evidence reports CPython 3.14.5 and `pip check` PASS.
- Current raw source files are hash-identified in `freeze/freeze_manifest.json`.
  This is not a production snapshot; `data_hash` remains null.

## B. Completed Governance

- The hashed primary panel is designated the canonical ALRM V3 historical
  research dataset. Secondary sources are reference datasets for monitoring
  and validation. Historical primary records must not be modified solely
  because a reference source differs.
- S2 disposition is DOCUMENTED LIMITATION, approved by the owner. Raw S2
  remains FAIL for the core universe; this does not rewrite validation
  findings.
- The original 16-entry candidate lock is preserved. Candidate definitions
  were not changed; the owner-approved sigma-horizon amendment is separately
  recorded in `freeze/sigma_lock_amendment_001.json`.
- Any WS5 winner must complete a documented 12-month shadow phase before a
  Freeze-Day promotion review. Immediate promotion is prohibited.
- Owner selected `sigma_horizon = 20`; `sigma_win = 60` remains unchanged.
  Original WS1 is retired; WS1-LIMITED hurdle analysis is complete and awaits
  owner review. WS5 has not run and must wait for that review. IWM shadow mode
  was not activated; Freeze Day was not authorized or declared.

## C. Validation Findings

| S2 asset | Raw status | Tolerance violations | Active primary gaps | Maximum daily-return divergence |
|---|---|---:|---:|---:|
| SPX | FAIL | 2 | 5 | 0.119429% |
| NDX | FAIL | 551 | 6 | 2.464020% |
| BTC | FAIL | 777 | 8 | 6.765273% |
| ETH | FAIL | 878 | 8 | 6.266315% |
| SOL | FAIL | 525 | 8 | 6.702362% |
| IWM | INCONCLUSIVE | n/a | n/a | 2.918101% in same-vendor IWM/^RUT sensitivity comparison |

Independent validation established disagreement, not source equivalence, for
NDX, BTC, ETH, and SOL under approved thresholds. The cause remains unresolved.
See `validation/VALIDATION_SUMMARY.md`,
`validation/S2_DISCREPANCY_REPORT.md`,
`validation/S2_CAUSE_ASSESSMENT.md`, and `freeze/S2_LIMITATION_STATEMENT.md`.

## D. Candidate Lock Status

- Baseline: C0.
- Candidates: 15.
- Total: 16.
- Audit status: PASS; unique IDs, baseline present, registered content matches,
  mutation rejection verified.
- Candidate-lock SHA-256:
  `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`.
- No candidate definitions or lock contents were modified.
- S6 look-ahead result remains PASS: 320/320 exact matches.

Evidence: `freeze/candidate_lock_audit.json`,
`reports/ws5/candidates.lock.json`, and
`reports/g6/s6_lookahead_audit.json`.

## E. Registry Status

- Registry verification: PASS, 23 rows with unique IDs.
- Registry N: **18 structural lower bound**, not 16 and not exact historical N.
- Registry N_eff: **8 structural lower bound**, not a return-correlation
  estimate.
- `INCOMPLETE_RETURNS=True` remains for OPTION_AC, DMA, VOLTARGET, V8.1, AAII,
  and unexecuted WS5 candidates. No return series was fabricated or
  reconstructed.
- Exact historical N, empirical N_eff, and DSR values remain unavailable.

Methodology and assumptions: `research/REGISTRY_RECONCILIATION.md` and
`research/neff_report.json`.

## F. Remaining Risks

- S2 source disagreements and primary coverage gaps remain recorded as raw
  validation failures. The owner-approved documented-limitation treatment
  does not change that evidence.
- Historical lineage returns and exact trial counts remain incomplete;
  historical DSR point estimates are not calculated. WS1-LIMITED reports
  conditional expected-maximum-Sharpe hurdles only.
- No approved production-frozen snapshot exists; the freeze-manifest
  `data_hash` is null.
- IWM remains INCONCLUSIVE for shadow activation only.
- The 12-month shadow phase is a future requirement; it has not started.

## G. Remaining Decisions

1. Owner review of `reports/ws1/WS1_LIMITED_RESULTS.md` before any WS5
   authorization or execution.
2. Reconcile the locked 2025 crypto stress-panel window with the holdout
   boundary before a WS5 lock can be created. The runner correctly rejects a
   panel window extending beyond 2023-12-31.
3. Complete the remaining WS5 implementation evidence noted in the runbook,
   including production-model parity and independent-source/S5/S1-S7 evidence.
4. Before any Freeze-Day review: approve/freeze data vintage, populate and
   verify production `data_hash`, satisfy the 12-month shadow requirement for
   any WS5 winner, and obtain explicit Freeze-Day authorization.

## H. Repository State

**READY_FOR_SIGMA_DECISION** — The owner-approved S2 limitation and
`sigma_horizon = 20`, `sigma_win = 60` are recorded. Original WS1 is retired;
WS1-LIMITED completed as a hurdle analysis, with no historical DSR point
estimates. Raw S2 and raw G6 remain FAIL. WS5 awaits review and separate
authorization; IWM shadow mode, production snapshot creation, and Freeze-Day
authorization remain outstanding or prohibited.
