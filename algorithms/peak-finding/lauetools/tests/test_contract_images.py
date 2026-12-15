"""通用数据契约测试：自动扫描 data/images/*.tif，对每张图断言输出结构合法。

刻意不检查的项（都不是 bug）：
  - 峰数：不同衍射图峰数本就不同（Ge=139, AH12=245）。
  - 峰坐标/强度数值：没有 golden，不做数值对拍。
  - sigma 正负：上游 fit_peaks_gaussian=1 无 bounds，AH12 图会拟出负 sigma，
    这是原生行为，不是错误。
只断言所有图都必须满足的结构性质：类型、形状、范围、元数据、确定性。
新增图只需复制进 data/images/*.tif，下次运行自动纳入。
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from conftest import ROOT  # noqa: F401  确保 src 入 sys.path
from lauetools_peakfinder import PeakList, find_peaks

# tests/ 的上两级是 peak-finding/，共享数据在 peak-finding/data/images/
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "images"


def _discover_images() -> list[Path]:
    if not DATA_DIR.is_dir():
        return []
    return sorted(DATA_DIR.glob("*.tif")) + sorted(DATA_DIR.glob("*.tiff"))


IMAGES = _discover_images()

pytestmark = pytest.mark.skipif(
    not IMAGES,
    reason=f"no shared tif images in {DATA_DIR}; copy images there first",
)


def _assert_common_contract(result: PeakList, image_shape: tuple[int, ...]) -> None:
    h, w = image_shape[:2]

    # 类型与规模
    assert isinstance(result, PeakList)
    assert len(result) > 0, "finder returned no peaks"

    native = result.to_native_array()
    assert native.shape == (len(result), 10)
    assert np.all(np.isfinite(native)), "native table must be finite"

    centers = result.centers()
    assert centers.shape == (len(result), 2)
    # 坐标 1-based，允许 1 像素的拟合外推余量
    assert np.all(centers[:, 0] >= 0) and np.all(centers[:, 0] <= w + 1)
    assert np.all(centers[:, 1] >= 0) and np.all(centers[:, 1] <= h + 1)

    # 强度为正；后 4 列是上游硬编码的 pad 列
    assert np.all(native[:, 2] > 0), "amplitude must be positive"
    assert np.all(native[:, 6:] == 0), "upstream pad columns must be zero"

    # 原生候选坐标第二返回值：(N,4) x,y,intensity,boxsize
    candidates = result.native_candidates
    assert candidates.shape[1] == 4
    assert candidates.shape[0] == len(result)

    # 每个 Peak 对象
    assert [p.peak_id for p in result] == list(range(len(result)))
    for i, peak in enumerate(result):
        assert len(peak.native_row) == 10
        assert tuple(peak.native_row) == tuple(native[i])
        assert peak.x_err is None
        assert peak.y_err is None
        assert peak.intensity_err is None

    # 元数据：来源、列义、不确定性说明
    source = result.metadata["source"]
    assert source["version"] == "3.2.22"
    assert source["function"] == "readmccd.peaksearch_skimage"
    assert len(result.metadata["table_columns"]) == 10
    assert "pcov" in " ".join(result.warnings)


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_contract_on_image(path: Path) -> None:
    """每张共享图都必须产出合法的 PeakList。"""
    image = plt.imread(str(path))
    result = find_peaks(image)
    _assert_common_contract(result, image.shape)


def test_deterministic_on_first_image() -> None:
    """同一张图两次调用必须逐位一致（curve_fit / peak_local_max 是确定性的）。"""
    image = plt.imread(str(IMAGES[0]))
    first = find_peaks(image).to_native_array()
    second = find_peaks(image).to_native_array()
    assert np.array_equal(first, second), "same image must give bitwise-identical peaks"
