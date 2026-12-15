"""背景扣除 —— 逐行复刻 LaueTools 3.2.22 imageprocessing.py 的 sCMOS 路径。

来源：imageprocessing.py:1459-1461, :1297-1313, :1316-1383, :1515-1553
差异：函数签名改为吃已读好的数组；算法语句未改。
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage


def filter_minimum(im: np.ndarray, boxsize: int = 10) -> np.ndarray:
    """imageprocessing.py:1459-1461 逐行等价。"""
    return ndimage.filters.minimum_filter(im, size=boxsize)


def compute_autobackground_image(
    dataimage: np.ndarray, boxsizefilter: int = 10
) -> np.ndarray:
    """imageprocessing.py:1297-1313：背景 = 最小值滤波。"""
    return filter_minimum(dataimage, boxsize=boxsizefilter)


def applyformula_on_images(
    A: np.ndarray,
    B: np.ndarray,
    formulaexpression: str = "A-B",
    SaturationLevel: float | None = 65535,
    clipintensities: bool = True,
) -> np.ndarray:
    """imageprocessing.py:1515-1553。

    刻意保留源码行为：np.clip(A,0,None) 丢弃返回值（no-op）；
    先转 float32 再运算；最后 clip 到 [0, SaturationLevel]。
    """
    if A.shape != B.shape:
        raise ValueError("input arrays in applyformula_on_images() have not the same shape.")

    np.clip(A, 0, None)
    np.clip(B, 0, None)

    A32 = np.asarray(A, dtype="float32")
    B32 = np.asarray(B, dtype="float32")

    resformula = eval(
        formulaexpression,
        {"__builtins__": {}, "np": np},
        {"A": A32, "B": B32},
    )

    if clipintensities:
        if SaturationLevel is None:
            raise ValueError("saturation level is unknown to clip data for large intensity!")
        return np.clip(resformula, 0, SaturationLevel)
    return resformula


def compute_background_subtracted(
    dataimage: np.ndarray,
    ccd_label: str = "sCMOS",
    boxsizefilter: int = 10,
    saturation_level: float = 65535,
) -> np.ndarray:
    """等价于 computefilteredimage(..., formulaexpression="A-B") 的 sCMOS 分支。

    源码 :1334-1336 对 sCMOS 强制 usemask=False，因此只走 applyformula_on_images。
    """
    backgroundimage = compute_autobackground_image(dataimage, boxsizefilter)
    return applyformula_on_images(
        dataimage,
        backgroundimage,
        formulaexpression="A-B",
        SaturationLevel=saturation_level,
        clipintensities=True,
    )
