# PeakFinder 提取报告（工作包 ②）

> 本组件位于 `D:/laue-framework/algorithms/peak-finding/lauetools/`。
> 上游 `E:/laue_project/LauePipeline/modules/lauetools` 未被修改。

## 1. 文件状态

### 已粘贴/生成（使用者）
```
algorithms/peak-finding/lauetools/
├── pixi.toml
├── pixi.lock
├── src/lauetools_peakfinder/
│   ├── __init__.py
│   ├── config.py
│   ├── models.py
│   ├── background.py
│   ├── detect.py
│   ├── fit.py
│   ├── core.py
│   ├── adapter.py
│   └── api.py
└── tests/
    ├── conftest.py
    ├── test_unit.py
    ├── test_regression.py
    └── test_parity_original.py
```

### 已写入（助手）
- `README.md`
- `LICENSES.md`
- `REPORT.md`（本文件）

## 2. Pixi 依赖与 lockfile

`pixi.toml` 固定版本（已在 E 盘验收环境对齐）：

| 依赖 | 版本 | 理由 |
|---|---|---|
| python | `3.11.*`（实测 3.11.18） | 与基线一致 |
| numpy | `==1.26.4` | 逐位一致前提 |
| scipy | `==1.17.1` | `curve_fit` / `ndimage` 行为一致 |
| scikit-image | `==0.26.0` | `peak_local_max` 行为一致 |
| matplotlib | `==3.11.2` | `plt.imread` 读图与上游一致 |
| pytest | `>=9.2.0,<10` | 测试框架 |

`[activation] env = { PYTHONPATH = "src" }` 用于让 `pixi run` 直接导入 `src/` 下的包。
`pixi.lock` 已由 `pixi install` 生成在组件目录，并随组件提交。

## 3. API 使用示例

```python
import matplotlib.pyplot as plt
from lauetools_peakfinder import (
    find_peaks, find_peaks_in_file, PeakFinderConfig, LaueToolsPeakFinderAdapter,
)

image = plt.imread("img_Ge_sCMOS_0000.tif")
result = find_peaks(image)

print(len(result))                    # 139
print(result.centers().shape)         # (139, 2)
print(result.to_native_array().shape) # (139, 10)

finder = LaueToolsPeakFinderAdapter(PeakFinderConfig())
result2 = finder.find(image)
```

## 4. 测试结果

### 4.1 算法基线复验（工作包 ② 启动前，E 盘已装 LaueTools 环境）

命令：
```powershell
cd E:\laue_project\LauePipeline\modules\lauetools
pixi run pytest ../tests/test_peakfinding_parity.py -v
```
结果：**2 passed**。

- `test_module_equals_original`：`np.array_equal` 为 True，139 峰逐位一致。
- `test_module_matches_golden`：与 golden CSV `np.allclose(..., atol=1e-3)` 为 True。

### 4.2 新包实测（2026-12-15）

命令：
```powershell
cd D:\laue-framework\algorithms\peak-finding\lauetools
pixi install
pixi run test-minimal
```

实测输出摘要：

```
platform win32 -- Python 3.11.18, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\laue-framework\algorithms\peak-finding\lauetools
collected 5 items

tests/test_unit.py::test_find_single_peak_and_metadata PASSED
tests/test_unit.py::test_no_fit_mode PASSED
tests/test_unit.py::test_unsupported_paths_raise PASSED
tests/test_regression.py::test_matches_golden_table PASSED
tests/test_regression.py::test_peak_count_and_centers PASSED

5 passed, 4 warnings in 5.61s
```

结论：
- 单元层：输出契约、`PeakList` 元数据、无拟合模式、两个不支持分支 → 全过。
- 回归层：139 峰、`np.allclose(atol=1e-3)` 与 golden CSV 一致。
- 警告：`scipy.ndimage.filters.minimum_filter` 命名空间弃用（4 条）。**不改变数值结果**，本验收提交未改代码；后续若统一改为 `scipy.ndimage.minimum_filter`，必须重新跑 golden 与逐位对比。

`test_parity_original.py` 在最小环境中自动跳过；只有设置
`LAUETOOLS_SOURCE_ROOT` 指向含 `LaueTools/` 的目录时才与原始函数逐位对比。

