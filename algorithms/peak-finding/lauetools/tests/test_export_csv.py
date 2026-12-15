"""把 data/images/*.tif 的寻峰结果导出为 CSV。

输出目录：algorithms/peak-finding/result/lauetools_skimage/
文件名：  <图像 stem>.csv
格式与 data/golden/lauetools_skimage/*.csv 一致：
表头 + %.18e + 逗号分隔，可直接与 golden 做文本 diff。
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from conftest import ROOT  # noqa: F401
from lauetools_peakfinder import UPSTREAM_TABLE_COLUMNS, find_peaks

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "images"
RESULT_DIR = Path(__file__).resolve().parents[2] / "result" / "lauetools_skimage"

IMAGES = sorted(DATA_DIR.glob("*.tif")) + sorted(DATA_DIR.glob("*.tiff"))

pytestmark = pytest.mark.skipif(
    not IMAGES, reason=f"no images in {DATA_DIR}"
)


@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.stem)
def test_export_peak_table(path: Path) -> None:
    """寻峰结果写到 result/lauetools_skimage/<stem>.csv，并回读校验。"""
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    table = find_peaks(plt.imread(str(path))).to_native_array()
    out = RESULT_DIR / f"{path.stem}.csv"

    np.savetxt(
        out,
        table,
        delimiter=",",
        fmt="%.18e",
        header=",".join(UPSTREAM_TABLE_COLUMNS),
        comments="",
    )

    assert out.is_file()
    written = np.loadtxt(out, delimiter=",", skiprows=1, ndmin=2)
    assert written.shape == table.shape
    assert np.array_equal(written, table)
