# R-001 — ETH3D delivery_area

## 研究问题

从一组已标定的室内多视角图像构建可浏览的 3D 场景，并将重建几何与独立激光扫描评估点云比较。新视角画质不能替代几何评价。

## 数据输入与归档辨析

运行前必须具备以下三部分内容：

1. Undistorted DSLR images：44 张预去畸变图像，官方页面列出的单场景包为 delivery_area_dslr_undistorted.7z（约 0.5 GB）。
2. COLMAP calibration：cameras.txt 与 images.txt；points3D.txt 如有则仅作为图像三角化辅助点，不是 ground truth。标定可能位于独立 dslr_calibration_undistorted 归档/目录中；下载器会探测候选官方端点，并在解压后强制验证实际文件。
3. Scan_eval：独立激光扫描评估点云，官方页面列出的单场景包为 delivery_area_dslr_scan_eval.7z（约 0.1 GB）。

官方数据页当前列出图像包和 scan_eval 包。ETH3D 格式文档规定 calibration 的 COLMAP 文件格式，但不应仅凭网页表格推断标定文件一定嵌在图像包内。PoMVG 数据加载器文档记录了分离的 calibration archive 布局；NVIDIA 的 ETH3D 预处理脚本则使用 multi_view_training_dslr_undistorted.7z 全训练集归档获取图像与标定。Kynorbit 的获取流程因此先下载最小单场景包，再探测可选标定归档，并在解压后检查目录结构；若实际标定缺失，实验必须停在 preflight，不得继续重建。

官方来源：
- https://www.eth3d.net/datasets
- https://www.eth3d.net/documentation
- 标定目录参考：https://posdk.readthedocs.io/en/latest/coords_and_poses/datasets/eth3d.html

## 预期目录结构

~~~text
delivery_area/
├── images/
│   └── dslr_images_undistorted/
│       └── *.JPG
├── dslr_calibration_undistorted/
│   ├── cameras.txt
│   ├── images.txt
│   └── points3D.txt
└── ...scan_eval.../
    ├── scan_alignment.mlp
    └── *.ply
~~~

## 获取与许可

用户已于 2026-12-15 明确确认本次仅用于非商业实验。ETH3D 数据使用 CC BY-NC-SA 4.0；任何用途转为商业时必须停止使用并重新进行许可审查。

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

下载器把两个官方页面列出的归档列为必需，并探测候选的独立 calibration archive（若服务器可用则下载）。原始归档和解压数据必须位于 Git 工作树之外。下载完成后使用 7-Zip 解压所有归档到同一个 delivery_area 场景根目录。

## 数据 preflight

~~~powershell
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\delivery_area
~~~

检查必须通过：44 张图像签名有效、44 条 COLMAP 图像位姿记录、PINHOLE 内参有效、所有相机 ID 和图像引用能匹配、至少一个有效 scan_eval PLY。只有真实数据运行该程序并得到报告后，才能标记 DATA_PREFLIGHT_VERIFIED。

## 重建阶段

1. 记录所有归档 SHA-256、文件长度、下载 URL、获取时间和解压清单。
2. 保留原始 calibration 副本，不覆盖输入。
3. 导出并记录提供的相机/位姿和三角化辅助点，标为 PROVIDED_CALIBRATION，不得声称它是 Kynorbit 的重建结果。
4. 使用 COLMAP CPU sparse pipeline 单独运行 feature extraction、matching 和 mapping；明确标记为 INDEPENDENT_SFM。
5. 如有 GPU 和显存余量，再做 dense MVS；不要将 CPU sparse 结果冒充 dense reconstruction。
6. 用 scan_alignment.mlp 中的变换合并多扫描参考点云；完成坐标对齐后再计算几何指标。
7. 生成真实的稀疏点云诊断图和新视角渲染；诊断图不代表 VISUAL_VERIFIED。
8. 记录命令、软件版本、Commit、耗时、内存/显存、点数、失败原因和所有输出 SHA-256。

## 当前状态

R-001 的下载、解压、真实数据 preflight、COLMAP 运行、几何比较、渲染及视觉验收均须由本次 GitHub Actions 实验运行结果决定；不以模拟测试替代真实结果。
