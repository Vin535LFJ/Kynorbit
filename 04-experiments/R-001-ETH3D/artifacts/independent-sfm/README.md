# R-001 Independent SfM（本机 CPU COLMAP 3.13.0，2026-12-16）

本目录保存 R-001 G0 收口时在本机 WSL2 上独立运行的 CPU Sparse SfM 证据，用于 Independent SfM → Dense 路线。它不替代 `SPARSE-BASELINE-RESULTS.md` 记录的 GitHub Actions（COLMAP 3.7）稀疏基线，两者是不同环境、不同 COLMAP 版本的真实运行。

## 运行信息

- 运行目录（Git 外）：`D:\KynorbitRuns\R001\independent-sfm\`（WSL：`/mnt/d/KynorbitRuns/R001/independent-sfm/`）
- 命令：

```bash
python3 kynorbit-lab/scripts/run_colmap_sparse.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output /mnt/d/KynorbitRuns/R001/independent-sfm \
  --colmap /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --max-image-size 1600 --max-features 8192 --threads 4
```

- 环境：WSL2 Ubuntu 24.04，8 核 CPU，COLMAP 3.13.0（conda-forge，CUDA 构建但本次只用 CPU：`FeatureExtraction.use_gpu=0`、`FeatureMatching.use_gpu=0`），Python 3.12.3。
- 输入：ETH3D `delivery_area` 官方 44 张去畸变图像 + 官方相机内参初值；**不使用官方相机位姿作为 SfM 输入**；官方位姿只在 `model_aligner` 阶段作为参考相机中心（`ref_is_gps=0`）用于坐标系对齐。
- 许可：CC BY-NC-SA 4.0，仅非商业实验/研究。

## 结果

| 项目 | 结果 |
|---|---|
| manifest 状态 | `SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS` |
| 注册图像 | 44 / 44 |
| SIFT 特征 | 44 张共 232,418 个（最少 2,399，最多 9,608，均值 5,282） |
| 稀疏点 | 15,773（`aligned_model_text/points3D.txt` 行数；COLMAP 3.7 Actions 基线为 15,820） |
| feature_extractor | 63.47 s |
| exhaustive_matcher | 113.07 s |
| mapper | 62.61 s |
| model_aligner | 1.66 s（第一次尝试 `--alignment_max_error 0.5` 即成功，44/44 参考图像） |
| 对齐误差（COLMAP 报告） | mean 0.003877 m（3.877 mm），median 0.003522 m（3.522 mm） |
| 对齐误差（独立复核，`alignment_check.json`） | 44/44 按文件名匹配；相机中心误差 mean 3.877 mm / median 3.522 mm / p95 7.281 mm / max 8.999 mm；光轴旋转误差 mean 0.0277° / max 0.0490° |
| 总墙钟时间 | 约 4 分 04 秒（2026-12-16T11:57:58Z → 12:02:02Z） |

对齐只说明相机中心/姿态配准到 ETH3D 参考相机坐标系（mean 3.9 mm），不代表 SfM 点云是几何真值。

## 文件

- `colmap_manifest.json`：完整运行 manifest（命令、退出码、日志、阶段耗时、对齐尝试）。
- `alignment_check.json`：独立脚本对 `aligned_model_text/images.txt` 与官方 `images.txt` 的相机中心/旋转复核。
- `reference_camera_centers.txt`：交给 `model_aligner` 的 44 个参考相机中心。
- `aligned_model_text/`：由成功的 `aligned_models/threshold_0.5` 二进制模型经 `colmap model_converter --output_type TXT` 转换得到的文本模型（`cameras.txt` 1 个 PINHOLE、`images.txt` 44 条位姿、`points3D.txt` 15,773 点）；Dense Runner 的 `--input-model` 直接使用本目录。
- `independent_sfm_aligned.ply`：对齐后的稀疏点云 PLY（237 KB，未在本目录重复评估；Dense 评价见 `../independent-dense-1200/`）。
- `logs/`：特征提取、匹配、Mapper、对齐与导出日志。

SHA-256 见 `../SHA256SUMS.txt`。
