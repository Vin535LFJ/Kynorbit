# R-003 3DGS 依赖许可审查（TR-003 / LICENSE-GATES）

- **日期：** 2026-12-17
- **范围：** 本机 WSL Ubuntu `dl_gpu` conda 环境中实际执行 R-003 受控运行所使用的软件依赖（`run_r003_3dgs.py`）
- **方法：** 读取已安装发行版的 `importlib.metadata`（版本、License / License-Expression、License 文件头）；未从网络下载代码、权重或额外包
- **结论：** 代码依赖全部为宽松开源许可（Apache-2.0 / BSD-3-Clause / MIT），CUDA 运行时组件为 NVIDIA 专有许可（随 PyTorch wheel 分发、仅限按 NVIDIA EULA 使用）；**未使用任何预训练权重**；训练输出为 ETH3D（CC BY-NC-SA 4.0）的研究衍生结果，**仅限非商业研究**，再分发与商用保持 `BLOCKED`。R-003 仍为 `PARTIAL`，不因运行成功而 ADOPT。

## 1. 已安装组件清单（WSL dl_gpu 环境）

| 组件 | 版本 | 许可（已核实来源） | 用途 | 风险/义务 |
|---|---|---|---|---|
| gsplat | 1.5.3 | **Apache-2.0**（`gsplat-1.5.3.dist-info/licenses/LICENSE` 头部为 Apache License 2.0；CUDA 源码内附 GLM `copying.txt`，MIT） | 3DGS 光栅化与 CUDA 扩展（JIT 编译） | 保留版权与许可声明；不得用其名称背书 |
| torch | 2.5.1+cu121 | **BSD-3-Clause**（metadata License 字段 + OSI BSD 分类器） | 训练/自动微分 | 保留版权与免责声明 |
| triton | 3.1.0 | **MIT**（OSI MIT 分类器） | torch 依赖（本脚本未直接调用） | 保留声明 |
| numpy | 2.1.2 | **BSD-3-Clause**（metadata License 文本 + OSI BSD 分类器） | 数值计算 | 保留声明 |
| pillow (PIL) | 11.3.0 | **MIT-CMU**（`License-Expression: MIT-CMU`，LICENSE 文件为 PIL 版权声明） | 图像读写与缩放 | 保留声明 |
| ninja | 1.13.2 | **Apache-2.0**（`License-Expression: Apache-2.0`，`LICENSE_Apache_20`） | gsplat CUDA 扩展 JIT 编译构建工具 | 仅构建期使用 |
| setuptools | 80.9.0 | MIT（发行方公开许可；本地 metadata 未暴露许可字段，未从 dist-info 直接核实） | torch cpp_extension 构建辅助 | 仅构建期使用 |
| nvidia-cuda-runtime-cu12 | 12.1.105 | **NVIDIA Proprietary Software**（NVIDIA CUDA Toolkit EULA） | CUDA 运行时 | 仅按 NVIDIA EULA 使用；不得单独再分发 |
| nvidia-cudnn-cu12 | 9.1.0.70 | NVIDIA Proprietary Software（cuDNN SLA） | cuDNN（torch 依赖） | 同上 |
| nvidia-cublas-cu12 | 12.1.3.1 | NVIDIA Proprietary Software | cuBLAS | 同上 |
| nvidia-nccl-cu12 | 2.21.5 | NVIDIA Proprietary Software | 多卡通信（未使用） | 同上 |
| nvidia-cuda-nvrtc-cu12 | 12.1.105 | NVIDIA Proprietary Software | CUDA 运行时编译 | 同上 |
| nvidia-nvjitlink-cu12 | 12.9.86 | NVIDIA Proprietary（`LicenseRef-NVIDIA-Proprietary`） | JIT 链接 | 同上 |
| nvidia-cusparse-cu12 / cusolver-cu12 / curand-cu12 / cufft-cu12 / nvtx-cu12 | 12.1.x / 11.4.x / 10.3.x / 11.0.x | NVIDIA Proprietary Software | torch CUDA 依赖 | 同上 |
| lpips | 0.1.4 | **BSD**（dist-info LICENSE：Copyright (c) 2018 Richard Zhang, Phillip Isola, Alexei A. Efros, Eli Shechtman, Oliver Wang；OSI BSD 分类器） | LPIPS 感知距离评估（2026-12-17 新增，用于 G-001 pilot 与 R-003 validation-only 复算） | 保留版权与许可声明 |
| scipy | 1.15.3 | **BSD-3-Clause**（dist-info LICENSE：Copyright (c) 2001-2002 Enthought, Inc. 2003-2024, SciPy Developers） | lpips 依赖 | 保留声明 |
| torchvision | 0.20.1+cu121 | **BSD-3-Clause**（dist-info LICENSE） | LPIPS 的 AlexNet 骨干 | 保留声明 |
| AlexNet 预训练权重 `alexnet-owt-7be5be79.pth` | torchvision 0.20.1 权重（233 MB，缓存于本机 `~/.cache/torch/hub/checkpoints/`，未入仓库） | torchvision 模型库权重（BSD-3-Clause 代码库分发；仅用于 LPIPS 特征提取，不参与 R-003 训练） | LPIPS 特征骨干 | 不随仓库分发；仅本地评估使用 |

