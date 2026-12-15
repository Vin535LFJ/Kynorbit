# R-001 本机执行任务单（交给本地 AI）

你是 Kynorbit 的本地工程代理，拥有 Windows 文件系统、GPU 和桌面程序权限。任务是把 ETH3D delivery_area 从“真实数据预检通过”推进到“本机 GPU Dense MVS + 官方几何评价 + 可视化预览”。请实际执行，不要只写计划。

## 事实和约束

- 总控仓库：Vin535LFJ/Kynorbit；Lab 在 kynorbit-lab/ 目录内，用户以后自行拆分。
- GitHub Actions 真实预检：44 张图、1 个 PINHOLE 相机、44 条位姿、44/44 图像名匹配、scan1.ply / scan2.ply 和官方 scan_alignment.mlp。
- 用户确认本轮 ETH3D 只用于 CC BY-NC-SA 4.0 许可范围内的非商业实验和研究。不得用于商业项目、商业训练或商业服务。
- 两个归档 SHA-256：
  - delivery_area_dslr_undistorted.7z: 9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3
  - delivery_area_dslr_scan_eval.7z: 8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2
- calibration 文件已在图像归档中，不需要第三个归档。
- 目标机器历史配置 RTX 4060 8GB VRAM / 32GB RAM；必须实测，不能把历史配置写成本次检测结果。
- 所有数据、模型、缓存、数据库、截图和评估产物放在 Git 工作树外，不得提交原始数据、大型 PLY 或模型权重。

## 1. 读取规则并审计本机状态

阅读根目录 START_HERE.md、AGENTS.md、03-projects/PROJECT-REGISTRY.json、03-projects/PROJECT-STATUS.json，再阅读 kynorbit-lab/START_HERE.md、kynorbit-lab/AGENTS.md、kynorbit-lab/PROJECT_STATUS.json。

执行 git status --short、git branch --show-current、git log -5 --oneline。不要 reset、clean 或覆盖用户未提交文件；若工作树非干净，保留并报告。

## 2. 环境盘点

执行并保存输出：py -3.11 --version、py -3.11 kynorbit-lab/scripts/check_environment.py、nvidia-smi、colmap -h、7z / 7zz 版本、docker version（若安装）、磁盘可用空间、系统 RAM、GPU 型号/显存/驱动版本。

若缺少工具，记录准确缺失项，不要把静态检查冒充环境验证。

## 3. 获取与校验数据

如本机没有两个已校验归档：

```powershell
$ArchiveRoot = "D:\KynorbitData\ETH3D\archives"
$ExtractRoot = "D:\KynorbitData\ETH3D\extracted"
New-Item -ItemType Directory -Force $ArchiveRoot, $ExtractRoot | Out-Null
py -3.11 kynorbit-lab/scripts/download_eth3d.py --output $ArchiveRoot --accept-license
```

用 7-Zip 将两个归档解压到同一个 ExtractRoot，按实际压缩包目录确认 DataRoot：

```powershell
7z x "$ArchiveRoot\delivery_area_dslr_undistorted.7z" "-o$ExtractRoot" -y
7z x "$ArchiveRoot\delivery_area_dslr_scan_eval.7z" "-o$ExtractRoot" -y
$DataRoot = Join-Path $ExtractRoot "delivery_area"
py -3.11 kynorbit-lab/scripts/validate_r001_dataset.py --data-root $DataRoot
```

预检必须得到 PREFLIGHT_PASS_NOT_RECONSTRUCTED。核对 SHA-256；若不一致，先调查。下载 manifest 位于 $ArchiveRoot\download_manifest.json。

## 4. CPU sparse（若 GitHub 尚无成功 evidence artifact）

```powershell
$RunRoot = "D:\KynorbitRuns\R001"
New-Item -ItemType Directory -Force $RunRoot | Out-Null
py -3.11 kynorbit-lab/scripts/run_colmap_sparse.py --data-root $DataRoot --output "$RunRoot\cpu-sparse" --max-image-size 1600 --max-features 8192 --threads 4 --timeout-seconds 3600
```

保存 manifest、日志、PLY 和 SHA-256，记录实际注册图像数；不得预先填写 44/44。若相机中心对齐失败，不能把未对齐点云直接与 scan_eval 算 F1。

## 5. RTX 4060 Dense MVS

先读 kynorbit-lab/scripts/run_r001_mvs.py 和 kynorbit-lab/experiments/R-001-ETH3D/EXTERNAL-TOOLS.md。以 8GB 显存保守配置开始，不启用 geometric consistency：

```powershell
py -3.11 kynorbit-lab/scripts/run_r001_mvs.py --data-root $DataRoot --output-root "$RunRoot\dense-mvs" --download-manifest "$ArchiveRoot\download_manifest.json" --colmap-exe colmap --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --run-poisson-mesher
```

若 CUDA OOM：保存完整日志与显存信息；依次把 max-image-size 降到 1000、800；每次只改一个参数且使用独立输出目录；不得把 CPU fallback 写成 GPU 成功。确认 fused PLY、mesh 非空，记录点数/面数和文件大小。

## 6. 官方几何评价

使用仓库固定版本 ETH3D evaluator，并保留原始 scan_alignment.mlp 的扫描变换。不得以 identity 简单合并 scan1 / scan2。Docker 构建或运行失败时保留日志；不得用自写近似 Chamfer 指标冒充官方 F1。记录 Accuracy、Completeness、F1，容差 1 / 2 / 5 / 10 / 20 / 50 cm。

## 7. 预览与视觉检查

用 MeshLab、Blender 或 Open3D 打开 fused PLY / Poisson mesh，生成透视全景、正面、左右侧、顶部、局部细节 PNG。检查孔洞、漂浮点、墙地完整性、边缘噪声、结构扭曲和新视角伪影。结论写 PASS / PARTIAL / FAIL 并列出缺陷。截图不代表用户已接受，必须用户看过后才可标记 VISUAL_VERIFIED / ACCEPTED。

## 8. 回传

在 Git 工作树外形成 handoff 目录，至少含 environment.txt、preflight.json、cpu-sparse、dense-mvs、official-evaluation、previews、run-summary.md、SHA256SUMS.txt。记录机器环境、软件版本、归档 SHA-256、完整命令、耗时、退出码、注册图像数、点数/面数、RAM/VRAM、官方指标、预览和失败重试。

不要创建 kynorbit-recon 独立仓库。等真实 dense 结果、官方评价和预览给用户审阅后，再讨论拆分。现在开始执行；不能完成时提供准确错误、日志和剩余工作。
