# R-001 — ETH3D delivery_area

## 研究问题

从一组已标定的室内多视角图像构建可浏览的 3D 场景，并将重建几何与独立激光扫描评估点云比较。新视角画质不能替代几何评价。

## 必需输入

必须同时准备三类数据：

1. delivery_area_dslr_undistorted.7z：预去畸变 DSLR 图像（44 张）。
2. delivery_area_dslr_calibration_undistorted.7z：COLMAP 相机内参、图像位姿和已有三角化辅助点。
3. delivery_area_dslr_scan_eval.7z：独立激光扫描评估点云。

官方来源：https://www.eth3d.net/datasets；官方格式文档：https://www.eth3d.net/documentation。标定数据单独存放及目录结构参考：https://posdk.readthedocs.io/en/latest/coords_and_poses/datasets/eth3d.html。

解压到同一个场景根目录，最终应能识别出以下结构（允许外层再套一层 scene 目录）：

~~~text
delivery_area/
├── images/
│   └── dslr_images_undistorted/
│       └── *.JPG
├── dslr_calibration_undistorted/
│   ├── cameras.txt
│   ├── images.txt
│   └── points3D.txt          # 若归档提供；非 ground truth
└── ...scan_eval.../
    └── *.ply
~~~

ETH3D 文档说明：undistorted images 使用 PINHOLE，原始畸变图像使用 THIN_PRISM_FISHEYE；images.txt 每张图像有一条 world-to-camera pose 记录和一条 2D observation 记录。points3D.txt 是由图像三角化的点，不是独立真值。scan_eval 才是几何评估参考。

## 准备与检查

在确认符合 CC BY-NC-SA 4.0 非商业研究条件后，才执行下载：

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

下载后使用 7-Zip 将三个归档解压到同一个 delivery_area 目录，然后执行：

~~~powershell
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\delivery_area
~~~

数据检查必须通过：44 张图像、44 条图像位姿记录、所有引用的图像均存在、相机模型为 PINHOLE、存在有效 scan_eval PLY。检查通过只代表输入数据 preflight pass，不代表已经重建或验收。

## 运行阶段

1. 记录输入归档 SHA-256 和解压后数据 manifest。
2. 保存预提供 COLMAP 模型副本，作为相机/位姿参考，不覆盖原始输入。
3. 建立图像与 calibration 的精确映射，验证相机 ID 和 image name。
4. 跑独立 COLMAP sparse baseline；将“提供的初始化/位姿”与“独立 SfM”分开记录，不能混淆。
5. 稀疏基线稳定后，再评估受限分辨率 dense reconstruction。
6. 可选运行 3DGS；不要用新视角画面替代几何评价。
7. 将输出与 scan_eval 对齐并计算 Chamfer、Precision/Recall/F-score。
8. 保存真实新视角截图、FPS、峰值内存和失败记录。

## 当前状态

PLANNED：数据未下载，数据 preflight 未运行，COLMAP 未运行，几何和视觉验收均未执行。
