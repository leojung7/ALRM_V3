# ALRM V3 Baseline Validation — Owner Decision 007

**Result label: PRE-FREEZE, DESCRIPTIVE**  
**Final status: BASELINE_CRITERIA_NOT_MET**  
**Configuration:** Certified OPTION_AC_V1, floor 0.10, `sigma_horizon=20`,
`sigma_win=60`  
**Evaluation:** Selection-period data only; no observations dated
2024-01-01 or later were used. No WS1, WS5, Freeze Day, or holdout evaluation
was run.

## Criteria and version control

The v1 criteria file remains unchanged and is superseded by v2:

- Retained v1: `BASELINE_VALIDATION_CRITERIA.md`,
  SHA-256 `355DA5F8F23DDAA96747F028624DE9BC981FA89BC45BCE0E39ECD4DE0E81E2E6`.
- Amended v2: `BASELINE_VALIDATION_CRITERIA_v2.md`,
  SHA-256 `02FE39C3C25990B5EC343FAB9B49760D612F2E15D175C23B7DAEFE0EF2442B4F`.
- V2 replaces the unavailable plain DMA200 secondary comparator with
  DMA_V1, VOLTARGET_V1, and constant exposure equal to OPTION_AC_V1's
  per-asset mean exposure. Other thresholds and methodology are unchanged.
- V2 was hashed before comparator verification and performance calculations.

The result label applies to every result in this report. No source data was
corrected, and no model, lock, harness, criteria v1, registry, or input file
was edited.

## Comparator verification and trial accounting

| Comparator | Implementation and SHA-256 | Recorded parameters | Registry match | Status |
|---|---|---|---|---|
| OPTION_AC_V1 (baseline) | `models/option_ac_v1.py` — `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` | DMA 200; realized-vol window 40; target vol 0.20; max exposure 1.0; floor 0.10. The production source does not consume sigma_horizon or sigma_win. | Registry row `OPTION_AC_V1` points to its lock record; owner-approved implementation binding records the path, hash, and floor. | Available |
| DMA_V1 | `models/dma_v1.py` — `d38bb36cfdfb42292dc1bd80ad79f1d76c36ac514cf3bacb18a453268cc6f84f` | Windows 100/150/200/250; target vol 0.20; vol window 40; trend band 0.05; rebalance band 0.05; exposure range 0–1. | Existing `DMA_V1` row points to `models/dma_v1.py`; code defaults identify the parameters. | Available |
| VOLTARGET_V1 | `models/voltarget_v1.py` — `09e30b89ccd314d503061c36a7ca8b429394405a037cd9390771f52eea7790f6` | Vol window 40; target vol 0.20; max exposure 1.0. | Existing `VOLTARGET_V1` row points to `models/voltarget_v1.py`; code constants identify the parameters. | Available |
| Constant average exposure | Defined in frozen criteria v2; no separate model file. | Per-asset constant equal to the OPTION_AC_V1 full-input mean exposure. | Descriptive benchmark calculation, not a registered strategy. | Available |

DMA_V1 and VOLTARGET_V1 are already present as historical counted lineages in
`research/trial_registry.csv`. Using them as comparators adds no registry
trial. Registry contents were not changed.

## Data and calculation method

Inputs were the existing hashed selection-only extracts. Hashes were checked
against `reports/ws5_owner_auth_004/inputs.sha256.json` before calculation;
each file ended by 2023-12-31 or earlier, and each had zero holdout rows.
Crypto return periods use 365 observations/year; equity uses 252.

Returns are next-close-to-close asset returns multiplied by the prior
observation's exposure, less a 25 bps cost per unit of one-way exposure
turnover. This is the certified harness default; separate fee and slippage
amounts are not specified. Annual turnover and transaction-cost drag use the
same observation-count annualization. CAGR, annualized volatility, Sharpe,
maximum drawdown, and maximum underwater duration are calculated per asset;
no pooled asset statistic is presented.

