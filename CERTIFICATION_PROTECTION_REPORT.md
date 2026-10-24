# Certification Protection Report

**Status: BLOCKED — working tree contains changes to protected evidence**

## Protected evidence checks

| Asset | Finding |
|---|---|
| OPTION_AC_V1 | Working file is 0.10 (SHA-256 `8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0`); committed `HEAD` evidence is 0.25 (SHA-256 `0e2a1d4d297bfa307e40f1956a7385be8d3b3305c7cae33847d018c3d7dde71d`). The protected file is modified locally; do not commit or overwrite the 0.25 evidence. |
| DMA_V1 / VOLTARGET_V1 | No production-model change was made in this task. |
| Signal runner | Worktree is modified for IWM/date operations. Current SHA-256: `21de99b749fda8170f4d33628f378cd12c69a9d56d87c6a9deaefb24c28ddd69`. Do not treat it as deployed. |
| Candidate lock | Working lock hash remains `4b18556c6b85637dda92dd032e55a2bbfa4852658f0c448473bf58e8cbfb6eed`; unchanged. |
| Registry | Canonical registry integrity passes at 23 rows; hash `d333015b...d54388`. No append occurred. |
| WS5 harness | No WS5 execution or harness modification was made in this task. |
| Owner decisions, amendments, manifests, criteria, reports | Existing evidence was not deleted or moved. New operations records/reports are untracked preparation documents. |
| Protected 0.25 source evidence | Still present at committed `HEAD`; preserve it. |

The worktree's 0.10 model file is an existing local change and conflicts with
the protected 0.25 evidence at `HEAD`. It was not reverted or modified here.
No commit is safe until the owner-approved lineage and file disposition are
made consistent without destroying either record.
