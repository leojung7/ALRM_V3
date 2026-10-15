# ============================================================
# test_model_parity.py
#
# Purpose:
# Verify extracted V3 models produce identical outputs to the
# certified implementations embedded inside ALRM_AUDIT_RUNNER.py
# ============================================================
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
from models.voltarget_v1 import voltarget_v1
from models.blend_dma_oac import blend_dma_oac

from backtests.ALRM_AUDIT_RUNNER import (
    dma_v1 as runner_dma_v1,
    option_ac_v1 as runner_option_ac_v1,
    voltarget_v1 as runner_voltarget_v1,
)

def make_test_series(n=2000):
    np.random.seed(42)

    returns = np.random.normal(
        loc=0.0005,
        scale=0.02,
        size=n
    )

    prices = 100 * np.cumprod(
        1 + returns
    )

    idx = pd.date_range(
        "2018-01-01",
        periods=n,
        freq="D"
    )

    return pd.Series(
        prices,
        index=idx,
        name="close"
    )

def assert_series_equal(a, b, name):
    diff = (a - b).abs()

    max_diff = np.nanmax(diff)

    if max_diff > 1e-12:
        raise AssertionError(
            f"{name} mismatch: max diff = {max_diff}"
        )

    print(
        f"PASS: {name}"
    )

def test_dma_v1():

    close = make_test_series()

    a = dma_v1(
        close,
        "BTC",
        365
    )

    b = runner_dma_v1(
        close,
        "BTC",
        365
    )

    assert_series_equal(
        a,
        b,
        "DMA_V1"
    )

def test_option_ac_v1():

    close = make_test_series()

    a = option_ac_v1(
        close,
        "BTC",
        365
    )

    b = runner_option_ac_v1(
        close,
        "BTC",
        365
    )

    assert_series_equal(
        a,
        b,
        "OPTION_AC_V1"
    )

def test_voltarget_v1():

    close = make_test_series()

    a = voltarget_v1(
        close,
        "BTC",
        365
    )

    b = runner_voltarget_v1(
        close,
        "BTC",
        365
    )

    assert_series_equal(
        a,
        b,
        "VOLTARGET_V1"
    )

def test_blend_dma_oac():

    close = make_test_series()

    dma = dma_v1(
        close,
        "BTC",
        365
    )

    oac = option_ac_v1(
        close,
        "BTC",
        365
    )

    expected = (
        dma.fillna(0.0)
        +
        oac.fillna(0.0)
    ) / 2

    actual = blend_dma_oac(
        close,
        "BTC",
        365
    )

    assert_series_equal(
        actual,
        expected,
        "BLEND_DMA_OAC"
    )

if __name__ == "__main__":

    print()
    print("=" * 60)
    print("MODEL PARITY TESTS")
    print("=" * 60)

    test_dma_v1()
    test_option_ac_v1()
    test_voltarget_v1()
    test_blend_dma_oac()

    print()
    print("=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)
