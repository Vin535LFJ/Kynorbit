# R-001 Independent SfM-Dense 2400 px（2026-12-16）

本目录保存 **Independent SfM → Dense** 路线的 2400 px 对照运行证据：输入同样是 `../independent-sfm/aligned_model_text/`（独立 CPU SfM + `model_aligner` 对齐模型），与 `../dense-2400/`（Known-Pose 2400）分开记账。1200 px 主运行见 `../independent-dense-1200/`。

## 运行信息

- 运行目录（Git 外）：`D:\KynorbitRuns\R001\independent-sfm-dense-2400\R-001_20261216T121257Z\`
- 命令（WSL，当前 Runner；未传 `--run-evaluator`，原因见下）：

```bash
python3 kynorbit-lab/scripts/run_r001_mvs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output-root /mnt/d/KynorbitRuns/R001/independent-sfm-dense-2400 \
  --download-manifest /mnt/d/KynorbitData/ETH3D/archives/download_manifest.json \
  --colmap-exe /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --gpu-index 0 --max-image-size 2400 --cache-size-gb 4 --geom-consistency \
  --input-model /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_model_text \
  --input-model-aligned-to-reference \
  --run-poisson-mesher \
  --alignment-file /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval/scan_alignment.mlp
```

- Manifest 关键字段：`status = RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN`；`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`；`input_model.kind = USER_SUPPLIED_COLMAP_TEXT_MODEL`；`declared_aligned_to_eth3d_reference = true`；`geom_consistency = true`；`stereo_fusion.input_type = geometric`；输入模型文件哈希与 1200 px 运行一致（`cameras.txt c29f3106…8822f`、`images.txt cd94fbcc…092d`、`points3D.txt e7b8ae83…34fb`）。
- 环境：WSL2 Ubuntu 24.04，RTX 4060 Laptop 8 GB（8188 MiB，驱动 617.71），COLMAP 3.13.0 CUDA，Python 3.12.3；资源监控 `resource-monitor.csv`（270 采样，3 s 间隔）。

## 结果

| 阶段 | 状态 | 耗时 (s) |
|---|---|---:|
| image_undistorter | SUCCESS | 29.358 |
| patch_match_stereo | SUCCESS | 638.834 |
| stereo_fusion | SUCCESS | 63.275 |
| poisson_mesher | SUCCESS | 148.099 |
| 官方 evaluator（固定镜像单独执行） | SUCCESS，exit 0 | 约 3 分 01 秒（含 MLP 准备） |

- 总墙钟（重建）：2026-12-16T12:12:57Z → 12:27:42Z（14 分 45 秒）。
- 资源：峰值显存 1979 MiB，GPU 利用率峰值 100%，最低可用内存 17,725 MB。
- 输出：`fused.ply` 3,368,012 点（90,936,559 bytes）；`meshed-poisson.ply` 4,820,312 顶点 / 9,554,102 三角面（215,790,582 bytes）。大文件留在本机运行目录，未提交 Git。
- 未传 `--run-evaluator` 的原因：1200 px 运行中 Runner 内嵌 `docker build` 因无法访问 `registry-1.docker.io` 元数据超时失败（环境限制，详见 `../independent-dense-1200/README.md`）；2400 px 沿用同一固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（image ID `e4afde89c0b8`，commit `0daa4f4`）单独执行官方评价，命令与参数同 1200 px。

## 官方 ETH3D 几何评价（仅 `fused.ply` 点云）

| 容差 | Accuracy | Completeness | F1（Independent 2400） | Known-Pose 2400 F1（对照，来自 `../evaluation-2400/`） |
|---:|---:|---:|---:|---:|
| 0.01 m | 0.737469 | 0.325007 | 0.451177 | 0.459391 |
| 0.02 m | 0.902762 | 0.532252 | 0.669676 | 0.669326 |
| 0.05 m | 0.974872 | 0.715026 | 0.824972 | 0.820659 |
| 0.10 m | 0.988198 | 0.811803 | 0.891357 | 0.889868 |
| 0.20 m | 0.991554 | 0.889921 | 0.937993 | 0.936371 |
| 0.50 m | 0.993638 | 0.971866 | 0.982631 | 0.981741 |

- 与 Known-Pose 2400 相比：F1 在 2–50 cm 略高（+0.0004 ～ +0.0043），1 cm 低 0.0082（Accuracy 0.737 vs 0.819，Completeness 0.325 vs 0.319）；整体仍高度一致。两者是两次独立运行，不得互相替代引用。
- 结果文件：`evaluation/results.json`、`evaluation/evaluator_fused.stdout.log`、`evaluation/eval_separate.console.log`；12 个 accuracy/completeness 输出点云保留在本机运行目录 `evaluation/`。

## 文件

- `run_manifest.json`、`environment.json`、`prepared_image_map.json`、`resource-monitor.csv`。
- `logs/`：各阶段 stdout+stderr 日志与 `eval_separate.console.log`。
- `evaluation/`：官方评价结果、原始输出、MLP 与单独评价日志。
- 同机位对照图见 `../previews-indep-2400/`。
