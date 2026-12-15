# 项目协作规则

本项目根为 `D:/laue-framework/`。所有算法组件、调查报告、测试数据和状态文件都放在此目录下。

## 必加载 skill

在本项目下工作时，加载项目级 skill `generative-engineering`（路径：`.workbuddy/skills/generative-engineering/SKILL.md`）。该 skill 源自 2026 南京大学《生成式软件工程》课程实录，定义本项目的 git 节奏、pre-commit 检查、agent 状态文件和长任务完成标记。

## Git 节奏

- **Git 操作由用户自行执行**：助手不运行 `git commit`、`git tag`、`git push` 等写操作，只在用户要求时提供命令文本。
- 每完成一个可验收垂直切片，立即提交，提交信息使用 `type(scope): summary`。
- 验收通过后打语义化 tag；例如 PeakFinder 逐位一致验收通过后打 `peakfinder-parity-ok`。
- `pixi.lock` 必须提交；`.pixi/`、`__pycache__/`、`.pytest_cache/` 必须忽略。
- 保持线性历史，优先 rebase；不要创建无意义的 merge commit。
- 提交前在组件目录运行 `pixi run test-all`，并确认上游源码零改动。

## 当前验收状态

- `algorithms/peak-finding/lauetools`：已通过 `test-minimal`（5 passed），对应 `peaksearch_skimage` 支线，139 峰 golden 回归通过。
- 尚未提交该组件；尚未打 `peakfinder-parity-ok` tag。
- 主路径 `PeakSearch` 尚未提取，需另建组件，不得修改现有包。

## 工作方式

- 代码文件只给完整内容由用户粘贴；`.md` 文档可由助手写入。
- 不修改上游源码；不确定项标记 `NOT VERIFIED`。
- 一次只推进一个可验收切片，禁止同时提取多个算法组件。
