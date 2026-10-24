# Baseline Validation Criteria — Owner Decision 006

**Status:** Frozen before calculations  
**Label for every result:** PRE-FREEZE, DESCRIPTIVE  
**Certified configuration only:** OPTION_AC_V1; floor 0.10;
`sigma_horizon = 20`; `sigma_win = 60`  
**Evaluation dates:** Selection period through 2023-12-31 inclusive. No
observation dated 2024-01-01 or later may be read or used.

## Costs and calculation conventions

- Use the certified harness default of **25 basis points per unit of
  one-way turnover**. Turnover is the sum of absolute daily exposure changes,
  annualized by the asset's observations per year. The harness supplies one
  combined transaction-cost rate; separate fee and slippage components are not
  specified, so neither will be invented.
- Net returns are position times next close-to-close asset return, less
  turnover cost, with crypto annualization 365 and equity annualization 252.
- Bootstrap confidence intervals use a circular moving-block bootstrap,
  block length 20 observations, 1,000 replicates, seed 12345. Apply the same
  resampled blocks to baseline and comparator returns when bootstrapping their
  Sharpe difference. CIs are percentile 95% intervals.
- Primary exposure-matched benchmark: buy-and-hold asset returns scaled each
  day to the baseline's full-window mean exposure; rebalance costs use the
  same 25 bps turnover convention. This is numerically the same return stream
  as the requested secondary constant-exposure comparator, so report the
  shared series once and identify the duplicate definition.
- Secondary alternatives: plain DMA200, VOLTARGET_V1, and the constant
  exposure comparator defined above.
- Best calendar year exclusion: remove the asset's highest calendar-year
  net baseline return year and report the baseline and benchmark metrics on
  the remaining selection-period observations; this is descriptive only.
- Drawdown episodes follow the existing harness episode detector and
  owner-approved sigma parameters. An asset is ANECDOTAL if it has fewer than
  252 evaluation observations or fewer than 3 qualifying episodes.

## Pass criteria

| Criterion | Predeclared rule |
|---|---|
| a. Drawdown | Baseline maximum drawdown is no worse than the primary exposure-matched benchmark in at least 4 of 5 assets. |
| b. Sharpe | Baseline net Sharpe point estimate is at least the primary benchmark in at least 3 of 5 assets. Report each paired bootstrap CI; criterion b does not require statistical significance, but state whether each CI excludes zero. |
| c. Simple alternatives | For no more than 2 of 5 assets does any one secondary simple alternative strictly dominate the baseline on both lower maximum drawdown and higher net Sharpe. |
| d. Trading burden | Every asset has annualized turnover no greater than 6.0 times NAV per year and annualized transaction-cost drag no greater than 1.50% of NAV. |
| e. Replay parity | Production signal-runner exposures match the certified backtest exposure series on every evaluation date, with maximum absolute difference at most 1e-6 per asset. |

An unavailable or non-reproducible metric is INCONCLUSIVE, not a pass. These
criteria assess the certified baseline descriptively; they do not select or
register a candidate and do not authorize WS1, WS5, holdout evaluation, or
Freeze Day.
