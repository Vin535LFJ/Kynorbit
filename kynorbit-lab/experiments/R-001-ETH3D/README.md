# R-001 — ETH3D delivery_area

## 研究问题

使用 ETH3D delivery_area 的 44 张室内 DSLR 图像和相机标定，生成可浏览的稠密三维重建，并将点云与独立激光扫描真值比较。新视角画质不能代替几何精度。

## 必需输入

三个归档必须同时齐备：

1. delivery_area_dslr_undistorted.7z：44 张预去畸变 DSLR 图像。
2. delivery_area_dslr_calibration_undistorted.7z：COLMAP cameras.txt、images.txt（可能包含 points3D.txt）。
3. delivery_area_dslr_scan_eval.7z：独立评估激光扫描 PLY；多扫描场景提供 scan_alignment.mlp。

解压后目录布局应包含：

~~~text
delivery_area/
├── images/
│   └── dslr_images_undistorted/
├── dslr_calibration_undistorted/
│   ├── cameras.txt
│   ├── images.txt
│   └── points3D.txt
└── dslr_scan_eval/
    ├── scan_alignment.mlp
    ├── scan1.ply
    └── scan2.ply
~~~

扫描数量以实际归档为准，不假设固定为两个。单扫描没有 MLP 时可用单位变换；多扫描没有 MLP 时必须停止。

官方格式说明：undistorted images 使用 PINHOLE；原始畸变图像使用 THIN_PRISM_FISHEYE。images.txt 的四元数和位移是 world-to-camera pose。points3D.txt 是从图像三角化的辅助点，不是 ground truth。scan_eval 是几何评估参考；scan_alignment.mlp 将每个扫描从局部坐标系变换到全局坐标系。

## 许可与数据获取

用户于 2026-12-15 明确确认本轮仅用于符合 CC BY-NC-SA 4.0 的非商业实验和研究。此确认只覆盖本轮 ETH3D 实验，不代表商业使用授权。

~~~powershell
$DataRoot = "D:\KynorbitData\ETH3D\delivery_area"
New-Item -ItemType Directory -Force $DataRoot | Out-Null
python scripts/download_eth3d.py --output $DataRoot --accept-license

7z x "$DataRoot\delivery_area_dslr_undistorted.7z" "-o$DataRoot" -y
7z x "$DataRoot\delivery_area_dslr_calibration_undistorted.7z" "-o$DataRoot" -y
7z x "$DataRoot\delivery_area_dslr_scan_eval.7z" "-o$DataRoot" -y

python scripts/validate_r001_dataset.py --data-root $DataRoot
~~~

下载器会将每个归档的 URL、文件大小、SHA-256、下载时间写入 download_manifest.json。数据必须在 Git 仓库外。助手执行容器当前对 www.eth3d.net 的 DNS 解析失败，尚未下载数据；这不代表 ETH3D 官方服务器不可用。

## 重建流程

### A. 标定输入

保留原始 cameras.txt、images.txt 和 points3D.txt。脚本为 COLMAP 单独准备副本，修复图像相对路径映射；原始数据不修改。若 calibration 包未提供 points3D.txt，仅在副本中创建空的 COLMAP 第三个文件，不伪造稀疏点。

### B. Dense MVS

使用 COLMAP：
1. image_undistorter：根据提供的 PINHOLE 相机和图像位姿建立 undistorted workspace。
2. patch_match_stereo：估计每张参考图像的深度图。
3. stereo_fusion：融合深度图为 fused.ply。
4. 可选 poisson_mesher：将融合点云转为表面网格。

首轮 RTX 4060 8 GB profile 默认 max_image_size=1200、cache_size=4 GB、window_radius=4、window_step=2、num_samples=10、num_iterations=5，关闭 geometric consistency 以降低显存压力。质量对照可另开一轮，启用 geometric consistency 并提高分辨率；如果 OOM，降低分辨率或 source images 数量。

运行命令：

~~~powershell
$RunRoot = "D:\KynorbitRuns\R001"
python scripts/run_r001_mvs.py --data-root $DataRoot --output-root $RunRoot --run-poisson-mesher --run-evaluator
~~~

## 官方几何评估

使用 ETH3D/multi-view-evaluation 固定源码 commit 0daa4f4de036d47d37a6ba054c51fd66642ef896。Dockerfile 会从官方仓库取这个精确 commit 并构建，不把其源码复制进 Kynorbit。

评估输入：
- reconstruction_ply_path：COLMAP fused.ply。
- ground_truth_mlp_path：保留官方 scan_alignment.mlp 变换的 ground_truth_evaluation.mlp。
- tolerances：0.01, 0.02, 0.05, 0.1, 0.2, 0.5 米。

官方程序输出 Accuracy、Completeness 和 F1-scores。run_manifest.json 保存各容差数值及 2 cm headline F1。评估程序不替预测点云做 ICP/尺度对齐；预测点云应处在 ETH3D 标定定义的全局坐标系中。不要为了提高分数在评估后随意拟合变换。

## 验收与质量门槛

- 数据 preflight：44 张有效图像、44 条位姿、相机 ID 全匹配、PINHOLE 焦距有效、所有图像引用可解析、scan_eval PLY 有有效顶点载荷。
- Runtime：COLMAP 每一阶段返回 0，输出 fused.ply 非空，命令和日志可复现。
- Geometry：保存官方 evaluator 原始输出、Accuracy/Completeness/F1，各容差及 2 cm F1；多扫描必须保留 MLP 原变换。
- Visual：至少检查输入视角重投影和多个留出/新视角的真实预览，记录孔洞、漂浮点、重影、漂浮平面、遮挡边界和纹理/颜色问题。
- Performance：记录处理总耗时、单阶段耗时、峰值内存/显存、预览 FPS。
- Acceptance：只有真实几何结果和真实预览都存在，才可标记几何/视觉验收通过。

## 当前执行状态

- 用户已确认本轮非商业研究用途。
- 下载授权：CONFIRMED_NONCOMMERCIAL_SCOPE。
- 官方下载：NOT_DOWNLOADED（助手容器 DNS 阻断；用户工作站可尝试）。
- 真实数据 preflight：NOT_RUN。
- COLMAP：NOT_RUN。
- 官方几何评分：NOT_RUN。
- 视觉验收：NOT_RUN。
