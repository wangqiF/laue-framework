"""图像数据读取正确性验证（独立脚本，不是 pytest 测试）。

刻意不 import 寻峰包：本脚本检验的是「输入图像是否被正确复制、正确解码、
是否真的含有衍射结构」，与算法输出完全解耦。

三层验证（对应 data/DATA_VALIDATION.md）：
  L1 文件完整性 —— 由外部 sha256sum / Get-FileHash 完成，本脚本不做。
  L2 解码正确性 —— 4 个独立读取器交叉比对，必须逐位一致。
  L3 物理合理性 —— dtype 为 uint16，且高强尾部 p99.99/median > 2.5
                    （真实衍射图 3.3~4.3x，均匀噪声约 2.0x）。

运行：
    pixi run python tests/verify_image_data.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from skimage import io as skio
import tifffile

# tests/ 上两级是 peak-finding/，共享数据在 peak-finding/data/images/
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "images"

TAIL_RATIO_MIN = 2.5  # p99.99 / median 的下限


def verify_one(path: Path) -> tuple[bool, str]:
    """返回 (是否通过, 该图的报告文本)。"""
    lines = [f"[{path.name}]"]

    # --- L2: 多读取器交叉 ---
    mpl = plt.imread(str(path))
    reads = {
        "matplotlib": mpl,
        "PIL": np.asarray(Image.open(str(path))),
        "tifffile": tifffile.imread(str(path)),
        "skimage": skio.imread(str(path)),
    }
    l2_ok = all(np.array_equal(arr, mpl) for arr in reads.values())
    for name, arr in reads.items():
        lines.append(f"    L2 {name:11s}: shape={arr.shape} dtype={arr.dtype} "
                     f"identical={np.array_equal(arr, mpl)}")

    # --- L3: 物理合理性 ---
    arr64 = mpl.astype("int64")
    median = float(np.median(arr64))
    p9999 = float(np.percentile(arr64, 99.99))
    tail_ratio = p9999 / max(median, 1.0)
    dtype_ok = mpl.dtype == np.uint16
    tail_ok = tail_ratio > TAIL_RATIO_MIN
    l3_ok = dtype_ok and tail_ok
    lines.append(f"    L3 dtype uint16 : {dtype_ok} ({mpl.dtype})")
    lines.append(f"    L3 tail ratio   : {tail_ratio:.2f}x "
                 f"(> {TAIL_RATIO_MIN}x, median={median:.0f}, p99.99={p9999:.0f})")

    ok = l2_ok and l3_ok
    lines.append(f"    ==> {'PASS' if ok else 'FAIL'}")
    return ok, "\n".join(lines)


def main() -> int:
    if not DATA_DIR.is_dir():
        print(f"no data dir: {DATA_DIR}")
        return 2

    images = sorted(DATA_DIR.glob("*.tif")) + sorted(DATA_DIR.glob("*.tiff"))
    if not images:
        print(f"no tif images in {DATA_DIR}")
        return 2

    print(f"Verifying {len(images)} image(s) in {DATA_DIR}")
    print("=" * 64)

    all_ok = True
    for path in images:
        ok, report = verify_one(path)
        print(report)
        all_ok &= ok

    print("=" * 64)
    print(f"RESULT: {'ALL PASS' if all_ok else 'FAILED'}")
    if not all_ok:
        print("L1 (file hash) must still be checked separately with sha256sum/Get-FileHash.")
    return 0 if all_ok else 1


raise SystemExit(main())

