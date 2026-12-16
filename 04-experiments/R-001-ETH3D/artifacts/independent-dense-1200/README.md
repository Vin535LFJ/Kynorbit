# R-001 Independent SfM-Dense 1200 px（2026-12-16）

本目录保存 **Independent SfM → Dense** 路线的 1200 px 运行证据：输入是 `../independent-sfm/aligned_model_text/`（独立 CPU SfM 输出、由 `model_aligner` 对齐到 ETH3D 参考相机坐标系），不是 ETH3D 官方位姿。它与 `../dense-1200/`、`../dense-2400/` 的 Known-Pose Dense 分开记账，指标不得混用。

## 运行信息

- 运行目录（Git 外）：`D:\KynorbitRuns\R001\independent-sfm-dense-1200\R-001_20261216T120247Z\`
- 命令（WSL，当前 Runner）：

```bash
python3 kynorbit-lab/scripts/run_r001_mvs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output-root /mnt/d/KynorbitRuns/R001/independent-sfm-dense-1200 \
  --download-manifest /mnt/d/KynorbitData/ETH3D/archives/download_manifest.json \
  --colmap-exe /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --geom-consistency \
  --input-model /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_model_text \
  --input-model-aligned-to-reference \
  --run-poisson-mesher --run-evaluator \
  --alignment-file /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval/scan_alignment.mlp
```

- Manifest 关键字段：`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`；`input_model.kind = USER_SUPPLIED_COLMAP_TEXT_MODEL`；`declared_aligned_to_eth3d_reference = true`；`patch_match_stereo.geom_consistency = true`；`stereo_fusion.input_type = geometric`。
- 输入模型文件哈希（manifest 记录）：`cameras.txt` `c29f3106…8822f`、`images.txt` `cd94fbcc…092d`、`points3D.txt` `e7b8ae83…34fb`；44/44 图像按名称唯一匹配并 hardlink。
- 环境：WSL2 Ubuntu 24.04，RTX 4060 Laptop 8 GB（8188 MiB，驱动 617.71），COLMAP 3.13.0 CUDA，Python 3.12.3；资源监控 `resource-monitor.csv`（116 采样，3 s 间隔）。

## 结果

| 阶段 | 状态 | 耗时 (s) |
|---|---|---:|
| image_undistorter | SUCCESS | 25.335 |
| patch_match_stereo | SUCCESS | 245.762 |
| stereo_fusion | SUCCESS | 19.097 |
| poisson_mesher | SUCCESS | 57.959 |
| build_eth3d_evaluator（Runner 内 `--run-evaluator` 第一步） | FAILED（环境网络，见下） | 33.457 |
| 官方 evaluator（用已构建固定镜像单独执行） | SUCCESS，exit 0 | 约 2 分 54 秒（含 MLP 准备） |

- 资源：峰值显存 511 MiB，GPU 利用率峰值 97%，最低可用内存 20,733 MB。
- 输出：`fused.ply` 930,779 点（25,131,267 bytes）；`meshed-poisson.ply` 1,695,077 顶点 / 3,330,103 三角面（75,499,130 bytes）。
- **Runner 内 evaluator 构建失败原因**：`build_eth3d_evaluator` 执行 `docker build` 时访问 `registry-1.docker.io` 获取 `ubuntu:22.04` 元数据超时（`logs/build_eth3d_evaluator.stderr.log`），exit 1，因此 `run_manifest.json` 的最终 `status` 为 `FAILED`。失败发生在全部重建步骤成功之后，只影响 Runner 内嵌评价步骤。
- **实际评价方式**：使用本机已构建的固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（image ID `e4afde89c0b8`，与 Known-Pose 1200/2400 评价同一镜像、同一 commit `0daa4f4`），按与 Runner 相同的参数对本次 `fused.ply` 单独运行官方 evaluator；原始 stdout/stderr、MLP 和完整命令见 `evaluation/`。未修改任何代码。

## 官方 ETH3D 几何评价（仅 `fused.ply` 点云）

| 容差 | Accuracy | Completeness | F1（Independent 1200） | Known-Pose 1200 F1（对照，来自 `../evaluation-1200/`） |
|---:|---:|---:|---:|---:|
| 0.01 m | 0.652592 | 0.148403 | 0.241815 | 0.238976 |
| 0.02 m | 0.859665 | 0.366824 | 0.514225 | 0.503990 |
| 0.05 m | 0.956274 | 0.622613 | 0.754188 | 0.751091 |
| 0.10 m | 0.977358 | 0.753029 | 0.850652 | 0.847509 |
| 0.20 m | 0.984372 | 0.856200 | 0.915823 | 0.915640 |
| 0.50 m | 0.989313 | 0.955528 | 0.972127 | 0.972993 |

- 该表只评价 `fused.ply`，不评价 Poisson mesh；Mesh 的独立诊断见 `../G0-CLOSEOUT-REPORT.md`。
- 12 个官方 accuracy/completeness 输出点云（约 2.2 GiB）保留在本机运行目录 `evaluation/`，不进入 Git。
- 结果文件：`evaluation/results.json`、`evaluation/evaluator_fused.stdout.log`、`evaluation/eval_separate.console.log`。

## 文件

- `run_manifest.json`、`environment.json`、`prepared_image_map.json`、`resource-monitor.csv`。
- `logs/`：image_undistorter / patch_match_stereo / stereo_fusion / poisson_mesher 的 stdout+stderr 日志，以及失败的 `build_eth3d_evaluator` 日志。
- `fused.ply`、`meshed-poisson.ply`：本次运行的点云与 Poisson mesh。
- `evaluation/`：官方评价结果、原始输出、MLP 与单独评价的控制台日志。
- 同机位对照图见 `../previews-indep-1200/`。
