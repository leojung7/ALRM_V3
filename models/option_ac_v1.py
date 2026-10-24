import numpy as np
import pandas as pd

def option_ac_v1(close, asset, ppy):

    DMA_WINDOW = 200
    VOL_WINDOW = 40
    VOL_TARGET = 0.20
    MAX_EXPOSURE = 1.0
    BEAR_FLOOR = 0.10

    dma200 = close.rolling(
        DMA_WINDOW
    ).mean()

    trend_raw = close > dma200

    returns = close.pct_change()

    realized_vol = (
        returns
        .rolling(VOL_WINDOW)
        .std()
        * np.sqrt(ppy)
    )

    raw_exposure = (
        VOL_TARGET /
        realized_vol
    ).clip(
        upper=MAX_EXPOSURE
    )

    exposure = pd.Series(
        np.where(
            trend_raw,
            np.maximum(
                BEAR_FLOOR,
                raw_exposure
            ),
            BEAR_FLOOR
        ),
        index=close.index
    )

    return exposure.fillna(
        BEAR_FLOOR
    )