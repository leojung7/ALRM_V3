# Registry Reconciliation

- Registry SHA-256: `d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388`
- Candidate lock file SHA-256: `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`
- Registry validation: PASS (23 rows; unique IDs).
- Candidate lock: PASS (C0 baseline plus 15 candidates; no edits made).
- Structural N lower bound: **18**
- Structural N_eff lower bound: **8**
- `INCOMPLETE_RETURNS=True` for the requested historical lineages.
- These structural counts are not exact historical N or return-correlation
  estimates; exact historical counts remain unknown.

## Recovery attempt

Inspected the repository's registry, backtest code, execution reports,
walk-forward reports, certification/audit reports, and signal history.
The repository includes aggregate metric tables (for example
`reports/walkforward/walkforward_results.csv`,
`reports/walkforward/continuous_oos_performance.csv`,
`reports/audit_out/audit_metrics.csv`, and
`reports/certification/audit_metrics.csv`) and signal/exposure records
in `logs/signal_history.csv`. These artifacts do not contain the exact
aligned daily return streams needed to reproduce trial-level Sharpe, DSR,
or return-correlation clustering.

Aggregate reports identify additional historical strategy labels,
including DMA_V1_W1, DMA_V1_W2, BLEND_DMA_OAC, BLEND_OAC_VT, DMA200, and
VOL_ONLY. They are not added to or edited in the currently locked registry;
the available outputs do not recover their exact return series or a full
trial universe.

## Returns recovery status

| Lineage | Exact return stream recovered | INCOMPLETE_RETURNS | Evidence found |
|---|---:|---:|---|
| OPTION_AC | No | True | Aggregate walk-forward metrics and signal history only |
| DMA | No | True | Aggregate walk-forward/audit metrics and signal history only |
| VOLTARGET | No | True | Aggregate audit metrics only |
| V8.1 allocation | No | True | Registry placeholder; no trial return stream found |
| AAII | No | True | Registry placeholder; no trial return stream found |
| WS5 candidates | No (not executed) | True | Prospective locked definitions only |

No historical returns were reconstructed from summary statistics.

## N methodology

The structural lower bound counts the three documented, implemented
baseline lineages (OPTION_AC_V1, DMA_V1, VOLTARGET_V1) and the 15 unique
locked prospective WS5 candidate definitions. C0 is the OPTION_AC baseline
and is not double-counted as an additional candidate. This gives
`N_lower_bound = 3 + 15 = 18`. The exact N is unresolved
because historical in-scope variants (including V8.1/AAII) cannot be
fully enumerated and some output tables identify additional variants.
ARCHIVAL CORE21/V2/abandoned records are excluded.

## N_eff methodology

With no trial returns, empirical return-correlation clustering is not
possible. The reported structural proxy groups the 15 locked candidates by
their primary registered mechanism: trend gate, volatility brake,
drawdown brake, graded trend, or confirmation-only. The three distinct
verified baseline model lineages are kept as separate model clusters.
Thus the structural proxy is
`N_eff_lower_bound = 3 + 5 = 8`.
This is a conservative, documented structure proxy—not a statistical
effective trial count. Pairwise parameter distances and return correlations
cannot be calibrated without complete inputs.

| Structural cluster | Locked candidate IDs |
|---|---|
| trend_gate | C1_100, C1_100+C5, C1_150, C1_150+C5 |
| volatility_brake | C2_k2, C2_k2+C5, C2_k3, C2_k3+C5 |
| drawdown_brake | C3_m2, C3_m2+C5, C3_m3, C3_m3+C5 |
| graded_trend | C4, C4+C5 |
| confirmation_only | C5 |

## DSR readiness and assumptions

The DSR engine is implemented and ready to consume verified trial return
series. It uses the observed Sharpe, sample skewness, Pearson kurtosis,
variance of the trial Sharpe distribution, an expected-maximum-Sharpe
adjustment, and a normal-CDF deflation score. Its interpretation assumes
consistent return frequency and sample, an adequate trial universe and
trial Sharpe variance, and the engine's sampling approximation. Serial
dependence, overlapping samples, survivorship, source vintage, and
unrecovered research variants remain material limitations.

No DSR value is calculated here: exact returns are missing. The engine's
sensitivity function remains available for the specified N values once
proper return streams and trial counts are approved.

## Readiness

The positive structural N/N_eff lower bounds and DSR implementation make
the calculation infrastructure usable for WS1 ingestion. They do not
complete the historical evidence or authorize WS1/WS5 execution.

## Final registry assumptions for pre-sigma readiness

The candidate-lock population is a separate inventory from registry trial
counts:

| Measure | Recorded value | Interpretation |
|---|---:|---|
| Locked baseline | 1 (`C0`) | OPTION_AC baseline |
| Locked candidates | 15 | Fixed prospective WS5 definitions |
| Lock total | 16 | Candidate-lock count only; not Registry N |
| Registry N | 18 lower bound | Three verified baseline lineages plus 15 locked candidates |
| Registry N_eff | 8 structural lower bound | Three baseline model clusters plus five candidate-mechanism clusters |

Accordingly, **Registry N is not assumed to equal the 16 lock entries**.
`N=18` and `N_eff=8` are lower-bound structure estimates only. The exact
historical N and return-correlation-based N_eff are unknown. `INCOMPLETE_RETURNS
= TRUE` remains in force for OPTION_AC, DMA, VOLTARGET, V8.1, AAII, and the
unexecuted WS5 candidates. No daily return series was fabricated or
reconstructed from aggregate statistics.

The registry passed schema/unique-ID verification at 23 rows. The independent
candidate-lock audit passed with 15 candidates plus C0, no duplicates, matching
hashes, and a passing mutation-rejection probe. Neither the registry count nor
the structural lower bounds imply that all historical trials have been
recovered.

DSR is infrastructure-ready but no DSR value is available: the exact return
streams, exact historical trial count, and empirical Sharpe variance inputs
are incomplete. Any later DSR must state the trial universe, consistent
frequency/sample assumptions, dependence and overlap limitations, and the
chosen N basis. Archival CORE21/V2/abandoned records remain excluded from N,
N_eff, and DSR.
