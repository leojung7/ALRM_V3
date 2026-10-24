# DSR Primitive Validation Report

**Validation status:** PASS for primitive conventions and WS1-LIMITED hurdles  
**Historical DSR results:** Not available  
**WS5:** Not run

## Known-case validation

`tests/test_dsr.py::test_dsr_matches_hand_checked_known_case` uses synthetic
returns `[0, 1, 0, 1]` and trial Sharpes `[0, 1]`. Hand-calculated assertions
verify:

- Trial Sharpe variance: 0.5
- Observed sample Sharpe: 0.8660254037844386
- Expected maximum Sharpe for N=10: 1.113409136526399
- DSR z-score: -0.428481194075116
- DSR probability: 0.334150411179348

The same test confirms Pearson kurtosis for `[0, 0, 1, 1]` is 1.0 (excess
kurtosis would be -2.0).

## Sharpe annualization convention

`backtests/ws5_harness.py::sharpe` computes sample mean divided by sample
standard deviation and multiplies by `sqrt(ann)`. `ann` is 252 for equity and
365 for crypto. The test suite verifies this against the unannualized
`research.dsr.py::sharpe` multiplied by `sqrt(252)`.

The DSR primitive itself returns Sharpe in the input return frequency; it does
not annualize. WS1-LIMITED's expected-maximum-Sharpe hurdle is reported in
annualized Sharpe units by interpreting the owner-specified 0.3 variance as
annualized Sharpe², consistent with the WS5 annualized Sharpe comparison.
This is a documented sensitivity assumption, not observed cross-trial
variance.

## Kurtosis convention

`research.dsr.py::kurtosis` computes Pearson (non-excess) kurtosis, where a
normal distribution is 3. The DSR sampling denominator uses
`(kurtosis - 1) / 4`, matching the implementation's Pearson convention.
Known-case tests check this convention.

## Sensitivity reproduction

The validation tests reproduce all 21 WS1-LIMITED expected-maximum-Sharpe
hurdles for N = 8, 10, 18, 25, 50, 100, 250 and variance scales 0.5x, 1.0x,
2.0x of the 0.3 annualized Sharpe² base. The N=250, 1.0x value is 1.554260
(rounded to six decimals).

Verification command: `python -m pytest tests\test_dsr.py tests\test_governance_controls.py -q`
(13 passed at final run).

Mandatory WS5 disclosures: "No empirical cross-trial Sharpe variance exists.
WS1-LIMITED uses documented sensitivity assumptions only." The WS5 result must
also state: "The holdout is protected from this point forward and may not
represent a pristine historical holdout."

No empirical cross-trial Sharpe variance exists. WS1-LIMITED uses documented
sensitivity assumptions only. No per-model/per-asset historical DSR,
empirical N_eff, or historical-trial basket DSR is claimed.
