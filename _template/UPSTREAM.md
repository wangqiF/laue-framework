# <Component Name> 上游信息与许可证模板

## 1. 身份

| 项 | 值 | 证据（本地路径 / URL） |
|---|---|---|
| 仓库 | `<url>` | `<path:line>` |
| 版本 | `<version>` | `<path:line>` |
| commit | `<hash>` 或 **NOT VERIFIED** | `<原因：checkout 无 .git>` |
| 调查日期 | `<YYYY-MM-DD>` | — |

## 2. 许可证

- 声明 A：`<SPDX>`；证据：`<LICENSE / pyproject.toml / codemeta.json : line>`
- 声明 B（如有冲突）：`<SPDX>`；证据：`<path : line>`
- LICENSE 文件是否存在：`<是/否>`
- 裁定状态：`<已裁定 / 未裁定，禁止分发>`

## 3. 提取范围（仅策略 A 填写）

| 本组件文件 | 上游源文件 | 行号 | 是否修改 |
|---|---|---|---|
| `<file>` | `<path>` | `:a-b` | 否（原样）/ 是（说明） |

## 4. 外部依赖（策略 B/C/D 填写）

- pip/conda 包：`<name==version>`
- 可执行文件：`<name>`，版本检测命令：`<cmd>`
- 动态库：`<lib>`，ABI 检查：`<cmd>`
- 外部数据/权重：`<path>`，来源与许可：`<说明>`

## 5. 已知数值差异

| 项 | 上游行为 | 本组件行为 | 原因 |
|---|---|---|---|
| `<项>` | `<...>` | `<...>` | `<源码 bug / 健壮性处理 / 未提取分支>` |

## 6. 未验证项

- `<NOT VERIFIED 1>`
- `<NOT VERIFIED 2>`
