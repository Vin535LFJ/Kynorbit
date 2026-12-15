# R-001 — ETH3D delivery_area

## 研究问题

使用已标定的室内多视角图像进行静态场景重建，并将输出几何与 ETH3D 独立激光扫描真值比较。视觉新视角质量、几何准确度、完整度与运行性能分别评估。

## 已验证的官方输入

本实验只需要两个官方归档：

1. delivery_area_dslr_undistorted.7z
   - 44 张 dslr_images_undistorted 图像。
   - 同一归档同时包含 dslr_calibration_undistorted/cameras.txt、images.txt 和 points3D.txt。
2. delivery_area_dslr_scan_eval.7z
   - dslr_scan_eval/scan_alignment.mlp。
   - 独立评估扫描 scan1.ply 和 scan2.ply。

这两个官方 URL 已从 GitHub 托管 Runner 实际下载并列出归档内容，确认上述目录结构。此前猜测的独立 calibration URL 返回 HTTP 404，已从下载清单移除。

官方下载页面：https://www.eth3d.net/datasets
格式文档：https://www.eth3d.net/documentation
许可：CC BY-NC-SA 4.0，仅用于符合该许可的非商业研究。本轮用途已由用户明确确认为非商业实验。

## 解压后预期布局

~~~text
delivery_area/
├── images/
│   └── dslr_images_undistorted/
│       ├── DSC_0675.JPG
│       └── ... (44 images)
├── dslr_calibration_undistorted/
│   ├── cameras.txt
│   ├── images.txt
│   └── points3D.txt
└── dslr_scan_eval/
    ├── scan_alignment.mlp
    ├── scan1.ply
    └── scan2.ply
~~~

points3D.txt 是从图像三角化出的稀疏辅助点，不是独立真值。scan_alignment.mlp 为 scan1 / scan2 提供坐标变换；计算几何指标前必须应用其 4×4 矩阵。

## 下载和预检

在 kynorbit-lab/ 目录下执行，数据保存到 Git 工作树之外：

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\archives --accept-license
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_undistorted.7z -oD:\KynorbitData\ETH3D\extracted -y
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_scan_eval.7z -oD:\KynorbitData\ETH3D\extracted -y
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\extracted\delivery_area
~~~

预检必须通过：44 张有效 JPEG；COLMAP 标定模型为 PINHOLE；44 条图像位姿记录有效并引用已存在图像；scan_alignment.mlp XML 可解析；每个 MLMesh 有 16 个有限矩阵元素且 PLY 文件存在；scan1 和 scan2 PLY 具有有效头部和顶点数据。

预检通过仅代表真实输入结构已验证，不表示 COLMAP 已运行。

## 重建阶段

1. 保存原始下载 manifest、SHA-256 与运行环境。
2. 单独备份官方 cameras / images / points3D 输入。
3. 运行 COLMAP sparse baseline；区分官方提供的相机/位姿与独立 SfM 结果。
4. 在 sparse 稳定后运行 dense MVS（若硬件与软件依赖支持）。
5. 可选尝试 3DGS，但不以新视角渲染代替几何验证。
6. 使用 ETH3D 官方 multi-view-evaluation 工具，读取 scan_alignment.mlp，对 scan1、scan2 评估 accuracy / completeness / F-score，并记录容差阈值；Chamfer 作为补充指标。
7. 保存点云/Mesh、相机轨迹、真实渲染视图、运行日志、显存/内存和 FPS。

## 验收分层

- DATA_PREFLIGHT_VERIFIED：真实下载、校验和、目录、相机、位姿、图像、MLP 和扫描均通过。
- RUNTIME_VERIFIED：COLMAP 命令真实完成并生成可读取的模型/点云。
- GEOMETRY_VERIFIED：官方 scan_alignment 和评估工具输出有效几何指标。
- VISUAL_VERIFIED：实际检查重建的新视角 / 预览输出。
- ACCEPTED：上述证据满足预先登记的质量门槛。

禁止把稀疏点云可生成等同于高质量三维重建。

## 当前状态

两个官方归档已在临时托管 Runner 上实际下载并检查；当前 PR 将执行可重复下载、解压和真实数据 preflight。COLMAP、几何和视觉验收尚未完成。
