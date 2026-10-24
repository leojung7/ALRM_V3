# DMA Aggregation Provenance

**Decision:** **CANNOT DETERMINE** whether the current working-tree
`backtests/ALRM_AUDIT_RUNNER.py` aggregation change produced the recorded
validation results. Per Decision 012, the DMA aggregation hunk remains
uncommitted.

## Evidence reviewed

1. `VALIDATION_REPORT.md` identifies the DMA comparator as
   `models/dma_v1.py`, SHA-256
   `d38bb36cfdfb42292dc1bd80ad79f1d76c36ac514cf3bacb18a453268cc6f84f`.
   That model source uses `mean(..., skipna=False)`.
2. The report describes its OPTION_AC replay and hashed inputs but does not
   record a hash for `backtests/ALRM_AUDIT_RUNNER.py`, nor does it identify
   that module as the implementation used for the DMA comparator metrics.
3. Owner Decision Record 008 records the same DMA model path/hash and
   descriptive results, but does not record the audit-runner hash or
   aggregation setting.
4. The working-tree audit runner now uses `skipna=False`; clean `HEAD` and
   the recorded commit `1b4a55a` use pandas' default `skipna=True`.
5. The current audit-runner file timestamp is later than its recorded
   `1b4a55a` commit timestamp. The validation report timestamp is later still.
   File timestamps show ordering only and do not prove which module the
   calculation process loaded.
6. The parity test fixture was modified shortly before the audit-runner
   file timestamp and does not record a validation-run artifact identity or
   execution log.
7. The recorded validation result is reproducible from a separately hashed
   `models/dma_v1.py` lineage in principle, but the supplied records do not
   establish whether the metrics were computed from that module or from the
   audit runner.

## Conclusion

The matching `skipna=False` behavior in the hashed model source is evidence
consistent with the working-tree aggregation. It is not proof that the
working-tree audit-runner version produced the recorded metrics. No
timestamp, result table, or parity fixture supplies the missing execution
identity.

Accordingly, the audit-runner DMA aggregation hunk is **excluded from the
snapshot commits** and must remain uncommitted. No new performance
calculation was run to resolve this provenance question.