## 5. 与原始实现的差异（逐条，不隐藏）

1. **空峰处理**：上游 `tabIsorted` 未定义会 `UnboundLocalError`；本组件返回空 `PeakList`。仅在零峰时触发。
2. **不确定度不可用**：上游 `readmccd.py:1060-1066` 计算 `pcov` 但只保留 `popt`；本组件 `x_err/y_err/intensity_err = None`，并在 `warnings` 中记录原因。未虚构数值。
3. **`boxsize` 恒为 5**：上游 `:997` 切片 `2*bs`，`:998` 判断 `2*bs+1`，永不相等；原样保留。
4. **背景 `np.clip` no-op**：`applyformula_on_images` 中 `np.clip(A,0,None)` 丢弃返回值，原样保留。
5. **拟合角度可跑飞**：skimage 路径无拒绝规则，golden 表 angle 达 1.9e6 度；原样保留。
6. **多进程未提取**：`use_multiprocessing=True` 分支（`:1026-1045`）不支持，显式报错。
7. **`npixels != 0` 波段删除未提取**：固定 `npixels=0`，非 0 时显式报错。
8. **GUI 未提取**：`GUI/*`、`wxPython`、`FileSeries/*` 全部不依赖。
9. **commit / license**：commit `NOT VERIFIED`；license 冲突见 `LICENSES.md`。

## 6. 尚未解决的问题

- 上游 license 冲突（MIT vs CECILL-B，且无 LICENSE 文件）需裁定后才能分发。
- 上游 commit hash 无法从该 checkout 获得。
- 不确定度字段是否可通过改动上游调用方式获得，需另立任务验证；本组件未做。
- 若未来需要主路径 `PeakSearch` 的 8 组拒绝规则，须单独提取并以另一份 golden 表验收。

## 7. 测试图像覆盖范围与公共测试数据设计

### 现状

当前测试**只覆盖一张真实衍射图 + 一张合成图**：

| 测试 | 图像 | 覆盖点 |
|---|---|---|
| `test_unit.py` | 合成 64×64 单峰图 | 输出契约、无拟合分支、不支持分支 |
| `test_regression.py` | `img_Ge_sCMOS_0000.tif` | 139 峰 golden 回归 |
| `test_parity_original.py` | 同上（可选） | 与上游原始函数逐位对比 |

因此**不能回答“不同衍射图片是否都能通过”**。单一 golden 只能证明该图该参数下行为一致。

### 建议的公共测试数据位置

把共享图像放在**类别级**目录，而不是任何单个组件的 `tests/`：

```
algorithms/peak-finding/
├── data/
│   ├── manifest.yaml              图像清单、探测器参数、适用算法
│   ├── images/
│   │   ├── img_Ge_sCMOS_0000.tif
│   │   └── ...                    其他材料/曝光/探测器图
│   └── golden/
│       ├── lauetools_skimage/
│       │   └── img_Ge_sCMOS_0000.csv
│       └── lauetools_mainpath/
│           └── ...                主路径需另建 golden
├── tests/
│   └── ...                        类别级调度与跨算法契约测试
└── lauetools/
    └── tests/                     组件内测试继续保留
```

理由：`peak-finding/` 下未来会有 lauetools、lauenn、pf8 等多个实现，它们应使用**同一批图像**做横向对照；图像放组件内会被复制多份。

### golden 的组织原则

- 每个算法各自一份 golden，**不能跨算法共用**：不同算法峰数、坐标、拟合参数本来就不同。
- golden 文件名包含 `算法名/路径名 + 图像名`，例如 `lauetools_skimage/img_Ge_sCMOS_0000.csv`。
- 主路径 `PeakSearch` 需要**独立生成 golden**，不能复用 skimage 支线的 139 峰 CSV。

### 跨算法测试该断言什么

- **必须断言**：所有算法输出统一 `PeakList` 契约、坐标在图像范围内、强度非负、元数据含来源与许可证。
- **不应断言**：不同算法峰数相同、坐标逐位相同——那是算法差异，不是 bug。
- **可输出报告**：峰数、中心重合率、耗时，作为观察表而非 pass/fail。
