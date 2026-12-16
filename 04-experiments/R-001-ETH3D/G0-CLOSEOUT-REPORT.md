# R-001 ETH3D `delivery_area` — G0 Closeout Report（2026-12-16）

本报告记录 R-001（ETH3D Static Reconstruction）G0 收口轮的真实执行结果：Known-Pose Dense 复核、本机 Independent Sparse SfM、Model Alignment、Independent Dense MVS（1200 px，及 2400 px 对照）、官方 ETH3D evaluator 指标、点云/Mesh 可视化检查材料与仓库状态同步。

**证据分层原则**：代码与 Runner 验证、GitHub Actions 静态验证、本机实验执行、官方数值评价、AI 侧可视化/几何诊断、用户 Human Visual Acceptance 是不同状态，本报告分开记录，互不替代。

## 0. 结论摘要

| 验收项 | 状态 | 证据位置 |
|---|---|---|
| Known-Pose Dense（1200 / 2400 px） | 已有结果完成 AI 侧可视化/几何复核；用户人工验收仍为 `NOT_RUN / PENDING` | `LOCAL-DENSE-RESULTS.md`、`artifacts/dense-1200/`、`artifacts/dense-2400/`、`D:\KynorbitHandoff\R001\previews\` |
| Independent Sparse SfM | 本机真实执行：44/44 注册，15,773 稀疏点，`SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS` | `artifacts/independent-sfm/`、`D:\KynorbitRuns\R001\independent-sfm\` |
| Model Alignment | 真实对齐成功：COLMAP `model_aligner` 首次尝试（阈值 0.5）通过，mean 3.877 mm / median 3.522 mm；独立复核 44/44 | `artifacts/independent-sfm/alignment_check.json` |
| Independent Dense MVS | 本机真实执行：1200 px 与 2400 px 均产出 `fused.ply` 与 Poisson mesh；1200 px 由当前 Runner 自定义对齐模型参数运行 | `artifacts/independent-dense-1200/`、`artifacts/independent-dense-2400/`、`D:\KynorbitRuns\R001\independent-sfm-dense-*\` |
| ETH3D Evaluation | 真实官方指标（evaluator commit `0daa4f4`，仅 `fused.ply`） | 本报告 §7、各运行 `evaluation/results.json` |
| Visual Review | 已有 + 新增同机位对照材料可查看 | `D:\KynorbitHandoff\R001\previews\`、`artifacts/previews-*/`、`review-interactive.html` |
| Human Acceptance | **等待用户最终确认**（不得由 AI 填写 PASS） | `D:\KynorbitHandoff\R001\visual-review.html`、`review-interactive.html` |
| Repository Status | 已按真实证据更新（注册表、状态 JSON、README、ACCEPTANCE、Dashboard） | 本轮提交 |

核心数字（官方 ETH3D evaluator，`fused.ply`，F1 @ 1 / 5 / 20 cm）：

| 路线 | 1200 px F1 @ 1 / 5 / 20 cm | 2400 px F1 @ 1 / 5 / 20 cm |
|---|---|---|
| Known-Pose Dense | 0.238976 / 0.751091 / 0.915640 | 0.459391 / 0.820659 / 0.936371 |
| Independent SfM → Dense | 0.241815 / 0.754188 / 0.915823 | 0.451177 / 0.824972 / 0.937993 |

## 1. 执行环境和硬件

- 主机：Windows 11 + WSL2 Ubuntu 24.04（内核 5.15.167.4-microsoft-standard-WSL2），8 逻辑 CPU，约 24 GB RAM。
- GPU：NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB，驱动 617.71（WSL 内 `nvidia-smi` 可见）。
- COLMAP：3.13.0（conda-forge，CUDA 12.6），路径 `~/miniforge3/envs/colmap/bin/colmap`；`colmap -h` 输出 `COLMAP 3.13.0 -- Structure-from-Motion and Multi-View Stereo (Commit Unknown on Unknown with CUDA)`。
- Python：WSL `/usr/bin/python3` 3.12.3（Runner 与稀疏脚本）；预览/诊断使用 conda env `kynorbit-preview`（Open3D 0.20.0、numpy 2.4.6）。
- Docker：WSL 内 Docker Engine（非 Docker Desktop），已存在固定 evaluator 镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（image ID `sha256:e4afde89c0b8…`，对应 ETH3D/multi-view-evaluation commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`）。
- 仓库：本地 `E:\Downloads\Kynorbit`，分支 `master`，本轮起点 HEAD `200c05a319954efcdf8ae11cd4b0293ac4048f79`，与 `origin/master` 一致，工作树干净。
- CI 状态（执行前核查）：GitHub Actions run `49784002469`（commit `200c05a`，push）completed / success；`validate` job 中静态校验、Dashboard 生成与一致性、Lab 脚本编译、JSON/TOML 校验、Lab 单元测试、whitespace 均 success；R-001 重型步骤（安装 COLMAP、下载数据、CPU sparse、evaluator、证据上传）全部 skipped。`49783711500`（`94103aa`，含 Runner 回归测试的代码提交）同样 success。
- 本轮未修改 Runner 或测试代码；未发现需要在实验流程中修复的代码缺陷（`--run-evaluator` 的 `docker build` 失败属于离线网络环境问题，见 §6、§11）。
- 本轮 G0 证据/报告提交：`4fc85441b716c20969d9f94f735a5499b80d226e`（`R-001 G0 closeout: local independent SfM-Dense 1200/2400 with official fused evaluation and visual diagnostics`），CI run `49797951698` PASS（静态校验、Dashboard、Lab 测试、whitespace；R-001 重型步骤 skipped）。

