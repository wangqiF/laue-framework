"""峰候选检测 —— 复刻 readmccd.py:968-996 的中值滤波 + peak_local_max 段。"""
from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage.feature import peak_local_max


def detect_candidates(
    data_bg_sub: np.ndarray,
    min_dist: int = 10,
    pkid_threshold: int = 5,
    exclude_border: int = 10,
) -> np.ndarray:
    """返回 (N,2) 的 [x, y] 候选坐标（已 fliplr，0-based）。

    threshold 是 median_filter 后整幅图的全局标准差 * pkid_threshold。
    """
    img = ndimage.median_filter(data_bg_sub, size=2)
    threshold = np.std(img) * pkid_threshold
    coords = peak_local_max(
        img,
        min_distance=min_dist,
        threshold_abs=threshold,
        exclude_border=exclude_border,
    )
    return np.fliplr(coords)


def collect_intensity_boxsize(
    data_bg_sub: np.ndarray,
    coords: np.ndarray,
    bs: int = 6,
) -> tuple[np.ndarray, np.ndarray]:
    """readmccd.py:982-996：附 intensity 与 boxsize。

    刻意保留源码 bug：切片 2*bs，判断 2*bs+1，故 boxsize 恒为 5。
    """
    intensity: list[float] = []
    boxsize: list[int] = []
    for i in range(len(coords)):
        px, py = int(coords[i, 0]), int(coords[i, 1])
        sub = data_bg_sub[py - bs:py + bs, px - bs:px + bs]
        if sub.shape[0] != 2 * bs + 1 or sub.shape[1] != 2 * bs + 1:
            boxsize.append(5)
        else:
            boxsize.append(bs)
        intensity.append(data_bg_sub[coords[i, 1], coords[i, 0]])

    intensity_arr = np.asarray(intensity).reshape((len(intensity), 1))
    boxsize_arr = np.asarray(boxsize).reshape((len(boxsize), 1))
    return intensity_arr, boxsize_arr
