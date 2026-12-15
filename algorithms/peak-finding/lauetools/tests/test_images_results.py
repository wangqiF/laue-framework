"""data/images 共享图上的寻峰结果测试（使用 lauetools_peakfinder）。

数据来源严格限定：
  - 输入图：peak-finding/data/images/*.tif
  - 冻结期望：peak-finding/data/golden/lauetools_skimage/<stem>.csv（仅存在的图）
不读取 data/imported/，不读取 E 盘，不依赖环境变量。

覆盖：
  1. 峰数 + golden 数值回归（有 golden 的图）
  2. 三个公开入口 find_peaks / find_peaks_in_file / adapter 逐位一致
  3. 候选点边界、拟合中心与候选点一致性（所有图，自洽校验，无需 golden）
  4. fit_peaks_gaussian=0 时结果表与候选表严格对应
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from conftest import ROOT  # noqa: F401  确保 src/ 进入 sys.path
from lauetools_peakfinder import (
    LaueToolsPeakFinderAdapter,
    PeakFinderConfig,
    find_peaks,
    find_peaks_in_file,
)

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
IMAGE_DIR = DATA_ROOT / "images"
GOLDEN_DIR = DATA_ROOT / "golden" / "lauetools_skimage"

# 默认参数下的实测峰数（DATA_CONTRACT.md 第 2 节，2026-12-15 本环境复核）
EXPECTED_PEAK_COUNTS = {
    "img_Ge_sCMOS_0000": 139,
    "AH12_CMT_r14_0000": 245,
    "AH12_CMT_r14_0001": 245,
}

IMAGES = sorted(IMAGE_DIR.glob("*.tif")) + sorted(IMAGE_DIR.glob("*.tiff"))

pytestmark = pytest.mark.skipif(
    not IMAGES, reason=f"no tif images in {IMAGE_DIR}"
)


def test_expected_images_present() -> None:
    """防止 images/ 被清空后所有参数化用例静默跳过。"""
    stems = {p.stem for p in IMAGES}
    missing = set(EXPECTED_PEAK_COUNTS) - stems
    assert not missing, f"missing shared images: {sorted(missing)}"


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_peak_count(path: Path) -> None:
    expected = EXPECTED_PEAK_COUNTS.get(path.stem)
    if expected is None:
        pytest.skip(f"no recorded peak count for {path.stem}")
    result = find_peaks_in_file(path)
    assert len(result) == expected, (
        f"{path.stem}: expected {expected} peaks, got {len(result)}"
    )


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_golden_table(path: Path) -> None:
    golden_path = GOLDEN_DIR / f"{path.stem}.csv"
    if not golden_path.is_file():
        pytest.skip(f"no golden CSV at {golden_path}")
    got = find_peaks_in_file(path).to_native_array()
    golden = np.loadtxt(golden_path, delimiter=",", skiprows=1, ndmin=2)
    assert got.ndim == 2 and got.shape[1] == 10
    assert got.shape == golden.shape
    assert np.allclose(got, golden, rtol=0, atol=1e-3)


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_public_entrypoints_agree(path: Path) -> None:
    image = plt.imread(str(path))
    expected = find_peaks(image).to_native_array()
    assert np.array_equal(find_peaks_in_file(path).to_native_array(), expected)
    assert np.array_equal(
        LaueToolsPeakFinderAdapter().find(image).to_native_array(), expected
    )


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_result_geometry(path: Path) -> None:
    image = plt.imread(str(path))
    h, w = image.shape[:2]
    margin = PeakFinderConfig().exclude_border

    result = find_peaks(image)
    candidates = result.native_candidates
    assert candidates.shape == (len(result), 4)
    assert np.all(candidates[:, 0] >= margin)
    assert np.all(candidates[:, 0] < w - margin)
    assert np.all(candidates[:, 1] >= margin)
    assert np.all(candidates[:, 1] < h - margin)

    # 拟合中心应贴近某个候选点（1-based，故候选 +1）。
    # 上游 mode 1 无 bounds，个别峰会跑飞（AH12 实测 max 2.35 px，Ge 1.28 px），
    # 所以用分位数做典型性断言，同时用 max 兜底防止整体漂移。
    centers = result.centers()
    nearest = np.min(
        np.linalg.norm(
            centers[:, None, :] - (candidates[None, :, :2] + 1.0), axis=2
        ),
        axis=1,
    )
    assert float(np.median(nearest)) < 1.0
    assert float(np.percentile(nearest, 95)) < 1.5
    assert float(np.max(nearest)) < 3.0


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_nofit_table_matches_candidates(path: Path) -> None:
    """fit=0 时结果表前 3 列应严格等于候选表（0-based + 1-based 偏移）。"""
    image = plt.imread(str(path))
    result = find_peaks(image, PeakFinderConfig(fit_peaks_gaussian=0))
    table = result.to_native_array()
    candidates = result.native_candidates
    assert table.shape == (len(result), 10)
    assert np.all(table[:, 6:] == 0)

    table_keys = np.column_stack(
        (table[:, 0] - 1.0, table[:, 1] - 1.0, table[:, 2])
    )
    candidate_keys = candidates[:, :3]
    table_sorted = table_keys[np.lexsort((table_keys[:, 1], table_keys[:, 0]))]
    candidate_sorted = candidate_keys[
        np.lexsort((candidate_keys[:, 1], candidate_keys[:, 0]))
    ]
    assert np.array_equal(table_sorted, candidate_sorted)