### Hashed input files

| Asset | Input path | SHA-256 |
|---|---|---|
| BTC | `data/ws5_owner_auth_004/crypto_BTC.csv` | `c75c91ba6e5225c10dc08b1c04d3c573a29cb7203b576f25f99ca790bf35e6ad` |
| ETH | `data/ws5_owner_auth_004/crypto_ETH.csv` | `2d10bbc7970ce2b29bbb566a80291a408f9209051599e93a1c0db712bba3be0a` |
| SOL | `data/ws5_owner_auth_004/crypto_SOL.csv` | `812516992db42c6181fe76a05ec3d8e1dd13a83104dd7fd302f9322f823b41d8` |
| NDX | `data/ws5_owner_auth_004/equity_NDX.csv` | `2c33ca6e45bca6c537c241aad8cc9dbb056d8a3e7002177ae66dc3f706ca4199` |
| SPX | `data/ws5_owner_auth_004/equity_SPX.csv` | `49972a943cff41e2bc6eda94d05e6cb26a6bddc8951c6712f0f327de59006fc4` |

The primary exposure-matched benchmark is constant exposure set to the
baseline's average exposure. Its return stream is exactly the same as the
secondary constant-average-exposure comparator, so it is reported once.
Bootstrap intervals are circular moving-block, 20 observations per block,
1,000 replicates, seed 12345, percentile 95%. Sharpe-difference intervals use
paired blocks for baseline and benchmark.

## Per-asset results

All rows below are PRE-FREEZE, DESCRIPTIVE. Drawdown duration is the longest
underwater run in observations. Cost drag is annualized percent of NAV.

| Asset (group) | Series | Net CAGR | Ann. vol. | Net Sharpe | Max DD | DD duration | Avg exposure | Turnover/year | Cost drag |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC (crypto) | OPTION_AC_V1 | 28.85% | 18.38% | 1.471 | 27.11% | 965 | 0.263 | 3.33 | 0.83% |
| BTC (crypto) | Exposure-matched / constant | 19.38% | 18.60% | 1.046 | 33.17% | 953 | 0.263 | 0.03 | 0.01% |
| BTC (crypto) | DMA_V1 | 30.90% | 17.50% | 1.622 | 18.40% | 939 | 0.224 | 2.80 | 0.70% |
| BTC (crypto) | VOLTARGET_V1 | 29.00% | 23.10% | 1.216 | 38.30% | 755 | 0.366 | 3.30 | 0.82% |
| ETH (crypto) | OPTION_AC_V1 | 19.20% | 16.80% | 1.129 | 21.10% | 756 | 0.191 | 1.78 | 0.45% |
| ETH (crypto) | Exposure-matched / constant | 13.40% | 17.30% | 0.812 | 37.00% | 1041 | 0.191 | 0.03 | 0.01% |
| ETH (crypto) | DMA_V1 | 16.00% | 15.40% | 1.044 | 21.00% | 756 | 0.140 | 1.56 | 0.39% |
| ETH (crypto) | VOLTARGET_V1 | 12.10% | 21.40% | 0.641 | 43.70% | 961 | 0.268 | 2.14 | 0.53% |
| SOL (crypto) | OPTION_AC_V1 | 33.10% | 17.70% | 1.708 | 27.00% | 738 | 0.133 | 1.38 | 0.35% |
| SOL (crypto) | Exposure-matched / constant | 32.00% | 18.60% | 1.589 | 29.10% | 774 | 0.133 | 0.04 | 0.01% |
| SOL (crypto) | DMA_V1 | 26.50% | 13.60% | 1.798 | 23.00% | 733 | 0.074 | 1.29 | 0.32% |
| SOL (crypto) | VOLTARGET_V1 | 35.30% | 21.90% | 1.489 | 40.80% | 761 | 0.175 | 1.41 | 0.35% |
| NDX (equity) | OPTION_AC_V1 | 8.80% | 14.80% | 0.643 | 37.20% | 2532 | 0.693 | 5.98 | 1.50% |
| NDX (equity) | Exposure-matched / constant | 10.30% | 18.10% | 0.632 | 68.30% | 3584 | 0.693 | 0.02 | <0.01% |
| NDX (equity) | DMA_V1 | 8.10% | 13.30% | 0.648 | 30.50% | 2451 | 0.633 | 5.77 | 1.44% |
| NDX (equity) | VOLTARGET_V1 | 13.20% | 18.10% | 0.778 | 52.20% | 1885 | 0.857 | 1.35 | 0.34% |
| SPX (equity) | OPTION_AC_V1 | 5.10% | 10.70% | 0.519 | 42.90% | 3477 | 0.683 | 5.32 | 1.33% |
| SPX (equity) | Exposure-matched / constant | 4.50% | 13.00% | 0.403 | 72.80% | 5687 | 0.683 | 0.01 | <0.01% |
| SPX (equity) | DMA_V1 | 4.10% | 9.50% | 0.477 | 38.00% | 3592 | 0.613 | 5.36 | 1.34% |
| SPX (equity) | VOLTARGET_V1 | 5.70% | 14.90% | 0.448 | 76.60% | 6251 | 0.939 | 0.71 | 0.18% |

