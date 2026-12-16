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

### B. Independent SfM → Dense — 已完成（2026-12-16，G0 收口）

- 本机 CPU COLMAP 3.13.0 独立 SfM（WSL2）：44/44 图像注册、15,773 个稀疏点。
- `model_aligner` 首次尝试（`--alignment_max_error 0.5`）对齐成功：mean 3.877 mm / median 3.522 mm（独立复核 44/44，max 8.999 mm，旋转 mean 0.0277°）。该数值只描述相机中心/姿态配准，不是表面几何误差。
- 对齐模型经 `model_converter --output_type TXT` 转为 `aligned_model_text/`，由当前 Runner 的 `--input-model` + `--input-model-aligned-to-reference` 在全新目录运行 Dense（`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`，`geom_consistency=true → geometric`）。
- 1200 px：`fused.ply` 930,779 点；Poisson mesh 1,695,077 顶点 / 3,330,103 三角面；官方 fused 点云 F1（1 / 2 / 5 / 10 / 20 / 50 cm）= 0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127。
- 2400 px：`fused.ply` 3,368,012 点；Poisson mesh 4,820,312 顶点 / 9,554,102 三角面；官方 fused 点云 F1 = 0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631。
- 1200 px 运行中 Runner 内嵌 `docker build` 因离线网络访问 Docker Hub 元数据超时失败（环境限制，未改代码），官方评价改用同一固定镜像单独执行；2400 px 未传 `--run-evaluator`，评价同样单独执行。
- 与 Known-Pose Dense 的对照、诊断与限制见总控仓库 `04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md`；公开证据见 `04-experiments/R-001-ETH3D/artifacts/independent-sfm/`、`independent-dense-1200/`、`independent-dense-2400/`。
- 不得把 A 路线的 Dense F1 复制为 B 路线成绩；B 路线数值只来自 B 路线自身的两次运行。

## 当前 Runner 契约

run_r001_mvs.py：
- 默认使用 ETH3D 官方相机/位姿文本模型。
- 可用 --input-model 指定自定义 COLMAP 文本模型目录，要求包含 cameras.txt、images.txt 和可选 points3D.txt。
- 自定义模型用于 ETH3D 官方 evaluator 时，还必须传入 --input-model-aligned-to-reference；否则程序拒绝执行官方评价。
- PatchMatch 的 geom_consistency=true 对应 Stereo Fusion --input_type geometric；false 对应 photometric。
- Run Manifest 同时记录 PatchMatch / Stereo Fusion 的实际配置。

## 当前状态

- [x] 官方数据预检。
- [x] 独立 CPU Sparse SfM + 相机中心对齐（Actions COLMAP 3.7 与 2026-12-16 本机 COLMAP 3.13.0 各一次，分开记录）。
- [x] 官方 Sparse 点云评价（Actions #49524130651）。
- [x] Known-Pose Dense 1200px 与 2400px。
- [x] Known-Pose Dense 官方 fused point cloud 几何评价。
- [x] Poisson Mesh 生成（Known-Pose 与 Independent 各 1200/2400px）。
- [x] 固定视角预览、同机位验证面板与 Independent 同机位对照。
- [x] Independent SfM → Dense 1200px 与 2400px + 独立官方评价（`G0-CLOSEOUT-REPORT.md`）。
- [x] Mesh 独立几何完整性诊断（拓扑/连通性/面积，`G0-CLOSEOUT-REPORT.md` §9.3）；Mesh 官方几何评价不适用。
- [x] Runner 回归测试在 CI 通过（run `49783711500`、`49784002469`，重型步骤 skipped）。
- [ ] 用户视觉验收（PASS / PARTIAL / FAIL）— 仍为 PENDING，等待用户查看预览。

完整记录见总控仓库 04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md、ACCEPTANCE.md 和 LOCAL-DENSE-RESULTS.md，以及本目录 G0-R001-CLOSEOUT-HANDOFF.md。
