# pinkIndexer 源码调查报告

- 调查对象：`D:/note/学习笔记/raw/pinkindexer-main/`
- 本轮只调查，未编译、未运行任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 项目名 | pinkIndexer | 目录名 + `meson.build` |
| 版本 | **NOT VERIFIED**（`meson.build` 未读出明确 version；无 git） | — |
| license | **GPL v3 or later** | `COPYING` 首行 `GNU GENERAL PUBLIC LICENSE Version 3` |
| 构建 | `INSTALL` 明确用 **CMake**（`mkdir cmakeBuild; cd; cmake ..; make; make install`） | `INSTALL` |
| 依赖 | Eigen3（可选自带 `subprojects/eigen.wrap`） | `INSTALL`, `subprojects/eigen.wrap` |

GPLv3 → 不得复制源码进自有包；只能 subprocess 或动态链接（且遵守 GPL）。

## 2. 公共 C++ API（`[SOURCE]`）

`include/pinkIndexer/PinkIndexer.h`：
```cpp
namespace pinkIndexer {
class PinkIndexer {
 public:
  enum class ConsideredPeaksCount { veryFew, few, standard, many, manyMany };
  enum class AngleResolution { extremelyLoose, loose, standard, dense, extremelyDense };
  enum class RefinementType {
    none, fixedLatticeParameters, variableLatticeParameters,
    firstFixedThenVariableLatticeParameters,
    firstFixedThenVariableLatticeParametersMultiSeedLengths,
    firstFixedThenVariableLatticeParametersMultiSeed,
    firstFixedThenVariableLatticeParametersCenterAdjustmentMultiSeed
  };

  PinkIndexer(const ExperimentSettings& experimentSettings,
              ConsideredPeaksCount consideredPeaksCount,
              AngleResolution angleResolution,
              RefinementType refinementType,
              float maxResolutionForIndexing_1_per_A);

  int indexPattern(Lattice& indexedLattice,
                   Eigen::Vector2f& centerShift,
                   Eigen::Array<bool, Eigen::Dynamic, 1>& fittedPeaks,
                   Eigen::RowVectorXf& intensities,
                   const Eigen::Matrix2Xf& detectorPeaks_m,
                   int threadCount);

  int indexPattern(Lattice& indexedLattice,
                   Eigen::Vector2f& centerShift,
                   Eigen::Array<bool, Eigen::Dynamic, 1>& fittedPeaks,
                   Eigen::RowVectorXf& intensities,
                   const Eigen::Matrix3Xf& meanReciprocalPeaks_1_per_A,
                   int threadCount);
};
}
```

单位（来自参数名）：`detectorPeaks_m` 为**米**，`meanReciprocalPeaks_1_per_A` 为 **Å⁻¹**，`maxResolutionForIndexing_1_per_A` 为 Å⁻¹；`centerShift` 与 `intensities` 无显式单位标注 → NOT VERIFIED。

输出：`indexedLattice`（晶格）、`centerShift`（束心偏移）、`fittedPeaks`（哪些峰被拟合）、返回 int 状态码（含义 NOT VERIFIED）。

## 3. CrystFEL 适配层（`[SOURCE]`）

`include/pinkIndexer/adaptions/crystfel/` 含：
`PinkIndexer.h`, `ExperimentSettings.h`, `Lattice.h`, `projectionData.h`, `indexerData.h`, `SimpleProjection.h`, `SimpleDiffractionPatternPrediction.h`

说明 pinkIndexer 设计为可被 CrystFEL 调用（作为 indexer 后端），适配层隔离了实验设置与晶格表示。

## 4. 独立运行条件（`[SOURCE]` + NOT VERIFIED）

已确认：
- CMake + Eigen3 可独立编译（`INSTALL`）
- `src/main.cpp` 存在（但 grep `argc/argv` 无结果，**未确认是否是 CLI 入口** → NOT VERIFIED；可能是测试/示例）
- `src/tests.cpp` 存在 → 有自测
- `Algorithm documentation/algorithm description.txt` 提供算法说明（本轮未读）

未确认：
- 是否有可用的 CLI（`-i` 输入峰表 / `-o` 输出晶格）
- 输入峰表格式（CrystFEL stream? 纯文本 x,y? ）
- 是否需要先有波长/能量估计（pinkIndexer 名称暗示"粉红/白光"索引，但源码未验证）

## 5. 接入策略建议

**C（CLI/subprocess）优先；若确认无 CLI，则 D（动态链接 + 自建 extern "C" 包装）**：
- GPL 约束下绝不复制源码。
- 组件 `pinkindexer/` 只放 Adapter：把统一峰表（x/y 像素 + 几何）转成 `detectorPeaks_m`，调用外部可执行文件/库，解析 `Lattice` + `centerShift` → `OrientationModel`。
- 前置验证：编译后确认有无 CLI、输入格式、状态码含义、是否能从 Laue 峰表直接驱动。

## 6. NOT VERIFIED 汇总

- 精确版本 / commit
- `src/main.cpp` 是否为 CLI 入口及其参数
- 输入峰表格式与必需字段
- `int indexPattern` 返回值语义
- `centerShift` / `intensities` 单位
- 与多色 Laue 数据的直接兼容性
- Windows 下的可编译性
