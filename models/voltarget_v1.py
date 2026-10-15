import numpy as np

def voltarget_v1(close, asset, ppy):

    VOL_WINDOW = 40
    VOL_TARGET = 0.20
    MAX_EXPOSURE = 1.0

    returns = close.pct_change()

    realized_vol = (
        returns
        .rolling(VOL_WINDOW)
        .std()
        * np.sqrt(ppy)
    )

    exposure = (
        VOL_TARGET /
        realized_vol
    ).clip(
        upper=MAX_EXPOSURE
    )

    return exposure.fillna(0.0)