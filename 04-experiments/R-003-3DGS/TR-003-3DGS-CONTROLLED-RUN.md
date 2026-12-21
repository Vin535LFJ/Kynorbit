# TR-003 — R-003 3DGS 受控运行报告（delivery_area，2026-12-17）

- **实验：** R-003（3D Gaussian Splatting / gsplat）
- **任务：** TR-003（许可门禁、split 冻结与受控运行）
- **状态：** PARTIAL — delivery_area 受控运行已完成并评估 held-out 一次；Dev 场景（office/courtyard）运行依赖 BM-003 数据获取；ADOPT/DEFER/REJECT 决策未定
- **视觉验收：** PENDING（由用户完成）

## 1. 问题

在官方 COLMAP 相机与稀疏点初始化下，固定高斯数量（无 densification）的 3DGS 基线在冻结的 held-out 视角上能达到什么图像保真度、训练耗时、显存与渲染 FPS？高斯图像保真度与 Mesh 几何精度分开记录，不混用 R-001 的 fused 点云 F1。

## 2. 输入与坐标契约

- **数据：** DS-ETH3D / delivery_area，经 Dataset Resolver 解析到 `D:/KynorbitData/ETH3D/extracted/delivery_area`（复用本机既有数据，未重新下载）。
- **相机与初始化：** 官方 `dslr_calibration_undistorted/{cameras.txt,images.txt,points3D.txt}`（PINHOLE，6208×4135），世界到相机 `x_cam = R(q)·x_world + t`（COLMAP 约定）。
- **Split：** `05-datasets/splits/eth3d-delivery-area-r003-v1.json`（冻结 36 train / 4 validation / 4 held-out，图像级不相交；held-out = DSC_0685 / DSC_0696 / DSC_0707 / DSC_0718）。训练与 checkpoint 选择只用 train/validation；held-out 仅在配置固定后评估一次。
- **归一化：** 以 44 个相机中心均值 `center` 与最大半径 `radius` 把世界缩放到单位球（`x_n = (x_w − center)/radius`，viewmat 同步变换 `V·T⁻¹`）；保留距离 `center` 不超过 `2.5·radius` 的 `points3D` 点（31,978 → 27,440）。

## 3. 环境（WSL Ubuntu，dl_gpu conda 环境）

| 组件 | 版本 |
|---|---|
| Python | 3.10.19 |
| PyTorch | 2.5.1+cu121（CUDA 12.1） |
| gsplat | 1.5.3（本地已安装，未下载代码/权重） |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB |

工具：`kynorbit-lab/scripts/run_r003_3dgs.py`（`kynorbit-r003-3dgs` 0.1.0，纯训练/评估脚本，不依赖 Nerfstudio）。输出目录在 Git 外：`D:/KynorbitRuns/R003/runs/`。

## 4. 本轮修复的渲染缺陷（真实运行发现）

首版脚本把 `log(scale)` 原值作为线性尺度、把未激活的 opacity 原值直接传给 `gsplat.rasterization`，导致所有高斯投影后 alpha 全为 0、渲染全黑，评估退化为常数底图（val PSNR 7.92 / SSIM 0.002，损失恒定 ~0.61）。经最小复现脚本定位（`op=2.0` 可渲染、`op=0.0` 全零）后修复为：

- `scales` 传入 `torch.exp(params["scales"])`（训练、评估、FPS 测量 4 处一致）；
- `opacities` 传入 `torch.sigmoid(params["opacities"])`（与导出 `gaussian.ply` 的激活一致）。

修复后同一 seed 的 300 步 smoke：val PSNR 17.96 / SSIM 0.666；随后执行 3000 步受控运行。修复前的那次运行目录已重命名为 `r003-delivery-area-v1-INVALID-zero-render`，不计入结果。

## 5. 受控运行 v1（冻结配置）