### Bootstrap intervals vs exposure-matched benchmark

The precomputed bootstrap output reports the certified baseline Sharpe
interval and its paired difference interval against the exposure-matched
benchmark. “Excludes zero” refers to the difference CI.

| Asset | Baseline Sharpe 95% CI | Baseline minus exposure-matched Sharpe difference 95% CI | Difference CI excludes zero? |
|---|---|---|---|
| BTC | [0.666, 2.185] | [0.017, 0.820] | YES |
| ETH | [0.255, 1.961] | [-0.085, 0.696] | NO |
| SOL | [0.593, 2.850] | [-0.229, 0.423] | NO |
| NDX | [0.329, 0.971] | [-0.205, 0.237] | NO |
| SPX | [0.325, 0.713] | [-0.037, 0.269] | NO |

### Anecdotal thresholds and floor behavior

| Asset | Observations | Qualifying drawdown episodes | Label |
|---|---:|---:|---|
| BTC | 3393 | 5 | Not anecdotal |
| ETH | 2244 | 2 | ANECDOTAL |
| SOL | 1361 | 1 | ANECDOTAL |
| NDX | 9640 | 18 | Not anecdotal |
| SPX | 24115 | 64 | Not anecdotal |

The rule is at least 252 observations and at least 3 qualifying episodes.
Each asset had at least 252 observations. ETH and SOL are ANECDOTAL due to
episode counts.

OPTION_AC_V1 exposure never fell below 0.10. On every observation below its
200-day moving average, exposure equaled 0.10. This matches the production
floor rule. The certified OPTION_AC_V1 source does not implement sigma
scaling and does not read `sigma_horizon` or `sigma_win`; therefore no
production sigma-scaled behavior is claimed.

## Replay: production runner vs certified backtest

The production runner's `load_close` and `option_ac_v1` functions were applied
to the same hash-verified input files; their daily exposure arrays were
compared with the certified backtest implementation and the locked C0 harness
exposure. Every series had identical dates and zero differences.

| Asset | Maximum absolute difference | Mean absolute difference | Mismatch dates | Result |
|---|---:|---:|---|---|
| BTC | 0 | 0 | None | PASS |
| ETH | 0 | 0 | None | PASS |
| SOL | 0 | 0 | None | PASS |
| NDX | 0 | 0 | None | PASS |
| SPX | 0 | 0 | None | PASS |

No replay mismatch required a cause investigation.

## Failure analysis: worst market drawdown episodes

Episodes use the existing harness detector and owner-approved detector
settings (`sigma_win=60`, `sigma_horizon=20`, 3-sigma threshold). Episode
depth and duration describe the underlying asset decline; strategy returns
are net over peak-to-trough intervals.