## 2. COLMAP 版本与完整配置

### 2.1 Independent Sparse SfM（CPU-only）

```bash
python3 kynorbit-lab/scripts/run_colmap_sparse.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output /mnt/d/KynorbitRuns/R001/independent-sfm \
  --colmap /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --max-image-size 1600 --max-features 8192 --threads 4
```

- `feature_extractor`：`--ImageReader.single_camera 1 --ImageReader.camera_model PINHOLE --ImageReader.camera_params 3408.59,3408.87,3117.24,2064.07 --FeatureExtraction.use_gpu 0 --SiftExtraction.max_image_size 1600 --FeatureExtraction.num_threads 4 --SiftExtraction.max_num_features 8192`。
- `exhaustive_matcher`：`--FeatureMatching.use_gpu 0 --FeatureMatching.num_threads 4`。
- `mapper`：`--Mapper.ba_refine_focal_length 0 --Mapper.ba_refine_principal_point 0 --Mapper.ba_refine_extra_params 0`。
- `model_aligner`：`--input_path sparse/0 --output_path aligned_models/threshold_0.5 --ref_images_path reference_camera_centers.txt --ref_is_gps 0 --min_common_images 3 --alignment_max_error 0.5`（COLMAP 3.13 的鲁棒阈值参数名为 `--alignment_max_error`）。
- `model_converter --input_path aligned_models/threshold_0.5 --output_path aligned_model_text --output_type TXT`。

### 2.2 Dense MVS（CUDA，Runner `kynorbit-lab/scripts/run_r001_mvs.py`）

- `image_undistorter --output_type COLMAP --max_image_size {1200|2400}`。
- `patch_match_stereo --PatchMatchStereo.geom_consistency true --PatchMatchStereo.gpu_index 0 --PatchMatchStereo.max_image_size {1200|2400} --PatchMatchStereo.cache_size 4.0 --PatchMatchStereo.window_radius 4 --PatchMatchStereo.window_step 2 --PatchMatchStereo.num_samples 10 --PatchMatchStereo.num_iterations 5 --PatchMatchStereo.filter true`。
- `stereo_fusion --input_type geometric --StereoFusion.max_image_size {1200|2400} --StereoFusion.cache_size 4.0`（Runner 规则：`geom_consistency=true → geometric`）。
- `poisson_mesher --input_path fused.ply --output_path meshed-poisson.ply`（默认参数）。
- Independent 运行的 `--input-model` 指向 `aligned_model_text`，并显式传入 `--input-model-aligned-to-reference`。Manifest 记录：`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`、`input_model.kind = USER_SUPPLIED_COLMAP_TEXT_MODEL`、`declared_aligned_to_eth3d_reference = true`、`patch_match_stereo.geom_consistency = true`、`stereo_fusion.input_type = geometric`。

## 3. 输入数据集和数据版本信息

