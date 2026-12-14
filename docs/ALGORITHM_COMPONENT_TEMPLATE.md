# 统一算法组件开发模板（Laue Algorithm Ecosystem）

> 适用范围：`D:/laue-framework` 及后续算法组件目录。
> 本文件只定义**模板与决策规则**，不涉及任何算法实现。
> 所有第三方软件结论见同目录 `survey_*.md`，证据均为本地源码路径/行号或明确标注 NOT VERIFIED。

## 1. 每个组件必须具备的文件

```
algorithms/<category>/<name>/
├── README.md              # 用途、快速开始、API 示例、限制、对应关系
├── AGENTS.md              # 该组件的 Agent 协作规则（来自总控 AGENTS.md 的子集）
├── pyproject.toml         # 包名、依赖、可选依赖、entry points
├── pixi.toml              # 独立环境（conda-forge + 精确锁版本）
├── pixi.lock              # 由 pixi install 生成，不手工伪造
├── src/<package>/         # 独立源代码目录
│   ├── __init__.py
│   ├── api.py             # 公开 API（稳定契约）
│   ├── adapter.py         # <Name>Adapter，统一输入/输出转换
│   ├── models.py          # 数据契约（dataclass / TypedDict）
│   └── upstream/          # 仅"源码提取"策略时存在，原样保留
├── tests/
│   ├── conftest.py
│   ├── test_unit.py       # 合成数据单元测试
│   ├── test_regression.py # 真实数据回归测试
│   └── test_parity.py     # 与上游输出对比（无上游环境时 skip）
├── docs/
│   ├── DATA_CONTRACT.md   # 输入输出、形状、dtype、单位、坐标系
│   └── UPSTREAM.md        # 上游版本、commit、仓库、license、提取范围
└── SURVEY.md              # 或链接到 docs/survey_<name>.md
```

## 2. 四种接入策略（按软件特点选择，不是所有软件都复制源码）

| 策略 | 使用条件 | 目录特征 | 本次调查后建议用于 |
|---|---|---|---|
| **A. 源码提取** | 算法小、纯计算、无大规模外部 runtime、许可允许；需要数值逐位一致 | `src/.../upstream/` 原样保留 + 薄 API | LaueTools PeakFinder（已完成） |
| **B. Python API** | 上游提供稳定 Python 包，安装成本可接受，许可允许 | `pyproject.toml` 声明依赖，`adapter.py` 只做数据转换 | pyFAI、careless、DIALS（Python 层） |
| **C. CLI/subprocess** | 上游无稳定 Python API，或有复杂进程隔离/配置文件/多进程副作用 | `adapter.py` 用 `subprocess.run`，输入输出为文件或标准流 | DIALS `dials.find_spots`/`dials.integrate`、pinkIndexer CLI（若存在） |
| **D. C/C++ binding** | 上游以 C/C++ 库发布；有现成 Cython/FFI 层或可用 ctypes；性能关键 | `native/` + 构建脚本 + ABI 测试 | PF8（C）、XGANDALF（C++/Cython）、pinkIndexer（C++） |

**选择顺序**：B → C → D → A。只有在 B/C/D 无法满足数值一致性或依赖过重时才选 A。

## 3. 统一 Adapter 契约（所有组件一致）

```python
class XxxAdapter:
    name: str                    # 组件唯一标识，如 "pyfai.integrate1d"
    version: str                 # 上游版本（NOT VERIFIED 时如实写）
    def run(self, request: XxxRequest) -> XxxResult: ...
```

- Request/Result 用 `dataclass`，字段带单位后缀（`_mm`, `_keV`, `_deg`, `_px`, `_adu`）。
- 不静默转换坐标系或角度单位；转换必须显式方法并记录。
- 上游原生输出放在 `result.native`，统一契约字段放在 `result`，便于对比。
- 不确定度若上游不提供，写 `None` 并在 `result.warnings` 说明，不得伪造。

## 4. 数据契约文档必填项

1. 输入类型（文件路径 / ndarray / reflection table / stream）
2. 形状与 dtype
3. 每个物理量的单位（mm / px / keV / Å⁻¹ / 度）
4. 坐标系（实验室 / 探测器 / 晶体 / 倒易空间）与手性
5. 1-based 还是 0-based
6. 输出字段含义与上游列名映射
7. 缺失值/掩码约定
8. 误差与不确定度来源

## 5. 测试三件套的判定标准

- `test_unit.py`：合成数据，验证数据结构、单位、异常路径；不依赖上游。
- `test_regression.py`：真实数据 + 固定 golden；验证数值稳定。
- `test_parity.py`：直接调用上游函数/CLI 对比；上游不可用时 `pytest.skip`。
- 所有测试必须记录输入摘要、版本、参数、随机种子。

## 6. 上游版本与许可证规则

- 每个组件 `docs/UPSTREAM.md` 记录仓库 URL、版本/tag、commit（无法获取写 NOT VERIFIED）、license 原文路径。
- license 冲突时**同时记录全部声明**，不自行裁定（LaueTools 已有先例）。
- GPL 组件（PF8/CrystFEL）：只能通过进程隔离或动态链接使用，**不得复制源码进自有包**。
- LGPL 组件（XGANDALF）：可链接，修改源码需披露；优先动态库 + ctypes/Cython。
- MIT/BSD/Apache 组件（careless、pyFAI 等）：可提取，但优先 API 集成。

## 7. 与总控 AGENTS.md 的关系

本模板继承 `D:/note/学习笔记/raw/LauePipeline_Agent_Development_Kit/AGENTS.md` 的证据标签：
`[SOURCE]` / `[DERIVED]` / `[IMPLEMENTED]` / `[TESTED]` / `[HYPOTHESIS]` / `[UNKNOWN]`。
调查报告中的每条结论均标注证据路径；没有源码证据的一律 NOT VERIFIED。
