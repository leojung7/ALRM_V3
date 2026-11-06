import os
import sys

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.insert(0, PROJECT_ROOT)

import numpy as np
import pandas as pd

from models.dma_v1 import dma_v1
from models.option_ac_v1 import option_ac_v1
from models.voltarget_v1 import voltarget_v1
from signals import ALRM_SIGNAL_RUNNER as live_runner

from backtests.ALRM_AUDIT_RUNNER import (
    dma_v1 as runner_dma_v1,
    option_ac_v1 as runner_option_ac_v1,
    voltarget_v1 as runner_voltarget_v1,
)


def test_close():

    np.random.seed(42)

    returns = np.random.normal(
        0.0005,
        0.02,
        2500
    )

    px = 100 * np.cumprod(
        1 + returns
    )

    idx = pd.date_range(
        "2015-01-01",
        periods=len(px),
        freq="D"
    )

    return pd.Series(
        px,
        index=idx
    )


def compare(a, b, name):

    diff = (a - b).abs()

    max_diff = diff.max()

    if max_diff > 1e-12:

        idx = diff.idxmax()

        print()
        print("NAME:", name)
        print("DATE:", idx)
        print("MODEL:", a.loc[idx])
        print("RUNNER:", b.loc[idx])
        print("DIFF:", max_diff)

        raise AssertionError(
            f"{name} mismatch: {max_diff}"
        )

    print(f"PASS: {name}")


close = test_close()

compare(
    dma_v1(close, "BTC", 365),
    runner_dma_v1(close, 365),
    "DMA_V1"
)

compare(
    option_ac_v1(close, "BTC", 365),
    runner_option_ac_v1(close, 365),
    "OPTION_AC_V1"
)

compare(
    voltarget_v1(close, "BTC", 365),
    runner_voltarget_v1(close, 365),
    "VOLTARGET_V1"
)

compare(
    dma_v1(close, "BTC", 365),
    live_runner.dma_v1(close, 365),
    "Live DMA_V1"
)

compare(
    option_ac_v1(close, "BTC", 365),
    live_runner.option_ac_v1(close, 365),
    "Live OPTION_AC_V1"
)

print()
print("=" * 60)
print("RUNNER PARITY PASSED")
print("=" * 60)