| 配置 | 值 |
|---|---|
| run_id | `r003-delivery-area-v1` |
| 高斯数量 | 27,440（固定，无 densification / pruning） |
| 初始化 | 位置 = 归一化 points3D；颜色 = 点 RGB（sigmoid 参数化）；quat = 单位四元数；初始尺度 = `0.8 × 平均最近邻距离`（0.0479，单位球） |
| 球谐 | 无（`sh_degree=None`，RGB 直接参数化） |
| 分辨率 | 800×533（由 6208×4135 等比缩放，K 同步缩放） |
| 迭代 | 3,000 步（每步 1 个训练视角，轮转 36 视角）；每 500 步在 validation 上评估 |
| 优化 | Adam；lr: means 1e-3 / scales 5e-3 / quats 1e-3 / opacities 5e-2 / colors 2.5e-2；loss = L1 + 0.2·(1 − SSIM) |
| checkpoint 选择 | validation 平均 PSNR 最高（选中 step 3000） |
| seed | 0 |

### 结果（单位：PSNR dB / SSIM）

| 组 | 视角数 | PSNR | SSIM |
|---|---:|---:|---:|
| train | 36 | 20.755 | 0.7037 |
| validation | 4 | 19.311 | 0.6966 |
| **held-out（只评一次）** | 4 | **18.363** | **0.6968** |

**LPIPS 复评（2026-12-17 17:30–17:35，工具安装后；配置与 checkpoint 未变）：** 使用已保存的 `best_checkpoint.pt` 重新渲染全部 44 个视角，PSNR/SSIM 与原受控运行完全一致（train 20.755 / 0.7037，validation 19.311 / 0.6966，held-out 18.363 / 0.6968），新增 LPIPS（AlexNet，整帧 800×533，RGB [-1,1]，越低越好）：**train 0.7114，validation 0.7272，held-out 0.7099**。数值偏高，与预览图“可辨认但严重模糊”的视觉判断一致。held-out 逐视角 LPIPS：DSC_0685 0.7835、DSC_0696 0.6993、DSC_0707 0.6939、DSC_0718 0.6629。证据：`artifacts/r003-delivery-area-v1/lpips-eval-all-splits.json`（含全部三组）与 `lpips-validation-only.json`（仅 train/validation）；脚本 `kynorbit-lab/scripts/r003_lpips_eval.py`。**复评披露：** held-out 首次评估于 15:32（PSNR/SSIM）；17:33 应用户明确要求，在冻结配置与 checkpoint 不变的前提下复评一次以补充 LPIPS 指标，两次评估之间没有任何调参或配置改动；此后不再重复评估 held-out，下一次 held-out 评估只属于新冻结配置。`run_r003_3dgs.py` 已集成 LPIPS，后续配置将在受控运行中直接记录 LPIPS（100 步 smoke 验证通过）。

held-out 逐视角：

| 视角 | PSNR | SSIM |
|---|---:|---:|
| DSC_0685.JPG | 17.675 | 0.5955 |
| DSC_0696.JPG | 18.766 | 0.7342 |
| DSC_0707.JPG | 18.737 | 0.7693 |
| DSC_0718.JPG | 18.273 | 0.6881 |

### 资源

| 指标 | 值 |
|---|---|
| 训练耗时（3000 步，含验证评估） | 34.3 s |
| 峰值显存（`torch.cuda.max_memory_allocated`） | 119.0 MiB |
| 渲染速度（validation 视角，800×533，50 帧平均） | 1,095 FPS |
| 高斯资产 `gaussian.ply` | 1,866,335 B，SHA-256 `3712b94944e719a6699cc6039432475703a5ed3406c79abea786dd8bc65718ec` |
| checkpoint `best_checkpoint.pt` | SHA-256 `0ae96e56962771fec3835c71c9b98b3af5bafe44eec1aaba944ed3647cd72334` |

### 视觉检查

已实际查看 held-out 并排对比图（左原图 / 右渲染，`artifacts/r003-delivery-area-v1/previews/`）：场景布局、货架、黄色箱体、白色拖车与地面可辨认，但整体严重模糊、细节丢失。原因：高斯数量固定、初始尺度偏大、仅 3000 步单视角轮转，无 densification 与更细的尺度收缩。该结果只能作为固定高斯基线，不构成高质量 3DGS 结论。

### 验证集调优记录（不触碰 held-out）

