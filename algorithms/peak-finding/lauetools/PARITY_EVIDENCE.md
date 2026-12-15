# 与 LaueTools 寻峰结果一致性：证据与验证方法

> 核心问题：契约测试通过 ≠ 与 LaueTools 算得一样。
> 本文记录「我们的组件输出是否等于上游 `peaksearch_skimage`」的实测证据与复现方法。

## 1. 三种"通过"的含义（不要混为一谈）

| 层次 | 测试/手段 | 比对对象 | 断言强度 | 证明什么 |
|---|---|---|---|---|
| L0 结构契约 | `test_contract_images.py` | 无（只看输出长相） | 弱 | 输出是合法 PeakList、坐标在范围内 |
| L1 回归 | `test_regression.py` | 冻结的 golden CSV | 中（`atol=1e-3`） | 与快照在浮点文本精度内一致 |
| **L2 逐位对比** | 本文的脚本 / `test_parity_original.py` | **实时运行的上游函数** | **最强（`array_equal`）** | 与上游函数每一个数值完全相同 |

只有 L2 能回答"是否和 LaueTools 寻峰结果一致"。L0/L1 都不能。

## 2. 实测结论（2026-12-15，本环境）

对 `img_Ge_sCMOS_0000.tif`，默认参数 `min_dist=10, pkid_threshold=5, bs=6,
fit_peaks_gaussian=1, ccd_label="sCMOS"`：

| 指标 | 上游 | 组件 | 结论 |
|---|---|---|---|
| 峰数 | 139 | 139 | 相同 |
| 输出形状 | (139, 10) | (139, 10) | 相同 |
| 峰中心最大差 | — | — | **0.0** |
| 强度最大差 | — | — | **0.0** |
| 全表 `np.array_equal` | — | — | **True** |
| `max(abs(diff))` | — | — | **0.0** |

结论：**逐位完全一致**，不是近似、不是四舍五入后相等，是每一个 float 的二进制值都相同。

## 3. 为什么组件的 `test_parity_original.py` 会被 SKIPPED

该测试在**组件自己的 pixi 环境**里运行，而组件环境按"最小依赖"设计，只装
numpy/scipy/skimage/matplotlib/pytest。上游 `LaueTools.readmccd` 顶层经
`CrystalParameters` import `yaml`，组件环境里没有 → import 失败 → 测试被 `skipif` 跳过。

这是**预期行为**，不是失败。跳过不代表不一致，只代表"这个环境不具备 import 上游的条件"。
要做逐位对比，必须用能 import 上游的环境（见第 4 节）。

## 4. 正确的逐位对比方法（可重复）

在 **E 盘上游 pixi 环境**（`E:/laue_project/LauePipeline/modules/lauetools`）运行，
让该环境同时 import 上游函数和我们的组件：

```powershell
cd E:\laue_project\LauePipeline\modules\lauetools
pixi run python scripts\parity_check.py
```

`parity_check.py` 的内容见同目录的 `PARITY_SCRIPT.md`（或下方第 5 节），要点：

```python
sys.path.insert(0, "D:/laue-framework/algorithms/peak-finding/lauetools/src")
from LaueTools import readmccd as RM          # 上游
from lauetools_peakfinder import find_peaks   # 组件
# 同一张图、同样参数，两边各跑一次，np.array_equal 比对
```

为什么能逐位相等：两个环境的数值栈版本一致（Python 3.11.18、numpy 1.26.4、
scipy 1.17.1），且组件代码逐行复刻上游算法段，没有改变任何浮点运算顺序。

## 5. 逐位对比脚本内容

见同目录 `PARITY_SCRIPT.md`（纯文档，含可粘贴的完整脚本）。运行后应打印：

```
peaks: 139 139
centers max diff: 0.0
intensity max diff: 0.0
all columns equal: True
```

## 6. 边界

- 逐位相等只在**基准图 + 默认参数**上验证过。AH12 两张图无上游 golden，未做逐位对比。
- 换参数（如 `fit_peaks_gaussian=2/3`、`npixels!=0`、多进程）不在已验证范围内。
- 上游 `peaksearch_skimage` 的 `Time:` 打印是源码自带调试输出，不影响结果。
