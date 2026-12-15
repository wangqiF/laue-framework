# peak-finding 类别路线图

## 当前状态

- 已验收组件：`lauetools/`（`peaksearch_skimage` 支线），tag `peakfinder-parity-ok`。
- 该组件只覆盖一条支线；**不含**上游主路径 `readmccd.PeakSearch`。

## 1. 主路径 PeakSearch 提取计划

### 源码事实（LaueTools 3.2.22）

`readmccd.py:1114` 定义：

```python
PeakSearch(filename, stackimageindex=-1, CCDLabel="sCMOS", center=None,
           boxsizeROI=(200, 200), PixelNearRadius=5, removeedge=2,
           IntensityThreshold=400, thresholdConvolve=200,
           paramsHat=(4, 5, 2), boxsize=15, verbose=0,
           position_definition=1, local_maxima_search_method=0,
           peakposition_definition="max", fit_peaks_gaussian=1,
           xtol=0.00001, return_histo=1, FitPixelDev=25,
           write_execution_time=1, Saturation_value=65535,
           Saturation_value_flatpeak=65535, MinIntensity=0,
           PeakSizeRange=(0, 200), Data_for_localMaxima=None,
           Fit_with_Data_for_localMaxima=False,
           Remove_BlackListedPeaks_fromfile=None,
           maxPixelDistanceRejection=15.0, NumberMaxofFits=5000,
           reject_negative_baseline=True, formulaexpression="A-1.1*B",
           listrois=None, outputIpixmax=True, computerrorbars=False,
           npixels=10, raise_too_many=False)
```

三种候选检测法（源码 `:1346-1395`）：

| `local_maxima_search_method` | 实现 | 源码函数 |
|---|---|---|
| 0（默认） | 简单强度阈值 | `imageprocessing.LocalMaxima_from_thresholdarray` |
| 1 | 平移数组局部极大 | `imageprocessing.LocalMaxima_ShiftArrays` |
| 2 | 墨西哥帽卷积 | `imageprocessing.ConvolvebyKernel` + `paramsHat` |

共享拟合/拒绝段（源码 `:758-825`）提供 8 条拒绝规则：拟合迭代过多、负基线、位置偏移过大、强度饱和、强度过弱、峰过小、峰过大、拟合不确定度过大。这是主路径与 skimage 支线的关键差异——后者没有拒绝规则。

### 提取策略

- **另建组件**：`algorithms/peak-finding/lauetools-mainpath/`，不修改已打 tag 的 `lauetools/`。
- **分三种配置验收**：method 0 / 1 / 2 各自生成 golden，不能共用。
- **优先 method 0**：默认配置、依赖最少，先达到逐位一致；method 1/2 后续逐个加入。
- **仍只做算法**：GUI、文件 IO、`FileSeries/*` 不提取。
- **共同契约**：复用 `PeakList`，但新增字段（如拒绝原因、fit 不确定度）须先进 `DATA_CONTRACT.md`。

### 必须先做的事

1. 为同一张真实图生成主路径 golden（用上游 `PeakSearch` 实跑，不是 skimage CSV）。
2. 确认 `computerrorbars=True` 时上游是否输出 `Xfiterr/Yfiterr`；若为真的不确定度，写入契约，否则继续标 `None`。
3. 确认 method 1/2 是否引入额外依赖（尤其 `ConvolvebyKernel` 的 `sum` 语义）。

## 2. 共享测试数据集

### 当前覆盖不足

现有 `test_unit.py` 用合成 64×64 单峰图，`test_regression.py` 用一张真实图 `img_Ge_sCMOS_0000.tif`。**不能涵盖不同衍射图片**。

### 目标结构

```
algorithms/peak-finding/
├── data/
│   ├── manifest.yaml
│   ├── images/
│   └── golden/
│       ├── lauetools_skimage/
│       └── lauetools_mainpath/
├── tests/
└── lauetools/
```

### 规则

- 图像放类别级 `data/`，不放单个组件 `tests/`，避免多实现重复拷贝。
- 每个算法/路径各自 golden，禁止跨算法共用。
- 跨算法测试只断言统一契约；峰数、坐标重合率、耗时作为观察报告，不作 pass/fail。