| 变体 | 初始尺度系数 | val PSNR | val SSIM | 说明 |
|---|---:|---:|---:|---|
| v1（冻结） | 0.8 | 19.311 | 0.6966 | held-out 已评一次 |
| tune-sf025 | 0.25 | 19.571 | 0.7065 | `--skip-heldout`，仅验证集；+0.26 dB，提升有限 |

为保持 held-out 只评一次，`tune-sf025` 未做 held-out 评估，也未晋升为正式配置。若后续引入 densification / 更高分辨率 / 更多步数，应以新配置在 validation 上定型后再评 held-out。

## 6. 限制

- 固定 27,440 个高斯，无 densification / pruning；无球谐（仅视角无关 RGB）。
- 受控运行当时（2026-12-17 15:32）环境未安装 lpips；17:30 安装 `lpips 0.1.4` + `torchvision 0.20.1` 后对已保存 checkpoint 做了 LPIPS 复评（train/validation/held-out 三组，配置未变，见 §5）；held-out 的复评是用户明确要求的第二次查看，已披露，此后不再重复评估。
- 单 seed（0）、单分辨率（800×533）；未做多 seed 方差。
- 高斯图像保真度不等于 Mesh 几何精度，不与 R-001 fused 点云 F1 合并。
- ETH3D 数据为 CC BY-NC-SA 4.0，仅限非商业研究；商用需另行处理。
- gsplat 许可审计：本地环境已安装 gsplat 1.5.3（未从网络下载代码/权重），但依赖许可逐项审计未完成，`LICENSE-GATES.json` 中 R-003-3DGS 保持 `REQUIRES_REVIEW`。

## 7. 决策与下一步

- 本轮结论：**基线可运行、可复现、指标真实，但质量弱**；不做 ADOPT/DEFER/REJECT 最终决策。
- 下一步（按依赖）：
  1. BM-003 office/courtyard 数据到位后，在同一脚本上选择 1 个 Dev 场景运行（TR-003 出口条件之一）；
  2. 在 validation 上评估 densification / 更高分辨率 / 更多迭代的配置，再对 held-out 评一次；
  3. ~~安装 LPIPS 评估依赖并记录~~（已完成：lpips 0.1.4 + torchvision 0.20.1；17:33 应用户要求用同一冻结配置复评 held-out 一次并新增 LPIPS 指标，见 §5）；
  4. 完成 gsplat / torch 依赖许可审计并更新 LICENSE-GATES。

## 8. 复现

```bash
# 在 WSL Ubuntu 的 dl_gpu 环境（PATH 含 conda env bin 与 CUDA）
python /mnt/e/Downloads/Kynorbit/kynorbit-lab/scripts/run_r003_3dgs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --split /mnt/e/Downloads/Kynorbit/05-datasets/splits/eth3d-delivery-area-r003-v1.json \
  --output-root /mnt/d/KynorbitRuns/R003/runs \
  --run-id r003-delivery-area-v1 \
  --max-width 800 --iterations 3000 --eval-every 500 --seed 0
```

证据文件：`04-experiments/R-003-3DGS/artifacts/r003-delivery-area-v1/{run_manifest.json,metrics.json,train.log,previews/}`；调优记录：`artifacts/r003-tune-sf025/`。

## 9. Post-run split-isolation correction (2026-12-21)

A code review found that the original v1 script used all 44 camera centers to calculate scene normalization, including the four held-out views. The corrected implementation now computes center/radius from the 36 `dev/train` cameras only and applies that transform to validation/held-out views.

A second leakage path was closed: the COLMAP `points3D.txt` sparse model may contain points triangulated from multiple split groups. The corrected loader now admits a point only when its complete COLMAP track contains training image IDs exclusively. Validation/held-out observations therefore cannot influence Gaussian initialization through those points.

The historical v1 metrics above describe the original run and are intentionally unchanged. They do **not** validate the corrected pipeline. The correction is covered by CPU unit tests; no GPU retraining or held-out evaluation was performed as part of this code fix. A future corrected run must use a new run_id and a new, unconsumed held-out split (or an explicitly authorized fresh evaluation set).
