"""统一 PeakFinder 协议与 LaueTools 适配器。"""
from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

import numpy as np

from .config import PeakFinderConfig
from .core import run
from .models import PeakList


@runtime_checkable
class PeakFinder(Protocol):
    name: str

    def find(self, image: np.ndarray) -> PeakList:
        ...


class LaueToolsPeakFinderAdapter:
    """供上层框架统一调用的适配器；算法本体不做任何改动。"""

    name = "lauetools.peaksearch_skimage"

    def __init__(self, config: PeakFinderConfig | None = None):
        self.config = config or PeakFinderConfig()

    def find(self, image: np.ndarray) -> PeakList:
        return run(image, self.config)

    def find_file(self, path: str | Path) -> PeakList:
        import matplotlib.pyplot as plt

        return self.find(plt.imread(str(path)))
