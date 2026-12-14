# R-001 — ETH3D delivery_area

## 研究问题

能否从带相机标定的室内多视角照片构建可浏览的 3D 场景，并将几何与独立激光扫描评估点云比较？

## 数据

- `delivery_area_dslr_undistorted.7z`（约 0.5 GB，44 张图像和相机信息）
- `delivery_area_dslr_scan_eval.7z`（约 0.1 GB，评估点云）

官方数据页：<https://www.eth3d.net/datasets>  
格式文档：<https://www.eth3d.net/documentation>  
许可：CC BY-NC-SA 4.0，仅非商业研究。

## 阶段

1. 检查归档、相机文件、图像数、扫描 PLY 和 SHA-256。
2. 查看官方相机位姿与其提供的三角化稀疏点。
3. 从 undistorted images 独立运行 COLMAP sparse。
4. 稀疏基线稳定后，再运行受限分辨率的 dense reconstruction。
5. 可选：从 COLMAP 相机和稀疏点运行 3DGS；不要用新视角画质替代几何评价。
6. 与 scan_eval 对齐并计算几何指标。
7. 保存真实新视角截图、FPS 和内存记录。

注意：官方 `points3D.txt` 是从图像三角化的稀疏点，不是激光扫描真值。scan_eval 才是几何评估参考。
当前状态：PLANNED；数据未下载，重建未运行。
