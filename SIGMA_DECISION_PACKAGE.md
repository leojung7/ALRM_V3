# ALRM V3 Sigma-Horizon Decision Package

**Purpose:** Preserve the owner decision and its implementation meaning.  
**Decision status:** Owner selected `sigma_horizon = 20`; `sigma_win = 60` remains unchanged.  
**Execution status:** Original WS1 retired as infeasible. WS1-LIMITED hurdle
analysis completed; no historical DSR point estimates were produced.

`sigma_win` is the rolling lookback used to estimate daily-return volatility.
`sigma_horizon` is a separate scaling parameter that multiplies that
volatility estimate by `sqrt(sigma_horizon)` for normalized signal/episode
thresholds. Accordingly, the owner decision selects `sigma_horizon = 20`; it
does **not** change `sigma_win`, which remains 60. See
`backtests/ws5_harness.py` for the implementation. The expected qualitative
effects below are not measured ALRM V3 outcomes.

The original WS5 candidate lock records `sigma_horizon = 60` and
`sigma_win = 60`. OWNER_DECISION_RECORD_001 supersedes its horizon value with
`sigma_horizon = 20`, preserving the original lock hash and recording the
amendment separately in `freeze/sigma_lock_amendment_001.json`. Although
sigma_horizon=60 was present in configuration and the original lock, no
empirical market-data performance evaluation using it, or comparison of 60
versus 20, was found. The owner decision specifies that the unevaluated 60
setting does not add a trial to the accounting.

## Option 1 — sigma = 20 trailing sessions

- **Conceptual rationale:** Use a shorter recent-volatility estimate to define
  the sigma unit. It emphasizes current conditions over longer-term history.
- **Expected sensitivity:** Higher sensitivity to recent volatility changes;
  recent volatility spikes or collapses influence the unit more quickly.
- **Expected responsiveness:** Faster response to regime changes, with a
  greater possibility of short-lived fluctuations affecting the threshold.
- **Expected episode count impact:** Likely to detect more short-lived or
  volatility-regime-sensitive episodes than a longer window, but the net count
  depends on the locked episode rules and observed path.
- **Expected WS5 statistical power impact:** More detected episodes could
  increase nominal event observations, but higher noise and serial dependence
  may reduce effective information. Net power cannot be known without the
  authorized evaluation.
- **Advantages:** More adaptive to recent volatility; potentially earlier
  response when volatility changes abruptly.
- **Disadvantages:** More sensitive to noise and short-term volatility
  estimation error; potentially less stable episode classification.

## Option 2 — sigma = 60 trailing sessions

- **Conceptual rationale:** Use a longer recent-volatility estimate to define
  the sigma unit. It smooths short-term fluctuations.
- **Expected sensitivity:** Lower sensitivity to isolated volatility changes;
  the unit is more influenced by a broader recent sample.
- **Expected responsiveness:** Slower response to abrupt regime changes.
- **Expected episode count impact:** Likely fewer short-lived or
  volatility-regime-sensitive episodes than a shorter window, though the net
  count depends on the locked episode rules and observed path.
- **Expected WS5 statistical power impact:** Fewer episodes could mean fewer
  nominal event observations, while more stable classifications could reduce
  noise. Net power cannot be known without the authorized evaluation.
- **Advantages:** Smoother volatility scale; potentially more stable episode
  definitions across brief shocks.
- **Disadvantages:** May lag volatility regime changes and can underreact to
  rapid transitions.

## Recorded owner decision

The owner selected **OPTION 1: `sigma_horizon = 20`**, with
`sigma_win = 60` unchanged. This is a recorded parameter decision, not evidence
that the value has been empirically tested. Original WS1 is retired; recovery
is not authorized. WS1-LIMITED completed as a hurdle-only analysis; the
results are ready for owner review. WS5 remains prohibited until those results
are reviewed. Freeze-Day authorization remains absent and Freeze Day is not
declared.
