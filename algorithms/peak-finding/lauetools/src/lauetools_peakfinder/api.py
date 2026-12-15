"""公开 API。"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from .adapter import LaueToolsPeakFinderAdapter, PeakFinder
from .config import PeakFinderConfig
from .core import run
from .models import (
    Peak, PeakList, UNCERTAINTY_UNAVAILABLE,
    UPSTREAM_NATIVE_CANDIDATE_COLUMNS, UPSTREAM_TABLE_COLUMNS,
)


def find_peaks(image: np.ndarray, config: PeakFinderConfig | None = None) -> PeakList:
    """对已读好的二维数组寻峰（推荐；IO 与算法解耦）。"""
    return run(image, config)


def find_peaks_in_file(
    path: str | Path, config: PeakFinderConfig | None = None
) -> PeakList:
    """直接传图像路径；用 plt.imread 读取，与上游读法一致。"""
    return run(plt.imread(str(path)), config)


__all__ = [
    "find_peaks",
    "find_peaks_in_file",
    "PeakFinderConfig",
    "Peak",
    "PeakList",
    "PeakFinder",
    "LaueToolsPeakFinderAdapter",
    "UPSTREAM_TABLE_COLUMNS",
    "UPSTREAM_NATIVE_CANDIDATE_COLUMNS",
    "UNCERTAINTY_UNAVAILABLE",
]
