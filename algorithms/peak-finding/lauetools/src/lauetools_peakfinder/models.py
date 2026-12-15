"""统一输出模型：Peak / PeakList，并保留上游原生表与候选坐标。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

UPSTREAM_TABLE_COLUMNS = (
    "X_fit", "Y_fit", "amplitude", "sigma1", "sigma2", "angle",
    "pad0", "pad1", "pad2", "pad3",
)
UPSTREAM_NATIVE_CANDIDATE_COLUMNS = ("x", "y", "intensity", "boxsize")

UNCERTAINTY_UNAVAILABLE = (
    "LaueTools peaksearch_skimage computes pcov but does not return it; "
    "x_err/y_err/intensity_err are therefore None."
)


@dataclass(frozen=True)
class Peak:
    """单个峰：统一字段 + 上游 10 列原值。坐标单位为像素，1-based。"""

    peak_id: int
    x: float
    y: float
    intensity: float
    sigma_x: float
    sigma_y: float
    angle_deg: float
    native_row: tuple[float, ...]
    x_err: float | None = None
    y_err: float | None = None
    intensity_err: float | None = None


@dataclass(frozen=True)
class PeakList:
    peaks: tuple[Peak, ...]
    metadata: dict[str, Any] = field(default_factory=dict)
    warnings: tuple[str, ...] = ()

    def __len__(self) -> int:
        return len(self.peaks)

    def __getitem__(self, index: int) -> Peak:
        return self.peaks[index]

    def centers(self) -> np.ndarray:
        """返回 (N,2) 的 X_fit / Y_fit，单位像素，1-based。"""
        if not self.peaks:
            return np.zeros((0, 2), dtype=float)
        return np.asarray([[p.x, p.y] for p in self.peaks], dtype=float)

    def to_native_array(self) -> np.ndarray:
        """返回上游原生 (N,10) tabIsorted，列义见 UPSTREAM_TABLE_COLUMNS。"""
        if not self.peaks:
            return np.zeros((0, 10), dtype=float)
        return np.asarray([list(p.native_row) for p in self.peaks], dtype=float)

    @property
    def native_candidates(self) -> np.ndarray:
        """上游第二返回值 peak_coords，列义 x,y,intensity,boxsize（0-based，未排序）。"""
        arr = self.metadata.get("native_candidates")
        if arr is None:
            return np.zeros((0, 4), dtype=float)
        return np.asarray(arr)
