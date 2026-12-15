"""与原始 LaueTools 逐位对比；仅在设置了上游源码根目录时运行。"""
from __future__ import annotations

import sys

import matplotlib.pyplot as plt
import numpy as np
import pytest

from conftest import IMAGE, SOURCE_ROOT
from lauetools_peakfinder import find_peaks

try:
    sys.path.insert(0, str(SOURCE_ROOT))
    from LaueTools import readmccd as RM
    _IMPORT_ERROR = None
except Exception as exc:  # pragma: no cover
    RM = None
    _IMPORT_ERROR = exc

pytestmark = pytest.mark.skipif(
    RM is None or not IMAGE.exists(),
    reason=f"LaueTools source not importable or image missing: {_IMPORT_ERROR}",
)


def test_bitwise_equal_to_original():
    original = RM.peaksearch_skimage(
        str(IMAGE),
        min_dist=10,
        pkid_threshold=5,
        bs=6,
        fit_peaks_gaussian=1,
        ccd_label="sCMOS",
        verbose=0,
    )[0]

    got = find_peaks(plt.imread(str(IMAGE))).to_native_array()
    assert np.array_equal(original, got)
