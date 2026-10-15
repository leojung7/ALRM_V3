from dma_v1 import dma_v1
from option_ac_v1 import option_ac_v1

def blend_dma_oac(close, asset, ppy):

    dma = dma_v1(
        close,
        asset,
        ppy
    ).fillna(0.0)

    oac = option_ac_v1(
        close,
        asset,
        ppy
    ).fillna(0.0)

    return (
        dma + oac
    ) / 2