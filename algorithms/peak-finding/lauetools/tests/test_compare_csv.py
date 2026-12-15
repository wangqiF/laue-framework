"""对比 result/ 与 golden/ 下同名 CSV。

按 golden 来源分层断言：
  - Ge 图：golden 来自上游，且拟合完全确定 → 数值 + 字节双重断言
  - AH12 图：golden 自证 + curve_fit 末位抖动 → 只做数值断言，跳过字节
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pytest

from conftest import ROOT  # noqa: F401  确保 src/ 进入 sys.path
from lauetools_peakfinder import UPSTREAM_TABLE_COLUMNS, find_peaks_in_file

DATA_DIR = ROOT / "data" / "images"
GOLDEN_DIR = ROOT / "data" / "golden" / "lauetools_skimage"
RESULT_DIR = ROOT / "result" / "lauetools_skimage"

# 有独立 golden 且拟合完全确定，可承受字节级断言的图
BYTE_EXACT_STEMS = {"img_Ge_sCMOS_0000"}

STEMS = sorted(
    p.stem
    for p in GOLDEN_DIR.glob("*.csv")
    if (DATA_DIR / f"{p.stem}.tif").is_file()
)

pytestmark = pytest.mark.skipif(
    not STEMS, reason=f"no comparable CSV pair in {GOLDEN_DIR}"
)


def _export(stem: str) -> Path:
    """重新寻峰并写出 result/<stem>.csv，返回文件路径。"""
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULT_DIR / f"{stem}.csv"
    table = find_peaks_in_file(DATA_DIR / f"{stem}.tif").to_native_array()
    np.savetxt(
        out,
        table,
        delimiter=",",
        fmt="%.18e",
        header=",".join(UPSTREAM_TABLE_COLUMNS),
        comments="",
    )
    return out


def _first_diff(a: bytes, b: bytes) -> int | None:
    """返回两段字节第一个不同的下标；完全相同返回 None。"""
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


@pytest.mark.parametrize("stem", STEMS)
def test_csv_numeric_matches_golden(stem: str) -> None:
    """所有图：数值逐列对比（对拍数据正确性）。"""
    result_path = _export(stem)
    golden_path = GOLDEN_DIR / f"{stem}.csv"

    got = np.loadtxt(result_path, delimiter=",", skiprows=1, ndmin=2)
    golden = np.loadtxt(golden_path, delimiter=",", skiprows=1, ndmin=2)
    assert got.shape == golden.shape
    assert np.allclose(got, golden, rtol=0, atol=1e-3)


@pytest.mark.parametrize("stem", sorted(BYTE_EXACT_STEMS))
def test_csv_bytes_identical(stem: str) -> None:
    """仅确定性图：字节级全等（表头、精度、列顺序、换行符）。

    AH12 不纳入：curve_fit(mode 1) 在第 56 号峰有末位抖动，
    字节级断言会间歇性失败，但数值断言已覆盖其正确性。
    """
    if stem not in STEMS:
        pytest.skip(f"no golden CSV for {stem}")

    result_path = _export(stem)
    golden_path = GOLDEN_DIR / f"{stem}.csv"

    a = result_path.read_bytes()
    b = golden_path.read_bytes()
    assert a == b, f"byte diff at {_first_diff(a, b)}; sizes {len(a)} vs {len(b)}"