- 数据集：ETH3D `delivery_area`（DS-ETH3D），许可 CC BY-NC-SA 4.0，用户确认仅用于非商业实验/研究（2026-12-15）。
- 归档（本机 `D:\KynorbitData\ETH3D\archives\`，本轮未重新下载，Dense Runner 运行时再次校验 SHA-256 与字节数）：
  - `delivery_area_dslr_undistorted.7z`：478,076,254 bytes，SHA-256 `9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3`。
  - `delivery_area_dslr_scan_eval.7z`：122,553,428 bytes，SHA-256 `8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2`。
- 解压目录：`D:\KynorbitData\ETH3D\extracted\delivery_area\`；44 张 DSLR 去畸变图像（6208×4135，`images/dslr_images_undistorted/DSC_0675.JPG … DSC_0718.JPG`），官方标定 `dslr_calibration_undistorted/`（1 个 PINHOLE 相机，44 条位姿），真值 `dslr_scan_eval/scan1.ply`、`scan2.ply`、`scan_alignment.mlp`。
- 预检状态：`PREFLIGHT_PASS_NOT_RECONSTRUCTED`（Dense manifest 内 `data_preflight`）。

## 4. Independent Sparse SfM 结果

本机运行目录：`D:\KynorbitRuns\R001\independent-sfm\`（Git 外）；manifest：`colmap_manifest.json`；总墙钟时间 2026-12-16T11:57:58Z → 12:02:02Z（约 4 分 04 秒）。

| 阶段 | 退出码 | 耗时 (s) | 结果 |
|---|---:|---:|---|
| provided_model_export | 0 | 0.63 | 官方随包稀疏模型导出为基线（单独标注，不计入独立 SfM） |
| feature_extractor | 0 | 63.47 | 44 张图，共 232,418 个 SIFT 特征（min 2,399 / max 9,608 / mean 5,282） |
| exhaustive_matcher | 0 | 113.07 | CPU exhaustive matching 完成 |
| mapper | 0 | 62.61 | 注册 44 / 44 张图像 |
| independent_model_export | 0 | 0.42 | `independent_sfm_sparse.ply`（236,774 bytes，未对齐） |
| model_aligner（threshold 0.5） | 0 | 1.66 | 对齐成功，输出 `aligned_models/threshold_0.5` |
| aligned_model_export | 0 | 0.37 | `independent_sfm_aligned.ply`（236,774 bytes） |

- manifest 状态：`SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS`；`registered_images = 44`；`best_model = sparse/0`。
- 对齐模型文本文件：`aligned_model_text/cameras.txt`（1 PINHOLE，6208×4135，fx 3408.59 / fy 3408.87 / cx 3117.24 / cy 2064.07）、`images.txt`（44 条位姿）、`points3D.txt`（15,773 点）。
  - SHA-256：`cameras.txt` `c29f3106f379894396450198464da06482785633926e12547c8a1a189c08822f`；`images.txt` `cd94fbcc647429b735922471f4e2b08099cdacabb6c782151f6987705ce9092d`；`points3D.txt` `e7b8ae83615d4cb64de87cf2b22a5a4175d6d4013a2032def7d551ea7eb134fb`。
- 与既有 GitHub Actions 稀疏基线（COLMAP 3.7，`SPARSE-BASELINE-RESULTS.md`）的区别：本次为 COLMAP 3.13.0 本机 CPU 独立运行，44/44 注册一致，稀疏点 15,773 vs 15,820（不同版本/运行，属正常差异）。本轮未对本地 sparse PLY 重新做官方 sparse 评价；Actions 的 sparse F1 仍归该次运行，不混写。

## 5. Model Aligner 的执行记录和对齐结果

- `alignment_thresholds_attempted = [0.5]`：第一次尝试即成功（exit 0，1.66 s），未尝试更宽阈值。
- COLMAP 原始输出（`logs/model_aligner_threshold_0.5.log`）：
  - `=> Using 44 reference images`
  - `=> Alignment error: 0.003877 (mean), 0.003522 (median)`
  - `=> Alignment succeeded`
- 独立复核（`D:\KynorbitHandoff\R001\scripts\verify_alignment.py` → `alignment_check.json`）：将 `aligned_model_text/images.txt` 与官方 `dslr_calibration_undistorted/images.txt` 按文件名匹配 44/44：
  - 相机中心误差：mean 3.877 mm，median 3.522 mm，p95 7.281 mm，max 8.999 mm。
  - 相机光轴旋转误差：mean 0.0277°，median 0.0271°，max 0.0490°。
- 结论：对齐模型确实对齐到 ETH3D 参考相机坐标系（仅相机中心/姿态层面），因此调用方可以在 `--input-model-aligned-to-reference` 下声明对齐并用于官方 scan_eval 评分。该声明不使 SfM 点云成为几何真值。

## 6. Independent Dense MVS 结果

### 6.1 1200 px（主运行）

- 运行目录：`D:\KynorbitRuns\R001\independent-sfm-dense-1200\R-001_20261216T120247Z\`；manifest：`run_manifest.json`。
- 输入模型：`D:\KynorbitRuns\R001\independent-sfm\aligned_model_text`（文件哈希见 §4 与 manifest `prepared_inputs.model_source_files`）；44/44 图像按名称唯一匹配并 hardlink。

| 阶段 | 状态 | 耗时 (s) |
|---|---|---:|
| input_preparation | SUCCESS | — |
| image_undistorter | SUCCESS | 25.335 |
| patch_match_stereo | SUCCESS | 245.762 |
| stereo_fusion | SUCCESS | 19.097 |
| poisson_mesher | SUCCESS | 57.959 |
| build_eth3d_evaluator（`--run-evaluator` 第一步） | FAILED（exit 1，Docker Hub 元数据访问超时） | 33.457 |

- 输出：`workspace/dense/fused.ply` 930,779 点（25,131,267 bytes）；`workspace/dense/meshed-poisson.ply` 1,695,077 顶点 / 3,330,103 三角面（75,499,130 bytes）。
- **Manifest 状态说明**：`run_manifest.json` 的最终 `status` 为 `FAILED`，`failure = Step build_eth3d_evaluator failed with exit code 1`；失败原因是 `docker build` 访问 `registry-1.docker.io` 解析 `ubuntu:22.04` 元数据超时（`logs/build_eth3d_evaluator.stderr.log`），属于本机离线网络环境限制；全部重建阶段（input_preparation、image_undistortion、patch_match_stereo、stereo_fusion、poisson_meshing）均为 `SUCCESS`。
- **实际官方评价**：使用本机已存在的固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（ID `e4afde89c0b8`，commit `0daa4f4`），按与 Runner 相同的 `docker run` 参数单独对本次 `fused.ply` 执行 evaluator，exit 0，stderr 0 字节；MLP 保留官方 `scan_alignment.mlp` 两个 scan 的原始变换。控制台日志与 stdout/stderr 见 `evaluation/`。

### 6.2 2400 px（对照运行）

1200 px 成功后评估：Known-Pose 2400 峰值显存仅 1979 MiB（8188 MiB 中），无资源风险；为与 Known-Pose 2400 主结果对照，使用同一对齐模型、同一 Dense 参数（仅 `max_image_size` 2400）在全新目录运行。因 1200 px 已确认 Runner 内嵌 `docker build` 在当前离线环境失败，本次未传 `--run-evaluator`（避免重复同一环境失败），官方评价在重建完成后单独执行。

- 运行目录：`D:\KynorbitRuns\R001\independent-sfm-dense-2400\R-001_20261216T121257Z\`；manifest：`run_manifest.json`。
- 输入模型：`D:\KynorbitRuns\R001\independent-sfm\aligned_model_text`（与 1200 px 相同的三个文件哈希，manifest 已记录）；44/44 图像匹配并 hardlink。

| 阶段 | 状态 | 耗时 (s) |
|---|---|---:|
| input_preparation | SUCCESS | — |
| image_undistorter | SUCCESS | 29.358 |
| patch_match_stereo | SUCCESS | 638.834 |
| stereo_fusion | SUCCESS | 63.275 |
| poisson_mesher | SUCCESS | 148.099 |
| 官方 evaluator（固定镜像单独执行） | SUCCESS，exit 0 | 约 3 分 01 秒（含 MLP 准备） |

- Manifest 状态：`RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN`；`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`、`declared_aligned_to_eth3d_reference = true`、`geom_consistency = true`、`stereo_fusion.input_type = geometric`。
- 总墙钟（重建）：2026-12-16T12:12:57Z → 12:27:42Z（14 分 45 秒）。
- 输出：`workspace/dense/fused.ply` 3,368,012 点（90,936,559 bytes）；`workspace/dense/meshed-poisson.ply` 4,820,312 顶点 / 9,554,102 三角面（215,790,582 bytes）。大文件留在本机运行目录，未提交 Git。
- 官方评价：固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（ID `e4afde89c0b8`，commit `0daa4f4`），对本次 `fused.ply` 执行，exit 0，stderr 0 字节；原始输出见 `artifacts/independent-dense-2400/evaluation/`。

## 7. 官方 evaluator 指标（仅 `fused.ply` 点云）

Evaluator：ETH3D/multi-view-evaluation commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`，镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`；容差 0.01 / 0.02 / 0.05 / 0.1 / 0.2 / 0.5 m；真值 `scan1.ply` + `scan2.ply`（保留原始 `scan_alignment.mlp`）。以下为 `fused.ply` 指标，**不评价 Poisson mesh**。

### 7.1 Independent SfM-Dense 1200 px（本次运行）

| 容差 | Accuracy | Completeness | F1 |
|---:|---:|---:|---:|
| 0.01 m | 0.652592 | 0.148403 | 0.241815 |
| 0.02 m | 0.859665 | 0.366824 | 0.514225 |
| 0.05 m | 0.956274 | 0.622613 | 0.754188 |
| 0.10 m | 0.977358 | 0.753029 | 0.850652 |
| 0.20 m | 0.984372 | 0.856200 | 0.915823 |
| 0.50 m | 0.989313 | 0.955528 | 0.972127 |

原始 stdout（`artifacts/independent-dense-1200/evaluation/evaluator_fused.stdout.log`）：

```
Tolerances: 0.01 0.02 0.05 0.1 0.2 0.5
Completenesses: 0.148403 0.366824 0.622613 0.753029 0.8562 0.955528
Accuracies: 0.652592 0.859665 0.956274 0.977358 0.984372 0.989313
F1-scores: 0.241815 0.514225 0.754188 0.850652 0.915823 0.972127
```

### 7.2 Independent SfM-Dense 2400 px（本次运行）

| 容差 | Accuracy | Completeness | F1 |
|---:|---:|---:|---:|
| 0.01 m | 0.737469 | 0.325007 | 0.451177 |
| 0.02 m | 0.902762 | 0.532252 | 0.669676 |
| 0.05 m | 0.974872 | 0.715026 | 0.824972 |
| 0.10 m | 0.988198 | 0.811803 | 0.891357 |
| 0.20 m | 0.991554 | 0.889921 | 0.937993 |
| 0.50 m | 0.993638 | 0.971866 | 0.982631 |

原始 stdout（`artifacts/independent-dense-2400/evaluation/evaluator_fused.stdout.log`）：

```
Tolerances: 0.01 0.02 0.05 0.1 0.2 0.5
Completenesses: 0.325007 0.532252 0.715026 0.811803 0.889921 0.971866
Accuracies: 0.737469 0.902762 0.974872 0.988198 0.991554 0.993638
F1-scores: 0.451177 0.669676 0.824972 0.891357 0.937993 0.982631
```

### 7.3 Known-Pose Dense 1200 / 2400 px（既有结果，复核引用）

| 容差 | KP 1200 Acc | KP 1200 Comp | KP 1200 F1 | KP 2400 Acc | KP 2400 Comp | KP 2400 F1 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.01 m | 0.720744 | 0.143234 | 0.238976 | 0.818564 | 0.319291 | 0.459391 |
| 0.02 m | 0.880080 | 0.353098 | 0.503990 | 0.925955 | 0.524078 | 0.669326 |
| 0.05 m | 0.957304 | 0.617973 | 0.751091 | 0.976621 | 0.707651 | 0.820659 |
| 0.10 m | 0.977408 | 0.748087 | 0.847509 | 0.988180 | 0.809347 | 0.889868 |
| 0.20 m | 0.984670 | 0.855655 | 0.915640 | 0.991564 | 0.886998 | 0.936371 |
| 0.50 m | 0.989576 | 0.956957 | 0.972993 | 0.993606 | 0.970157 | 0.981741 |

参考：GitHub Actions COLMAP 3.7 独立 sparse（15,820 点）官方 sparse F1 = 0.00438226 / 0.0208218 / 0.102607 / 0.234048 / 0.427125 / 0.738638（不同路线、不同运行，仅作阶段参考）。

## 8. 与 Known-Pose Dense 的对照表

### 8.1 1200 px 对照

| 指标 | Known-Pose 1200 | Independent SfM-Dense 1200 | 差值（Indep − KP） |
|---|---:|---:|---:|
| 相机位姿来源 | ETH3D 官方标定/位姿 | 独立 CPU SfM（对齐到参考相机坐标系，mean 3.877 mm） | — |
| COLMAP / GPU | 3.13.0 CUDA / RTX 4060 | 3.13.0 CUDA / RTX 4060 | 相同 |
| PatchMatch / Fusion | geom_consistency=true / geometric | geom_consistency=true / geometric | 相同 |
| patch_match_stereo (s) | 248.714 | 245.762 | −2.952 |
| stereo_fusion (s) | 19.079 | 19.097 | +0.018 |
| poisson_mesher (s) | 54.069 | 57.959 | +3.890 |
| 峰值显存 (MiB) | 535 | 511 | −24 |
| fused.ply 点数 | 919,083 | 930,779 | +11,696 (+1.27%) |
| Poisson 顶点 / 三角面 | 1,650,952 / 3,242,615 | 1,695,077 / 3,330,103 | +44,125 / +87,488 |
| Accuracy @ 1 cm | 0.720744 | 0.652592 | −0.068152 |
| Completeness @ 1 cm | 0.143234 | 0.148403 | +0.005169 |
| F1 @ 1 cm | 0.238976 | 0.241815 | +0.002839 |
| F1 @ 2 cm | 0.503990 | 0.514225 | +0.010235 |
| F1 @ 5 cm | 0.751091 | 0.754188 | +0.003097 |
| F1 @ 10 cm | 0.847509 | 0.850652 | +0.003143 |
| F1 @ 20 cm | 0.915640 | 0.915823 | +0.000183 |
| F1 @ 50 cm | 0.972993 | 0.972127 | −0.000866 |

解读：在同为 1200 px、同一 COLMAP 3.13.0 CUDA、同一 Dense 配置下，用独立 SfM 对齐模型替代官方位姿，官方 fused 点云 F1 在 1–20 cm 容差与 Known-Pose 基本持平（差异 ≤ 0.0102），1 cm 严格容差下 Accuracy 较低（0.653 vs 0.721）但 Completeness 略高（0.148 vs 0.143）。这说明该场景下独立 SfM 位姿误差（相机中心 mean 3.9 mm）对 1200 px Dense 的官方 fused F1 影响很小；**但 Independent 与 Known-Pose 的数字仍是两次独立运行，不得互相替代引用**。

### 8.2 2400 px 对照

| 指标 | Known-Pose 2400 | Independent SfM-Dense 2400 | 差值（Indep − KP） |
|---|---:|---:|---:|
| 相机位姿来源 | ETH3D 官方标定/位姿 | 独立 CPU SfM（对齐到参考相机坐标系，mean 3.877 mm） | — |
| COLMAP / GPU | 3.13.0 CUDA / RTX 4060 | 3.13.0 CUDA / RTX 4060 | 相同 |
| PatchMatch / Fusion | geom_consistency=true / geometric | geom_consistency=true / geometric | 相同 |
| image_undistorter (s) | 25.458 | 29.358 | +3.900 |
| patch_match_stereo (s) | 643.736 | 638.834 | −4.902 |
| stereo_fusion (s) | 61.612 | 63.275 | +1.663 |
| poisson_mesher (s) | 191.600 | 148.099 | −43.501 |
| 峰值显存 (MiB) | 1979 | 1979 | 0 |
| fused.ply 点数 | 3,327,898 | 3,368,012 | +40,114 (+1.21%) |
| Poisson 顶点 / 三角面 | 4,759,528 / 9,432,050 | 4,820,312 / 9,554,102 | +60,784 / +122,052 |
| Accuracy @ 1 cm | 0.818564 | 0.737469 | −0.081095 |
| Completeness @ 1 cm | 0.319291 | 0.325007 | +0.005716 |
| F1 @ 1 cm | 0.459391 | 0.451177 | −0.008214 |
| F1 @ 2 cm | 0.669326 | 0.669676 | +0.000350 |
| F1 @ 5 cm | 0.820659 | 0.824972 | +0.004313 |
| F1 @ 10 cm | 0.889868 | 0.891357 | +0.001489 |
| F1 @ 20 cm | 0.936371 | 0.937993 | +0.001622 |
| F1 @ 50 cm | 0.981741 | 0.982631 | +0.000890 |

解读：2400 px 下 Independent 与 Known-Pose 同样高度接近：F1@1cm 0.4512 vs 0.4594（−0.0082），2–50 cm 容差下 Independent 略高（+0.0004 ～ +0.0043）；Accuracy@1cm 较低（0.737 vs 0.819）但 Completeness 略高（0.325 vs 0.319）。两个分辨率呈现一致规律：独立 SfM 对齐模型带来的位姿差异（相机中心 mean 3.9 mm）对官方 fused 点云 F1 的影响在 1 cm 严格容差下约 −0.003（1200 px）至 −0.008（2400 px），其余容差在 ±0.010 内。**Independent 与 Known-Pose 是四次独立运行，各自指标只能引用自身运行，不得互相替代。**

## 9. 点云和网格可视化检查材料与 AI 侧复核

### 9.1 已有材料（Known-Pose）

- `D:\KynorbitHandoff\R001\previews\`：1200 px 6 视角 `fused_*.png` / `mesh_*.png`（1600×1000，Open3D 0.20.0 离屏，相机参数在 `fused_preview_meta.json` / `mesh_preview_meta.json`）。
- `previews\verify\`：44 张输入照片联系表与 3 张原图样例；对齐后的激光真值渲染 `gt_*.png`、同机位 `fused_samecam_*.png`、三栏对照 `compare_perspective_overview.jpg` / `compare_top.jpg`；`camera_coverage.json`（相机覆盖统计）；`distance_stats.json`（近似最近点距离，仅用于视觉复核，非官方指标）；`README.md` 说明判读方法。
- `previews\hi2400\`：2400 px 四栏/三栏对照 `compare_hi_*.jpg`、单张渲染 `hi_fused_raw_*` / `hi_fused_clean_*` / `hi_mesh_*`、`gt_*`、仅预览用 SOR 点云 `fused_sor.ply`（3,227,170 点）、`README.md`。
- 交互查看器：`D:\KynorbitHandoff\R001\review-interactive.html`（自包含 WebGL，约 8 MB，GT/2400/1200 图层、误差热图、覆盖热图、距离统计）与 `visual-review.html`（验收指南）。

### 9.2 新增材料（Independent 1200 / 2400）

- `artifacts/previews-indep-1200/`：`compare_indep_1200_{perspective_overview,top,detail,front}.jpg` 与 8 张单视角 PNG（同相机参数、同渲染脚本）。
- `artifacts/previews-indep-2400/`：`compare_indep_2400_{perspective_overview,top,detail,front}.jpg` 与 8 张单视角 PNG（`indep_hi_fused_clean_*` / `indep_hi_mesh_*`，同相机参数、同渲染脚本；Independent 2400 的 `fused.ply` / `meshed-poisson.ply` 大文件留在本机 handoff）。
- 渲染记录：`render.log`（保留在本机 handoff `previews\indep-1200\` / `previews\indep-2400\`）。

### 9.3 AI 侧几何完整性诊断（不替代人工验收）

脚本：`D:\KynorbitHandoff\R001\scripts\known_pose_integrity.py`、`indep_integrity.py`；结果：`D:\KynorbitHandoff\R001\closeout\known_pose_geometry_integrity.json`、`indep_sfm_dense_1200_geometry_integrity.json`。点云 SOR 参数 `nb_neighbors=20, std_ratio=2.0`（与仅预览过滤一致）；DBSCAN 在 5 cm 体素降采样上 `eps=0.15 m, min_points=8`。

| 指标 | Known-Pose 1200 | Known-Pose 2400 | Independent 1200 | Independent 2400 |
|---|---:|---:|---:|---:|
| fused 点数 | 919,083 | 3,327,898 | 930,779 | 3,368,012 |
| 原始 AABB 对角线 (m) | 88.56 | 90.91 | 87.37 | 90.92 |
| SOR 离群点比例 | 3.392% | 3.027% | 3.521% | 3.090% |
| SOR 后 AABB 尺寸 (m) | 49.53 × 39.47 × 6.20 | 49.43 × 44.85 × 6.13 | 49.49 × 39.48 × 6.29 | 49.33 × 41.69 × 6.07 |
| 5 cm 体素 DBSCAN 簇数 | 357 | 350 | 319 | 357 |
| 最大簇占比 | 71.2% | 80.8% | 80.3% | 80.7% |
| ≥1% 簇数量 | 3 | 3 | 2 | 3 |
| Poisson 顶点 / 三角面 | 1,650,952 / 3,242,615 | 4,759,528 / 9,432,050 | 1,695,077 / 3,330,103 | 4,820,312 / 9,554,102 |
| 网格 AABB 尺寸 (m) | 33.57 × 29.54 × 5.01 | 41.27 × 39.52 × 5.74 | 33.47 × 29.95 × 5.09 | 41.60 × 39.70 × 5.67 |
| 网格总表面积 (m²) | 646.28 | 1191.22 | 632.64 | 1189.31 |
| 水密 / 边流形 / 点流形 | 否 / 是 / 是 | 否 / 是 / 是 | 否 / 是 / 是 | 否 / 是 / 是 |
| 边界边数 | 59,183 | 86,578 | 59,945 | 86,200 |
| 边界环数（最大环边数） | 39（36,565） | 74（60,232） | 39（25,700） | 87（46,857） |
| 连通分量数（最大分量三角面占比） | 48（79.4%） | 184（97.4%） | 52（75.0%） | 171（97.4%） |
| ≥1% 三角面的分量数 | 6 | 1 | 5 | 1 |
| 零面积三角面比例 | 3.27e-5 | 4.20e-5 | 3.99e-5 | 4.18e-5 |

AI 观察（基于实际查看 `compare_*.jpg`、`hi_*.png`、`indep_*.png` 与上表）：

1. **布局与配准**：GT 激光扫描、Known-Pose 1200/2400 与 Independent 1200 在 overview/top/front 视角下轮廓与主要结构（地面、卷帘门、黄黑警示柱、绿色料箱、墙体、走廊）位置一致；Independent 1200 进入 Dense 后与 Known-Pose 同机位渲染几乎重合，说明对齐模型在 Dense 中保持了参考坐标系。
2. **孔洞/未观测区**：所有网格均非水密，存在大面积未覆盖区域（最大边界环 2.5 万–6 万条边）；地面中段、远端及边缘有明显空洞，属于 44 张照片视角覆盖不足（`camera_coverage.json`：真值采样点中位仅 4 个相机可见，≥3 相机占 92.7%；GSD 全分辨率 1.35 mm，2400 px 为 3.49 mm，1200 px 为 6.98 mm）。
3. **漂浮噪点/离群点**：原始 `fused.ply` 的 AABB 远大于真实场景（约 87–91 m 对角线），SOR 移除 3.0%–3.5% 的离群点后仍约 64–67 m；DBSCAN 显示除主簇外存在数百个小簇，说明融合点云中存在长距离漂浮碎片。原始 `fused.ply` 未修改，官方指标基于原始点云。
4. **Poisson Mesh 伪影**：1200 px 网格 48 个分量、最大分量仅 79.4% 三角面；2400 px 网格最大分量升至 97.4%（主表面更连通），但网格 AABB 与总面积显著增大（646 → 1191 m²），在边界/背景方向出现更明显的翼状外扩与鼓包；2400 px 仍存在边缘鼓包与孔洞。两个分辨率下均无 >2 面共享的非流形边，零面积三角面可忽略。
5. **分辨率差异**：2400 px 相比 1200 px 明显更锐利完整（官方 F1@1cm 0.239 → 0.459，Completeness@1cm 0.143 → 0.319，点数 0.92M → 3.33M），但代价是显存峰值 535 → 1979 MiB、耗时约 2.5 倍、以及更宽的 Poisson 外扩。Independent 2400 与 Known-Pose 2400 的拓扑诊断几乎一致（最大分量 97.4% vs 97.4%，面积 1189.3 vs 1191.2 m²，边界环 87 vs 74），说明独立 SfM 对齐模型没有改变 Poisson 表面的整体形态与伪影分布。
6. **Known-Pose 既有预览是否足够**：足以支持人工判断（已有同机位 GT/fused/mesh 三/四栏对照、单视角渲染、交互查看器与覆盖/距离统计）；本轮补充了独立 SfM-Dense 的同机位对照，并补充了上表的几何完整性诊断。
7. **限制**：预览为无纹理点云着色（defaultUnlit）或顶点色光照网格（defaultLit），不是带纹理的新视角渲染；GT 渲染使用 0.02 m 体素降采样；未计算 PSNR/SSIM/LPIPS；上述均为 AI 侧观察，**不构成 Human Visual Acceptance**。

## 10. 执行时间、显存及资源消耗

| 运行 | 总耗时（重建 + 评价） | 峰值显存 | GPU 利用率峰值 | 最低可用内存 | 备注 |
|---|---|---:|---:|---:|---|
| Independent Sparse（CPU） | 4 分 04 秒 | 未使用 GPU | — | — | 8 逻辑 CPU，4 线程 |
| Known-Pose 1200 | 约 6 分（25.8 + 248.7 + 19.1 + 54.1 + 评价约 196 s） | 535 MiB | 100% | 20,797 MB | `dense-mvs-wsl-resource-monitor.csv`（102 采样） |
| Known-Pose 2400 | 约 19 分（25.5 + 643.7 + 61.6 + 191.6 + 评价 196 s） | 1979 MiB | 99% | 17,363 MB | `resource-monitor.csv`（312 采样） |
| Independent 1200 | 约 9 分 15 秒（25.3 + 245.8 + 19.1 + 58.0 + 失败 build 33.5 s + 单独评价约 174 s） | 511 MiB | 97% | 20,733 MB | `independent-sfm-dense-1200-resource-monitor.csv`（116 采样） |
| Independent 2400 | 约 17 分 50 秒（29.4 + 638.8 + 63.3 + 148.1 + 单独评价约 181 s） | 1979 MiB | 100% | 17,725 MB | `independent-sfm-dense-2400-resource-monitor.csv`（270 采样） |

## 11. 失败、异常、限制及未完成事项

1. **Runner `--run-evaluator` 内嵌 `docker build` 失败（环境限制，未改代码）**：Independent 1200 运行时 Runner 在 `build_eth3d_evaluator` 步骤执行 `docker build`，BuildKit 访问 `registry-1.docker.io` 解析 `ubuntu:22.04` 元数据超时（exit 1，33.457 s）。本机已有同一固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`，因此官方评价改用同一镜像、同一参数单独执行（与 Known-Pose 1200/2400 的评价方式一致），结果真实有效。该次 `run_manifest.json` 保留 `status = FAILED` 原始记录，未手工改写；重建步骤全部 `SUCCESS`。Independent 2400 因此未传 `--run-evaluator`，避免重复同一环境失败。
2. **未修改代码**：本轮没有修改 Runner、稀疏脚本或测试；CI `49784002469`（`200c05a`）与 `49783711500`（`94103aa`）为既有 PASS，重型步骤 skipped，不构成新的 GPU/Dense 运行证明。
3. **Poisson Mesh 未单独做官方几何评价**：官方 ETH3D evaluator 只对 `fused.ply`；Mesh 仅有本报告的拓扑/连通性/面积诊断与同机位渲染，不得把 fused F1 当作 Mesh 质量分数。
4. **2400 px Poisson mesh 与部分大文件不在 Git**：`meshed-poisson-2400.ply` 等 >100 MB 文件沿用既有 GitHub Release `r001-artifacts-2026-12-16` 方案；本轮 Independent 2400 的 `fused.ply` / `meshed-poisson.ply` 留在本机 handoff（`D:\KynorbitRuns\R001\independent-sfm-dense-2400\`），未上传 Release（如需公开讨论可另行追加）。
5. **未做位姿/尺度再优化**：Known-Pose 直接使用官方标定与位姿；Independent 使用对齐后的独立 SfM 模型，未做 BA 精修或 MVS 位姿优化。
6. **视觉验收未完成**：`Human Acceptance` 保持 `PENDING`，需用户查看 `visual-review.html` / `review-interactive.html` 与 `previews\` 后给出 PASS / PARTIAL / FAIL。
7. **数据许可限制**：ETH3D `delivery_area` 为 CC BY-NC-SA 4.0，仅非商业实验/研究；本轮所有派生产物同样受该许可约束。
8. **未启动项**：未启动 R-002 VGGT、R-003 3DGS、G-001 M2，未冻结 G-001 测试集帧编号/阈值，未拆分专业仓库（符合本轮禁止事项）。

## 12. 最终 G0 状态及后续建议

**G0 状态：实验执行与数值评价完成，人工视觉验收待用户确认。**

- 代码/Runner：已有修复与回归测试在 CI `49783711500` / `49784002469` PASS（重型步骤 skipped）。
- Known-Pose Dense：1200/2400 px 历史证据完整、未被覆盖；AI 侧复核与补充诊断完成。
- Independent SfM → Dense：本机 CPU Sparse SfM → 对齐 → 独立 Dense（1200、2400）→ 官方 fused 点云评价全部真实执行并留存命令、日志、manifest、哈希与输出。
- Mesh：独立拓扑/连通性诊断与同机位渲染完成；未做官方几何评价。
- Human Acceptance：**PENDING**（等待用户）。

后续建议（按优先级）：

1. 用户查看现有预览与交互查看器，对 R-001 给出 PASS / PARTIAL / FAIL；若仅部分接受，指出具体问题（孔洞、鼓包、精度或覆盖）。
2. 可选：为 `run_r001_mvs.py --run-evaluator` 增加“复用已存在固定镜像、跳过 `docker build`”的显式选项（本轮未改代码；如需要可做最小改动 + 回归测试）。
3. 若需要公开 Independent 2400 的点云/网格，再把大文件作为 Release 资产追加，并更新 `RELEASE-SHA256SUMS.txt`。
4. R-001 证据闭环后再推进 R-002（先核验 VGGT-Omega 权重许可，做 4–6 图 smoke test）与 R-003（先冻结 train/validation/held-out split）；R-003 对照时使用一致的 COLMAP 相机与稀疏点模型。
5. 按用户建议顺序继续 G-001 M1（实例分割、平面拟合、相机假设、尺度来源、时序一致性），在 `RENDER-FIDELITY-TESTSET.json` 冻结前不进入 M2。

## 附录 A：本轮实际执行的关键命令

```bash
# 1) Independent CPU Sparse SfM（WSL）
python3 kynorbit-lab/scripts/run_colmap_sparse.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output /mnt/d/KynorbitRuns/R001/independent-sfm \
  --colmap /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --max-image-size 1600 --max-features 8192 --threads 4