| Asset | Peak → trough | Market depth | Duration (obs) | Type | OPTION_AC_V1 net episode return | Exposure-matched net episode return | OPTION_AC exposure at peak → trough |
|---|---|---:|---:|---|---:|---:|---|
| BTC | 2017-12-16 → 2018-12-15 | 83.40% | 364 | grind | -18.56% | -33.17% | 0.154 → 0.100 |
| BTC | 2021-11-08 → 2022-11-21 | 76.63% | 378 | grind | -20.98% | -28.72% | 0.309 → 0.100 |
| BTC | 2019-06-26 → 2020-03-12 | 61.81% | 260 | gap | -21.99% | -18.38% | 0.263 → 0.100 |
| ETH | 2018-01-13 → 2018-12-14 | 93.96% | 335 | grind | -21.11% | -36.99% | 0.100 → 0.100 |
| ETH | 2021-11-08 → 2022-06-18 | 79.35% | 222 | grind | -20.28% | -23.58% | 0.303 → 0.100 |
| SOL | 2021-11-06 → 2022-12-29 | 96.27% | 418 | grind | -27.03% | -29.12% | 0.199 → 0.100 |
| NDX | 2000-03-27 → 2002-10-07 | 82.90% | 634 | grind | -33.69% | -68.26% | 0.474 → 0.100 |
| NDX | 1987-10-05 → 1987-10-26 | 39.93% | 15 | crash | -17.24% | -29.25% | 1.000 → 0.100 |
| NDX | 1990-07-16 → 1990-10-11 | 32.90% | 62 | grind | -13.64% | -23.96% | 1.000 → 0.100 |
| SPX | 1930-04-10 → 1932-06-01 | 83.02% | 537 | grind | -18.00% | -69.11% | 1.000 → 0.100 |
| SPX | 2008-05-19 → 2009-03-09 | 52.58% | 202 | grind | -6.44% | -38.74% | 0.100 → 0.100 |
| SPX | 1937-08-13 → 1938-03-31 | 50.78% | 158 | grind | -8.38% | -37.68% | 1.000 → 0.100 |

The largest crypto declines overlap major historical cycles; ETH and SOL have
few qualifying episodes, so those episode comparisons are anecdotal. The
best-year-excluded comparison below remains positive for OPTION_AC_V1 versus
the exposure-matched benchmark on all five assets, although NDX is close.
The primary Sharpe-difference bootstrap CI excludes zero only for BTC. The
descriptive comparison does not establish that one asset or episode is a
generalizable source of future performance.

## Results excluding the single best calendar year

The excluded year is each asset's calendar year with the highest compounded
baseline net return. Each remaining-period result is CAGR / Sharpe / maximum
drawdown.

| Asset | Excluded year | OPTION_AC_V1 | Exposure-matched / constant | DMA_V1 | VOLTARGET_V1 |
|---|---:|---:|---:|---:|---:|
| BTC | 2017 | 21.16% / 1.194 / 27.11% | 11.06% / 0.684 / 32.00% | 23.56% / 1.384 / 18.41% | 21.27% / 0.960 / 38.33% |
| ETH | 2020 | 10.96% / 0.747 / 21.11% | 7.39% / 0.502 / 36.99% | 9.63% / 0.744 / 15.40% | 1.27% / 0.165 / 43.70% |
| SOL | 2021 | 12.12% / 0.793 / 26.88% | 10.60% / 0.670 / 31.04% | 7.85% / 0.811 / 17.62% | 14.85% / 0.734 / 39.89% |
| NDX | 1999 | 7.66% / 0.579 / 37.21% | 9.09% / 0.574 / 68.26% | 7.00% / 0.581 / 30.51% | 12.19% / 0.729 / 52.20% |
| SPX | 1954 | 4.71% / 0.485 / 42.93% | 4.24% / 0.384 / 72.81% | 3.79% / 0.441 / 38.04% | 5.35% / 0.424 / 76.64% |

