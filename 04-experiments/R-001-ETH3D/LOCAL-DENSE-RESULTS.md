# R-001 本机 Dense MVS 与官方 Dense 几何评价结果（2026-12-16）

本文件只记录本机（Windows 11 + WSL2 Ubuntu 24.04 + RTX 4060 Laptop 8 GB）真实运行的结果，与
`SPARSE-BASELINE-RESULTS.md` 中 GitHub Actions CPU sparse baseline 分开记账。

证据目录（Git 工作树之外）：`D:\KynorbitHandoff\R001\`
（WSL：`/mnt/d/KynorbitHandoff/R001/`）

## 状态

- 本机环境盘点：DONE（`environment.txt`、`preflight_wsl.json`）
- 本机数据归档校验：PASS（两个归档 SHA-256 与任务单一致）
- 本机 GPU Dense MVS（PatchMatch Stereo + Stereo Fusion）：PASS
- Poisson meshing：PASS
- 固定视角预览渲染：PASS（Open3D 0.20.0 离屏）
- 官方 ETH3D dense 几何评价（fused.ply）：PASS
- 用户视觉验收：NOT_RUN（等待用户查看 `previews/` 与 `previews/verify/`）

## 环境（实测）

- GPU：NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB，驱动 617.71；WSL 内 `nvidia-smi` 可见。
- COLMAP 3.13.0（conda-forge，CUDA 12.6），`~/miniforge3/envs/colmap/bin/colmap`。
- Docker Engine 运行在 WSL 内（dockerd，非 Docker Desktop）。
- 原始数据：`D:\KynorbitData\ETH3D\extracted\delivery_area`，CC BY-NC-SA 4.0，仅非商业研究。

## Dense MVS

运行命令见 `D:\KynorbitHandoff\R001\wsl\run_mvs_wsl.sh`：使用 ETH3D 官方标定与位姿做
`image_undistorter`，随后 `patch_match_stereo`（`geom_consistency=true`、`gpu_index=0`、
`max_image_size=1200`、`cache_size=4`、`window_radius=4`、`window_step=2`、`num_samples=10`、
`num_iterations=5`）、`stereo_fusion`、`poisson_mesher`。

输出：`D:\KynorbitRuns\R001\dense-mvs-wsl\R-001_20261216T033635Z\workspace\dense\`

| 阶段 | 状态 | 耗时 (s) |
|---|---|---|
| image_undistorter | SUCCESS | 25.771 |
| patch_match_stereo | SUCCESS | 248.714 |
| stereo_fusion | SUCCESS | 19.079 |
| poisson_mesher | SUCCESS | 54.069 |

- 资源监控 102 个采样：峰值显存 535 MiB，GPU 利用率峰值 100%，最低可用内存 20,797 MB。
- `fused.ply`：919,083 点（带颜色），24,815,475 bytes。
- `meshed-poisson.ply`：1,650,952 顶点 / 3,242,615 三角面，73,523,359 bytes。
- 注意：`fused.ply` 含离群点（AABB 约 X[-55.8,17.4] Y[-10.9,38.0] Z[-8.0,1.4]），大于真实场景；
  `previews/fused_*.png` 的自动取景因此使主体偏小。同机位对照使用 `previews/verify/fused_samecam_*.png`。

## 官方 ETH3D Dense 几何评价

- Evaluator：ETH3D/multi-view-evaluation commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`，
  镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（镜像 ID `e4afde89c0b8`）。
- 镜像构建：第 1 次（mirrors.aliyun.com）在 apt 下载阶段停滞约 56 分钟后失败，日志保留为
  `wsl/build_wsl_attempt1_aliyun.log`；第 2 次改用 mirrors.tuna.tsinghua.edu.cn（实测约 9 MB/s）
  耗时 241 s 构建成功（`wsl/build_wsl.log`）。
- 运行：`wsl/run_eval_wsl.sh`，ground-truth MLP 保留原始 `scan_alignment.mlp` 两个 scan 的变换
  （未使用 identity 合并），对 `fused.ply` 评价，耗时约 2 分 8 秒，exit 0，stderr 为空。
- 结果文件：`official-evaluation/results.json`、`official-evaluation/evaluator_fused.stdout.log`。

| 容差 | Accuracy | Completeness | F1 (dense fused.ply) | 远端 sparse baseline F1（仅参考） |
|---|---|---|---|---|
| 0.01 m | 0.720744 | 0.143234 | 0.238976 | 0.00438226 |
| 0.02 m | 0.880080 | 0.353098 | 0.503990 | 0.0208218 |
| 0.05 m | 0.957304 | 0.617973 | 0.751091 | 0.102607 |
| 0.10 m | 0.977408 | 0.748087 | 0.847509 | 0.234048 |
| 0.20 m | 0.984670 | 0.855655 | 0.915640 | 0.427125 |
| 0.50 m | 0.989576 | 0.956957 | 0.972993 | 0.738638 |

- 官方输出 12 个点云（6 容差 × accuracy/completeness），合计约 2.16 GiB。
- 解读边界：accuracy 在 1 cm 容差为 0.72，说明重建表面存在约厘米级噪声；completeness 受拍摄覆盖限制，
  未拍摄区域天然缺失。该指标只评价 `fused.ply` 点云，不评价 Poisson mesh，也不等于视觉验收通过。

