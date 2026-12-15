# 上游 license 声明（冲突未裁定）

> 本文件如实记录上游源码中关于 license 的**全部**声明及其源码证据。
> 本组件不自行选择其一；在发布前必须由上游或法务裁定。

## 声明 A：MIT

| 来源 | 原文证据 |
|---|---|
| `E:/laue_project/LauePipeline/modules/lauetools/pyproject.toml` | `license = {text = "MIT"}` |
| `E:/laue_project/LauePipeline/modules/lauetools/lauetools.egg-info/PKG-INFO` | `License: MIT` |

## 声明 B：CECILL-B

| 来源 | 原文证据 |
|---|---|
| `E:/laue_project/LauePipeline/modules/lauetools/codemeta.json` | `"license": "https://spdx.org/licenses/CECILL-B"` |

## 缺失

- 在 checkout `E:/laue_project/LauePipeline/modules/lauetools` 内执行
  `find . -iname "*licen*" -o -iname "*copying*"` → **无任何 LICENSE / COPYING 文件**。
- 仓库地址：`https://github.com/BM32ESRF/lauetools`（证据：`pyproject.toml [project.urls] Homepage`；`codemeta.json codeRepository`；README badge）。
- 版本：3.2.22（`pyproject.toml` 与 `PKG-INFO`）；`codemeta.json` 仍写 3.1.19（陈旧）。
- commit：**NOT VERIFIED**（该 checkout 无自身 `.git`，git 解析到外层空仓库）。

## 本组件的处理

1. 从上游搬迁的算法代码逐行保留，并在每个模块头部标注来源文件与行号。
2. 同时保留上述两种声明，不合并、不择一、不新造 license 文本。
3. 若最终裁定为 CECILL-B，需补充其完整条款文件并复核分发方式；若为 MIT，需补 LICENSE 文本。
4. 在上述裁定完成前，本组件**不得对外发布或分发**。

## 搬迁代码的来源清单

| 本组件文件 | 上游源文件 | 上游行号（3.2.22） |
|---|---|---|
| `background.py` | `LaueTools/imageprocessing.py` | `:1459-1461`, `:1297-1313`, `:1316-1383`, `:1515-1553` |
| `detect.py` | `LaueTools/readmccd.py` | `:968-996` |
| `fit.py` | `LaueTools/readmccd.py` | `:920-930`, `:1027-1085` |
| `core.py` | `LaueTools/readmccd.py` | `:947-1092`（算法段，去 IO / GUI） |

上游源码未被修改：所有对比都在 E 盘原始 checkout 上直接调用 `LaueTools.readmccd.peaksearch_skimage` 完成，
本组件只是读取它并对比。
