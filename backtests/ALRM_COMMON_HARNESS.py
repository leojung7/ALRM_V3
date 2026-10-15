# ============================================================
# ALRM_COMMON_HARNESS.py
# ============================================================
# Unified audit framework for:
#
# OPTION_AC
# VOLTARGET
# DMA
#
# Research Standards
#
# - 365-day crypto annualization
# - 252-day equity annualization
# - Cash yield support
# - Exposure-matched benchmark
# - Bootstrap confidence intervals
# - Walk-forward testing
# - Uniform performance metrics
# ============================================================

import numpy as np
import pandas as pd

DEFAULT_CASH_RATE = 0.04

CRYPTO = {
    "BTC",
    "ETH",
    "SOL",
}

EQUITIES = {
    "NDX",
    "SPX",
    "SPY",
}

# ============================================================
# CALENDAR
# ============================================================

def periods_per_year(asset):

    if asset.upper() in CRYPTO:
        return 365

    return 252

# ============================================================
# PERFORMANCE METRICS
# ============================================================

def performance_metrics(
    returns,
    asset,
    exposure=None,
):

    ppy = periods_per_year(asset)

    equity = (
        1 + returns
    ).cumprod()

    years = max(
        len(returns) / ppy,
        0.01,
    )

    total_return = (
        equity.iloc[-1] - 1
    )

    cagr = (
        equity.iloc[-1]
        ** (1 / years)
        - 1
    )

    vol = (
        returns.std()
        * np.sqrt(ppy)
    )

    if returns.std() > 0:

        sharpe = (
            returns.mean()
            /
            returns.std()
            *
            np.sqrt(ppy)
        )

    else:

        sharpe = 0

    maxdd = (
        equity
        /
        equity.cummax()
        - 1
    ).min()

    calmar = (
        cagr / abs(maxdd)
        if maxdd < 0
        else np.nan
    )

    out = {

        "TotalReturn":
            float(total_return),

        "CAGR":
            float(cagr),

        "Volatility":
            float(vol),

        "Sharpe":
            float(sharpe),

        "MaxDD":
            float(maxdd),

        "Calmar":
            float(calmar),
    }

    if exposure is not None:

        out["AvgExposure"] = float(
            exposure.mean()
        )

        out["AnnTurnover"] = float(
            exposure.diff()
            .abs()
            .sum()
            /
            years
        )

    return out

# ============================================================
# BACKTEST
# ============================================================

def evaluate_strategy(
    close,
    target_exposure,
    asset,
    cost_bps=0,
    cash_rate=DEFAULT_CASH_RATE,
):

    ppy = periods_per_year(asset)

    ret = (
        close
        .pct_change()
        .fillna(0)
    )

    position = (
        target_exposure
        .shift(1)
        .fillna(0)
    )

    turnover = (
        position.diff()
        .abs()
        .fillna(position.abs())
    )

    costs = (
        turnover
        * cost_bps
        / 10000
    )

    cash = (
        (1 - position)
        .clip(lower=0)
        *
        cash_rate
        /
        ppy
    )

    strategy_ret = (
        position * ret
        + cash
        - costs
    )

    metrics = performance_metrics(
        strategy_ret,
        asset,
        position,
    )

    return strategy_ret, metrics

# ============================================================
# EXPOSURE MATCHED B&H
# ============================================================

def exposure_matched_benchmark(
    close,
    avg_exposure,
    asset,
):

    ret = (
        close
        .pct_change()
        .fillna(0)
    )

    r = avg_exposure * ret

    pos = pd.Series(
        avg_exposure,
        index=close.index,
    )

    return performance_metrics(
        r,
        asset,
        pos,
    )

# ============================================================
# BOOTSTRAP SHARPE
# ============================================================

def bootstrap_sharpe(
    returns,
    asset,
    iterations=5000,
    seed=42,
):

    rng = np.random.default_rng(seed)

    ppy = periods_per_year(asset)

    values = []

    x = returns.dropna().to_numpy()

    n = len(x)

    for _ in range(iterations):

        sample = rng.choice(
            x,
            size=n,
            replace=True,
        )

        s = np.std(sample)

        if s == 0:
            continue

        sharpe = (
            np.mean(sample)
            /
            s
            *
            np.sqrt(ppy)
        )

        values.append(sharpe)

    values = np.array(values)

    return {

        "mean":
            float(values.mean()),

        "ci_low":
            float(
                np.percentile(values, 2.5)
            ),

        "ci_high":
            float(
                np.percentile(values, 97.5)
            ),
    }

# ============================================================
# WALK FORWARD
# ============================================================

def walk_forward_split(
    df,
    split_date,
):

    train = (
        df.loc[
            df.index < split_date
        ]
        .copy()
    )

    test = (
        df.loc[
            df.index >= split_date
        ]
        .copy()
    )

    return train, test

# ============================================================
# HEAD TO HEAD
# ============================================================

def compare_strategies(
    metrics_a,
    metrics_b,
    name_a,
    name_b,
):

    rows = []

    for metric in [

        "CAGR",
        "Sharpe",
        "MaxDD",
        "Calmar",
        "AvgExposure",
        "AnnTurnover",

    ]:

        rows.append({

            "Metric":
                metric,

            name_a:
                metrics_a.get(metric),

            name_b:
                metrics_b.get(metric),
        })

    return pd.DataFrame(rows)

# ============================================================
# PROMOTION REPORT
# ============================================================

def promotion_report(
    baseline,
    challenger,
):

    report = {}

    report["Sharpe_Improved"] = (
        challenger["Sharpe"]
        >
        baseline["Sharpe"]
    )

    report["Calmar_Improved"] = (
        challenger["Calmar"]
        >
        baseline["Calmar"]
    )

    report["Drawdown_Improved"] = (
        challenger["MaxDD"]
        >
        baseline["MaxDD"]
    )

    report["Turnover_OK"] = (
        challenger["AnnTurnover"]
        <=
        1.25
        *
        baseline["AnnTurnover"]
    )

    return report

# ============================================================
# MODULE ENTRY
# ============================================================

if __name__ == "__main__":

    print(
        "ALRM_COMMON_HARNESS loaded successfully."
    )
