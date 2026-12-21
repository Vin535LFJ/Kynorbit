# R-001 验收标准

## 数据输入与预检
- [x] 用户确认本轮 ETH3D 使用仅限 CC BY-NC-SA 4.0 非商业实验/研究。
- [x] 两个官方归档在临时 GitHub Runner 下载、解压并记录 SHA-256。
- [x] 44 张图像有效，1 个 PINHOLE 相机，44 条位姿，44/44 图像名匹配。
- [x] scan1.ply、scan2.ply 和原始 scan_alignment.mlp 通过预检。
- [x] 本机下载数据并完成 SHA-256 复验（由本机 AI 执行）。
  - 2026-12-16 本机完成：`D:\KynorbitData\ETH3D\archives\sha256_check.txt`，两个归档 SHA-256 与任务单一致；`preflight_wsl.json` 状态 `PREFLIGHT_PASS_NOT_RECONSTRUCTED`。

数据证据：[Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)。

## CPU Sparse SfM 与对齐
- [x] 独立 CPU COLMAP 真实运行。
- [x] 44/44 张图像注册，产生 15,820 个稀疏点。
- [x] 保存特征提取、匹配、Mapper 日志和二进制/文本模型。
- [x] 参考相机中心对齐通过，mean error 3.798 mm，median 3.559 mm。
- [x] 导出 independent aligned sparse PLY，记录文件大小与 SHA-256。

端到端运行：[Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651)。证据：[artifact 16869314846](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651/artifacts/16869314846)。

## 官方几何评价
- [x] 固定版本 ETH3D evaluator 构建成功。
- [x] 使用原始 scan_alignment.mlp 对 aligned independent sparse PLY 运行官方 evaluator。
- [x] 保存 1 / 2 / 5 / 10 / 20 / 50 cm 的 Accuracy / Completeness / F1 和原始输出。
- [ ] 用户定义 sparse baseline 的质量门槛并决定是否接受（运行测量完成不自动代表达到项目质量要求）。

## 稠密重建
- [x] 在有 CUDA 的本机运行 PatchMatch Stereo。
- [x] Stereo Fusion 输出非空 fused point cloud。
- [x] 按质量决定是否运行 Poisson mesher / texture pipeline。
- [x] 对 dense 输出运行 ETH3D 官方几何评价。
- [x] 记录点数、面数、文件大小、耗时、峰值 RAM / VRAM。

