# courtyard · Independent SfM-Dense 1200 px（B1.1 / BM-003 / TR-005-C）

- **场景：** ETH3D `courtyard`（B1.1 Dev 场景，38 张 DSLR 图、4 个 PINHOLE 相机模型；CC BY-NC-SA 4.0，非商业研究）
- **数据状态：** 两个官方归档完整（undistorted 500,990,569 B / scan_eval 182,151,847 B），本地 SHA-256 固定、7z test PASSED、安全解压、Tree Manifest、语义 preflight `PASSED`（38 图 / 4 相机 / 38 位姿 / 3 扫描文件）。
- **冻结 Dev split：** `05-datasets/splits/eth3d-courtyard-dev-v1.json`（38 图 dev-only；content_sha256 `03eeb63b...`）。
- **路线：** Independent COLMAP SfM（multi-camera：4 个 PINHOLE 内参逐相机写入 `database.db`，mapper 不细化内参）→ 对齐到官方相机中心（`model_aligner`，max_error 0.5 m，首次尝试成功）→ 1200 px 稠密 MVS（geometric consistency）→ Poisson Mesh；仅 `fused.ply` 送官方 evaluator。**这是独立 SfM 结果，不是 Known-Pose Dense；两套运行分别记账，不混用数值。**
- **视觉验收：** PENDING；本页只记录数值结果，不声称视觉通过；逐场景固定视角/新视角预览仍归 TR-005-D。

## 独立 Sparse SfM（COLMAP 3.13.0 CPU，2026-12-19）

- 运行目录（Git 外）：`D:/KynorbitRuns/BM003/courtyard-independent-sfm/`；`--camera-configuration auto` 自动选择 `multi`。
- **注册图像：38 / 38**（单个 sparse 模型 `sparse/0`），24,717 个稀疏点；4 个相机内参逐相机与官方 `cameras.txt` 完全一致（未合并、未细化）。
- 逐相机注册数（与官方图像分布一致）：camera 0 = 1 / 1、camera 1 = 23 / 23、camera 2 = 2 / 2、camera 3 = 12 / 12。
- `database.db` 修补：feature_extractor 后 38 个单相机占位记录 → 按官方 `cameras.txt`/`images.txt` 修补为 4 个相机（并重建 `rigs`/`frames`/`frame_data` 引用），校验通过。
- 对齐：`model_aligner --alignment_max_error 0.5` 首次成功；官方日志 Alignment error 0.004572 m（mean）/ 0.003276 m（median）；独立复核 38/38 相机中心 mean 4.572 mm / median 3.286 mm / max 19.3 mm。对齐前独立模型与官方相机中心平均距离 8.33 m，确认是 COLMAP mapper 新生成的模型而非复制官方位姿。
- 稀疏 PLY：`independent_sfm_sparse.ply` 370,934 B、`independent_sfm_aligned.ply` 370,934 B；`provided_calibrated_sparse.ply`（502,484 B）是官方标定基线，不当作新 SfM。
- 资源：稀疏全流程 299.7 s（feature_extractor 129.4 s、exhaustive_matcher 102.7 s、mapper 62.4 s、model_aligner 0.9 s 等），峰值 RSS 2,528,896 KiB（约 2.41 GiB），CPU-only（`FeatureExtraction.use_gpu 0` / `FeatureMatching.use_gpu 0`），目录约 123 MB。

## 结果（官方 evaluator commit `0daa4f4`）

| 容差 | 1 cm | 2 cm | 5 cm | 10 cm | 20 cm | 50 cm |
|---|---:|---:|---:|---:|---:|---:|
| Accuracy | 0.608 | 0.809 | 0.946 | 0.985 | 0.993 | 0.996 |
| Completeness | 0.053 | 0.224 | 0.602 | 0.740 | 0.831 | 0.912 |
| **F1** | **0.098** | **0.351** | **0.736** | **0.845** | **0.905** | **0.952** |

- 官方指标只评价 `fused.ply`（695,808 点，18,787,050 B，SHA-256 `7b02b6b8…`）；Poisson Mesh（1,362,955 顶点 / 2,671,391 面，60,625,584 B）没有官方分数，**不得把点云 F1 当作 Mesh 质量分数**。
- 稠密运行（Git 外）：`D:/KynorbitRuns/BM003/courtyard-independent-dense-1200/R-001_20261219T032248Z/`；配置与 office independent 运行一致：1200 px、`geom_consistency=true → geometric`、cache 4 GB、window_radius 4、window_step 2、num_samples 10、num_iterations 5、Poisson mesher（depth 13）。
- 资源：undistorter 23.7 s、patch_match 203.7 s、fusion 17.2 s、Poisson 50.8 s，总墙钟 300.2 s（manifest `RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN`，官方评价按既有模式用同一固定本地镜像单独执行，命令与日志见 `evaluation-results.json`）；Poisson 自身日志记录求解峰值内存约 4,549 MB（RAM，不是显存）。RTX 4060 Laptop 8GB；**本次未采集到峰值显存**（nvidia-smi 采样循环因 shell 引号问题未写入；运行前后 GPU 空闲 0 MiB，PatchMatch 未 OOM）。稠密运行目录约 4.7 GB（含 evaluator 输出的 6 个 completeness 点云约 3.0 GB）。
- 输入/输出 SHA-256、运行命令与 evaluator 日志索引见 [evaluation-results.json](evaluation-results.json)。

## 限制与下一步

- 官方 evaluator 只评价 fused 点云；Poisson Mesh 无官方分数。
- 本轮未生成固定视角/新视角预览图；按战略 v0.4 归入 TR-005-D（每场景预览与统一报告），因此 TR-005 仍为 `IN_PROGRESS`，不宣称 TR-005 完成。
- 峰值显存未采集（见上）；阶段耗时与总墙钟来自 `run_manifest.json`。
- 与已知位姿 1200 px 运行（`../courtyard-dense-1200/`）是两次独立运行、分别记账；本页不混用 Known-Pose 数值。
- facade 仍保持未下载、未调参；courtyard 为 Dev 场景。
- 人工视觉验收待用户给出（PENDING）。
