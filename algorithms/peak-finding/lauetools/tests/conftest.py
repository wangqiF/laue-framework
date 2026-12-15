"""测试公共路径配置；可用环境变量覆盖。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]        # peak-finding/：共享数据 data/ 的上一级
COMPONENT = HERE.parents[1]   # lauetools/：组件根目录
SRC = COMPONENT / "src"       # 真正的源码在这里（修正点）

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

DEFAULT_IMAGE = Path(
    "E:/laue_project/LauePipeline/modules/lauetools/LaueTools/LaueImages/img_Ge_sCMOS_0000.tif"
)
DEFAULT_GOLDEN = Path("E:/laue_project/LauePipeline/results/peaksearch_skimage.csv")
DEFAULT_SOURCE_ROOT = Path("E:/laue_project/LauePipeline/modules/lauetools")

IMAGE = Path(os.environ.get("LAUETOOLS_TEST_IMAGE", str(DEFAULT_IMAGE)))
GOLDEN = Path(os.environ.get("LAUETOOLS_GOLDEN_CSV", str(DEFAULT_GOLDEN)))
SOURCE_ROOT = Path(os.environ.get("LAUETOOLS_SOURCE_ROOT", str(DEFAULT_SOURCE_ROOT)))
