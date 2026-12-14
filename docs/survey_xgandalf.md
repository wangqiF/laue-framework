# XGANDALF 源码调查报告

- 调查对象：`D:/note/学习笔记/raw/xgandalf-main/`（另有 `xgandalf-master/`，似乎已编译过）
- 本轮只调查，未编译任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 项目名 | `libxgandalf`（meson project） | `meson.build:2 project('libxgandalf', ['cpp'], version:'1.0')` |
| 版本 | meson 声明 `1.0`；git tag/commit **NOT VERIFIED** | `meson.build:3` |
| license | **LGPL v3 or later** | `COPYING.LESSER` 首行 `GNU LESSER GENERAL PUBLIC LICENSE Version 3` |
| 依赖 | Eigen3（必需）；`meson.build:8-9` | `meson.build` |

LGPL → 可动态链接，修改源码需披露；优先动态库绑定，不复制算法源码进自有包。

## 2. 构建产物（`[SOURCE]`）

`meson.build:44-68` 用 `library('xgandalf', ...)` 构建**共享/静态 C++ 库**，源文件包括：
`Dbscan.cpp`, `DetectorToReciprocalSpaceTransform.cpp`, `ExperimentSettings.cpp`, `HillClimbingOptimizer.cpp`, `IndexerAutocorrPrefit.cpp`, `IndexerBase.cpp`, `IndexerPlain.cpp`, `InverseSpaceTransform.cpp`, `LatticeAssembler.cpp`, `Lattice.cpp`, `pointAutocorrelation.cpp`, `ReciprocalToRealProjection.cpp`, `refinement.cpp`, `samplePointsFiltering.cpp`, `SamplePointsGenerator.cpp`, `SimpleMonochromaticDiffractionPatternPrediction.cpp`, `SimpleMonochromaticProjection.cpp`, `SparsePeakFinder.cpp` + CrystFEL adaptions。

- 需要预计算采样点目录 `precomputedSamplePoints/`（大量 `pitch*_tolerance*` 文件），安装到 `${prefix}/share/xgandalf/precomputedSamplePoints`（`meson.build:4,60`）。
- `meson.build:末尾` 生成 `pkg-config` 文件 `xgandalf.pc`，并 `declare_dependency(...)`。
- **结论**：可独立编译为库，无需 CrystFEL 运行时；但必须有 Eigen3 和预计算数据。

## 3. 已有的 Python 绑定原型（`[SOURCE]`）

`include/xgandalf/adaptions/onda/`：
- `xgandalf_extension.pyx`：`cdef class Xgandalf`
- `xgandalf_cpp_extension.pxd`：Cython extern 声明

`.pyx` 关键方法：
- `precomputeWithoutLattice(float beamEenergy_eV, float detectorDistance_m, float minRealLatticeVectorLength_A, float maxRealLatticeVectorLength_A, float tolerance, int samplingPitch_selector, int gradientDescentIterationsCount_selector, float nonMonochromaticity=0.01, float reflectionRadius_1_per_A=-1)`
- 内部调用 `cpp.ExperimentSettings_new_nolatt(...)`、`cpp.IndexerPlain_new(...)`

单位证据（来自参数名）：能量 eV、距离 m、晶格长度 Å、反射半径 Å⁻¹、容差无量纲、发散角 deg。

**重要限制**：这两个文件在 `include/` 下作为"适配示例"存在，**meson.build 未编译它们**；是否能直接用于 Python 调用 **NOT VERIFIED**（需实际用 Cython 编译验证）。

## 4. 核心接口（头文件，`[SOURCE]`）

`include/xgandalf/` 内有：`IndexerPlain.h`, `IndexerBase.h`, `IndexerAutocorrPrefit.h`, `ExperimentSettings.h`, `Lattice.h`, `DetectorToReciprocalSpaceTransform.h`, `SimpleMonochromaticDiffractionPatternPrediction.h`, `Dbscan.h` 等。
`IndexerPlain` 是主要入口类（由 `.pyx` 调用证实）。

`SimpleMonochromaticDiffractionPatternPrediction` 名称表明：**XGANDALF 假定单色**，与 Laue 白光数据不直接匹配（需逐峰能量分配或多色适配）→ `[HYPOTHESIS]`，未在源码中证实多色支持。

## 5. 接入策略建议

**D（C/C++ binding）**，分两步：
1. 用 meson 独立编译 `libxgandalf`（需 Eigen3 + 预计算数据），产出 `.dll/.so` + `xgandalf.pc`。
2. 优先复用 `onda` 的 Cython `.pyx/.pxd` 原型编译 Python 扩展；Adapter 把统一坐标/能量转成 `ExperimentSettings` + 倒易空间峰列表（单位 Å⁻¹）。

备选 C：ctypes 调 C++ 需 extern "C" 包装，当前头文件未确认有纯 C ABI → 不推荐。

**不建议**：源码提取（C++ 算法 + Eigen + 数据文件，体积和依赖都大；LGPL 修改披露义务）。

## 6. NOT VERIFIED 汇总

- `onda` Cython 原型能否独立编译并运行
- `IndexerPlain` 的完整 C++ API 签名
- 预计算采样点文件的选择规则
- Windows 下 meson+Eigen3 编译是否顺利
- 多色 Laue 数据的适用性
- 精确 commit
