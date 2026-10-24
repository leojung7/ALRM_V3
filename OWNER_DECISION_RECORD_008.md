# OWNER DECISION RECORD 008
# Baseline validation disposition and shadow comparison plan

**Status: OWNER-APPROVED; SIGNED AND DATED BY REFERENCE**  
**Decision date:** 2026-10-23  
**Owner authorization:** Owner Decision 010 and explicit owner confirmation
dated 2026-10-23

Section 3 descriptive addendum values have been filled from the post-hoc
validation addendum. The owner-fixed shadow start date is 2026-10-25. The
drawdown alert threshold is intentionally left open by owner confirmation;
no drawdown alert is configured.

## 1. Finding being dispositioned

- Baseline validation: `VALIDATION_REPORT.md`, original report SHA-256
  `FF655BF77BEEB036D2B6B408454E32E658393F394EB83D87D312E16BDD03B584`.
  That hash identifies the report before the later post-hoc addendum. The
  current report, including that addendum, has SHA-256
  `2AD2E4DCBC7BEB84E2BDDFF40BC1E5321E4B1C352F5D3416C646539DBE1C03AC`.
- Criteria v2: `BASELINE_VALIDATION_CRITERIA_v2.md`, SHA-256
  `02FE39C3C25990B5EC343FAB9B49760D612F2E15D175C23B7DAEFE0EF2442B4F`.
- Final status: **BASELINE_CRITERIA_NOT_MET**. Criterion c failed:
  DMA_V1 strictly dominated OPTION_AC_V1 on both Sharpe and drawdown for
  BTC, SOL, and NDX, exceeding the predeclared limit of 2 assets. Criteria
  a, b, d, and e passed.
- The NOT_MET status stands. It is not relaxed, overwritten, or re-scored.

## 2. Disposition

The owner grants a written exception: OPTION_AC_V1 remains the certified
production baseline (FLOOR_EXPOSURE = 0.10, sigma_horizon = 20, sigma_win =
60, lock / signal-runner lineage). No replacement is authorized. Production
is unchanged. This record does not authorize Freeze Day.

This disposition is owner-approved under this record and Owner Decision 010.
It does not authorize a production change or Freeze Day.

## 3. Reasons for the exception

- The comparison is descriptive, pre-freeze, and selection-period only,
  through 2023-12-31. WS5 is INCOMPLETE; G6 and S2, S5, S7 are unverified.
  N >= 18 and N_eff >= 8 are lower bounds; this is not an audited
  multiple-testing correction.
- Crypto history is short and dominated by one cycle.
- Effective asset breadth: eigenvalue participation ratio = **2.319**,
  versus **5 nominal assets**. This estimate uses 937 common-date daily
  asset-return observations from 2020-04-13 through 2023-12-29. It is a
  descriptive return-correlation breadth estimate, not the structural
  N_eff used for the hurdle assumptions.
- Sharpe difference (DMA_V1 minus OPTION_AC_V1), paired circular
  moving-block bootstrap 95% CI, per asset:

  | Asset | Sharpe difference | 95% CI | Excludes zero? |
  |---|---:|---:|---|
  | BTC | +0.151 | [-0.018, +0.305] | No |
  | ETH | -0.085 | [-0.470, +0.282] | No |
  | SOL | +0.090 | [-0.588, +0.650] | No |
  | NDX | +0.005 | [-0.074, +0.087] | No |
  | SPX | -0.042 | [-0.102, +0.022] | No |

  Intervals use 20-observation circular blocks, 1,000 resamples, seed
  12345, percentile 95%. **None of the five intervals excludes zero**;
  therefore zero of the approximately 2.319 effectively independent assets
  have an interval excluding zero.
- Average exposure and maximum drawdown at matched exposure are stated
  per asset to avoid pooling unequal asset histories. OPTION_AC_V1 is scaled
  proportionally to match DMA_V1's mean exposure; no clipping is applied.

  | Asset | OPTION_AC_V1 avg. exposure | DMA_V1 avg. exposure | OPTION_AC_V1 scaled to DMA mean: max DD |
  |---|---:|---:|---:|
  | BTC | 0.2633 | 0.2243 | 23.48% |
  | ETH | 0.1913 | 0.1399 | 15.85% |
  | SOL | 0.1333 | 0.0736 | 15.76% |
  | NDX | 0.6930 | 0.6327 | 34.54% |
  | SPX | 0.6827 | 0.6133 | 39.36% |

