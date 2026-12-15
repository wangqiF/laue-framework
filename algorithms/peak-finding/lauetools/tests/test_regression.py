"""真实 Laue 图像 + golden CSV 回归测试。"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pytest

from conftest import GOLDEN, IMAGE
from lauetools_peakfinder import find_peaks

pytestmark = pytest.mark.skipif(
    not IMAGE.exists() or not GOLDEN.exists(),
    reason="real image or golden CSV not available; set LAUETOOLS_TEST_IMAGE / LAUETOOLS_GOLDEN_CSV",
)


def test_matches_golden_table():
    got = find_peaks(plt.imread(str(IMAGE))).to_native_array()
    golden = np.loadtxt(GOLDEN, delimiter=",", skiprows=1)
    assert got.shape == golden.shape
    assert np.allclose(got, golden, atol=1e-3)


def test_peak_count_and_centers():
    result = find_peaks(plt.imread(str(IMAGE)))
    golden = np.loadtxt(GOLDEN, delimiter=",", skiprows=1)

    assert len(result) == 139
    assert golden.shape[0] == 139
    assert np.allclose(result.centers(), golden[:, :2], atol=1e-3)
