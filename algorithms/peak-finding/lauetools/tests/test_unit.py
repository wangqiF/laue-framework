"""合成图单元测试：不依赖真实图像与 LaueTools。"""
from __future__ import annotations

import numpy as np
import pytest

from lauetools_peakfinder import PeakFinderConfig, find_peaks


def _synthetic_image() -> np.ndarray:
    rng = np.random.default_rng(0)
    y, x = np.mgrid[0:64, 0:64]
    background = rng.integers(0, 50, size=(64, 64)).astype(np.float32)
    gaussian = 100.0 * np.exp(-(((x - 32) ** 2) + ((y - 32) ** 2)) / (2 * 2.0 ** 2))
    return (background + gaussian).astype(np.float32)


def test_find_single_peak_and_metadata():
    result = find_peaks(_synthetic_image())

    assert len(result) == 1
    assert result.to_native_array().shape == (1, 10)
    assert result.native_candidates.shape[1] == 4
    assert result.metadata["source"]["version"] == "3.2.22"

    peak = result.peaks[0]
    assert 31.0 <= peak.x <= 35.0
    assert 31.0 <= peak.y <= 35.0
    assert peak.intensity > 0
    assert peak.x_err is None
    assert peak.y_err is None
    assert peak.intensity_err is None
    assert "pcov" in " ".join(result.warnings)
    assert tuple(peak.native_row[6:]) == (0.0, 0.0, 0.0, 0.0)


def test_no_fit_mode():
    result = find_peaks(
        _synthetic_image(), PeakFinderConfig(fit_peaks_gaussian=0)
    )
    assert len(result) >= 1
    assert result.peaks[0].sigma_x == 0.0
    assert result.peaks[0].sigma_y == 0.0
    assert result.peaks[0].angle_deg == 0.0


def test_unsupported_paths_raise():
    with pytest.raises(NotImplementedError):
        find_peaks(_synthetic_image(), PeakFinderConfig(npixels=1))
    with pytest.raises(NotImplementedError):
        find_peaks(_synthetic_image(), PeakFinderConfig(use_multiprocessing=True))
