# ALRM V3 Owner Decision Record 001

**Decision date:** 2026-10-23  
**Signed:** Owner  
**Freeze Day:** Not authorized

## S2 disposition

The owner approves the S2 Limitation Statement. The Yahoo canonical datasets
are accepted as the official ALRM V3 research datasets. S2 remains a
DOCUMENTED LIMITATION and is not an open blocker. Raw validation results remain
unchanged.

## Sigma decision and lock amendment

- `sigma_horizon = 20`
- `sigma_win = 60`
- The previous locked `sigma_horizon = 60` is superseded.
- The original candidate-lock file is preserved unchanged at
  `reports/ws5/candidates.lock.json` (SHA-256:
  `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`).
- The amendment is recorded separately in
  `freeze/sigma_lock_amendment_001.json`.
- Approved amendment SHA-256:
  `931534F9DC9ABEF94E473DA96ED867A2E53E56F6F8EDAC3931C2F0989F4E5A6F`.
- `sigma_horizon = 60` was present in configuration and the original lock, but
  no empirical market-data performance evaluation using that setting was
  found. A synthetic infrastructure test exercises `sigma_horizon = 20`; it is
  not market-data evidence. Under this decision, the unevaluated 60 setting
  does not increase trial accounting.

## Holdout protection

- Selection period ends 2023-12-31.
- Holdout starts 2024-01-01.
- The holdout may be evaluated exactly once, only after the candidate is
  frozen.
- Every attempted holdout access must be recorded in
  `freeze/holdout_access_log.csv`.
- No tuning is permitted using holdout data.
- No holdout access was performed in recording this decision.

## WS1 and WS5 governance

Original WS1 is infeasible; historical-return recovery is not authorized.
WS1-LIMITED may proceed only after its remaining feasibility conditions are
resolved and documented. In a follow-up decision, the owner specified the
variance basis below; the resulting WS1-LIMITED analysis is recorded in
`reports/ws1/WS1_LIMITED_RESULTS.md`.

In a follow-up decision, the owner specified a hypothetical base variance of
**0.3 Sharpe²** for the WS1-LIMITED 0.5x/1x/2x scenarios. This is a scenario
assumption, not an observed cross-trial variance. The hurdle analysis was
executed without returns and is available for review; it is not a historical
DSR audit.

WS5's primary sensitivity gate is N=250. Report N=18, N_eff=8, N=10, 25, 50,
and 100 as additional sensitivities. The owner accepts that no candidate may
pass. WS5 findings must contain exactly this limitation statement:

> Conditional on documented structural lower bounds (N ≥ 18, N_eff ≥ 8) and reported N sensitivity through N = 250. Historical selection was not auditable. This is not an audited multiple-testing correction.

The primary pass/fail hurdle is **N=250 at 1.0x variance**, with expected
maximum Sharpe hurdle **1.554260**. N_eff=8, N=10, 18, 25, 50, and 100, and
the 0.5x/2.0x variance scenarios are sensitivity analyses only.

No empirical cross-trial Sharpe variance exists. WS1-LIMITED uses documented
sensitivity assumptions only. The holdout is protected from this point
forward and may not represent a pristine historical holdout.

WS5 must not run until WS1-LIMITED results have been reviewed. Freeze Day is
not authorized.
