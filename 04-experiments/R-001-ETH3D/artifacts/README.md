# R-001 ETH3D `delivery_area` — 公开实验资料索引

本目录保存 R-001 的可直接进 Git 的资料（单文件均小于 100 MB）：44 张输入照片、相机标定、位姿、两次 dense 重建的 `fused.ply`、1200 px Poisson mesh、官方评价 accuracy 点云、全部报告/日志/manifest 和预览图。

超过 GitHub 普通 Git 单文件 100 MB 限制的大文件（原始归档、激光真值扫描、2400 px Poisson mesh、去离群点预览点云、全部 completeness 点云）放在同仓库的 GitHub Release：

- Release 页面：<https://github.com/Vin535LFJ/Kynorbit/releases/tag/r001-artifacts-2026-12-16>
- 下载前缀：`https://github.com/Vin535LFJ/Kynorbit/releases/download/r001-artifacts-2026-12-16/<文件名>`

## 目录结构

| 路径 | 内容 |
|---|---|
| `raw/images/` | ETH3D `delivery_area` 44 张 DSLR 去畸变原图（DSC_0675–DSC_0718，6208×4135） |
| `raw/calibration/` | 官方标定 `cameras.txt`（1 个 PINHOLE 相机）、`images.txt`（44 条位姿）、`points3D.txt` |
| `raw/scan_eval/` | 官方真值对齐变换 `scan_alignment.mlp`（scan1 / scan2 矩阵） |
| `raw/download_manifest.json`、`raw/sha256_check.txt` | 官方归档下载清单与本地 SHA-256 复验结果 |
| `dense-1200/` | 1200 px 运行：`fused.ply`（919,083 点）、`meshed-poisson.ply`（1,650,952 顶点 / 3,242,615 面）、`run_manifest.json`、`resource-monitor.csv`、`logs/` |
| `dense-2400/` | 2400 px 运行：`fused.ply`（3,327,898 点）、`run_manifest.json`、`resource-monitor.csv`、`logs/`（Poisson mesh 见 Release `meshed-poisson-2400.ply`） |
| `evaluation-1200/` | 1200 px 官方 dense 评价：`results.json`、原始 stdout、`ground_truth_evaluation.mlp`、6 个容差的 `accuracy.tolerance_*.ply` |
| `evaluation-2400/` | 2400 px 官方 dense 评价：`results.json`、原始 stdout/stderr、`ground_truth_evaluation.mlp`、`run_manifest.json`、6 个容差的 `accuracy.tolerance_*.ply` |
| `previews-1200/` | 1200 px 6 视角 `fused_*.png` / `mesh_*.png`、相机参数 meta；`verify/` 为素材对照（原图总览、对齐后的激光真值渲染、三栏对比、相机覆盖统计、`README.md`） |
| `previews-2400/` | 2400 px 对照图 `compare_hi_*.jpg`、单视角渲染 `hi_*.png`、真值渲染 `gt_*.png`、`README.md` |
| `independent-sfm/` | 本机独立 CPU Sparse SfM（COLMAP 3.13.0，2026-12-16）：`colmap_manifest.json`、`alignment_check.json`、`reference_camera_centers.txt`、`aligned_model_text/`（44 条位姿 / 15,773 点）、`independent_sfm_aligned.ply`、`logs/`、`README.md` |
| `independent-dense-1200/` | Independent SfM-Dense 1200 px：`fused.ply`（930,779 点）、`meshed-poisson.ply`（1,695,077 顶点 / 3,330,103 面）、`run_manifest.json`、`resource-monitor.csv`、`logs/`、`evaluation/`（`results.json`、stdout、MLP）、`README.md` |
| `independent-dense-2400/` | Independent SfM-Dense 2400 px：`run_manifest.json`、`resource-monitor.csv`、`logs/`、`evaluation/`（`results.json`、stdout、MLP）、`README.md`；`fused.ply` / `meshed-poisson.ply` 约 306 MB 留在本机 handoff，未进 Git |
| `previews-indep-1200/` | Independent 1200 px 同机位对照 `compare_indep_1200_*.jpg` 与 8 张单视角 PNG |
| `previews-indep-2400/` | Independent 2400 px 同机位对照 `compare_indep_2400_*.jpg` 与 8 张单视角 PNG |
| `SHA256SUMS.txt` | 本目录全部文件的 SHA-256（Release 资产校验值见 `RELEASE-SHA256SUMS.txt`） |

## Release 资产（>100 MB）

