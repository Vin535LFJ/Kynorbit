# R-001 — ETH3D delivery_area

## 研究问题

从一组带相机标定的室内多视角图像构建可浏览的 3D 场景，并将重建几何与独立激光扫描评估点云比较。新视角画质不能替代几何评价。

## 数据范围

- `delivery_area_dslr_undistorted.7z`：约 0.5 GB，44 张图像和配套 COLMAP 相机信息。
- `delivery_area_dslr_scan_eval.7z`：约 0.1 GB，激光扫描评估点云。
- 官方数据页：<https://www.eth3d.net/datasets>
- 格式文档：<https://www.eth3d.net/documentation>
- 许可：CC BY-NC-SA 4.0，仅限符合许可条件的非商业研究用途。

## 运行阶段

1. 完成用途和许可证确认。
2. 下载两个批准归档到 Git 工作树外部，记录 SHA-256。
3. 检查归档、相机文件、图像数和评估 PLY。
4. 复核官方相机参数与数据组织。
5. 使用 undistorted images 独立运行 COLMAP sparse。
6. 稀疏基线稳定后，再评估是否进行受限分辨率 dense reconstruction。
7. 可选运行 3DGS；不要用新视角画面替代几何评价。
8. 与 scan_eval 对齐并计算 Chamfer、Precision/Recall/F-score。
9. 保存真实新视角截图、FPS、峰值内存和失败记录。

注意：官方 `points3D.txt` 是从图像三角化的稀疏点，不是激光扫描真值；scan_eval 才是几何评估参考。

## 当前状态

`PLANNED`：数据未下载，COLMAP 未运行，几何和视觉验收均未执行。
