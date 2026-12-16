# G0 — R-001 收口任务单（交给本地 AI）

**状态：** EXECUTED_2026-12-16 — 实验执行、独立 SfM-Dense 1200/2400 与官方评价已完成；用户视觉验收仍为 PENDING（本任务单保留为原始执行规格）。执行结果见 `04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md`。  
**目标：**保留并验收既有 Known-Pose Dense 证据，修复 Runner 配置不一致，完成 Independent SfM → Dense 的独立对照，并等待用户对预览作最终视觉验收。

> 本任务不是重新执行第一轮 Known-Pose Dense。已有 1200px / 2400px Dense、官方 fused point cloud 评价、Poisson Mesh 和预览均为有效历史证据。所有新运行必须使用新的独立目录，不得覆盖历史结果。

## 0. 规则与工作区检查

1. 阅读根 START_HERE.md、AGENTS.md、03-projects/PROJECT-STATUS.json，Lab START_HERE.md、AGENTS.md、PROJECT_STATUS.json，以及 R-001 README、ACCEPTANCE、LOCAL-DENSE-RESULTS。
2. 审计 git status --short、git branch --show-current、git log -5 --oneline。不要 reset、clean 或覆盖用户未提交文件；以最新 master 为准。
3. 所有数据、COLMAP 模型、数据库、缓存、MVS 输出、评价点云、日志与预览继续放在 Git 工作树之外。
4. 本轮 ETH3D 仅限用户确认的 CC BY-NC-SA 4.0 非商业实验/研究用途。

## 1. Runner 修复与回归测试

本轮远端代码已修复 PatchMatch / Stereo Fusion 配置映射：
- geom_consistency=true → stereo_fusion --input_type geometric。
- geom_consistency=false → stereo_fusion --input_type photometric。
- Run Manifest 同时记录 PatchMatch 和 Stereo Fusion 的实际配置。

自定义独立 SfM 模型路线新增：
- --input-model <COLMAP_TEXT_MODEL_DIR>：使用包含 cameras.txt、images.txt、可选 points3D.txt 的文本模型。
- 使用自定义模型执行 ETH3D 官方 scan_eval 时，必须同时传 --input-model-aligned-to-reference。这是调用方对模型已对齐到 ETH3D 提供相机中心坐标系的明确声明；不能对未对齐的 SfM 世界坐标直接运行官方评分。

在 Lab 根目录运行：

    py -3.11 -m unittest discover -s tests -p test_run_r001_mvs.py -v
    py -3.11 -m unittest discover -s tests -v

确认两种 Fusion 映射、自定义 COLMAP 文本模型输入、路径安全和原有测试均通过。记录 Commit、退出码和完整日志。

## 2. 用户视觉验收（只由用户作结论）

预览位置：
- D:\KynorbitHandoff\R001\previews\verify\：源照片、对齐 scan 真值、fused point cloud 与 Poisson Mesh 的同机位对照。
- D:\KynorbitHandoff\R001\previews\hi2400\：2400px 高分辨率对照、六视角预览和说明。
- D:\KynorbitHandoff\R001\previews\：基础 1200px 六视角预览。

请整理一个不改变证据的 review 包，列出每张图的来源、视角、使用的输出（fused / mesh）和已知限制。特别检查主体比例、孔洞、漂浮点、墙地连续性、边缘鼓包和 2400px 是否改善主要细节。

本地 AI 不得替用户填写 Human Acceptance。用户查看后由用户给出 PASS / PARTIAL / FAIL，尚未给出时保持 PENDING。

## 3. 独立 SfM → Dense MVS（新增独立运行）

### 3.1 运行独立 Sparse SfM

先确认数据目录和归档 SHA-256 仍与已记录值一致。若数据本机已存在且 SHA-256 正确，不要重复下载。

    $DataRoot = "D:\KynorbitData\ETH3D\extracted\delivery_area"
    $SparseRoot = "D:\KynorbitRuns\R001\independent-sfm"
    New-Item -ItemType Directory -Force $SparseRoot | Out-Null
    py -3.11 kynorbit-lab/scripts/run_colmap_sparse.py --data-root $DataRoot --output $SparseRoot --colmap colmap --max-image-size 1600 --max-features 8192 --threads 4

检查 colmap_manifest.json：
- status 必须为 SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS。
- 确认 44/44 或记录实际注册数；少于 44 不得隐去。
- aligned_sfm_export 必须存在。
- 检查 stages.model_aligner_attempts 中第一个成功的对齐尝试及其 output_model。
- 确认所选模型目录中有 COLMAP 模型文件。

