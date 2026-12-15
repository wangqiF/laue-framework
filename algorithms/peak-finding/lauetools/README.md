# lauetools-peakfinder

从 LaueTools 3.2.22 `readmccd.peaksearch_skimage`（源码 `:947-1092`）剥离的**独立寻峰组件**。

- 只做寻峰，不含 GUI、不含指标化、不含积分。
- 核心算法逐行复刻上游；已在本机与 golden 表实测通过（139 峰）。
- 输出统一 `PeakList`，同时保留上游原生表与候选坐标。
- 上游 license 存在冲突，见 `LICENSES.md`（**未自行裁定**）。
- 当前状态：`pixi run test-minimal` → **5 passed**（4 条 `DeprecationWarning`）。

## 目录结构

```
algorithms/peak-finding/lauetools/
├── pixi.toml                      独立环境（固定版本，保证逐位一致）
├── pixi.lock                      pixi install 生成，已提交
├── README.md                      本文件
├── LICENSES.md                    上游 license 冲突记录（原文+路径）
├── REPORT.md                      提取报告与实测结果
├── src/lauetools_peakfinder/
│   ├── __init__.py
│   ├── config.py                  PeakFinderConfig
│   ├── models.py                  Peak / PeakList 统一输出
│   ├── background.py              上游 imageprocessing 背景扣除段
│   ├── detect.py                  上游 peak_local_max 候选检测段
│   ├── fit.py                     上游二维椭圆高斯拟合段
│   ├── core.py                    纯数组寻峰流水线（算法本体，未改动）
│   ├── adapter.py                 PeakFinder 协议 + LaueToolsPeakFinderAdapter
│   └── api.py                     公开 API
└── tests/
    ├── conftest.py
    ├── test_unit.py               合成图单元测试
    ├── test_regression.py         真实图 + golden CSV 回归
    └── test_parity_original.py    与原始 LaueTools 逐位对比（可选环境）
```

## 安装与测试

```powershell
cd D:\laue-framework\algorithms\peak-finding\lauetools
pixi install
pixi run test-minimal
```

固定版本：Python 3.11.18 / numpy 1.26.4 / scipy 1.17.1 /
scikit-image 0.26.0 / matplotlib 3.11.2 / pytest 9.2.0。这些与 E 盘已验收环境一致，
是逐位一致的前提；改动版本会破坏该保证。

`pixi.lock` 由 `pixi install` 生成，已随组件提交。

## API 使用示例

```python
import matplotlib.pyplot as plt
from lauetools_peakfinder import (
    find_peaks, find_peaks_in_file, PeakFinderConfig, LaueToolsPeakFinderAdapter,
)

image = plt.imread("img_Ge_sCMOS_0000.tif")
result = find_peaks(image)
print(len(result))                      # 139
print(result.centers()[:3])             # (N,2) X_fit, Y_fit
print(result.to_native_array().shape)   # (139,10) 上游原生表

cfg = PeakFinderConfig(min_dist=10, pkid_threshold=5, bs=6, fit_peaks_gaussian=1)
finder = LaueToolsPeakFinderAdapter(cfg)
result2 = finder.find(image)

for p in result.peaks[:3]:
    print(p.peak_id, p.x, p.y, p.intensity, p.sigma_x, p.sigma_y, p.angle_deg)
    print(p.native_row)     # 上游 10 列原值
print(result.warnings)      # 不确定度不可用等原因
```

## 单位与列义

统一 `PeakList`：

| 字段 | 含义 | 单位 |
|---|---|---|
| `x`, `y` | 上游 tabpeak 列 0/1（X_fit/Y_fit） | 像素，**1-based** |
| `intensity` | 上游列 2（amplitude，背景扣除后） | ADU |
| `sigma_x`, `sigma_y` | 上游列 3/4（sigmax/sigmay） | 像素 |
| `angle_deg` | 上游列 5（theta） | 度（源码在 `twoD_GaussianCF` 内 `deg2rad`） |
| `x_err/y_err/intensity_err` | **None** | 上游 `pcov` 被丢弃，见下 |

上游原生表 10 列：`X_fit, Y_fit, amplitude, sigma1, sigma2, angle, pad0, pad1, pad2, pad3`。
`native_candidates` 4 列：`x, y, intensity, boxsize`（未排序，坐标 0-based，已 fliplr）。

## 测试路径覆盖说明

当前测试只覆盖**一张真实图 + 一张合成图**：

- `test_unit.py`：合成 64×64 单峰图，验证输出契约与不支持分支。
- `test_regression.py`：真实 Laue 图 `img_Ge_sCMOS_0000.tif` 对 golden CSV（139 峰）。
- `test_parity_original.py`：可选，与上游原始函数逐位对比。

**尚未覆盖其他衍射图片。** 共享多图像测试集的设计见 `REPORT.md` 第 7 节。

## 与上游的差异

见 `REPORT.md` 第 5 节。核心原则：有峰时数值行为不变，仅空峰处理与显式报错为新增健壮性。
