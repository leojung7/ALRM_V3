# OPTION_AC_V1 Lineage Reconciliation

## Identity

| Identity | Path / reference | Floor | SHA-256 |
|---|---|---:|---|
| Committed source at current `HEAD` (`7bce6e63f1c301fc46a72d95a01766a7d112fc0c`) | `models/option_ac_v1.py` | 0.25 | `0e2a1d4d297bfa307e40f1956a7385be8d3b3305c7cae33847d018c3d7dde71d` |
| Working-tree source | `models/option_ac_v1.py` | 0.10 | `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` |
| Certified bound implementation, per `freeze/implementation_binding_amendment_001.json` | `models/option_ac_v1.py` | 0.10 | `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0` |

The amendment identifies the 0.25 source as a known, unadopted discrepancy
and records the bound 0.10 artifact by exact hash. The current working file
matches the bound hash byte-for-byte. It does not match the source blob at
current `HEAD`.

## Why both values exist

The 0.25 value is present in the committed model source at `HEAD`. Its hash
is retained in the implementation-binding amendment as evidence of that
source divergence. The owner selected 0.10 as authoritative based on the
certified lock and signal-runner provenance, not on comparative performance.
The binding amendment records the certified 0.10 file hash and explicitly
states that 0.25 was not adopted and was not evaluated as a trial.

## Coexistence and reproducibility assessment

Both versions can coexist **as evidence** if each remains addressable by an
immutable identity: the committed 0.25 blob/hash and the bound 0.10
artifact/hash, with the amendment connecting their dispositions. Git history
preserves the current `HEAD` 0.25 blob; the amendment preserves its hash and
classification.

They do **not** safely coexist as interchangeable implementations at one
path. A checkout at current `HEAD` loads 0.25; the certified binding loads
the 0.10 hash. Any runner or parity test that imports the path without
checking the bound hash can silently select the wrong lineage. The current
parity failures demonstrate this exact hazard.

## Determination

**Lineage status: AUTHORITATIVELY IDENTIFIED, NOT YET COMMIT-READY.** The
certified 0.10 identity is determinable and separately hashed. The repository
must still validate the complete proposed source/runner/test set from a
clean checkout before the 0.10 binding can be accepted as a reproducible
commit. No source was changed for this report.
