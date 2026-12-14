# AGENTS.md — <Component Name> 组件规则

## 职责边界

本组件只做 `<单一职责>`。不得在本组件内实现寻峰、指标化、积分或合并等其他职责。

## 接入策略

本组件采用策略 `<A/B/C/D>`（见 `../../docs/ALGORITHM_COMPONENT_TEMPLATE.md`）。
不得在未经调查确认的情况下改用其他策略；策略变更需更新 `SURVEY.md` 与 `docs/UPSTREAM.md`。

## 证据规则

继承总控 `AGENTS.md` 的证据标签：
`[SOURCE]` / `[DERIVED]` / `[IMPLEMENTED]` / `[TESTED]` / `[HYPOTHESIS]` / `[UNKNOWN]`。

- 不编造上游函数、接口、参数、版本或测试结果。
- 无源码证据的结论标 `NOT VERIFIED` / `[UNKNOWN]`。
- 两个源码声明冲突时同时记录，不自行裁定。

## 数值与单位规则

- 所有输入输出字段带单位后缀（`_mm`, `_px`, `_keV`, `_deg`, `_adu`, `_1_per_A`）。
- 不静默改变坐标系、矩阵方向、行列约定、手性或角度单位。
- 上游不提供不确定度时写 `None` 并记入 `result.warnings`，不得伪造。
- 上游的数值 bug 若为逐位一致所必需，原样保留并注释原因。

## 开发流程

1. 先读 `README.md`、`docs/DATA_CONTRACT.md`、`docs/UPSTREAM.md` 与相关 `survey_*.md`。
2. 先写测试（单元 → 回归 → parity），再写 Adapter。
3. 只给完整文件内容由使用者粘贴；不主动写入 `.py` 文件（本项目偏好）。
4. 实际运行测试后报告命令、环境、通过/失败数；未运行必须说明。
5. 完成后更新 `docs/UPSTREAM.md` 与总览 `SURVEY_INDEX.md`。

## 完成定义

接口/单位有文档；测试已运行；上游版本与许可证已记录；限制与未验证项已列明；无上游源码改动。