Each result is CAGR / Sharpe / maximum drawdown.

## Descriptive sensitivity appendix

**Not trials, not selection candidates; any decision based on them is a new
trial.** This appendix is separate from headline results. Values are annualized
net Sharpe under floor settings, with the sigma horizon shown. The certified
OPTION_AC_V1 implementation does not consume sigma horizon, so all three
horizon columns are identical for each floor. The floor values are computed
from the unchanged source formula with the appendix floor substituted only
for this descriptive calculation; no model source or certified setting was
changed.

| Asset | Floor | Horizon 10 | Horizon 20 | Horizon 60 |
|---|---:|---:|---:|---:|
| BTC | 0.05 | 1.484 | 1.484 | 1.484 |
| BTC | 0.10 (certified) | 1.471 | 1.471 | 1.471 |
| BTC | 0.15 | 1.437 | 1.437 | 1.437 |
| ETH | 0.05 | 1.159 | 1.159 | 1.159 |
| ETH | 0.10 (certified) | 1.129 | 1.129 | 1.129 |
| ETH | 0.15 | 1.059 | 1.059 | 1.059 |
| SOL | 0.05 | 1.812 | 1.812 | 1.812 |
| SOL | 0.10 (certified) | 1.708 | 1.708 | 1.708 |
| SOL | 0.15 | 1.596 | 1.596 | 1.596 |
| NDX | 0.05 | 0.625 | 0.625 | 0.625 |
| NDX | 0.10 (certified) | 0.643 | 0.643 | 0.643 |
| NDX | 0.15 | 0.658 | 0.658 | 0.658 |
| SPX | 0.05 | 0.513 | 0.513 | 0.513 |
| SPX | 0.10 (certified) | 0.519 | 0.519 | 0.519 |
| SPX | 0.15 | 0.523 | 0.523 | 0.523 |

At these descriptive points, no sharp peak is observed. The horizon dimension
is flat because the certified production model has no sigma-horizon input;
floor responses vary gradually and differ in direction across assets. This is
not a search or selection result.

## Criteria assessment

| Criterion | Result | Evidence |
|---|---|---|
| a. Drawdown | **PASS** | OPTION_AC_V1 maximum drawdown is no worse than exposure-matched benchmark in 5/5 assets. |
| b. Sharpe | **PASS** | OPTION_AC_V1 net Sharpe is at least the exposure-matched benchmark in 5/5 assets (threshold: 3/5). Paired difference CI excludes zero only for BTC; it includes zero for ETH, SOL, NDX, and SPX. |
| c. Simple alternatives | **FAIL** | DMA_V1 strictly dominates OPTION_AC_V1 on both Sharpe and drawdown in BTC, SOL, and NDX (3/5 assets; limit 2). Neither VOLTARGET_V1 nor the constant-exposure comparator adds another dominated asset. Criterion c counts an asset once if any available comparator dominates. |
| d. Trading burden | **PASS** | All assets are within 6.0 turnover/year and 1.50% annual cost drag. NDX is closest to the limits: 5.985 and 1.496%. |
| e. Replay parity | **PASS** | Runner/backtest maximum absolute exposure difference is 0 for every asset, below 1e-6. |

## Integrity and final status

| Check | Result | Evidence |
|---|---|---|
| Hashed selection inputs | PASS | Five input hashes matched the prior manifest; last dates were 2023-12-29 or 2023-12-31; zero rows on/after 2024-01-01. |
| Original candidate lock | PASS | `reports/ws5/candidates.lock.json` file SHA-256 is `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`, matching the specified original hash. The separate `reports/ws5_owner_auth_004/candidates.lock.json` is not the original lock. |
| Registry integrity | PASS | `research/trial_registry.csv` SHA-256 `d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388`; verification returned 23 unique rows. No registry update was made. |
| Holdout access log | PASS | `freeze/holdout_access_log.csv` was header-only at start and rechecked after calculations with zero entries. |
| Scope of file changes | PASS | This assessment created/updated only `BASELINE_VALIDATION_CRITERIA_v2.md` and `VALIDATION_REPORT.md`; no model, lock, harness, original criteria, registry, or data files were changed. |

