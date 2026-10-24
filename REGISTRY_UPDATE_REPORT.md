# Registry update report

**Status: PREPARED_NOT_APPENDED**  
**Registry integrity:** PASS at preparation time; 23 rows, SHA-256
`d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388`.  
**N / structural N_eff:** unchanged at 18 / 8. No trial count is added.

## Canonical registry and duplicate disposition

`research/trial_registry.csv` is canonical. Its integrity verifier passes at
23 rows with unique `variant_id` values. Its SHA-256 is
`d333015b8a5be1797d880778cf814a4c200b8b5e0d67c985a85fe8c886d54388`.

`reports/trial_registry.csv` is a noncanonical duplicate with 16 rows and a
different schema/hash (`6e3e80e529f69aa8a40d03c2d6ed0aec4d571174ee93fdd725e5ec4873070bf3`).
It is not used for integrity, N, or N_eff. It is preserved in place; no
archive or deletion was performed.

Owner Decision 010 authorizes preparation only. No governance entry has been
appended.

Proposed entry text, using a separate governance-event schema (not a trial
row and not appended to `research/trial_registry.csv`):

```json
[
  {
    "entry_id": "IWM_MONITORING_ACTIVATION_OWNER_DECISION_009",
    "type": "monitoring",
    "asset": "IWM",
    "models": ["OPTION_AC_V1", "DMA_V1", "VOLTARGET_V1"],
    "status": "pending verification",
    "trial": false,
    "state": "PREPARED_NOT_APPENDED",
    "verification_requirement": "Observed successful live scheduled workflow run"
  },
  {
    "entry_id": "ALRM_V3_OPERATIONS_TRANSITION_OWNER_DECISION_009",
    "type": "governance",
    "status": "owner-authorized by Decision 010; activation gate pending",
    "trial": false,
    "state": "PREPARED_NOT_APPENDED"
  }
]
```

The canonical trial registry has a fixed trial schema and no
monitoring/governance event type. Do not force these proposals into its trial
rows. Decision 009 is now owner-authorized through Decision 010, but no
append is authorized by Decision 010. Decision 008 is signed, but the
governance event remains unrecorded. Before any later owner-authorized
recording, identify the approved
append-only governance-event location and verify unique IDs, registry
integrity, N, and N_eff. IWM monitoring remains PENDING VERIFICATION until a
live run is observed.