### 3.2 导出对齐模型为 COLMAP 文本格式

run_colmap_sparse.py 的稀疏重建/对齐产物可能是二进制模型。Dense Runner 接收明确的文本模型目录，因此将同一个对齐模型转换为 TXT（不得改相机或点数据）：

    $SparseManifest = Get-Content (Join-Path $SparseRoot "colmap_manifest.json") -Raw | ConvertFrom-Json
    $AlignedAttempt = @($SparseManifest.stages.model_aligner_attempts | Where-Object { $_.exit_code -eq 0 } | Select-Object -First 1)
    if ($AlignedAttempt.Count -eq 0) { throw "No successfully aligned COLMAP model was recorded" }
    $AlignedModel = $AlignedAttempt[0].output_model
    $AlignedTextModel = Join-Path $SparseRoot "aligned_model_text"
    colmap model_converter --input_path $AlignedModel --output_path $AlignedTextModel --output_type TXT
    if (!(Test-Path (Join-Path $AlignedTextModel "cameras.txt")) -or !(Test-Path (Join-Path $AlignedTextModel "images.txt"))) { throw "Aligned TXT model incomplete" }

必须确认转换的是 model_aligner 成功输出，不是 best_model 的未对齐版本。

### 3.3 用独立对齐模型运行 Dense

第一轮先运行 1200px，以便与 Known-Pose 1200px 进行同分辨率对照。显式开启 --geom-consistency，因为已完成的 Known-Pose 实测使用 true；Runner 会自动将 Fusion 输入类型设置为 geometric。

    $DenseRoot = "D:\KynorbitRuns\R001\independent-sfm-dense-1200"
    py -3.11 kynorbit-lab/scripts/run_r001_mvs.py --data-root $DataRoot --output-root $DenseRoot --download-manifest "D:\KynorbitData\ETH3D\archives\download_manifest.json" --colmap-exe colmap --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --geom-consistency --input-model $AlignedTextModel --input-model-aligned-to-reference --run-poisson-mesher --run-evaluator --alignment-file "$DataRoot\dslr_scan_eval\scan_alignment.mlp"

检查 Run Manifest：
- camera_pose_source 必须为 INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE。
- input_model.declared_aligned_to_eth3d_reference 必须为 true。
- dense_stereo_configuration.patch_match_stereo.geom_consistency 必须为 true。
- dense_stereo_configuration.stereo_fusion.input_type 必须为 geometric。
- 所有命令、模型路径、模型文件哈希、环境、资源、产物和日志已保存。
- 官方评价只针对本次 Independent SfM-Dense 的 fused.ply；Mesh 另行检查。

只有 1200px 流程成功且没有显著资源风险，才考虑以相同对齐模型、相同 Dense 参数将 max-image-size 提高到 2400，并使用新的 independent-sfm-dense-2400 输出根目录。不要覆盖 1200px 或 Known-Pose 输出。

## 4. 结果报告

将 Known-Pose 与 Independent SfM-Dense 分栏呈现：
- Camera model 来源和模型/坐标系。
- SfM 注册图像数、Sparse 点数、对齐误差。
- Dense 配置、PatchMatch/Fusion 输入类型、运行时间、峰值 VRAM/RAM。
- fused point cloud 点数、文件 SHA-256。
- ETH3D Accuracy / Completeness / F1 @ 1/2/5/10/20/50 cm。
- Poisson Mesh 顶点/三角面/文件大小；不要引用 fused F1 当 Mesh F1。
- 六视角预览和同机位对照。
- 失败和已知限制。

所有新 Run Manifest、日志、预览与 hash 放在本机 Git 工作树外。需要向远端归档的小型报告/Manifest 先执行数据脱敏与许可检查；不要把 ETH3D 未授权大文件重新提交。

## 5. G0 出口条件

- Runner 两种几何一致性配置有自动回归测试并在 CI 通过。
- Known-Pose Dense 历史证据保持完整、不被覆盖。
- Independent SfM → Dense 使用独立对齐模型真实运行，官方评价完成，结果与 Known-Pose 分开报告；或给出有日志/证据的精确阻塞原因。
- Poisson Mesh 独立视觉/几何质量结论已记录。
- 用户完成 R-001 预览视觉验收，或明确继续保持 PENDING。
- 只有证据完整、运行可复现且用户接受后，才讨论 P3 / 独立 kynorbit-recon。

不得把 CI PASS 写成 GPU Dense 已重跑，也不得由 AI 代替用户给视觉验收。
