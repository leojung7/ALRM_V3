# ALRM V3 G6 Evidence Summary

**Evidence verification:** 2026-10-23  
**Raw G6 overall:** FAIL (S2)  
**Governance treatment of S2:** DOCUMENTED LIMITATION, owner approved  
**No historical WS1 performance audit or WS5 study executed**

G6 was recomputed from the existing evidence bundle using `verify_g6.py`.
Required evidence files and associated source reports are present. Raw evidence
statuses are preserved; the proposed S2 governance classification does not
rewrite raw validation to PASS.

| Section | Status | Evidence artifact | Associated report / basis |
|---|---|---|---|
| S1 | PASS | `reports/g6/s1_execution_stress_report.json` | Synthetic turnover/cost identity at 25, 50, and 100 bps |
| S2 | FAIL | `reports/g6/s2_independent_source_validation.json` | `validation/validation_report.json`; source comparison and gap/violation evidence |
| S3 | PASS | `reports/g6/s3_parameter_units_audit.json` | Static parameter-units audit; no signal outcome study |
| S4 | PASS | `reports/g6/s4_stress_panel_coverage.json` | Stress-panel coverage evidence |
| S5 | PASS | `reports/g6/asset_dependence_report.json` | Five-asset correlation/eigenvalue/effective-count report |
| S6 | PASS | `reports/g6/s6_lookahead_audit.json` | 320/320 exact matches across C0 and 15 locked candidates |
| S7 | PASS | `reports/g6/s7_reproducibility.json` | CPython 3.14.5, pinned requirements, `pip check` PASS |

## Interpretation

- The required pre-sigma evidence sections S1 and S3-S7 are present and PASS.
- S2 is present and correctly recorded as raw FAIL because the approved
  tolerance and active-gap checks were not met. Its DOCUMENTED LIMITATION
  disposition has been owner-approved and does not rewrite the raw result.
- `verify_g6.py` therefore correctly reports overall raw G6 **FAIL**. The
  governance readiness classification is separately
  `READY_FOR_SIGMA_DECISION`.
- Candidate-lock verification is separately PASS: 15 candidates plus C0,
  16 total, fixed lock hash
  `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`.

The G6 evidence predates the owner parameter decision and WS1-LIMITED
analysis. The owner selected `sigma_horizon = 20` and retained
`sigma_win = 60`. The later WS1-LIMITED report contains hurdles only; it is not
a historical performance study. WS5 has not been run.