> 说明：NVIDIA 组件由 `torch==2.5.1+cu121` 的 Linux wheel 依赖自动安装，属于 NVIDIA CUDA Toolkit / cuDNN 许可体系；本地研究使用允许，**再分发或商用须另行遵循 NVIDIA 条款**。本任务未下载任何 NVIDIA SDK 或额外二进制。

## 2. 模型权重

- **未使用任何预训练权重 / checkpoint**：R-003 高斯参数由 `points3D.txt` 稀疏点与点 RGB 初始化，从零优化 3000 步。
- 本地也不存在 gsplat / Nerfstudio / Splatfacto 预训练模型；`model_weights` 门禁为 `NOT_APPLICABLE`。
- 2026-12-17 17:30 为 LPIPS 评估下载了 torchvision AlexNet 预训练权重 `alexnet-owt-7be5be79.pth`（233 MB，缓存于本机 `~/.cache/torch/hub/checkpoints/`，不入仓库）；它仅作为 LPIPS 感知距离的特征骨干用于 G-001 pilot 与 R-003 validation-only 复算，不参与 R-003 训练、不改变 R-003 训练权重的结论。

## 3. 数据与输出（与代码许可分离）

- **输入数据：** DS-ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅非商业研究（见 `LICENSE-GATES.json#DS-ETH3D`：`redistribution = BLOCKED`，`commercial_use = BLOCKED`）。
- **输出：** `gaussian.ply`、`best_checkpoint.pt`、预览图与指标均为该数据的衍生结果，仅限非商业研究；不得公开再分发原始/衍生资产或用于商业用途，除非另行完成许可审查。
- **R-001 结果不混用：** 高斯图像保真度（PSNR/SSIM）不是 Mesh 几何精度，也不与 R-001 fused 点云 F1 合并。

## 4. 门禁更新与剩余风险

- `05-datasets/LICENSE-GATES.json#R-003-3DGS` 更新为：`code = ALLOWED`（已核实版本与许可）、`model_weights = NOT_APPLICABLE`、`data = NOT_APPLICABLE`（数据许可在 DS-ETH3D 条目）、`derivatives = REQUIRES_REVIEW`、`redistribution = BLOCKED`、`commercial_use = BLOCKED`，`decision = ALLOWED_RESEARCH_ONLY`。
- 剩余风险：
  1. gsplat CUDA 扩展在运行时 JIT 编译，编译产物为本机二进制，不得随仓库分发；
  2. 若未来引入 Nerfstudio / Splatfacto 或其他依赖，需重新做同样粒度的审查；
  3. 若未来公开发布高斯资产或预览，需要按 ETH3D CC BY-NC-SA 4.0 与 NVIDIA 条款再次审查（保持 `REQUIRES_REVIEW` / `BLOCKED`）。
- R-003 仍保持 `PARTIAL`：held-out 已评一次，不重复评估；后续配置只在 train/validation 调优，配置冻结后才可进行下一次 held-out 评估；Dev 场景运行依赖 BM-003 数据。
