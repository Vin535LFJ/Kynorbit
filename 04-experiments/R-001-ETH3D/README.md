# R-001 — ETH3D 室内重建基线

## 目标

从多视角图像与配套相机信息重建可浏览场景，并使用独立激光扫描真值评价几何。

## 已核实的最小数据范围

官方两个归档：

1. delivery_area_dslr_undistorted.7z：44 张预去畸变图像，且同包包含 dslr_calibration_undistorted/{cameras.txt,images.txt,points3D.txt}。
2. delivery_area_dslr_scan_eval.7z：dslr_scan_eval/{scan_alignment.mlp,scan1.ply,scan2.ply}。

ETH3D 官方数据包已在 GitHub 托管 Runner 实际下载和列出归档内容。此前猜测的独立 calibration archive URL 返回 HTTP 404，不属于本实验数据清单。

## 方法比较

1. COLMAP sparse reconstruction。
2. COLMAP dense MVS / depth fusion。
3. 可选 3D Gaussian Splatting。
4. 对照：官方 scan_eval 真值和相机视角渲染。

## 评价

必须读取 scan_alignment.mlp 中矩阵将 scan1 / scan2 变换到统一坐标，并使用 ETH3D 官方 multi-view-evaluation 评估 accuracy、completeness、F-score 和不同容差。Chamfer 是补充指标。外观和运行性能另行评估。

## 约束

- 数据仅限用户确认的 CC BY-NC-SA 4.0 非商业研究范围。
- 原始数据、模型和渲染输出不得提交 Git。
- 相机/位姿提供值与独立 SfM 的重估值必须分开记录。
- 仅通过输入 preflight 不能宣称已经重建。
