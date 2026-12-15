"""真实 Laue 图像 + golden CSV 回归测试（使用 peak-finding 共享数据）。

数据与上游 E 盘副本哈希一致（golden 80a12960… / 图像 e9bb4b31…，
见 data/DATA_VALIDATION.md），因此不再依赖 E 盘路径。
可用 LAUETOOLS_TEST_IMAGE / LAUETOOLS_GOLDEN_CSV 覆盖。

断言强度：rtol=0, atol=1e-3 —— 只放行 CSV 文本精度余量。
np.allclose 默认 rtol=1e-5 对 1.9e6 量级的 angle 会放过约 19 度偏差。
"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from conftest import ROOT  # ROOT = peak-finding/；conftest 负责把 src/ 加入 sys.path
from lauetools_peakfinder import find_peaks

# tests/ -> lauetools/ -> peak-finding/，共享数据在 peak-finding/data/
IMAGE = Path(
    os.environ.get(
        "LAUETOOLS_TEST_IMAGE",
        str(ROOT / "data" / "images" / "img_Ge_sCMOS_0000.tif"),
    )
)
GOLDEN = Path(
    os.environ.get(
        "LAUETOOLS_GOLDEN_CSV",
        str(ROOT / "data" / "golden" / "lauetools_skimage" / "img_Ge_sCMOS_0000.csv"),
    )
)


def _load_golden() -> np.ndarray:
    """表头 1 行 + (N,10) 数值；ndmin=2 防止单行 golden 被降为 1D。"""
    return np.loadtxt(GOLDEN, delimiter=",", skiprows=1, ndmin=2)


def test_matches_golden_table() -> None:
    got = find_peaks(plt.imread(str(IMAGE))).to_native_array()
    golden = _load_golden()
    assert got.shape == golden.shape == (139, 10)
    assert np.allclose(got, golden, rtol=0, atol=1e-3)


def test_peak_count_and_centers() -> None:
    result = find_peaks(plt.imread(str(IMAGE)))
    golden = _load_golden()

    assert len(result) == 139
    assert golden.shape[0] == 139
    assert np.allclose(result.centers(), golden[:, :2], rtol=0, atol=1e-3)
