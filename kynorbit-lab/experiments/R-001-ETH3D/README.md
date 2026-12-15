# R-001 — ETH3D delivery_area

## 研究目标
从已标定室内多视角图像重建可浏览的 3D 场景，并用独立激光扫描评估几何。新视角画质不能替代几何评价，稀疏点云也不能代表完整表面。

## 官方输入
本场景真实下载使用两个官方归档：
1. `delivery_area_dslr_undistorted.7z`：44 张预去畸变 DSLR 图像，解压后包含 COLMAP calibration。
2. `delivery_area_dslr_scan_eval.7z`：独立参考扫描和官方 `scan_alignment.mlp`。

图像包内已核实存在 `dslr_calibration_undistorted/cameras.txt`、`images.txt`、`points3D.txt`。不需要第三个 calibration 归档；此前猜测的独立 calibration URL 返回 HTTP 404。真实 evidence：[Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)。

## 真实数据预检
- 44/44 图像文件签名有效；
- 1 × PINHOLE 相机；
- 44 条位姿，图像名 44/44 匹配；
- scan1.ply、scan2.ply 与官方 scan_alignment.mlp 通过预检。

原始数据仅在临时 GitHub runner 上下载并预检，未进入 Git，也未保留为用户本机数据副本。

## 当前状态
- 非商业许可确认：PASS。
- 真实下载和 preflight：PASS。
- CPU COLMAP sparse SfM：尚无可验证成功运行。
- 官方 Accuracy / Completeness / F1：NOT RUN。
- Dense MVS、Mesh、预览图和视觉验收：NOT RUN。

此前草稿误将标准 CI 运行作为 COLMAP 结果，并列出注册数、对齐误差和 F1；这些数值已撤销。真实结果必须来自含 COLMAP job、run manifest、模型文件和 artifact 的实际执行记录。

## 实验顺序
1. 真实数据预检。
2. 独立 CPU COLMAP sparse SfM，保存模型与完整日志。
3. 官方相机中心坐标对齐后才可计算 scan_eval 指标。
4. GPU PatchMatch Stereo + Stereo Fusion。
5. 使用原始 scan_alignment.mlp 和固定版本官方 evaluator。
6. 导出点云/Mesh 固定视角预览并人工审查。
