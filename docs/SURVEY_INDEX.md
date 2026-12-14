# 算法组件源码调查总览

> 本轮任务：为后续接入 LaueNN / PF8 / pyFAI / DIALS / XGANDALF / pinkIndexer / Careless 建立统一开发模板，**只做源码调查，不做代码提取**。
> 所有结论证据见各 `survey_*.md`；无源码证据的标 `NOT VERIFIED`。

## 1. 六个重点确认（你点名要查的）

| # | 重点 | 确认结论 | 证据 |
|---|---|---|---|
| 1 | LaueNN 模型/权重/预处理/推理 | 模型定义在 `NNmodels.py`；**权重不在仓库内**，需用户提供 `model_<material>.json/.h5`；推理有 Keras 路径（`predict_with_file`）和**纯 numpy 手写前向**（`predict_DNN` / `predict_CNN_DNN`）；预处理入口 `predict_preprocessMP*`。许可 MIT vs CECILL-B 冲突。 | `survey_lauenn.md` |
| 2 | PF8 C 接口/CLI | C API 为 `peakfinder8(const struct image*, ...)` + `prepare_peakfinder8(det,fast_mode)`，返回 `ImageFeatureList*`；官方无 GUI 入口是 `indexamajig --peaks=peakfinder8`；**GPLv3**。 | `survey_peakfinder8.md` |
| 3 | DIALS Spot Finding / Integration 数据结构 | 核心结构是 **`flex.reflection_table`**（CCTBX），不是 ndarray；`SpotFinder.find_spots(ExperimentList) -> flex.reflection_table`；`Integrator` 家族 + `create_integrator()`；CLI `dials.find_spots` / `dials.integrate`。主线已含 `LaueSpotFinder`。 | `survey_dials.md` |
| 4 | XGANDALF 独立编译/Python 调用 | meson 可独立编译 `libxgandalf`（需 Eigen3 + 预计算采样点），生成 pkg-config；`include/.../onda/` 已有 Cython `.pyx/.pxd` 原型（`Xgandalf` 类），**但 meson 未编译它，能否直接用 NOT VERIFIED**；LGPLv3。 | `survey_xgandalf.md` |
| 5 | pinkIndexer 独立运行条件 | CMake + Eigen3 可独立编译；公共 API 是 C++ 类 `pinkIndexer::PinkIndexer::indexPattern(...)`，输入单位 m 或 Å⁻¹；有 CrystFEL adaption；**是否有 CLI 未确认**（`main.cpp` 未见 argc/argv）；GPLv3。 | `survey_pinkindexer.md` |
| 6 | Careless 输入/统计模型/范围 | 输入已积分反射（`LaueFormatter`, `read_hkl`）；统计模型是变分合并 + **谐波卷积似然**（`ConvolvedLikelihood`, `LaueBase`），明确支持 Laue 多色；只做合并，**不做寻峰/指标化/几何**；MIT，v0.5.4。 | `survey_careless.md` |

## 2. 策略矩阵（按软件特点，不是一刀切复制源码）

| 软件 | 建议策略 | 理由 | 许可 |
|---|---|---|---|
| LaueTools PeakFinder | A 源码提取（**已完成**） | 纯函数、逐位一致验收通过 | MIT/CECILL-B 冲突（未裁定） |
| LaueNN | B Python API（+ h5py 读权重） | 权重外置；有纯 numpy 推理路径 | MIT vs CECILL-B 冲突 |
| PF8 | C CLI/subprocess（D 动态链接备选） | GPL；依赖 CrystFEL 内部结构 | GPLv3 |
| pyFAI | B Python API | 稳定 Python 包；但单色假设需验证 | MIT |
| DIALS | C CLI 为主，B 为辅（重依赖） | CCTBX 编译栈极重；`flex.reflection_table` | NOT VERIFIED |
| XGANDALF | D C++ binding（复用 Cython 原型） | C++ 库 + Eigen + 数据文件 | LGPLv3 |
| pinkIndexer | C CLI（或 D 动态链接） | GPL；C++ API；CLI 待确认 | GPLv3 |
| Careless | C CLI/subprocess（B 可选） | TF/TFP 重依赖；统计合并 | MIT |

**未发现任何"必须复制源码"的新增软件**——除已完成的 LaueTools PeakFinder 外，全部走 API / CLI / binding。

## 3. 关键风险（先解决再动手）

1. **GPL 边界**：PF8、pinkIndexer 均 GPLv3；只能进程隔离或动态链接，不能把源码并入自有包。
2. **LGPL 边界**：XGANDALF 可动态链接；若修改其源码必须披露修改。
3. **Laue 多色适配**：pyFAI（单色积分）、XGANDALF（类名即 monochromatic prediction）与本项目的白光数据存在物理不匹配；DIALS 主线已有 `LaueSpotFinder`，Careless 有原生 Laue 似然——这两者是更安全的起点。
4. **权重/数据外置**：LaueNN 无随附权重；XGANDALF 需预计算采样点；pinkIndexer 需 Eigen；这些都要在组件 `docs/UPSTREAM.md` 明确记录。
5. **许可冲突**：LaueNN 与 LaueTools 都出现 `LICENSE`=MIT vs `codemeta.json`=CECILL-B；发布前必须裁定。

## 4. 建议下一步（一次只做一件事）

1. 先确认生态项目根目录与目标环境（当前报告写在 `D:/laue-framework/docs/`）。
2. 选一个策略 B 的软件做最小打通：建议 `pyFAI`（纯 Python API）或 `Careless`（Laue 原生支持）。
3. 为选定软件按 `ALGORITHM_COMPONENT_TEMPLATE.md` 建目录，先写 `DATA_CONTRACT.md` 和 Adapter 契约，再写测试。
4. 需要 C/C++ binding 时，先做**编译可行性验证**（独立的 spike），不要直接写 Adapter。

## 5. 本轮未做

- 未写任何算法代码
- 未编译/安装任何第三方软件
- 未修改任何上游源码
- 所有调查都是本地源码静态分析 + 已有 conda 环境列表确认
