# <Component Name> 组件模板

> 这是**模板说明文件**，实际使用时复制到 `algorithms/<category>/<name>/` 并替换占位符。
> 契约与决策规则见 `../../docs/ALGORITHM_COMPONENT_TEMPLATE.md`。

## 组件身份

- 名称：`<name>`
- 类别：`<peak-finding | indexing | integration | merging | geometry | ...>`
- 上游仓库：`<url>`
- 上游版本：`<version>`（无法确认写 NOT VERIFIED）
- 上游 commit：`<hash>`（无法确认写 NOT VERIFIED）
- license：`<SPDX>`（冲突时见 docs/UPSTREAM.md）
- 接入策略：`<A 源码提取 | B Python API | C CLI/subprocess | D C/C++ binding>`

## 用途

一句话说明这个组件解决什么问题，以及**不解决**什么。

## 快速开始

```powershell
cd algorithms/<category>/<name>
pixi install
pixi run pytest tests -v
```

## API 示例

```python
from <package> import <Name>Adapter, <Name>Request

adapter = <Name>Adapter()
result = adapter.run(<Name>Request(...))
print(result.unified_field)
print(result.native)   # 上游原生输出，未经改动
print(result.warnings) # 上游未提供字段的说明
```

## 数据与单位

见 `docs/DATA_CONTRACT.md`。所有物理量必须带单位后缀；不静默转换坐标系/手性/角度单位。

## 上游信息

见 `docs/UPSTREAM.md`。许可冲突未裁定前不得分发。

## 已知限制

- <限制 1>
- <限制 2>

## 测试

- `tests/test_unit.py`：合成数据，不依赖上游
- `tests/test_regression.py`：真实数据 + golden
- `tests/test_parity.py`：与上游对比（上游环境缺失时 skip）
