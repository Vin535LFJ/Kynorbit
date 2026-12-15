# R-001 — CPU Sparse SfM 与官方几何评价结果

## 执行状态

**真实运行成功，但仅完成 sparse baseline。**

- 真实数据获取与预检：GitHub Actions run #49511152511
  - https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511
- 独立 COLMAP CPU sparse SfM 与官方 evaluator：GitHub Actions run #49507263272
  - https://github.com/Vin535LFJ/Kynorbit/actions/runs/49507263272
- 证据包：r001-data-preflight-colmap-reports.zip（GitHub Actions artifact，不含原始数据）

## 数据证据

- 图像归档：delivery_area_dslr_undistorted.7z
  - 478,076,254 bytes
  - SHA-256: 9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3
- 扫描归档：delivery_area_dslr_scan_eval.7z
  - 122,553,428 bytes
  - SHA-256: 8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2
- 图像包内包含 dslr_calibration_undistorted/cameras.txt、images.txt 和 points3D.txt；独立 calibration archive 不需要下载，候选 URL 返回 404。
- 真实数据 preflight：
  - images: 44/44，482,635,990 bytes，文件签名有效
  - camera: 1 × PINHOLE，6208 × 4135
  - image pose rows: 44/44
  - image-name mapping: 44/44
  - scan_eval: scan1.ply + scan2.ply
  - scan vertices: 15,585,634 + 9,312,881 = 24,898,515
  - scan_alignment.mlp 为两份扫描提供官方坐标变换

原始数据只存在于临时 GitHub runner，不在 Git 历史，也没有复制到用户电脑。

## CPU COLMAP sparse SfM

独立运行参数：

- COLMAP CPU SIFT，max image size 1600，max features 8192，4 threads
- Exhaustive Matcher，CPU，4 threads
- Mapper，保持提供的焦距/主点先验，不做 focal/principal point refinement
- Model Aligner 使用 44 组官方图像相机中心，成功完成坐标对齐

阶段耗时：

| 阶段 | 耗时 |
|---|---:|
| SIFT feature extraction | 32.69 s |
| Exhaustive matching | 83.93 s |
| Mapper | 21.49 s |
| 独立 SfM image registration | 44 / 44 |
| Model alignment mean error | 0.003857 |
| Model alignment median error | 0.003495 |

独立 SfM 的稀疏点云文件为 236,624 bytes。provided calibration sparse cloud 为 479,849 bytes。两者都是 sparse clouds，并不是完整表面模型或最终场景资产。

## ETH3D 官方 Accuracy / Completeness / F1

官方评估同时使用 scan1.ply 与 scan2.ply，并应用原始 scan_alignment.mlp 变换。下表为官方 evaluator 输出的 F1。

| 容差 | 提供的标定稀疏点云 | 独立 COLMAP SfM 稀疏点云 |
|---|---:|---:|
| 1 cm | 0.0087 | 0.0043 |
| 2 cm | 0.0401 | 0.0206 |
| 5 cm | 0.1809 | 0.1022 |
| 10 cm | 0.3777 | 0.2335 |
| 20 cm | 0.6014 | 0.4267 |
| 50 cm | 0.8511 | 0.7380 |

### 结论

1. 端到端 CPU sparse SfM 可以稳定运行，44 张图像全部注册；这验证了最小静态重建路线的可执行性。
2. 在所有容差下，independent SfM sparse F1 低于 provided calibration sparse baseline。2 cm F1 为 0.0206，说明稀疏几何覆盖远未达到完整表面重建要求。
3. 提供的 points3D.txt / provided sparse PLY 是数据集附带的参考稀疏模型，不应记为 Kynorbit 算法成果。
4. 这不是 R-001 最终验收。下一步必须运行 PatchMatch Stereo + Stereo Fusion 的 dense MVS，并再次使用同一官方 evaluator；之后还需要可查看的新视角/表面预览和人工视觉检查。
5. 尚未生成通过视觉验收的完整 Mesh / 3DGS 场景，未测场景漫游 FPS，也未在用户本地 GPU 上运行 dense MVS。

## 可复现源代码

- kynorbit-lab/scripts/validate_r001_dataset.py
- kynorbit-lab/scripts/run_colmap_sparse.py
- kynorbit-lab/scripts/prepare_r001_ground_truth_mlp.py
- kynorbit-lab/scripts/run_r001_mvs.py
- kynorbit-lab/experiments/R-001-ETH3D/evaluator/Dockerfile

## P3 拆分结论

**暂不创建独立 kynorbit-recon。**

目前已有真实数据与 CPU sparse/evaluator 证据，但质量指标显示 sparse cloud 不足以代表实景表面。等 dense MVS 官方几何评价通过预设阈值，并有真实预览和视觉验收记录后，再决定是否拆分。
