# Trial registry schema and governance

`trial_registry.csv` is the canonical trial inventory. Its columns, in order,
are:

| Field | Meaning |
|---|---|
| `variant_id` | Stable unique identifier; never reused |
| `family` | Research family or candidate grouping |
| `model` | Model/version, or `UNKNOWN` when unrecovered |
| `asset_set` | Pipe-delimited assets or `UNKNOWN` |
| `parameters` | Known frozen parameters; do not infer missing values |
| `date_tried` | ISO date if evidenced, otherwise blank |
| `data_window` | Known data window or `UNKNOWN` |
| `outcome` | Evidenced outcome or `UNKNOWN` |
| `source` | Source for the row's known information |
| `counted_as` | `HISTORICAL`, `PROSPECTIVE`, `UNVERIFIED`, or `ARCHIVAL` |
| `dsr_scope` | `COUNTED_LINEAGE`, `NOT_COUNTED_IN_DSR`, or `UNKNOWN_N` |
| `late_added` | `TRUE` when recovered/added after the original trial time |
| `notes` | Provenance and unresolved information |

The registry is append-only. `append_trial` refuses duplicate IDs, writes one
CSV row without rewriting earlier bytes, and verifies the resulting file.
`verify_registry` validates schema, unique IDs, dates, and allowed fields.
`registry_hash` returns the SHA-256 of the exact registry bytes. `late_added`
does not imply that a trial was performed; rows with unknown history remain
`outcome=UNKNOWN` and must not be presented as evidenced historical results.

`ARCHIVAL` records are retained only as references to already documented
historical categories, are labeled `NOT_COUNTED_IN_DSR`, and are excluded from
both raw N and N_eff clustering. They are excluded from the trial-Sharpe input
and variance estimation used by DSR; their incidental presence in the CSV must
not increase any DSR trial count. No additional recovery work is authorized for
the early CORE21 experiments, ALRM V2 prototypes, or abandoned exploratory
variants.

The OPTION_AC, DMA, VOLTARGET, V8.1 allocation, AAII, and WS5 lineages remain
in scope for DSR. A lineage placeholder with unknown historical variants is
not itself a countable trial: keep its `dsr_scope=UNKNOWN_N`, do not invent a
number, and resolve the count from available records before calculating N or
N_eff. The 15 WS5 rows are known prospective definitions from
`backtests/ws5_harness.py`; they remain unrun and carry `dsr_scope=COUNTED_LINEAGE`.

Run registry checks with:

```powershell
python -m research.registry_tools verify
```
