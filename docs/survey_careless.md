# Careless 源码调查报告

- 调查对象：`D:/note/学习笔记/raw/careless-main/`
- 本轮只调查，未安装、未运行任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 仓库 | `https://github.com/rs-station/careless`（README badge） | `README.md` |
| 版本 | `0.5.4` | `careless/VERSION` |
| license | **MIT** | `LICENSE` 首行 `MIT License`, Copyright (c) 2020 Jack B. Greisman and Kevin M. Dalton |
| commit | **NOT VERIFIED** | checkout 无 git 元数据 |

MIT → 允许提取，但 Careless 是 TensorFlow/TFP 重依赖的概率模型，优先 API/subprocess。

## 2. 定位与统计模型（`[SOURCE]` README.md）

- 用途：近似贝叶斯推断（approximate Bayesian inference）合并 X 射线衍射数据；白光 Laue 是其明确支持的模式之一。
- 核心模型：`VariationalMergingModel`（`careless/models/merging/variational.py:11`）
  - merged structure factors 用 **truncated normal**（support (0,∞)）表示，符合 French & Wilson 对非中心反射的参数化（`README.md` Core Model 段）
  - 优化在数据似然与先验分布之间权衡
- 先验：`careless/models/priors/wilson.py` `Centric(tfd.HalfNormal)`, `Acentric(tfd.Weibull)`, `WilsonPrior`, `DoubleWilsonPrior`
- 后验：`careless/models/merging/surrogate_posteriors.py` `SurrogatePosterior`, `TruncatedNormal`, `RiceWoolfson`

## 3. Laue 专用似然（`[SOURCE]`）

`careless/models/likelihoods/laue.py`：
- `:9 class ConvolvedLikelihood()` —— 谐波卷积似然（白光多谐波叠加的关键）
- `:36 class LaueBase(Likelihood)`：`call()` 取 `harmonic_id` → `self.dist(inputs)` → `ConvolvedLikelihood(likelihood, harmonic_id)`
- 具体分布：
  - `:50 NormalEv11Likelihood`
  - `:59 StudentTEv11Likelihood`
  - `:68 NormalLikelihood`
  - `:76 LaplaceLikelihood`
  - `:84 StudentTLikelihood`
- 单色对应实现在 `careless/models/likelihoods/mono.py`（`NormalLikelihood`, `LaplaceLikelihood`, `StudentTLikelihood`, `Ev11Likelihood`, `NeuralLikelihood` 等）

**结论**：Careless 的 Laue 支持是**真实的统计模型实现**（谐波卷积 + 多波长缩放），不是事后补丁。这是它与"先分配波长再单色合并"路线的根本区别。

## 4. 数据输入（`[SOURCE]`）

- 格式化器：`careless/io/formatter.py`
  - `:60 class DataFormatter`
  - `:187 class MonoFormatter(DataFormatter)`
  - `:411 class LaueFormatter(DataFormatter)` —— Laue 专用输入
  - `:41 standardize_metadata(...)`
- 数据管理：`careless/io/manager.py:10 class DataManager`
- 输入文件工具：`careless/io/xds.py`
  - `:137 read_hkl(file_name, cell, spacegroup, file_type)`
  - `:86 read_integrate_hkl`, `:113 read_ascii_hkl`
  - `:128 infer_file_type`
- scripts：`scripts/stream2mtz`, `scripts/stills2mtz`, `scripts/precognition2mtz`, `scripts/to_intensities`
- 依赖：`README.md` Dependencies 段 —— TensorFlow, TensorFlow-Probability, ReciprocalSpaceship, GEMMI

## 5. CLI 与适用范围（`[SOURCE]`）

- 入口：`careless/careless.py:4 main()`, `:11 run_careless(parser)`；`careless/parser.py`
- 命令行：`careless mono --help`（单色）/ `careless poly --help`（Laue 多色）—— `README.md` Get Help 段
- CPU/GPU：`pip install careless` / `careless[cuda]`；`careless devices` 检查 GPU
- 适用：合并已积分的反射强度（需要 hkl + I + sigma + 谐波 id/波长信息），**不做寻峰、不做指标化、不做几何标定**。

## 6. 接入策略建议

**B（Python API）或 C（CLI/subprocess）**：
- 依赖极重（TF/TFP/GEMMI），不应成为轻量框架的核心依赖 → 建议独立 pixi/uv 环境 + subprocess。
- Adapter 输入：统一的 `IndexedPeakList`（含 hkl、I、sigma、波长/谐波 id）→ 转换为 ReciprocalSpaceship dataset → 调 `careless poly` → 输出合并强度表。
- 保留原生：`result.native` 存 TFP 的后验分布摘要（如可用）。
- 不复制源码（MIT 允许但维护成本高；统计模型复杂，API 集成足够）。

## 7. NOT VERIFIED 汇总

- 精确 commit
- `LaueFormatter` 要求的输入列与 dtype（需读 `:411` 起的实现）
- `harmonic_id` / 波长字段的具体输入格式
- `run_careless` 是否有可直接调用的 Python 入口（目前只见 CLI 风格）
- 与本框架 `IndexedPeakList` 的字段映射
- Windows 下 TF/TFP 版本兼容（README 建议 Python 3.12 + conda）
