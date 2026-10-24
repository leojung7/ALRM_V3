# Forward Monitoring Configuration

**Status: PREPARED ONLY — NOT ACTIVATED**  
**Owner-fixed date:** `FORWARD_MONITOR_START_DATE = 2026-10-25`

The start date is recorded in the operations decision, forward-monitoring
plan, workflow configuration, and IWM branch configuration. This setting
does not itself authorize activation. Decision 008 is signed by reference,
but no monitoring calculations, alerts, or permanent forward storage have
been enabled.

## Permitted pre-start inputs

Prices before 2026-10-25 may be consumed only as model-input history, such as
DMA lookbacks, sigma lookbacks, indicators, and signal-generation inputs.

Before 2026-10-25, do not produce or store return-based results, including
Sharpe, CAGR, drawdown, max drawdown, equity curves, performance summaries,
rankings, or promotion evidence. Do not evaluate the sealed holdout or use
pre-start data for performance analysis.

## Activation gate

Decision 008 is signed and dated with the drawdown alert threshold
intentionally unset. Forward monitoring remains blocked until Decision 009
is recorded, registry integrity is verified, and the deployment is separately
reviewed. IWM deployment additionally requires a successful scheduled live
workflow observation. No registry append or activation is authorized by
this configuration document.
