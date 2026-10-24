# Operational monitoring plan

**Status: PREPARED — FORWARD_MONITORING = BLOCKED.** No forward calculations,
alerts, or permanent forward storage are active.

## Activation prerequisites

`FORWARD_MONITOR_START_DATE = 2026-10-25` is owner-supplied under Owner
Decision 009A and reaffirmed by Decision 010. Decision 008 is signed and
dated; its drawdown alert threshold is intentionally unset, so no such alert
is configured. No monitoring is activated. Activation still requires the
remaining deployment and registry gates to pass.

## Daily checks after authorized activation

- Signal generation and ingestion/workflow status.
- Exposure values and exposure changes.
- Turnover and daily returns for authorized forward dates only.
- Signal-runner replay integrity.
- Production/model, runner, candidate-lock, registry, and amendment hashes.
- Holdout access-log status.
- Model files and history/report outputs match their recorded identities.
- Alert on replay mismatch, hash/lock mismatch, non-empty holdout log,
  ingestion/workflow failure, or monitoring-output failure.

Store daily signals, exposures, and returns only from the approved start date.
Do not reconstruct pre-start performance from `signal_history.csv`.

## Baseline risk controls

Once authorized, baseline-only drawdown/max-drawdown monitoring is permitted
as risk control, not comparative evidence. Decision 008 leaves its threshold
as `[OWNER TO SET X%]`; therefore the threshold is an **OPEN ITEM** and no
drawdown alert threshold is configured. Do not calculate comparative Sharpe,
comparative drawdown, rankings, or promotion scores until separately
authorized.
