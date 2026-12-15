# Kynorbit Lab — Start Here

## 1. 初始化环境

在 Windows PowerShell 中进入本目录：

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/check_environment.py
python -m unittest discover -s tests -v
~~~

真实重建还需要安装带 CUDA 支持的 COLMAP，并确保 colmap、nvidia-smi、7z 可在 PowerShell 中调用。若要运行官方几何评估，还需要 Docker Desktop，并给 Docker 分配足够内存（建议至少 8 GB）。

## 2. 获取 ETH3D 数据

本次 R-001 已获用户明确授权，仅用于符合 CC BY-NC-SA 4.0 的非商业实验和研究；不包含商业用途授权。下载器仍要求显式传入 --accept-license，并拒绝把数据写入 Git 工作树。

数据和结果均放在仓库外部：

~~~powershell
$DataRoot = "D:\KynorbitData\ETH3D\delivery_area"
$RunRoot = "D:\KynorbitRuns\R001"
New-Item -ItemType Directory -Force $DataRoot | Out-Null

python scripts/download_eth3d.py --output $DataRoot --accept-license

7z x "$DataRoot\delivery_area_dslr_undistorted.7z" "-o$DataRoot" -y
7z x "$DataRoot\delivery_area_dslr_calibration_undistorted.7z" "-o$DataRoot" -y
7z x "$DataRoot\delivery_area_dslr_scan_eval.7z" "-o$DataRoot" -y
~~~

三个必需归档分别提供预去畸变图像、匹配的 COLMAP 标定和独立 scan_eval 激光扫描。解压后应得到 images/dslr_images_undistorted、dslr_calibration_undistorted 和 dslr_scan_eval 等目录。多扫描场景还应包含 scan_alignment.mlp。

运行真实数据预检：

~~~powershell
python scripts/validate_r001_dataset.py --data-root $DataRoot
~~~

要求通过 44 张图像、44 条 COLMAP 位姿、PINHOLE 内参、图像引用和 scan_eval PLY 检查。预检通过不代表已经重建。

## 3. 运行 COLMAP 稠密重建和 ETH3D 官方评估

首轮为 RTX 4060 8 GB 采用保守 profile：图像长边 1200 px、4 GB PatchMatch cache、10 个采样视图、5 次迭代、window step 2，默认关闭较耗显存的 geometric consistency。

~~~powershell
python scripts/run_r001_mvs.py --data-root $DataRoot --output-root $RunRoot --run-evaluator --run-poisson-mesher
~~~

脚本会：
- 在 run 目录内复制相机/位姿模型，并按 images.txt 安全准备图像路径；不会修改原始标定。
- 运行 COLMAP image_undistorter、patch_match_stereo、stereo_fusion；可选运行 Poisson mesher。
- 固定构建指定 commit 的 ETH3D 官方 evaluator Docker 镜像。
- 保留官方 scan_alignment.mlp 的变换；多扫描缺失对齐文件时停止，不猜测矩阵。
- 运行 Accuracy、Completeness 和 F1，解析各容差结果并标记 2 cm F1。
- 保存命令、退出码、运行耗时、标准输出/错误日志、环境信息和结果 manifest。

如果 PatchMatch 出现 GPU out-of-memory，可先降低为：

~~~powershell
python scripts/run_r001_mvs.py --data-root $DataRoot --output-root $RunRoot --max-image-size 1000 --cache-size-gb 2 --run-evaluator
~~~

首轮通过后，可另外执行较高质量对照：把 max-image-size 提高到 1600 并添加 --geom-consistency。该模式会提高显存需求，必须单独记录为另一轮实验，不覆盖首轮结果。

## 4. 结果目录与验收

每次运行会生成独立的 R-001 时间戳目录，包含：
- run_manifest.json：输入、许可、配置、环境、每个阶段状态和几何指标。
- logs：每一步的命令、stdout、stderr 和退出码。
- workspace/dense/fused.ply：稠密融合点云。
- 可选 meshed-poisson.ply、evaluation accuracy/completeness PLY。
- ground_truth_evaluation.mlp：转换到 Docker /data 路径且保留官方扫描坐标变换的评估项目。

严禁把下载归档、图像、扫描、重建点云、网格、Docker 镜像或模型权重提交到 Git。真实运行、几何评分和视觉检查分开验收；CI 模拟数据测试不能代替真实 ETH3D 运行。
