# 寻峰共享测试数据契约

> 类别级公共数据，不属于任何单个寻峰组件。所有寻峰算法共用同一批输入图。
> 本文件只描述数据与约定，不含算法代码。

## 1. 目录结构

```
algorithms/peak-finding/data/
├── images/                          # 共享输入图（所有寻峰算法读同一批）
│   ├── img_Ge_sCMOS_0000.tif        # 基准图，有 golden
│   ├── AH12_CMT_r14_0000.tif
│   └── AH12_CMT_r14_0001.tif
└── golden/
    └── lauetools_skimage/           # 每个实现一套自己的 golden
        └── img_Ge_sCMOS_0000.csv    # 上游 peaksearch_skimage 冻结输出
```

- 图像放 `images/`，命名即图 ID；golden 文件名与图像 stem 一致。
- 每个算法组件在 `golden/<组件名>/` 下放自己的快照，互不覆盖。
- `.gitignore` 已对 `images/*.tif` 开例外；golden CSV 默认可入库。

## 2. 输入图清单

| 图 ID | 来源 | 尺寸 | dtype | 上游 golden | 备注 |
|---|---|---|---|---|---|
| `img_Ge_sCMOS_0000` | LaueTools `LaueImages/` | 2018×2016 | uint16 | 有（139 峰） | 已通过逐位对比 `np.array_equal` |
| `AH12_CMT_r14_0000` | 同上 | 2018×2016 | uint16 | 无 | 245 峰（默认配置下） |
| `AH12_CMT_r14_0001` | 同上 | 2018×2016 | uint16 | 无 | 245 峰（默认配置下） |

来源目录：`E:/laue_project/LauePipeline/modules/lauetools/LaueTools/LaueImages/`

**未验证（NOT VERIFIED）**：AH12 两张图的实际相机型号与采集参数。当前用默认 `ccd_label="sCMOS"` 能跑通，但参数是否与采集条件物理匹配未经确认，因此这两张图只用于**结构契约测试**，不用于严格数值对拍。

## 3. golden 契约（仅 `lauetools_skimage`）

`golden/lauetools_skimage/img_Ge_sCMOS_0000.csv`：

- 生成者：上游 `LaueTools.readmccd.peaksearch_skimage`
- 固定参数：`min_dist=10, pkid_threshold=5, bs=6, fit_peaks_gaussian=1, ccd_label="sCMOS"`
- 形状：139 行 × 10 列（文件含 1 行表头）
- 列义：`X_fit, Y_fit, amplitude, sigma1, sigma2, angle, pad0, pad1, pad2, pad3`
- 单位：X/Y = 像素（1-based）；amplitude = ADU；sigma = 像素；angle = 度；pad 列恒为 0
- 断言：`np.allclose(got, golden, atol=1e-3)`；`atol` 是 CSV 文本浮点精度余量

golden 是行为快照，不是物理真值。上游模式 1 无边界约束，某些图会出现负 sigma（AH12 图最小 -0.137）；这是被冻结的原生行为，不得"修正"。

## 4. 两类测试的分工

| 测试类型 | 文件 | 比对对象 | 断言 | 适用范围 |
|---|---|---|---|---|
| 严格回归 | `tests/test_regression.py` | 冻结 golden CSV | `np.allclose(atol=1e-3)` + 139 峰 | 仅基准图 |
| 逐位对比 | `tests/test_parity_original.py` | 实时上游函数 | `np.array_equal` | 仅基准图、可 import 上游时 |
| 通用契约 | `tests/test_contract_images.py` | `images/` 下所有 tif | 输出结构/范围/元数据/确定性 | **所有图，自动发现** |

通用契约测试**不比较峰数或坐标真值**——不同衍射图峰数本就不同，强行一致会把算法差异误判成 bug。新图只需复制进 `images/`，下次运行即自动纳入。

## 5. 新增图像流程

1. 复制图到 `images/`，命名即图 ID。
2. `pixi run pytest tests/test_contract_images.py -v` —— 结构契约应通过。
3. 若要纳入严格对拍：先用对应上游实现生成该图 golden，存入 `golden/<组件名>/<图 stem>.csv`，再扩展回归测试的图清单。
4. 禁止直接覆盖已有 golden；数值行为有意变更时必须显式重新生成并在提交信息注明版本与原因。
