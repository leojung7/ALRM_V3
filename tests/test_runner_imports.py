import os
import sys

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.insert(0, PROJECT_ROOT)

from models.dma_v1 import dma_v1
from models.option_ac_v1 import option_ac_v1
from models.voltarget_v1 import voltarget_v1
from models.blend_dma_oac import blend_dma_oac

print("PASS: DMA_V1")
print("PASS: OPTION_AC_V1")
print("PASS: VOLTARGET_V1")
print("PASS: BLEND_DMA_OAC")
print("PASS: All imports successful")
