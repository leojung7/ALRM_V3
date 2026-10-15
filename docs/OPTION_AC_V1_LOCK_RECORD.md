# OPTION_AC V1 LOCK RECORD

Status: LOCKED

Model: OPTION_AC_V1
Version: V1
Certification Date: 2026-10-14

Frozen Parameters

DMA_WINDOW = 200
VOL_WINDOW = 40
VOL_TARGET = 0.20
FLOOR_EXPOSURE = 0.10
MAX_EXPOSURE = 1.00

Model Rule

If Close > 200DMA:

Exposure = max(0.10, 0.20 / RealizedVol40)

Else:

Exposure = 0.10

Exposure is capped at 1.00.
No leverage permitted.

Execution

Signal calculated at close(t).

Position applied at session(t+1).

Certification Scope

Approved:
- SPX
- NDX
- BTC
- ETH
- SOL

Audit Conclusion

OPTION_AC_V1 remains the certified production model.

No alternative model demonstrated sufficient evidence to replace OPTION_AC_V1 under the pre-registered framework.

Known Weaknesses

- Maintains 10% exposure during bear markets
- Relies on realized volatility estimation
- Can underperform buy-and-hold during strong bull markets

Certification Decision

OPTION_AC_V1

Status: LOCKED

Version: 1.0 Certified

Approved For Production Use
