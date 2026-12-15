# R-001 — ETH3D delivery_area：CPU Sparse SfM 与官方几何评价结果

## 验证结论

**独立 CPU COLMAP sparse SfM、参考相机坐标对齐、ETH3D 官方几何评价均已真实运行并通过流水线。** 当前完成的是稀疏重建基线，不是 Dense MVS / 完整场景资产，也没有取得用户的视觉验收。

- 端到端运行：[GitHub Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651) — PASS
- 证据包：[r001-cpu-sparse-execution-evidence，artifact 16869314846](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651/artifacts/16869314846)（约 40.9 MB）
- 执行 commit：`c668b1ad3f29406f1a69e3f44d35e5c0d6022aae`
- COLMAP：3.7，CPU-only hosted runner；未使用 GPU
- ETH3D evaluator：固定 commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`

## 输入与运行配置

ETH3D `delivery_area`，仅限用户确认的非商业实验和研究（CC BY-NC-SA 4.0）。

| 阶段 | 结果 |
|---|---:|
| 有效图像 | 44 / 44 |
| 相机 | 1 × PINHOLE，6208 × 4135 |
| 参考位姿 | 44 |
| 图像名匹配 | 44 / 44 |
| 特征提取 | 43.64 s |
| Exhaustive matching | 176.46 s |
| Mapper | 26.02 s |
| COLMAP 注册图像 | 44 / 44 |
| 独立 sparse points | 15,820 |
| aligned sparse PLY | 237,479 bytes |

阶段耗时来自 artifact 内的 `reports/colmap_manifest.json`。重投影误差没有被本次 runner 的正式 manifest 汇总为独立统计项，因此不填写推测值。

## 参考坐标对齐

使用 COLMAP 3.7 `model_aligner`，把独立 SfM 相机中心拟合到 ETH3D 提供的相机位姿参考坐标系。该参考用于确定场景坐标框架，不代表激光扫描的几何真值。

- 匹配参考相机：44 / 44
- 参数：`--robust_alignment_max_error 0.5`
- COLMAP 报告 mean alignment error：0.003798 m（3.798 mm）
- COLMAP 报告 median alignment error：0.003559 m（3.559 mm）
- manifest：`SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS`

## 独立 SfM 的 ETH3D 官方几何评价

以下是官方 evaluator 对 `independent_sfm_aligned.ply` 的真实输出，评价读取原始 `scan_alignment.mlp` 并加载 scan1 / scan2 两份扫描。

| 容差 | Completeness | Accuracy | F1 |
|---:|---:|---:|---:|
| 1 cm | 0.00219874 | 0.633409 | 0.00438226 |
| 2 cm | 0.0105507 | 0.785848 | 0.0208218 |
| 5 cm | 0.0543433 | 0.917110 | 0.102607 |
| 10 cm | 0.133298 | 0.958518 | 0.234048 |
| 20 cm | 0.273107 | 0.979531 | 0.427125 |
| 50 cm | 0.589067 | 0.990014 | 0.738638 |

这些指标是无量纲比例。稀疏模型在严格容差下的 completeness 和 F1 较低，符合当前模型仅约 1.58 万稀疏点、尚未进行 PatchMatch Stereo / Stereo Fusion 的阶段特征。不能把 50 cm 容差分数解读为厘米级精度，也不能将 sparse 分数当作完整表面验收。

### ETH3D 随包提供的稀疏模型参考分数（单独列示）

下表是 `provided_calibrated_sparse.ply` 的得分，不属于 Kynorbit 独立 SfM 的得分：

| 容差 | Completeness | Accuracy | F1 |
|---:|---:|---:|---:|
| 1 cm | 0.0044031 | 0.674444 | 0.00874908 |
| 2 cm | 0.0205966 | 0.787264 | 0.040143 |
| 5 cm | 0.100698 | 0.887375 | 0.180870 |
| 10 cm | 0.237038 | 0.928753 | 0.377683 |
| 20 cm | 0.439787 | 0.950630 | 0.601366 |
| 50 cm | 0.761394 | 0.964788 | 0.851108 |

## 视觉预览

本次独立 aligned sparse PLY 的初步技术预览已在本轮交付中提供。它只展示稀疏点分布和相机轨迹，不是 textured rendering、mesh 或 novel-view 结果，也不构成用户视觉验收。

## 下一阶段：本机 Dense MVS

GitHub hosted runner 没有 NVIDIA GPU，不能代替用户本地 RTX 4060 执行 PatchMatch Stereo。

- 本机执行单：[LOCAL-AI-HANDOFF.md](../../kynorbit-lab/experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md)
- 先实测本机 GPU / 驱动 / CUDA / COLMAP / Docker 和磁盘空间。
- 在 Git 工作树外运行 Dense MVS、Stereo Fusion，并视质量决定是否运行 Poisson mesher。
- 使用固定版本 ETH3D evaluator 评价 dense fused PLY，并生成固定视角 PNG。
- 用户查看预览前，不得标记 `VISUAL_VERIFIED` 或 `ACCEPTED`。

P3 独立 `kynorbit-recon` 继续延后：需要 dense 结果、几何对照、预览和复现步骤形成闭环后再拆分。