本机证据（2026-12-16，WSL2 Ubuntu 24.04 + RTX 4060 Laptop 8 GB，COLMAP 3.13.0 CUDA）：
- 运行目录：`D:\KynorbitRuns\R001\dense-mvs-wsl\R-001_20261216T033635Z\`；manifest 同目录 `run_manifest.json`。
- PatchMatch Stereo（geom_consistency，max_image_size 1200）248.714 s；Stereo Fusion 19.079 s；Poisson mesher 54.069 s；峰值显存 535 MiB，最低可用内存 20,797 MB。
- `fused.ply` 919,083 点（带色，24,815,475 bytes）；`meshed-poisson.ply` 1,650,952 顶点 / 3,242,615 三角面（73,523,359 bytes）。
- 官方 evaluator（ETH3D/multi-view-evaluation commit `0daa4f4`，镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`）对 `fused.ply` 评价：F1 at 1/2/5/10/20/50 cm = 0.238976 / 0.50399 / 0.751091 / 0.847509 / 0.91564 / 0.972993（Accuracy / Completeness 见 `LOCAL-DENSE-RESULTS.md`）。
- 完整 handoff：`D:\KynorbitHandoff\R001\`（`official-evaluation/results.json`、`run-summary.md`、`SHA256SUMS.txt`）。

## Independent SfM → Dense（G0 收口，2026-12-16）

- [x] 本机 CPU COLMAP 3.13.0 独立 Sparse SfM 真实运行（WSL2，不使用官方位姿作为输入）：44/44 图像注册，15,773 稀疏点；`artifacts/independent-sfm/`。
- [x] `model_aligner` 对齐成功（首次尝试 `--alignment_max_error 0.5`）：mean 3.877 mm / median 3.522 mm；独立复核 44/44 相机中心 mean 3.877 mm / max 8.999 mm，旋转 mean 0.0277°（`alignment_check.json`）。
- [x] 成功的对齐模型转为 COLMAP TXT（`aligned_model_text/`，44 条位姿、15,773 点，记录三个文件 SHA-256）。
- [x] 用当前 Runner 的 `--input-model` + `--input-model-aligned-to-reference` 在全新目录运行 Independent Dense 1200 px（`camera_pose_source = INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE`，`geom_consistency=true → geometric`），重建阶段全部 SUCCESS。
- [x] 对 Independent 1200 px `fused.ply` 运行官方 ETH3D evaluator：Accuracy / Completeness / F1 已记录（`artifacts/independent-dense-1200/evaluation/results.json`）。
- [x] Independent Dense 2400 px 对照运行（同一对齐模型、全新目录）及官方评价（`artifacts/independent-dense-2400/`）。
- [x] 同机位对照预览与点云/网格几何完整性诊断（`artifacts/previews-indep-1200/`、`artifacts/previews-indep-2400/`、`G0-CLOSEOUT-REPORT.md` §9）。
- [x] 与 Known-Pose Dense 分栏对照，不混写（`G0-CLOSEOUT-REPORT.md` §8）。
- [x] Runner 回归测试在最新 CI 中通过（run `49783711500`、`49784002469`；重型步骤 skipped）。
- [x] 用户对 Known-Pose / Independent 预览作最终 Human Visual Acceptance（PASS / PARTIAL / FAIL）：**2026-12-18 记录为 PARTIAL**（`R-001-VISUAL`：known_pose = PARTIAL，independent_sfm = PARTIAL；依据验收包与 3D 交互评审；见 `09-dashboard/HUMAN-ACCEPTANCE.json`）。
- [x] Poisson Mesh 的独立质量门槛由用户/项目定义：**2026-12-18 记录为 PARTIAL**（`R-001-MESH-GATE` = PARTIAL：Mesh 仅作为展示资产带保留地接受，非水密/有孔洞/边缘外扩；未定义定量 Mesh 门槛，不用于几何测量或打印；官方 fused F1 仍不适用于 Mesh）。

## B1.1 courtyard 独立多相机 SfM-Dense（TR-005-C，2026-12-19）

- [x] `run_colmap_sparse.py --camera-configuration auto`（自动 `multi`）在 courtyard 真实运行：4 个 PINHOLE 相机逐相机内参写入 `database.db` 并校验，mapper 不细化内参。
- [x] 独立 SfM 注册 38/38 图像（camera 0/1/2/3 = 1/23/2/12），24,717 稀疏点；对齐前模型与官方相机中心平均距离 8.33 m（确认非复制位姿）。
- [x] `model_aligner` 首次阈值 0.5 m 成功：mean 4.572 mm / median 3.276 mm；独立复核 38/38 相机中心 max 19.3 mm。
- [x] 对齐模型转 COLMAP TXT，经 `run_r001_mvs.py --input-model ... --input-model-aligned-to-reference`（1200 px、`geom_consistency=true → geometric`、cache 4 GB、Poisson）在全新 Git 外目录完成 Dense：`fused.ply` 695,808 点，Poisson Mesh 1,362,955 顶点 / 2,671,391 面。
- [x] 官方 evaluator（commit `0daa4f4`，本地固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`）对 `fused.ply` 评价：Accuracy / Completeness / F1@1/2/5/10/20/50 cm 全部记录（`artifacts/courtyard-independent-dense-1200/evaluation-results.json`；F1@5cm 0.736094）。
- [x] 与 Known-Pose courtyard 运行（`artifacts/courtyard-dense-1200/`）分别记账、不混用；明确官方分数只评价点云，不当作 Mesh 质量分数。
- [x] 逐场景固定视角/新视角预览与统一报告（TR-005-D，2026-12-20）：office/courtyard 固定官方相机视角 + 新视角预览与 `mesh-diagnostics.json`（`artifacts/*-independent-dense-1200/previews/`、`mesh-diagnostics.json`；delivery_area 沿用 `previews-*` 并补 `artifacts/independent-dense-1200/mesh-diagnostics.json`）；三场景统一报告 `TR-005-MULTI-SCENE-REPORT.md`；B1.1 多场景出口 A–D 完成 → TR-005 `DONE`；TR-005-E / TR-006 `facade` held-out 未做（`BLOCKED`，facade 未下载/未调参）。
- [ ] courtyard 人工视觉验收（PENDING，由用户给出）。

## 视觉与拆分
- [x] 导出固定视角 PNG（全景、正面、左右、顶部、细节）。
- [x] AI 侧检查孔洞、漂浮点、墙地连续性、结构扭曲、纹理质量及新视角伪影（`G0-CLOSEOUT-REPORT.md` §9，不替代用户结论）。
- [ ] 用户查看预览并明确接受后才标记 VISUAL_VERIFIED / ACCEPTED。
- [ ] sparse + dense 结果可复现、质量达标且职责边界清晰后，才考虑独立 `kynorbit-recon`。

视觉校验材料：`D:\KynorbitHandoff\R001\previews\`（6 视角 `fused_*.png` / `mesh_*.png`）、`previews\verify\`（输入照片总览、对齐后的激光真值渲染、同机位三栏对照）、`previews\hi2400\`（2400 px 四栏对照）、`previews\indep-1200\` / `previews\indep-2400\`（Independent 同机位对照）、`review-interactive.html` / `visual-review.html`；Git 内副本见 `artifacts/previews-1200/`、`artifacts/previews-2400/`、`artifacts/previews-indep-1200/`、`artifacts/previews-indep-2400/`。

R-001 当前状态：**数据预检、CPU sparse baseline（Actions）、本机独立 Sparse SfM、Known-Pose Dense 1200/2400、Independent SfM-Dense 1200/2400、官方 fused 点云评价（四次运行分开记账）、Poisson mesh、固定视角与同机位对照预览、AI 侧几何完整性诊断均已完成；用户视觉验收已于 2026-12-18 记录：点云视觉 PARTIAL（Known-Pose / Independent 均 PARTIAL），Mesh 质量门槛 PARTIAL（仅作展示资产带保留地接受，未定义定量门槛）。记录为 PARTIAL，不是完整 PASS。** 详细记录见 `G0-CLOSEOUT-REPORT.md`、`LOCAL-DENSE-RESULTS.md`、`SPARSE-BASELINE-RESULTS.md` 与 `09-dashboard/HUMAN-ACCEPTANCE.json`。
