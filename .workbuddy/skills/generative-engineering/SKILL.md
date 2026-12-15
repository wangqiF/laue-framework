---
name: generative-engineering
description: 本项目专用的生成式软件工程协作规范。当在 D:/laue-framework 下进行算法组件开发、git 提交、测试验收、文档编写或长任务状态管理时使用。源自 2026 南京大学《生成式软件工程》课程实录，强调小步提交、验收后打 tag、pre-commit 检查、显式状态文件与完成标记。
agent_created: true
---

# Generative engineering

## Overview

把课程实录中的工程原则转为本项目可执行的协作规则。目标不是复述课程，而是约束每次提交、每次测试验收和长任务的状态管理，使 AI 与人类协作者都能从 Git 历史和状态文件中恢复上下文。

## When to use

- 新建或修改 `algorithms/` 下任一组件。
- 准备 git 提交、打 tag、写提交信息。
- 设计测试、回归基线或 pre-commit 检查。
- 启动跨多轮的长任务，需要保存进度与恢复点。
- 编写 `AGENTS.md`、`CONTRIBUTING.md`、`DATA_CONTRACT.md` 等规范文档。

## Core rules

### 1. Git cadence

- 每完成一个可验收的垂直切片，立即提交；不要把多个不相关改动堆到一个提交里。
- 提交信息使用 `type(scope): summary`，例如 `feat(peakfinder): add main path extractor`、`test(peakfinder): record golden parity`。
- 验收通过（真实图像回归 + 与上游 golden 对比）后打语义化 tag，例如 `peakfinder-parity-ok`、`peakfinder-main-parity-ok`。
- `pixi.lock` 必须提交；`.pixi/`、`__pycache__/`、`.pytest_cache/` 必须忽略。
- 保持线性历史：优先 rebase，不创建无意义的 merge commit。
- 提交前确认上游源码未被修改：`git -C E:/laue_project/LauePipeline status --short` 应为空。

### 2. Pre-commit checks

每次提交前执行并检查：

1. 组件环境内测试：`cd <component> && pixi run test-all`。
2. 数据契约未变：`PeakList` / `IndexedPeakList` 字段、单位、列顺序与 `DATA_CONTRACT.md` 一致。
3. 无敏感信息、无绝对路径硬编码到公开代码；测试路径通过环境变量或 `conftest.py` 覆盖。
4. 许可证信息未丢失：`UPSTREAM.md` / `LICENSES.md` 与上游声明一致。
5. 上游源码零改动。

不满足任一项时，不提交；把失败原因写入组件 `REPORT.md` 或状态文件。

### 3. Agent state and completion markers

- 长任务必须维护一个显式状态文件，默认 `docs/STATE.md` 或组件目录 `STATE.md`。
- 状态文件记录：当前切片、已完成项、阻塞项、下一步命令、期望输出。
- 使用显式完成标记，例如 `DONE: peakfinder-parity-ok`，只有验收通过后才写入。
- 长任务中途暂停或超时后，从状态文件恢复，不依赖对话记忆。

### 4. Plan mode and workflow

- 复杂任务先给计划与验收标准，得到确认后再写代码。
- 一次只推进一个可验收切片；禁止同时提取多个算法组件。
- 对未知接口使用 `NOT VERIFIED`，禁止虚构函数名或行为。
- 先写 `DATA_CONTRACT.md`，再写 Adapter，最后写测试。

### 5. Isolate complexity

- 算法计算、IO、GUI、Adapter 分层；核心计算不得 import GUI 框架。
- 组件自带 `pixi.toml` / `pixi.lock`；根环境只放通用开发工具。
- GPL/LGPL 上游软件禁止源码并入自有包，采用进程隔离或动态链接。
- 纯函数优先；状态显式传入，避免隐式全局状态。

## References

- `references/gse_principles.md` — 课程 PDF 中与本规则对应的原文要点和页码映射。

PDF 为图像型课件，无文字层；页码按 PDF 页序记录，不等于印刷页码。
