# R-001 高分辨率复跑（2400 px）对照材料

目的：验证 1200 px 低分辨率 + 保守参数是否拖累了观感。数据、相机位姿、融合/网格/评价流程完全相同，**只把 `max_image_size` 从 1200 提到 2400**（像素数 4 倍）。

## 运行信息（2026-12-16，WSL2 Ubuntu 24.04，RTX 4060 Laptop 8 GB，COLMAP 3.13.0 CUDA）

- 运行目录：`/mnt/d/KynorbitRuns/R001/dense-mvs-wsl-hi/R-001_20261216T060630Z`（Windows：`D:\KynorbitRuns\R001\dense-mvs-wsl-hi\R-001_20261216T060630Z`）
- manifest：`run_manifest.json`；资源监控：`resource-monitor.csv`（312 采样）
- 参数：`max_image_size=2400`，`geom_consistency=true`，`window_radius=4`，`window_step=2`，`num_samples=10`，`num_iterations=5`，`cache_size=4.0`，`gpu_index=0`
- 耗时：image_undistorter 25.458 s；patch_match_stereo 643.736 s；stereo_fusion 61.612 s；poisson_mesher 191.600 s；官方评价 195.987 s
- 资源：峰值显存 **1979 MiB**（1200 px 时为 535 MiB），GPU 利用率峰值 99%（312 个采样中 109 个 ≥50%，对应 PatchMatch 阶段），最低可用内存 17,363 MB
- 输出：`fused.ply` **3,327,898 点**（89,853,481 bytes）；`meshed-poisson.ply` **4,759,528 顶点 / 9,432,050 三角面**（213,048,970 bytes）
- 仅用于预览的离群点过滤：`fused_sor.ply`（统计离群点移除 nb_neighbors=20, std_ratio=2.0：3,327,898 → 3,227,170 点，97.0%）；**原始 `fused.ply` 未改动，官方指标基于原始点云**

## 官方 ETH3D dense 几何评价对比（同一 evaluator commit 0daa4f4、同一 scan_alignment.mlp）

| 容差 | Accuracy 1200 → 2400 | Completeness 1200 → 2400 | F1 1200 → 2400 |
|---|---|---|---|
| 0.01 m | 0.720744 → **0.818564** | 0.143234 → **0.319291** | 0.238976 → **0.459391** |
| 0.02 m | 0.880080 → **0.925955** | 0.353098 → **0.524078** | 0.503990 → **0.669326** |
| 0.05 m | 0.957304 → **0.976621** | 0.617973 → **0.707651** | 0.751091 → **0.820659** |
| 0.10 m | 0.977408 → **0.988180** | 0.748087 → **0.809347** | 0.847509 → **0.889868** |
| 0.20 m | 0.984670 → **0.991564** | 0.855655 → **0.886998** | 0.915640 → **0.936371** |
| 0.50 m | 0.989576 → **0.993606** | 0.956957 → **0.970157** | 0.972993 → **0.981741** |

结论：只提高分辨率，F1@1cm 从 0.239 提到 0.459（约 1.9 倍），Completeness@1cm 从 0.143 提到 0.319（约 2.2 倍），点云从 91.9 万增到 332.8 万。低分辨率确实是此前观感差的重要原因之一。

## 文件

- `compare_hi_perspective_overview.jpg`：GT 激光真值 ｜ 1200 px fused.ply ｜ 2400 px fused.ply（原始）｜ 2400 px Poisson mesh（同机位）
- `compare_hi_detail.jpg`：1200 px mesh 细节 ｜ 2400 px fused.ply 细节（SOR 清理后）｜ 2400 px mesh 细节
- `compare_hi_front.jpg`：正面三栏
- `compare_hi_top.jpg`：俯视四栏（GT ｜ 1200 fused ｜ 2400 fused clean ｜ 2400 mesh）
- `hi_fused_raw_*.png`、`hi_fused_clean_*.png`、`hi_mesh_*.png`、`gt_*.png`：1600×1000 单张渲染（视角与 1200 px 预览完全相同的相机参数，见 `../mesh_preview_meta.json`）
- `fused_sor.ply`：SOR 清理后的点云（仅预览用，164,585,937 bytes）

## 仍然存在的限制

- 2400 px 下仍能看到 Poisson mesh 的边缘鼓包和孔洞（未拍摄区域），这是 44 张照片覆盖不足，不是分辨率问题。
- 剩余观感问题：稀疏视角（真值采样点中位仅 4 个相机可见）、无纹理/反光表面、没有纹理贴图和渲染级后处理。
