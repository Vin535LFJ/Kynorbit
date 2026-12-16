> **SUPERSEDED — 2026-12-16.** This was the original handoff for the first local Known-Pose Dense MVS run. That work is complete: 1200px/2400px Dense MVS, official fused-point-cloud evaluation, Poisson meshes and previews are recorded in 04-experiments/R-001-ETH3D/LOCAL-DENSE-RESULTS.md. Do not follow the old step 5 command to rerun Known-Pose Dense. For remaining closeout work, use G0-R001-CLOSEOUT-HANDOFF.md. This file is retained as historical execution context.

---

# R-001 本机执行任务单（交给本地 AI）

你是 Kynorbit 的本地工程代理，拥有 Windows 文件系统、GPU 和桌面程序权限。CPU sparse SfM 与 sparse 官方几何评价已由 GitHub Actions 完成。你的主要任务是把 ETH3D delivery_area 推进到本机 GPU Dense MVS、dense 官方几何评价和可视化预览。请实际执行，不要只写计划。

## 0. 已完成的远端 baseline（不要误报为本机结果）

端到端运行：https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651
证据包：https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651/artifacts/16869314846

- ETH3D delivery_area：44 张有效图、1 个 PINHOLE 相机、44 条位姿、44/44 文件名匹配，scan1.ply / scan2.ply 和 scan_alignment.mlp。
- 独立 CPU COLMAP 3.7 sparse SfM：44/44 images registered，15,820 sparse points。
- 特征提取 43.64 s；Exhaustive matching 176.46 s；Mapper 26.02 s。
- 相机中心对齐：mean error 3.798 mm；median error 3.559 mm。
- 独立模型官方 F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.00438226 / 0.0208218 / 0.102607 / 0.234048 / 0.427125 / 0.738638。
- 上述是 sparse baseline，严格容差下 coverage 很低；不能把它写成 dense reconstruction 或完整场景质量通过。

用户确认本轮 ETH3D 只用于 CC BY-NC-SA 4.0 许可范围内的非商业实验和研究。不得用于商业项目、商业训练或商业服务。

两个官方归档 SHA-256：
- delivery_area_dslr_undistorted.7z: 9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3
- delivery_area_dslr_scan_eval.7z: 8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2

历史目标机器配置 RTX 4060 8GB VRAM / 32GB RAM，必须重新实测。GitHub hosted runner 没有 NVIDIA GPU。原始数据未保存到用户本机；artifact 只包含模型、报告和日志，不包含原始数据。

所有原始数据、数据库、缓存、MVS 输出、截图、模型和 evaluator 输出均放在 Git 工作树外；禁止提交原始数据、大型 PLY 或模型权重。

## 1. 先读规则并审计本机状态

阅读根目录 START_HERE.md、AGENTS.md、03-projects/PROJECT-REGISTRY.json、03-projects/PROJECT-STATUS.json，再阅读 kynorbit-lab/START_HERE.md、kynorbit-lab/AGENTS.md、kynorbit-lab/PROJECT_STATUS.json。

执行 git status --short、git branch --show-current、git log -5 --oneline。不要 reset、clean 或覆盖用户未提交文件；若工作树非干净，保留并报告。以 master 最新远端为准；本任务单在 PR #13 合并后从 master 读取。

## 2. 环境盘点

执行并保存输出：
- py -3.11 --version
- py -3.11 kynorbit-lab/scripts/check_environment.py
- nvidia-smi
- colmap -h（版本、CUDA 能力、完整路径）
- 7z / 7zz 版本
- docker version（若安装）
- 磁盘可用空间、系统 RAM、GPU 型号 / 显存 / 驱动版本

若缺少工具，报告准确缺失项并按用户授权安装。不能把 GitHub runner 的硬件数据写成本机结果。

## 3. 获取和校验数据

GitHub Actions 原始数据仅在 ephemeral runner，未保存到本机。如本机没有两个已校验归档：

    $ArchiveRoot = "D:\KynorbitData\ETH3D\archives"
    $ExtractRoot = "D:\KynorbitData\ETH3D\extracted"
    New-Item -ItemType Directory -Force $ArchiveRoot, $ExtractRoot | Out-Null
    py -3.11 kynorbit-lab/scripts/download_eth3d.py --output $ArchiveRoot --accept-license