**Final status: BASELINE_CRITERIA_NOT_MET.** Criterion c fails because DMA_V1
strictly dominates the baseline on Sharpe and drawdown together for 3 assets,
exceeding the predeclared maximum of 2. Criteria a, b, d, and e pass. This
status is descriptive and does not recommend deployment sizing.

## Limitations

pre-freeze data, descriptive not audited, WS5 INCOMPLETE and G6 unverified,
selection-period only, crypto sample short and dominated by one cycle, N >= 18
/ N_eff >= 8 lower bounds, not an audited multiple-testing correction.

## Validation addendum — POST-HOC, DESCRIPTIVE

This is a post-hoc descriptive addendum using the same five hash-verified
selection-period extracts listed above, without observations dated
2024-01-01 or later. It does not change model or parameter settings, add
variants, or alter the recorded `BASELINE_CRITERIA_NOT_MET` status. No model
recommendation is made.

For this addendum, daily net returns use the model exposure from the prior
close, next-close asset returns, and 25 bps per unit of one-way turnover.
Annualized turnover and cost drag use observations per year (365 crypto, 252
equity). Maximum drawdown is calculated on the full selection-period daily
net-return series. Matched-exposure OPTION_AC_V1 scales each of its daily
exposures by a single constant so its full-period mean equals DMA_V1's
full-period mean exposure; the resulting series is not clipped.

### Per-asset Sharpe differences

Differences are annualized Sharpe for the named comparator minus OPTION_AC_V1.
Intervals use a paired circular moving-block bootstrap on daily net returns:
20 observations per block, 1,000 resamples, seed 12345, percentile 95%.
The same resampled date indices are applied to both strategies.

| Asset | DMA_V1 minus OPTION_AC_V1 | 95% CI | VOLTARGET_V1 minus OPTION_AC_V1 | 95% CI |
|---|---:|---:|---:|---:|
| BTC | +0.151 | [-0.018, +0.305] | -0.255 | [-0.625, +0.092] |
| ETH | -0.085 | [-0.470, +0.282] | -0.489 | [-0.844, -0.108] |
| SOL | +0.090 | [-0.588, +0.650] | -0.219 | [-0.594, +0.179] |
| NDX | +0.005 | [-0.074, +0.087] | +0.135 | [-0.041, +0.303] |
| SPX | -0.042 | [-0.102, +0.022] | -0.071 | [-0.212, +0.071] |

### Exposure, turnover, costs, and drawdown

Each row is an independently computed net strategy series. Average exposure
is the mean of daily model exposure. Turnover/year and cost drag are
annualized.

| Asset | Model | Average exposure | Turnover/year | Cost drag/year | Maximum drawdown |
|---|---|---:|---:|---:|---:|
| BTC | OPTION_AC_V1 | 0.2633 | 3.329 | 0.832% | 27.11% |
| BTC | DMA_V1 | 0.2243 | 2.799 | 0.700% | 18.41% |
| BTC | VOLTARGET_V1 | 0.3659 | 3.294 | 0.824% | 38.33% |
| ETH | OPTION_AC_V1 | 0.1913 | 1.781 | 0.445% | 21.11% |
| ETH | DMA_V1 | 0.1399 | 1.564 | 0.391% | 21.00% |
| ETH | VOLTARGET_V1 | 0.2685 | 2.135 | 0.534% | 43.70% |
| SOL | OPTION_AC_V1 | 0.1333 | 1.379 | 0.345% | 27.03% |
| SOL | DMA_V1 | 0.0736 | 1.292 | 0.323% | 22.97% |
| SOL | VOLTARGET_V1 | 0.1750 | 1.413 | 0.353% | 40.85% |
| NDX | OPTION_AC_V1 | 0.6930 | 5.984 | 1.496% | 37.21% |
| NDX | DMA_V1 | 0.6327 | 5.767 | 1.442% | 30.51% |
| NDX | VOLTARGET_V1 | 0.8567 | 1.352 | 0.338% | 52.20% |
| SPX | OPTION_AC_V1 | 0.6827 | 5.316 | 1.329% | 42.93% |
| SPX | DMA_V1 | 0.6133 | 5.363 | 1.341% | 38.04% |
| SPX | VOLTARGET_V1 | 0.9388 | 0.712 | 0.178% | 76.64% |

