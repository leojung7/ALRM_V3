# Post-push verification checklist

**Prepared only; no push has occurred.**

- [ ] Confirm owner-signed Record 009 and signed Decision 008.
- [ ] Confirm `FORWARD_MONITOR_START_DATE` is exact, owner-supplied, and
      matches Decision 008. Do not backdate.
- [ ] Confirm approved registry entry is appended using the authorized
      append-only governance mechanism; verify integrity, unique IDs, N, and
      N_eff.
- [ ] Resolve clean-checkout test collection errors; run full suite and
      preserve pass/fail/warning counts.
- [ ] Review and approve the IWM branch changes; do not merge if prohibited
      certification or production changes are present.
- [ ] After owner-directed merge and push, capture commit and model, runner,
      harness, lock, registry, decision, amendment, validation, and snapshot
      hashes.
- [ ] Verify the scheduled workflow completed successfully on the pushed
      commit.
- [ ] Confirm IWM ingestion, all three monitoring exposures, history records,
      and monitor report are present and marked monitoring-only / non-routed.
- [ ] Verify the live run's recorded model hashes match the approved frozen
      files.
- [ ] Verify no capital allocation, production routing, parameter change,
      candidate selection, or promotion behavior was introduced.
- [ ] Confirm holdout access log is empty and only authorized forward-date
      metrics/storage exist.
- [ ] Record live-run evidence; until then deployment status is not VERIFIED.
- [ ] Keep Freeze Day unauthorized unless a separate owner decision is made.

