# ============================================================
# BLEND_DMA_OAC
# Certified 50/50 blend of DMA_V1 and OPTION_AC_V1
# ============================================================

from models.dma_v1 import dma_v1
from models.option_ac_v1 import option_ac_v1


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