import numpy as np
import pandas as pd

DMA_V1_CFG = dict(
    windows=[100, 150, 200, 250],
    vol_target=0.20,
    vol_window=40,
    trend_band=0.05,
    rebalance_band=0.05,
    max_exp=1.0,
    min_exp=0.0,
)

def apply_deadband(series, band):
    x = series.to_numpy(dtype=float)
    out = np.zeros_like(x)
    cur = np.nan

    for i, v in enumerate(x):
        if np.isnan(v):
            continue

        if np.isnan(cur) or abs(v - cur) >= band:
            cur = v

        out[i] = cur

    return pd.Series(out, index=series.index)

def _vol_scale(close, ppy, p):
    vol = close.pct_change().rolling(
        p["vol_window"]
    ).std() * np.sqrt(ppy)

    return (
        p["vol_target"] / vol
    ).clip(
        0,
        p["max_exp"]
    ).fillna(0)

def dma_v1(close, asset, ppy, **override):
    p = {**DMA_V1_CFG, **override}

    scores = []

    for w in p["windows"]:
        dma = close.rolling(w).mean()

        band = p["trend_band"]

        scores.append(
            (
                (close / dma - 1 + band)
                /
                (2 * band)
            ).clip(0, 1)
        )

    trend = pd.concat(
        scores,
        axis=1
    ).mean(
        axis=1,
        skipna=False
    )

    target = (
        trend *
        _vol_scale(close, ppy, p)
    ).clip(
        p["min_exp"],
        p["max_exp"]
    )

    return apply_deadband(
        target,
        p["rebalance_band"]
    )