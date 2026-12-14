# LaueNN 源码调查报告

- 调查对象：`D:/note/学习笔记/raw/寻峰算法/LaueNN-main/`
- 证据类型：`[SOURCE]` 本地源码；版本/commit 无法从 checkout 确认的标 `NOT VERIFIED`
- 本轮只调查，未提取任何代码

## 1. 身份与许可

| 项 | 结论 | 证据 |
|---|---|---|
| 仓库 | `https://github.com/BM32ESRF/LaueNN` | `codemeta.json:55 codeRepository` |
| 版本 | `setup.py:11 use_scm_version=True`（由 git tag 决定，本 checkout 无 `.git`）；`codemeta.json:84 version=3.1.19`（陈旧，与 LaueTools 的 codemeta 相同，**不视为运行版本**） | `setup.py`, `codemeta.json` |
| commit | **NOT VERIFIED** | checkout 无 git 元数据 |
| license | **冲突，需裁定**：`LICENSE` 首行 `MIT License`（Copyright 2022 Ravi）；`codemeta.json:75` 写 `https://spdx.org/licenses/CECILL-B` | `LICENSE`, `codemeta.json` |

## 2. 关键发现：模型权重不在源码内

全仓扫描 `*.h5 / *.hdf5 / *.pth / *.pt / *.keras / *.onnx` → **未发现模型权重文件**。
唯一二进制数据：`lauetoolsnn/uniform_orientations_2000.npz`（均匀取向采样，非权重）。

推理所需权重由用户在 GUI/脚本中指定目录：
- `lauetoolsnn/GUI_multi_mat_LaueNN.py:580` `self.filenameModel[0]` 作为 `.h5`
- 命名约定：`<model_direc>/model_<material>.json` + `model_<material>.h5`（`lauetoolsnn/NNmodels.py:357-375 predict_with_file`）

**结论**：组件不能自带权重，必须在 API 中显式接收 `model_dir` 与 `material`；无权重时应拒绝运行，不得伪造预测。

## 3. 模型定义（`[SOURCE]`）

`lauetoolsnn/NNmodels.py`：
- `:94 model_arch_general(...)`
- `:158 model_arch_CNN_DNN_optimized(...)`
- `:226 model_arch_general_optimized(...)`
- `:280 model_arch_general_onelayer(...)`
- `:551 user_defined_model(...)`

训练依赖：`setup.py:33-35` `tensorflow>=2.7.0,<=2.10.0`，另有 keras / h5py（见 setup.py install_requires）。

## 4. 两条推理路径（`[SOURCE]`）

### 4.1 Keras 路径（需要 TF）
- `NNmodels.py:357 predict_with_file(x, model_direc=None, material_=None)`
  - 读 `model_<prefix>.json` → `keras.models.model_from_json` → `load_weights(.h5)` → `model.predict(x)`
  - 多相时 `prefix` 为 `"mat1_mat2"` 形式（`:361-367`）

### 4.2 纯 numpy 路径（不需要 TF，适合独立组件）
- `NNmodels.py:320 read_hdf5(path)`：用 h5py 读权重到 dict
- `:333 predict_DNN(x, wb, temp_key)`：3 层 MLP，ReLU + softmax（手写矩阵乘）
- `:348 predict_DNN_onelayer(x, wb, temp_key)`
- `:526 predict_CNN_DNN(x, wb, temp_key)`：手写 CNN 前向，配合 `:445-524` 的 forward_pass_* 与 `:381 asStride` / `:416 calculate_output_dims`

**关键**：纯 numpy 推理路径存在，是"最小依赖提取"的候选；但需验证其与 Keras `model.predict` 数值一致性（**NOT VERIFIED**，本轮未运行）。

## 5. 预处理（`[SOURCE]`）

`lauetoolsnn/utils_lauenn.py`：
- `:1891 predict_preprocessMP_vsingle(files, cnt, ...)`：单张/少图预测预处理
- `:2079 predict_preprocessMP(files, cnt, ...)`：多进程预测预处理
- `:712 array_generatorV2(...)`：训练/验证数据生成器
- `:1190 getpatterns_(nb, nb1, material_, material1_, emin, emax, detectorparameters, pixelsize, ...)`：模拟图样，输入单位 keV / mm
- `:1761 ComputeGnomon_2(TwiceTheta_Chi, CenterProjection=(45*DEG,0*DEG))`：极坐标→ gnomonic 投影（角度单位：度）

预处理输出形状与 dtype 未在函数签名中声明，需实跑确认（**NOT VERIFIED**）。

## 6. 后处理 / 取向求解（`[SOURCE]`）

- `utils_lauenn.py:2412 predict_ubmatrix(...)`：由预测 HKL class 反推 UB
- `:3106 get_orient_mat_repredict(...)`、`:3430 get_orient_mat_graphv1(...)`、`:3722 get_orient_mat(...)`
- `:3906 propose_UB_matrix(...)`、`:4219 calculate_strains_fromUB(...)`

这些函数与 LaueTools 的晶体学工具耦合（需要 material / classhkl / detectorparams），**不可作为独立组件提取**；建议留在 Indexing 联合执行单元。

## 7. GUI 与命令行边界（`[SOURCE]`）

- GUI 主入口：`lauetoolsnn/lauetoolsneuralnetwork.py:289 class Window(QMainWindow)`, `:6509 def start()`
- 多材料 GUI：`lauetoolsnn/GUI_multi_mat_LaueNN.py`
- end-to-end 脚本：`lauetoolsnn/end_to_end_scripts/LaueNN_pyScript_1_or_2phase.py`, `..._3_or_more_phase.py`, `user_UB_index.py`
- 训练产物命名：`best_val_acc_model.h5`, `class_weights.pickle`, `model_*.json`（`LaueNN_pyScript_1_or_2phase.py:510,528-532`）

GUI 与算法未完全分离：推理入口 `predict_with_file` 不 import GUI，但预处理/UB 反推函数与 GUI 参数结构耦合。

## 8. 接入策略建议

**B（Python API）+ 可选 D（h5py 直接读权重）**，不复制源码：
- 依赖：`numpy`, `h5py`；Keras/TF 仅作为可选后端（`predict_with_file`）
- API 必须显式接收 `model_dir` + `material`，并把 `uniform_orientations_2000.npz` 作为可选资源
- Adapter 输出：HKL class 概率（shape NOT VERIFIED）+ 原生权重路径
- 前置验证：numpy 推理路径 vs Keras 推理的数值一致性；权重文件来源与许可

## 9. NOT VERIFIED 汇总

- 精确 commit / 运行版本
- 权重文件来源、许可、下载方式
- 预处理输出的 shape/dtype
- numpy 手写前向与 Keras 前向的数值一致性
- `angles` / `gnomonic` 投影的具体归一化约定（仅见函数签名）