| 资产 | 大小（约） | 说明 |
|---|---|---|
| `delivery_area_dslr_undistorted.7z` | 456 MB | ETH3D 官方原始归档（图像 + 标定），SHA-256 `9acf5efe…58f3` |
| `delivery_area_dslr_scan_eval.7z` | 117 MB | ETH3D 官方原始归档（激光真值扫描 + 对齐），SHA-256 `8e07f7a7…d5d2` |
| `scan1.ply` | 107 MB | 激光真值 scan1（9,312,881 点，无颜色） |
| `scan2.ply` | 178 MB | 激光真值 scan2（15,585,634 点，无颜色） |
| `meshed-poisson-2400.ply` | 203 MB | 2400 px 运行的 Poisson mesh（4,759,528 顶点 / 9,432,050 三角面） |
| `fused_sor-2400.ply` | 157 MB | 2400 px `fused.ply` 经统计离群点移除后的预览用点云（3,227,170 点） |
| `completeness-1200-tol{0.01,0.02,0.05,0.1,0.2,0.5}.ply` | 每个 356 MB | 1200 px 官方评价 completeness 点云（6 个） |
| `completeness-2400-tol{0.01,0.02,0.05,0.1,0.2,0.5}.ply` | 每个 356 MB | 2400 px 官方评价 completeness 点云（6 个） |

下载示例：

```bash
BASE=https://github.com/Vin535LFJ/Kynorbit/releases/download/r001-artifacts-2026-12-16
curl -L -O $BASE/scan1.ply
curl -L -O $BASE/completeness-2400-tol0.02.ply
```

## 关键结果（官方 ETH3D evaluator，commit `0daa4f4`）

| 容差 | Accuracy 1200 → 2400 | Completeness 1200 → 2400 | F1 1200 → 2400 |
|---|---|---|---|
| 0.01 m | 0.720744 → 0.818564 | 0.143234 → 0.319291 | 0.238976 → 0.459391 |
| 0.02 m | 0.880080 → 0.925955 | 0.353098 → 0.524078 | 0.503990 → 0.669326 |
| 0.05 m | 0.957304 → 0.976621 | 0.617973 → 0.707651 | 0.751091 → 0.820659 |
| 0.10 m | 0.977408 → 0.988180 | 0.748087 → 0.809347 | 0.847509 → 0.889868 |
| 0.20 m | 0.984670 → 0.991564 | 0.855655 → 0.886998 | 0.915640 → 0.936371 |
| 0.50 m | 0.989576 → 0.993606 | 0.956957 → 0.970157 | 0.972993 → 0.981741 |

- 远端 CPU sparse baseline（GitHub Actions run 49524130651，COLMAP 3.7）F1：0.00438226 / 0.0208218 / 0.102607 / 0.234048 / 0.427125 / 0.738638。
- 本机 Independent Sparse SfM（2026-12-16，COLMAP 3.13.0 CPU）：44/44 注册，15,773 点，对齐 mean 3.877 mm / median 3.522 mm（`independent-sfm/`）。
- Independent SfM-Dense 1200 px（`independent-dense-1200/`）F1：0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127。
- Independent SfM-Dense 2400 px（`independent-dense-2400/`）F1：0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631。
- 四次 Dense 运行（Known-Pose 1200/2400、Independent 1200/2400）互相独立，只能引用各自运行的数值；详细对照、诊断与限制见 `../G0-CLOSEOUT-REPORT.md`。
- 两次运行只差 `max_image_size`（1200 vs 2400）；其余参数一致：COLMAP 3.13.0 CUDA、PatchMatch Stereo（`geom_consistency=true`、window_radius 4、window_step 2、num_samples 10、num_iterations 5、cache 4 GB）+ Stereo Fusion + Poisson mesher（默认 depth 13）。
- 详细说明：`../LOCAL-DENSE-RESULTS.md`。

## 如何复现评价

```bash
docker run --rm \
  --mount type=bind,source=<delivery_area_dir>,target=/data,readonly \
  --mount type=bind,source=<dir_with_fused.ply_and_mlp>,target=/out \
  kynorbit/eth3d-multiview-evaluation:r001-0daa4f4 \
  --reconstruction_ply_path /out/fused.ply \
  --ground_truth_mlp_path /out/ground_truth_evaluation.mlp \
  --tolerances 0.01,0.02,0.05,0.1,0.2,0.5
```

`ground_truth_evaluation.mlp` 指向 `/data/dslr_scan_eval/scan1.ply` 与 `scan2.ply`，保留原始 `scan_alignment.mlp` 的矩阵（未使用 identity 合并）。

## 许可与引用

ETH3D 数据（`delivery_area` 场景，含原图、标定、激光真值）采用 **CC BY-NC-SA 4.0**，仅限非商业实验与研究；再分发需署名并以相同许可共享。详见 `NOTICE.md`。由这些数据派生的重建点云、网格、评价点云同样按 CC BY-NC-SA 4.0 共享。