用 7-Zip 将两个归档解压到同一个 ExtractRoot：

    7z x "$ArchiveRoot\delivery_area_dslr_undistorted.7z" "-o$ExtractRoot" -y
    7z x "$ArchiveRoot\delivery_area_dslr_scan_eval.7z" "-o$ExtractRoot" -y
    $DataRoot = Join-Path $ExtractRoot "delivery_area"
    py -3.11 kynorbit-lab/scripts/validate_r001_dataset.py --data-root $DataRoot

核对两个归档 SHA-256 与本任务单顶部值；不一致时停止并调查。下载 manifest 位于 $ArchiveRoot\download_manifest.json。图像归档已包含 calibration 文件，不需要第三个 calibration archive。

## 4. CPU sparse baseline

默认跳过。远端已完成 44/44 独立 sparse SfM、对齐和官方评价。若为了本机复现或与本机 COLMAP 版本做对照而重跑，必须使用独立目录并与远端 baseline 分开记账，不可覆盖或替代远端结果。

## 5. RTX 4060 Dense MVS

先读 kynorbit-lab/scripts/run_r001_mvs.py 和 kynorbit-lab/experiments/R-001-ETH3D/EXTERNAL-TOOLS.md，确认本机 COLMAP CUDA 能力与参数兼容。以 8GB 显存保守配置开始，不开启 geometric consistency：

    $RunRoot = "D:\KynorbitRuns\R001"
    New-Item -ItemType Directory -Force $RunRoot | Out-Null
    py -3.11 kynorbit-lab/scripts/run_r001_mvs.py --data-root $DataRoot --output-root "$RunRoot\dense-mvs" --download-manifest "$ArchiveRoot\download_manifest.json" --colmap-exe colmap --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --run-poisson-mesher --run-evaluator --alignment-file "$DataRoot\dslr_scan_eval\scan_alignment.mlp"

该 runner 先用 ETH3D 提供的标定/位姿做 image undistortion，再运行 PatchMatch Stereo + Stereo Fusion；这是与远端独立 sparse baseline 分开记录的 dense pipeline。它会将 dense fused PLY 交给 pinned ETH3D evaluator，并保留原始 MLP 的 scan transforms。

如 CUDA OOM：保存完整日志、峰值显存和失败 manifest；依次把 max-image-size 降到 1000、800；每次只改一个参数并使用独立输出目录；不得把 CPU fallback 写成 GPU MVS 成功。

成功后确认 fused PLY 和 mesh（如请求）非空，记录点数、面数、文件大小、耗时、峰值 RAM / VRAM。

## 6. 官方几何评价

Dense MVS 命令已通过 --run-evaluator 请求固定版本 ETH3D evaluator，并通过 --alignment-file 指向原始 scan_alignment.mlp。保持 scan1 / scan2 原始变换，禁止 identity 合并。Docker 构建或运行失败时保留完整日志；不得用自写近似 Chamfer 指标冒充 ETH3D 官方 F1。单独报告 dense output 的 Accuracy、Completeness、F1，容差 1 / 2 / 5 / 10 / 20 / 50 cm；与远端 sparse baseline 分开比较。

## 7. 预览与视觉检查

用 MeshLab、Blender 或 Open3D 打开 fused PLY / Poisson mesh，生成透视全景、正面、左侧、右侧、顶部和局部细节。检查孔洞、漂浮点、墙地连续性、边缘噪声、结构扭曲、纹理与新视角伪影。结论写 PASS / PARTIAL / FAIL 并列出缺陷。截图不代表用户已接受；必须用户查看后才可标记 VISUAL_VERIFIED / ACCEPTED。

## 8. 回传

在 Git 工作树外形成 handoff 目录，至少含 environment.txt、preflight.json、dense-mvs、official-evaluation、previews、run-summary.md、SHA256SUMS.txt。记录完整命令、软件版本、归档 SHA-256、耗时、退出码、点数 / 面数、文件大小、峰值 RAM / VRAM、官方指标、预览和失败重试。

不要创建 kynorbit-recon 独立仓库。先将真实 dense 结果和预览交给用户审阅；只有结果质量达标、可复现且用户接受后，才建议拆分专业仓库。

现在开始执行，不要仅返回计划。不能完成的步骤要给出准确错误、日志和剩余工作。