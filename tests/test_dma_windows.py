# tests/test_dma_windows_round2.py

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from models.dma_v1 import dma_v1


WINDOW_SETS = {
    # Baseline
    "BASE_100_150_200_250": [100, 150, 200, 250],

    # Round 1 winner
    "W50_75_150_200": [50, 75, 150, 200],

    # Nearby alternatives
    "W50_75_125_200": [50, 75, 125, 200],
    "W50_75_175_200": [50, 75, 175, 200],
    "W50_75_150_250": [50, 75, 150, 250],
    "W50_100_175_225": [50, 100, 175, 225],
    "W50_100_150_200": [50, 100, 150, 200],
    "W75_100_150_200": [75, 100, 150, 200],
}


DATA_FILES = {
    "SPY": ROOT / "data" / "raw_spx.csv",
    "QQQ": ROOT / "data" / "raw_ndx.csv",
    "BTC": ROOT / "data" / "raw_btc.csv",
    "ETH": ROOT / "data" / "raw_eth.csv",
    "SOL": ROOT / "data" / "raw_sol.csv",
}

CRYPTO = {"BTC", "ETH", "SOL"}


def periods_per_year(asset):
    return 365 if asset in CRYPTO else 252


def load_close(path):
    df = pd.read_csv(path)

    cols = {c.lower(): c for c in df.columns}

    date_col = next(
        cols[k]
        for k in ["date", "datetime", "timestamp", "time"]
        if k in cols
    )

    close_col = next(
        cols[k]
        for k in ["close", "adj close", "adj_close"]
        if k in cols
    )

    s = pd.Series(
        pd.to_numeric(df[close_col], errors="coerce").values,
        index=pd.to_datetime(df[date_col], errors="coerce"),
    )

    return s.dropna().sort_index()


def run_model(close, asset, windows):
    ppy = periods_per_year(asset)

    exposure = dma_v1(
        close,
        asset,
        ppy,
        windows=windows,
    )

    ret = close.pct_change().fillna(0)

    position = exposure.shift(1).fillna(0)

    strat_ret = position * ret

    equity = (1 + strat_ret).cumprod()

    years = len(strat_ret) / ppy

    cagr = equity.iloc[-1] ** (1 / years) - 1

    sharpe = (
        strat_ret.mean()
        / strat_ret.std()
        * np.sqrt(ppy)
        if strat_ret.std() > 0
        else np.nan
    )

    max_dd = (equity / equity.cummax() - 1).min()

    turnover = position.diff().abs().sum() / years

    return {
        "CAGR": cagr,
        "Sharpe": sharpe,
        "MaxDD": max_dd,
        "Turnover": turnover,
    }


results = []

for asset, path in DATA_FILES.items():

    print(f"\n=== {asset} ===")

    close = load_close(path)

    for config, windows in WINDOW_SETS.items():

        stats = run_model(close, asset, windows)

        results.append({
            "Asset": asset,
            "Config": config,
            **stats,
        })

        print(
            f"{config:22s}"
            f" Sharpe={stats['Sharpe']:6.2f}"
            f" CAGR={stats['CAGR']:7.2%}"
            f" MaxDD={stats['MaxDD']:7.2%}"
        )

df = pd.DataFrame(results)

summary = (
    df.groupby("Config")
    .agg(
        AvgSharpe=("Sharpe", "mean"),
        AvgCAGR=("CAGR", "mean"),
        WorstDD=("MaxDD", "min"),
        AvgTurnover=("Turnover", "mean"),
    )
    .sort_values(
        ["AvgSharpe", "AvgCAGR"],
        ascending=False,
    )
)

print("\n")
print("=" * 80)
print("ROUND 2 RANKING")
print("=" * 80)
print(summary.round(4))

df.to_csv("dma_round2_asset_results.csv", index=False)
summary.to_csv("dma_round2_summary.csv")

print("\nSaved:")
print("  dma_round2_asset_results.csv")
print("  dma_round2_summary.csv")