- DMA_V1 per-asset net Sharpe versus expected-maximum-Sharpe hurdles
  (1x variance), **descriptive, not a formal DSR**:

  | Asset | DMA_V1 net Sharpe | N=18 hurdle | N=50 hurdle | N=250 hurdle |
  |---|---:|---:|---:|---:|
  | BTC | 1.622 | 1.015408 | 1.246783 | 1.554260 |
  | ETH | 1.044 | 1.015408 | 1.246783 | 1.554260 |
  | SOL | 1.797 | 1.015408 | 1.246783 | 1.554260 |
  | NDX | 0.648 | 1.015408 | 1.246783 | 1.554260 |
  | SPX | 0.477 | 1.015408 | 1.246783 | 1.554260 |

- DMA_V1 was identified by inspecting a comparison after the fact. Both
  models are registered, so N is unchanged, but selecting DMA_V1 now would
  be a selection event.

## 4. Conditions and review

- Scheduled review date: **2027-04-23**.
- Early review triggers:
  - Live baseline drawdown alert threshold: **OPEN BY OWNER DECISION**; no
    threshold or alert is configured until a separate owner decision.
  - Any integrity failure (hash mismatch, signal-runner replay mismatch,
    holdout access log not empty).
  - A bounded change in the evidence in section 3.

## 5. Forward shadow comparison

No capital, no orders, and no feedback into parameters.

- Shadow both OPTION_AC_V1 and DMA_V1 on the five research assets, starting
  **2026-10-25**, using the frozen model files. Record paths
  and SHA-256 hashes:
  - OPTION_AC_V1: `models/option_ac_v1.py`,
    SHA-256
    `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0`.
  - DMA_V1: `models/dma_v1.py`,
    SHA-256
    `d38bb36cfdfb42292dc1bd80ad79f1d76c36ac514cf3bacb18a453268cc6f84f`.
- IWM shadow monitoring stays as approved in Decision 005: baseline only.
  DMA_V1 is not shadowed on IWM under this record.
- No retuning, new variants, or parameter changes (including DMA strength).
  Any variant or parameter change is a new trial, registered first.
- The comparison plan is owner-approved, but monitoring remains subject to
  the separate operations and deployment gates. The open alert threshold
  does not authorize a drawdown alert or any performance assessment before
  the approved start date.

## 6. Pre-declared review rule

The following rule is proposed to be fixed before any forward shadow data
arrives. A formal replacement evaluation of DMA_V1 may be opened only if all
conditions are met:

a. At least **12 months** of forward shadow data for both models.
b. Both models experienced at least **2 qualifying drawdown episodes**
   (harness definition).
c. DMA_V1 forward maximum drawdown is lower than OPTION_AC_V1's.
d. Forward Sharpe difference (DMA_V1 minus OPTION_AC_V1) point estimate is
   >= 0, with the CI reported.
e. The result is not carried by one asset or one period, and no asset used is
   labeled ANECDOTAL.
f. Integrity checks pass (hashes, replay).

Meeting a–f opens a formal evaluation (same criteria structure as v2,
DMA_V1 as candidate, certification review, separate owner decision). It
never triggers an automatic switch. A lead over a shorter window triggers
nothing. If a–f are not met by **24 months after the owner-approved shadow
start date**, the owner decides whether to continue or close the comparison.

## 7. Prohibited

- Relaxing or rewriting criteria v1/v2 or the 2-asset limit.
- Using the holdout (2024-01-01 onward) to settle this. If it is used later
  for a comparison, the choice rule must be recorded in advance and the
  evaluation run once. The holdout is protected from now on but not virgin.
- Treating a shadow lead, if any, as evidence before section 6 is met.

## 8. Registry

Proposed action after owner signature: append a governance-disposition entry
to the registry, with no new trial, then verify registry integrity and
confirm N and N_eff are unchanged. No registry entry has been appended while
this record remains unsigned and in DRAFT status.

## 9. Owner sign-off

Owner authorization: Owner Decision 010 and explicit confirmation in this
session.  
Date: 2026-10-23
