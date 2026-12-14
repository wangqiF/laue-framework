# PeakFinder8（PF8）源码调查报告

- 调查对象：`D:/note/学习笔记/raw/CrystFEL-0.13.0/crystfel-0.13.0/`
- PF8 不是独立仓库，而是 CrystFEL 内的 C 算法（源于 Cheetah）
- 本轮只调查，未提取/编译任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 上游 | CrystFEL 0.13.0（目录名） | `CrystFEL-0.13.0/crystfel-0.13.0/` |
| 文件 | `libcrystfel/src/peakfinder8.c`, `.h` | 本地实存（含两处重复 checkout：`libcrystfel/src/` 与根下同名目录） |
| 作者 | 2012-2021 DESY；Thomas White, Valerio Mariani, Anton Barty, Oleksandr Yefanov | `peakfinder8.h:5-14` |
| license | **GPL v3 or later** | `peakfinder8.h:17-26`；`COPYING` 首行 `GNU GENERAL PUBLIC LICENSE Version 3` |
| commit | **NOT VERIFIED** | checkout 无 git 元数据 |

**许可证硬约束**：GPLv3 → 不得把 PF8 源码复制进自有 MIT/闭源包；只能通过 **subprocess 调用 CrystFEL 可执行文件** 或 **动态链接系统 libcrystfel** 使用，并遵守 GPL 分发规则。这与 LaueTools/MIT 组件截然不同。

## 2. C 接口（`[SOURCE]` `peakfinder8.h:33-50`）

```c
struct pf8_private_data *prepare_peakfinder8(struct detgeom *det, int fast_mode);
void free_pf8_private_data(struct pf8_private_data *data);

extern ImageFeatureList *peakfinder8(
    const struct image *img,
    int max_n_peaks,
    float threshold,
    float min_snr,
    int mix_pix_count,
    int max_pix_count,
    int local_bg_radius,
    int min_res,
    int max_res,
    int use_saturated,
    int fast_mode,
    struct pf8_private_data *private_data);
```

- 输入单位：`img` 为 CrystFEL `struct image`（含探测器几何 `detgeom`）；`min_res/max_res` 为分辨率（Å，**需运行时确认是 d 还是 1/d，签名未注明** → NOT VERIFIED）；`local_bg_radius`、`mix_pix_count`、`max_pix_count` 为像素数。
- 输出：`ImageFeatureList *`（CrystFEL 内部峰列表结构，字段见 `image.h`，本轮未逐字段读取 → NOT VERIFIED）。
- 预处理：`prepare_peakfinder8(det, fast_mode)` 构造半径图与径向统计缓存，`free_pf8_private_data` 释放。

## 3. 调用方（`[SOURCE]`）

`grep -rln peakfinder8 .../src` 得到：
- `src/indexamajig.c`（主批处理 CLI）
- `src/process_image.c`（`--peaks=peakfinder8` 的调度）
- `src/im-argparse.c`（参数解析）
- `src/gui_peaksearch.c`, `src/gui_index.c`, `src/gui_project.c`（GUI）

**结论**：PF8 的"官方无 GUI 入口"是 `indexamajig --peaks=peakfinder8 ...`，通过配置文件传参；这是 CLI/subprocess 策略的落点。

## 4. 接入策略建议

**C（CLI/subprocess）优先，D（ctypes 动态链接）备选**：
- CLI：`subprocess.run(["indexamajig", "--peaks=peakfinder8", ...])`，输出为 CrystFEL stream 文本；Adapter 解析 stream → 统一 PeakList。
- 动态链接：若系统已装 `libcrystfel`，可用 ctypes 调 `peakfinder8`，但需先构造 `struct image` / `detgeom` / `ImageFeatureList`，这些是复杂 C 结构体，ctypes 手工构造风险高（**HYPOTHESIS**，未验证可行）。
- 不建议源码提取（GPL 传染 + 依赖 `image.h`/`detgeom` 等大量内部结构）。

## 5. 前置验证清单（NOT VERIFIED）

- `indexamajig --peaks=peakfinder8` 的完整参数名与默认值（需读 `im-argparse.c`）
- `ImageFeatureList` 的字段（fs/ss/intensity/...)
- `min_res/max_res` 单位与含义
- 本机是否已有编译好的 CrystFEL 可执行文件 / `libcrystfel`
- `fast_mode` 对数值结果的影响
- 与 LaueTools PeakSearch 峰中心的对应关系（不同算法，预计不会逐位一致）
