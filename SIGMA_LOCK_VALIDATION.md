# Sigma Lock Validation

**Dry-run status:** PASS for sigma amendment integrity and effective parameters  
**WS5:** Not run  
**Holdout:** Not accessed

## Verified controls

- Preserved original candidate-lock SHA-256:
  `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`.
- Original lock payload SHA validates and records `sigma_horizon = 60`,
  `sigma_win = 60`.
- Owner amendment SHA-256:
  `931534F9DC9ABEF94E473DA96ED867A2E53E56F6F8EDAC3931C2F0989F4E5A6F`.
- The machine-readable owner decision records that exact amendment hash and
  selects `sigma_horizon = 20`, `sigma_win = 60`.
- `backtests/ws5_harness.py` loads the approved amendment before lock creation
  or evaluation. The runner configuration has no 60-horizon fallback.
- The runner requires its sigma configuration to equal the verified amended
  configuration. A changed amendment hash or mismatched original-lock hash is
  an explicit `GovernanceError`.

Synthetic dry-run tests cover the approved values, amendment-hash mismatch,
original-lock mismatch, and an attempted 60-horizon fallback. These tests do
not load market data or run candidate evaluation.

## Execution boundary

The preserved original lock remains unchanged; the amended sigma values are a
separate governance overlay. The runner refuses to silently rewrite that
original lock. A new executable WS5 lock would be created only at a separately
reviewed output path after all governance checks pass.

The current locked stress panel includes a crypto window ending
2025-11-15. The holdout begins 2024-01-01. The runner's panel validator
therefore rejects the current panel before any data loading. This is a
deliberate fail-closed result and a remaining WS5 readiness blocker; the
stress-panel scope and new lock must be resolved without consuming holdout
observations.