# 2) 对齐模型转 TXT
colmap model_converter \
  --input_path /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_models/threshold_0.5 \
  --output_path /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_model_text \
  --output_type TXT

# 3) Independent Dense 1200（含失败的 Runner 内嵌 evaluator build）
python3 kynorbit-lab/scripts/run_r001_mvs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output-root /mnt/d/KynorbitRuns/R001/independent-sfm-dense-1200 \
  --download-manifest /mnt/d/KynorbitData/ETH3D/archives/download_manifest.json \
  --colmap-exe /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --geom-consistency \
  --input-model /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_model_text \
  --input-model-aligned-to-reference \
  --run-poisson-mesher --run-evaluator \
  --alignment-file /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval/scan_alignment.mlp

# 4) 用已构建固定镜像单独运行官方 evaluator（1200；2400 同形参）
docker run --rm \
  --mount type=bind,source=/mnt/d/KynorbitData/ETH3D/extracted/delivery_area,target=/data,readonly \
  --mount type=bind,source=/mnt/d/KynorbitRuns/R001/independent-sfm-dense-1200/R-001_20261216T120247Z,target=/out \
  kynorbit/eth3d-multiview-evaluation:r001-0daa4f4 \
  --reconstruction_ply_path /out/workspace/dense/fused.ply \
  --ground_truth_mlp_path /out/ground_truth_evaluation.mlp \
  --tolerances 0.01,0.02,0.05,0.1,0.2,0.5 \
  --accuracy_cloud_output_path /out/evaluation/accuracy \
  --completeness_cloud_output_path /out/evaluation/completeness

