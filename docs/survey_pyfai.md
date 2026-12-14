# pyFAI 源码调查报告

- 调查对象：`D:/note/学习笔记/raw/寻峰算法/pyFAI-main/`
- 本轮只调查，未提取/安装任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 仓库 | `https://github.com/silx-kit/pyFAI` | `copyright:4 Source:` |
| 版本 | 由 `version.py --wheel` 在构建时生成（`meson.build:5`）；**NOT VERIFIED** 具体版本号 | `meson.build`, `src/pyFAI/version.py` |
| license | MIT/X11 (BSD like) | `LICENSES.txt` 首行；`copyright:7 License: MIT/X11` |
| commit | **NOT VERIFIED** | checkout 无 git 元数据 |

MIT → 可自由提取，但 pyFAI 体量大且 Cython 加速，**优先 Python API 集成，不复制源码**。

## 2. 结构与核心入口（`[SOURCE]`）

- 包目录：`src/pyFAI/`
- 一维/二维积分主类：`src/pyFAI/integrator/azimuthal.py:73 class AzimuthalIntegrator(Integrator)`
- 构建：`meson.build`；`pyproject.toml`
- 依赖声明：`requirements.txt`

`AzimuthalIntegrator` 的方法签名本轮未逐行读取 → `integrate1d` / `integrate2d` 的精确参数（npt, radial_range, azimuth_range, unit, correctSolidAngle 等）**NOT VERIFIED**，需读 `azimuthal.py` 后确认。

## 3. 数据契约（待确认，标 NOT VERIFIED）

| 项 | 预期 | 状态 |
|---|---|---|
| 输入 | 2D ndarray + 探测器几何（distance, poni1, poni2, rot1/2/3, pixel1/2） | 单位 mm / rad，来源为 pyFAI 惯例，**未从本地源码逐行核实** |
| 输出 | 1D: (q 或 2theta, I, err)；2D: (I, radial, azimuth) | 同上 |
| 单位选项 | `unit="q_nm^-1"`, `"2th_deg"` 等 | NOT VERIFIED |

## 4. 与 Laue 多色数据的关键限制（`[HYPOTHESIS]`）

pyFAI 假定**单色** X 射线。Laue 是白光（连续谱），同一 `q` 对应多个波长 → pyFAI 的一维积分不直接适用。
需先按波长分配（Wavelength Assignment）把峰/像素分组，或仅使用 pyFAI 的**几何转换/探测器标定**部分。此限制**未在源码中验证**，属于物理推断，标 `[HYPOTHESIS]`。

## 5. 接入策略建议

**B（Python API）**：
- Adapter：`PyFAIIntegratorAdapter`，输入统一实验几何（distance_mm, beam_center_px, pixel_size_mm），转换为 pyFAI 的 poni 参数。
- 依赖：`pyFAI` 通过 `pixi.toml` / `pyproject.toml` 声明，不做源码提取。
- 输出统一 `IntegratedProfile`（q/I/err），保留 `result.native` 为 pyFAI 原始返回。
- 前置验证：读取 `azimuthal.py` 确认 `integrate1d/integrate2d` 签名；验证单色假设对 Laue 数据的适用性。

## 6. NOT VERIFIED 汇总

- 精确版本 / commit
- `integrate1d` / `integrate2d` 精确签名与默认单位
- pyFAI 几何参数与本项目探测器模型的映射
- 多色（Laue）条件下的适用性
- 本机是否已有可用 pyFAI 环境