## 高分辨率复跑（2400 px，2026-12-16）

为验证 1200 px 分辨率是否拖累观感，在相同数据/位姿/参数（`geom_consistency=true`、radius 4、step 2、samples 10、iterations 5、cache 4 GB）下只把 `max_image_size` 从 1200 提到 2400（像素 4 倍），独立输出目录运行。

- 运行目录：`D:\KynorbitRuns\R001\dense-mvs-wsl-hi\R-001_20261216T060630Z\`
- 耗时：image_undistorter 25.458 s；patch_match_stereo 643.736 s；stereo_fusion 61.612 s；poisson_mesher 191.600 s；官方评价 195.987 s
- 资源：峰值显存 1979 MiB（1200 px 为 535 MiB），GPU 利用率峰值 99%，最低可用内存 17,363 MB；`patch_match_stereo.stderr.log` 含 2376 行 `cudacc.cc` 计时，确认 CUDA 路径
- 输出：`fused.ply` 3,327,898 点（89,853,481 bytes）；`meshed-poisson.ply` 4,759,528 顶点 / 9,432,050 三角面（213,048,970 bytes）
- 仅用于预览的离群点过滤：`previews/hi2400/fused_sor.ply`（统计离群点移除后 3,227,170 点，97.0%）；原始 `fused.ply` 未改动，官方指标基于原始点云

| 容差 | Accuracy 1200 → 2400 | Completeness 1200 → 2400 | F1 1200 → 2400 |
|---|---|---|---|
| 0.01 m | 0.720744 → 0.818564 | 0.143234 → 0.319291 | 0.238976 → 0.459391 |
| 0.02 m | 0.880080 → 0.925955 | 0.353098 → 0.524078 | 0.503990 → 0.669326 |
| 0.05 m | 0.957304 → 0.976621 | 0.617973 → 0.707651 | 0.751091 → 0.820659 |
| 0.10 m | 0.977408 → 0.988180 | 0.748087 → 0.809347 | 0.847509 → 0.889868 |
| 0.20 m | 0.984670 → 0.991564 | 0.855655 → 0.886998 | 0.915640 → 0.936371 |
| 0.50 m | 0.989576 → 0.993606 | 0.956957 → 0.970157 | 0.972993 → 0.981741 |

对照材料在 `D:\KynorbitHandoff\R001\previews\hi2400\`（`README.md`、`compare_hi_*.jpg` 同机位对比、单张渲染、`SHA256SUMS.txt`）。结论：仅提高分辨率即让 F1@1 cm 从 0.239 提升到 0.459、Completeness@1 cm 从 0.143 提升到 0.319，观感明显更锐利完整；剩余鼓包/孔洞来自 44 张照片的视角覆盖不足。

## 预览与视觉校验

- `previews/fused_*.png`、`previews/mesh_*.png`：6 个固定视角。
- `previews/verify/README.md`：输入素材、点云来源、判读方法说明。
- `previews/verify/source_contact_sheet.jpg`：44 张输入照片总览。
- `previews/verify/compare_perspective_overview.jpg`、`compare_top.jpg`：
  官方激光真值（scan1+scan2，按 scan_alignment.mlp 对齐后渲染）｜`fused.ply`｜Poisson mesh 同机位并排。

用户尚未给出 PASS / PARTIAL / FAIL；在用户查看前不得标记 VISUAL_VERIFIED 或 ACCEPTED。

## 公开资料（2026-12-16 用户授权公开，供专家讨论）

用户明确授权将 R-001 的原始数据、重建点云、官方评价输出和预览图公开上传到本仓库，用于与其他专家讨论。由于 GitHub 普通 Git 单文件上限 100 MB，资料分两处存放：

- **Git 内**：`04-experiments/R-001-ETH3D/artifacts/`（149 个文件，约 1.1 GB）：44 张原图、标定/位姿、`scan_alignment.mlp`、`dense-1200/` 与 `dense-2400/` 的 `fused.ply`/1200 mesh/日志/manifest/资源监控、`evaluation-1200/` 与 `evaluation-2400/` 的 `results.json`/stdout/accuracy 点云、`previews-1200/`、`previews-2400/`、`SHA256SUMS.txt`、`RELEASE-SHA256SUMS.txt`。索引见 `artifacts/README.md`，许可与署名见 `artifacts/NOTICE.md`。
- **GitHub Release `r001-artifacts-2026-12-16`**（>100 MB 的 18 个文件，约 5.5 GB）：两个官方 `.7z` 归档、`scan1.ply`/`scan2.ply`、`meshed-poisson-2400.ply`、`fused_sor-2400.ply`、1200/2400 各 6 个 `completeness-tol*.ply`。下载地址：<https://github.com/Vin535LFJ/Kynorbit/releases/tag/r001-artifacts-2026-12-16>。

原始数据（ETH3D `delivery_area`）许可为 CC BY-NC-SA 4.0，仅限非商业实验与研究；再分发保留署名并以相同许可共享。

## 已知限制

- 未进行位姿/尺度再优化，直接使用 ETH3D 官方标定与位姿。
- Poisson mesh 未单独做官方几何评价。
- 本机工作副本 `D:\KynorbitHandoff\R001\` 仍保留全部原始 handoff（含 2.16 GiB 评价点云与 2400 评价点云），与仓库/Release 内容一致。