| Asset | DMA_V1 average exposure | OPTION_AC_V1 scaled to DMA average: average exposure | Scaled OPTION_AC_V1 maximum drawdown | DMA_V1 maximum drawdown |
|---|---:|---:|---:|---:|
| BTC | 0.2243 | 0.2243 | 23.48% | 18.41% |
| ETH | 0.1399 | 0.1399 | 15.85% | 21.00% |
| SOL | 0.0736 | 0.0736 | 15.76% | 22.97% |
| NDX | 0.6327 | 0.6327 | 34.54% | 30.51% |
| SPX | 0.6133 | 0.6133 | 39.36% | 38.04% |

The matched-exposure drawdown is an additional scaling diagnostic and does not
replace the unscaled baseline or DMA_V1 maximum drawdowns above.

### Cross-asset return correlation and effective breadth

The matrix uses simple daily close-to-close asset returns on dates common to
all five assets. SOL availability limits the aligned sample to 937 common
observations, 2020-04-13 through 2023-12-29. The effective asset count is the
eigenvalue participation ratio, `(sum eigenvalues)^2 / sum(eigenvalues^2)`,
of this five-asset correlation matrix.

| | BTC | ETH | SOL | NDX | SPX |
|---|---:|---:|---:|---:|---:|
| BTC | 1.0000 | 0.8256 | 0.5188 | 0.3816 | 0.3688 |
| ETH | 0.8256 | 1.0000 | 0.5977 | 0.3718 | 0.3634 |
| SOL | 0.5188 | 0.5977 | 1.0000 | 0.3058 | 0.3011 |
| NDX | 0.3816 | 0.3718 | 0.3058 | 1.0000 | 0.9200 |
| SPX | 0.3688 | 0.3634 | 0.3011 | 0.9200 | 1.0000 |

Eigenvalue participation ratio: **2.319 effective assets**. This is a
descriptive effective breadth estimate for the common-date daily asset return
matrix; it is not the structural `N_eff` used for the hurdle assumptions.

### DMA_V1 Sharpe beside expected-maximum hurdles

The hurdles are annualized 1x-variance values from the recorded WS1-LIMITED
table. DMA_V1 Sharpe is the per-asset selection-period net annualized Sharpe
from this descriptive calculation. This is **descriptive, not a formal DSR**.

| Asset | DMA_V1 net Sharpe | N=18 hurdle (1x) | N=50 hurdle (1x) | N=250 hurdle (1x) |
|---|---:|---:|---:|---:|
| BTC | 1.622 | 1.015408 | 1.246783 | 1.554260 |
| ETH | 1.044 | 1.015408 | 1.246783 | 1.554260 |
| SOL | 1.797 | 1.015408 | 1.246783 | 1.554260 |
| NDX | 0.648 | 1.015408 | 1.246783 | 1.554260 |
| SPX | 0.477 | 1.015408 | 1.246783 | 1.554260 |

### Addendum integrity

The five selection-only input hashes remain those listed under “Hashed input
files” above and were checked before calculation. The holdout access log
`freeze/holdout_access_log.csv` was rechecked after computation: header only,
**zero entries**. No holdout data was read. The recorded overall validation
status remains **BASELINE_CRITERIA_NOT_MET**.