# 5) Independent Dense 2400（不含 --run-evaluator，评价单独执行）
python3 kynorbit-lab/scripts/run_r001_mvs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area \
  --output-root /mnt/d/KynorbitRuns/R001/independent-sfm-dense-2400 \
  --download-manifest /mnt/d/KynorbitData/ETH3D/archives/download_manifest.json \
  --colmap-exe /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --gpu-index 0 --max-image-size 2400 --cache-size-gb 4 --geom-consistency \
  --input-model /mnt/d/KynorbitRuns/R001/independent-sfm/aligned_model_text \
  --input-model-aligned-to-reference \
  --run-poisson-mesher \
  --alignment-file /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval/scan_alignment.mlp
```

WSL 调用脚本（本机 Git 外）：`D:\KynorbitHandoff\R001\wsl\run_sparse_g0.sh`、`convert_aligned_model.sh`、`run_indep_dense_1200.sh`、`eval_indep.sh`、`run_indep_dense_2400.sh`、`eval_indep_2400.sh`、`render_indep_previews.sh`、`render_indep_2400.sh`。

## 附录 B：证据路径索引

- 本机运行目录（Git 外）：`D:\KynorbitRuns\R001\independent-sfm\`、`independent-sfm-dense-1200\R-001_20261216T120247Z\`、`independent-sfm-dense-2400\R-001_20261216T121257Z\`。
- 本机 handoff：`D:\KynorbitHandoff\R001\`（`wsl\` 控制脚本与日志、`closeout\` 诊断 JSON、`previews\indep-1200\`、`previews\indep-2400\`、资源监控 CSV、既有 `previews\` / `official-evaluation\`）。
- 仓库公开证据（<100 MB）：`04-experiments/R-001-ETH3D/artifacts/` 下 `independent-sfm/`、`independent-dense-1200/`、`independent-dense-2400/`、`previews-indep-1200/`、`previews-indep-2400/`，校验值见 `SHA256SUMS.txt`。
- 既有 Known-Pose 证据：`artifacts/dense-1200/`、`dense-2400/`、`evaluation-1200/`、`evaluation-2400/`、`previews-1200/`、`previews-2400/` 及 Release `r001-artifacts-2026-12-16`。
