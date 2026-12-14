# DIALS 源码调查报告（Spot Finding 与 Integration）

- 调查对象：`D:/note/学习笔记/raw/dials-main/`（另有 `D:/Laue/dials-main/`）
- 上游增强版：`D:/note/学习笔记/raw/laue-dials-main/`（`D:/Laue/laue-dials-main/`）
- conda 环境：`laue-dials`（`C:\Users\84775\.conda\envs\laue-dials`）
- 本轮只调查，未提取任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 仓库 | DIALS（CCTBX 生态）；本地 checkout 名 `dials-main` | 目录名 + `pyproject.toml` |
| 版本/commit | **NOT VERIFIED**（无 git 元数据） | — |
| license | **NOT VERIFIED**（本轮未读取 LICENSE 文件） | — |

## 2. Spot Finding（`[SOURCE]`）

`src/dials/algorithms/spot_finding/finder.py`：
- `:629 class SpotFinder`
- `:1093 class LaueSpotFinder(SpotFinder)` —— **白光/Laue 专用 spot finding 已存在于 DIALS 主线**
  - `__init__` 参数含 `min_spot_size=1`, `max_spot_size=20`, `initial_wavelength=None`
  - 说明 DIALS 已有 Laue 适配，不需要从零写
- `:687 SpotFinder.find_spots(self, experiments: ExperimentList) -> flex.reflection_table`
- `:315 shoeboxes_to_reflection_table(...) -> flex.reflection_table`
- `:341 pixel_list_to_reflection_table(...)`
- `:35 class ExtractPixelsFromImage`, `:171 ExtractPixelsFromImage2DNoShoeboxes`, `:364 class ExtractSpots`
- `factory.py` 提供 finder 工厂；`threshold.py` 阈值算法
- C++ 扩展：`boost_python/spot_finding_ext.cc`

CLI：`src/dials/command_line/find_spots.py` → `dials.find_spots`
（另有 `find_spots_client.py` / `find_spots_server.py` 并行服务模式）

## 3. 数据结构（`[SOURCE]`）

**核心：`flex.reflection_table`**（CCTBX 的 column table，不是 numpy ndarray）
- Spot finding 输出：`find_spots()` 返回 `flex.reflection_table`，列包括 shoebox、xyz/pixel、强度等（具体列名需运行确认 → NOT VERIFIED）
- Integration 输入：同一 `reflection_table`，加上 `ExperimentList`（探测器和束流几何）
- Integration 输出：`reflection_table` 附加积分强度、方差、profile 拟合结果

## 4. Integration（`[SOURCE]`）

`src/dials/algorithms/integration/integrator.py`：
- `:1111 class Integrator`
- `:1536 Integrator3D`, `:1546 IntegratorFlat3D`, `:1556 Integrator2D`, `:1566 IntegratorSingle2D`, `:1576 IntegratorStills`, `:1586 Integrator3DThreaded`
- `:1768 create_integrator(params, experiments, reflections)`
- `:351 class Parameters`, `:473 _initialize_rotation`, `:495 _initialize_stills`
- `:626 ProfileModellerExecutor`, `:836 IntegratorExecutor`, `:979 FrameSlicedIntegratorExecutor`
- `:81 generate_phil_scope()` —— DIALS 用 phil 参数系统，不是 argparse

C++ 扩展：`boost_python/integration_ext.cc`, `integration_integrator_ext.cc`, `parallel_integrator_ext.cc`, `fit/boost_python/ext.cc`, `bayes/boost_python/ext.cc`

CLI：`src/dials/command_line/integrate.py` → `dials.integrate`
（另有 `simple_integrate.py`, `ssx_integrate.py`, `tof_integrate.py`, `indexed_as_integrated.py`）

## 5. Laue 特化（`[SOURCE]`）

`dials-main` 中已有 `LaueSpotFinder`（`:1093`），`laue-dials-main` 是进一步适配的分支。
`laue-dials` conda 环境已安装，可作为对照运行环境。

**结论**：DIALS 不是"只做单色"——主线含 Laue spot finding，但 integration 是否支持多色需单独确认（**NOT VERIFIED**）。

## 6. 接入策略建议

**C（CLI/subprocess）为主，B（Python API）为辅**：
- DIALS 依赖 CCTBX（极重，pixi/conda 安装复杂），不适合作为轻量组件依赖。
- CLI 路径：`dials.find_spots` / `dials.integrate` 以 JSON/phil 配置 + `experiment.json` + `reflection_table` 文件为输入输出；Adapter 负责写实验文件、调 subprocess、读回 reflection_table。
- Python API 路径：仅在已安装 `laue-dials` 环境内使用，直接调 `SpotFinder`/`LaueSpotFinder` 与 `create_integrator`，输出 `flex.reflection_table` → 统一 `PeakList` / `IntegratedIntensityList`。
- 不复制源码（依赖 CCTBX 编译栈，提取不可行）。

## 7. NOT VERIFIED 汇总

- 精确版本 / commit / license 文件
- `flex.reflection_table` 的具体列名与 dtype
- `LaueSpotFinder` 与 `SpotFinder` 的数值差异
- integration 对多色 Laue 的支持范围
- phil 参数文件的最小集合
- 本机 `laue-dials` 环境能否无 GUI 跑通 `dials.find_spots`
