# R-001 — ETH3D delivery_area

## 研究目标

从已标定室内多视角图像恢复可浏览场景，并用独立激光扫描评价几何。视觉质量、新视角画质、稀疏点云覆盖和 Mesh 质量必须分别记录；任何一项都不能替代其他项。

## 官方输入

真实数据使用两个官方归档：
1. delivery_area_dslr_undistorted.7z：44 张预去畸变 DSLR 图像，含 COLMAP 标定/官方相机位姿。
2. delivery_area_dslr_scan_eval.7z：独立参考扫描和官方 scan_alignment.mlp。

图像包内含 dslr_calibration_undistorted/cameras.txt、images.txt、points3D.txt。数据预检 evidence：[Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)。

许可：CC BY-NC-SA 4.0；本用户仅确认本轮非商业实验和研究。不得用于商业用途。

## 两条 Dense 路线（严禁混写）

### A. Known-Pose Dense — 已完成

输入使用 ETH3D 官方相机/位姿。Runner 先执行 image_undistorter，再执行 PatchMatch Stereo、Stereo Fusion 和可选 Poisson mesher。该路线验证的是已知位姿条件下的 Dense MVS，不是独立 SfM 端到端路线。

| 配置 | fused 点数 | Poisson Mesh | F1 @ 1 / 2 / 5 / 10 / 20 / 50 cm |
|---|---:|---:|---|
| 1200 px | 919,083 | 1,650,952 顶点 / 3,242,615 三角形 | 0.238976 / 0.503990 / 0.751091 / 0.847509 / 0.915640 / 0.972993 |
| 2400 px | 3,327,898 | 4,759,528 顶点 / 9,432,050 三角形 | 0.459391 / 0.669326 / 0.820659 / 0.889868 / 0.936371 / 0.981741 |

- 硬件：Windows 11 + WSL2 Ubuntu 24.04，RTX 4060 Laptop 8GB，COLMAP 3.13.0 CUDA。
- 1200px 和 2400px 均为本机真实运行；2400px 除 max_image_size 从 1200 改为 2400，其余主要 Dense 参数保持一致。
- 官方 ETH3D evaluator 指标针对原始 fused.ply，不针对 Poisson Mesh。
- 结果、日志、资源和对照图见 LOCAL-DENSE-RESULTS.md、根项目 04-experiments/R-001-ETH3D/artifacts/、本机 handoff D:\KynorbitHandoff\R001\。

### B. Independent SfM → Dense — 待完成

- CPU COLMAP 3.7 独立 SfM 已完成：44/44 图像注册、15,820 个稀疏点。
- 参考相机中心对齐 mean 3.798 mm / median 3.559 mm。该数值只描述相机中心配准。
- Sparse 官方 F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.00438226 / 0.0208218 / 0.102607 / 0.234048 / 0.427125 / 0.738638。
- 仍需将独立 SfM 的 aligned COLMAP 模型（不是仅 PLY）交给 Dense Runner，运行 Dense 并独立评价。
- 自定义模型对 ETH3D scan_eval 评分前，必须明确声明它已对齐到 ETH3D 提供相机中心坐标系；Runner 现通过 --input-model-aligned-to-reference 强制要求此声明。
- 不得把 A 路线的 Dense F1 复制为 B 路线成绩。

## 当前 Runner 契约

run_r001_mvs.py：
- 默认使用 ETH3D 官方相机/位姿文本模型。
- 可用 --input-model 指定自定义 COLMAP 文本模型目录，要求包含 cameras.txt、images.txt 和可选 points3D.txt。
- 自定义模型用于 ETH3D 官方 evaluator 时，还必须传入 --input-model-aligned-to-reference；否则程序拒绝执行官方评价。
- PatchMatch 的 geom_consistency=true 对应 Stereo Fusion --input_type geometric；false 对应 photometric。
- Run Manifest 同时记录 PatchMatch / Stereo Fusion 的实际配置。

## 当前状态

- [x] 官方数据预检。
- [x] 独立 CPU Sparse SfM + 相机中心对齐。
- [x] 官方 Sparse 点云评价。
- [x] Known-Pose Dense 1200px 与 2400px。
- [x] Known-Pose Dense 官方 fused point cloud 几何评价。
- [x] Poisson Mesh 生成（1200/2400px）。
- [x] 固定视角预览和同机位验证面板。
- [ ] 用户视觉验收（PASS / PARTIAL / FAIL）。
- [ ] Independent SfM → Dense + 独立官方评价。
- [ ] Mesh 独立质量评价 / 检查，不使用 fused.ply 的 F1 代替。
- [ ] Runner 回归测试在最新 CI 中通过。

完整记录见总控仓库 04-experiments/R-001-ETH3D/ACCEPTANCE.md 和 LOCAL-DENSE-RESULTS.md，以及本目录 G0-R001-CLOSEOUT-HANDOFF.md。
