# ALRM V3 Owner Decision Record 005

**Decision date:** 2026-10-23  
**Record status:** Owner decision recorded  
**Freeze Day:** Not authorized

## Certified production determination

- Certified production implementation: `OPTION_AC_V1`.
- Authoritative implementation lineage: certified lock / signal-runner lineage.
- Certified floor exposure: `0.10`.
- Certified parameters: `sigma_horizon = 20`, `sigma_win = 60`.
- The committed source divergence at floor `0.25` is not adopted. The
  production baseline remains unchanged.

The implementation is bound by
`freeze/implementation_binding_amendment_001.json`, which records the
certified implementation path and SHA-256 and identifies the known unadopted
source divergence. The approved sigma parameters are separately recorded in
`freeze/sigma_lock_amendment_001.json`.

## Shadow monitoring and candidate disposition

- IWM shadow monitoring is approved.
- This is approval for shadow monitoring only; it does not authorize capital
  deployment, production routing changes, a WS5 rerun, or Freeze Day.
- No WS5 candidate is approved for promotion or production replacement.
- Existing production baseline remains unchanged.

This record documents authorization; it does not claim that IWM shadow
monitoring has been operationally activated or that a monitoring period has
started. Activation and its start date must be evidenced separately.

## Freeze Day

Freeze Day remains a separate decision and is **not authorized** by this
record. See `FREEZE_READINESS_REPORT.md` for the current readiness assessment.
This decision does not waive any Freeze-Day evidence, validation, shadow
duration, snapshot, or authorization requirement.

## Evidence reviewed

- `WS5_RESULTS.md` records the single authorized WS5 run. Its outcome is
  incomplete, with no selected candidate and all 15 candidates inconclusive.
- `reports/ws5_owner_auth_004/integrity.json` records G6, S2, S5, and S7 as
  UNVERIFIED.
- `freeze/freeze_manifest.json` has `data_hash: null`; the hash-only source
  manifest is not a production-frozen snapshot.
- `freeze/holdout_access_log.csv` is header-only as of this record; no new
  holdout evaluation is authorized.

