# Kynorbit Lab

实验编排、数据基准、可复现执行与结果评估工作区。

本目录是完整、自包含的 Lab 项目目录，暂存在总控仓库中；不是独立 GitHub 仓库，用户准备好时自行拆出并推送。

## 职责

- 管理实验定义、数据版本、SHA-256 与许可证。
- 提供环境盘点、数据获取、数据预检和可复现执行脚本。
- 分别记录运行结果、几何精度、视觉质量、性能和失败原因。
- 原始数据、缓存、数据库、模型、重建输出和 Docker 镜像必须在 Git 工作树之外。

## R-001 当前状态（2026-12-16）

R-001 必须区分两条 Dense 输入路线，不得混写。

### 已验证：Independent CPU Sparse SfM

- GitHub Actions #49524130651：COLMAP 3.7 CPU-only，44/44 图像注册，15,820 稀疏点。
- 参考相机中心对齐 mean 3.798 mm / median 3.559 mm。此值是相机中心配准误差，不是场景表面几何误差。
- 官方 ETH3D sparse F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.00438226 / 0.0208218 / 0.102607 / 0.234048 / 0.427125 / 0.738638。
- 原始数据在 GitHub hosted runner 临时环境，未保留在用户电脑；本机后续已另行获取和校验数据。

### 已验证：Known-Pose Dense MVS

此路线使用 ETH3D 官方提供的相机和位姿，不是从独立 SfM 输出的模型继续计算。

- 本机 WSL2 Ubuntu 24.04 + RTX 4060 Laptop 8GB + COLMAP 3.13.0 CUDA。
- 1200px：fused.ply 919,083 点；Poisson mesh 1,650,952 顶点 / 3,242,615 三角形；官方 evaluator 对 fused.ply 的 F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.238976 / 0.503990 / 0.751091 / 0.847509 / 0.915640 / 0.972993。
- 2400px：fused.ply 3,327,898 点；Poisson mesh 4,759,528 顶点 / 9,432,050 三角形；官方 evaluator 对 fused.ply 的 F1：0.459391 / 0.669326 / 0.820659 / 0.889868 / 0.936371 / 0.981741。
- 官方指标只评价 fused point cloud，不评价 Poisson Mesh。Mesh 需要单独的几何检查/评价。
- 结果、日志、资源和对照图在 04-experiments/R-001-ETH3D/ 与本机 D:\KynorbitHandoff\R001\。

### 已验证：Independent SfM → Dense（本机，2026-12-16）

- 本机 WSL2 CPU COLMAP 3.13.0 独立 SfM：44/44 注册，15,773 稀疏点；`model_aligner` 首次尝试（0.5）对齐成功，mean 3.877 mm / median 3.522 mm（独立复核 44/44，max 8.999 mm）。
- 对齐模型转 TXT 后由当前 Runner 的 `--input-model` + `--input-model-aligned-to-reference` 在全新目录运行 Dense（`geom_consistency=true → geometric`）。
- 1200px：fused.ply 930,779 点；官方 fused F1（1 / 2 / 5 / 10 / 20 / 50 cm）= 0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127。
- 2400px：fused.ply 3,368,012 点；官方 fused F1 = 0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631。
- 1200px 运行中 Runner 内嵌 `docker build` 因离线访问 Docker Hub 超时失败，官方评价用同一固定镜像单独执行；详见 `04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md`。

### 仍待完成

- 用户视觉验收（2026-12-18 记录）：点云 PARTIAL、Mesh 门槛 PARTIAL（不是完整 PASS；见 `09-dashboard/HUMAN-ACCEPTANCE.json`）。
- Poisson Mesh 的独立质量门槛：用户记录 PARTIAL（仅展示资产带保留地接受，未定义定量门槛；官方 fused F1 不适用于 Mesh）。
- Dense Runner 的 PatchMatch / Stereo Fusion 参数映射已修复，回归测试在 CI run `49783711500` / `49784002469` PASS（重型步骤 skipped）。

原始数据许可：ETH3D delivery_area，CC BY-NC-SA 4.0；用户仅确认本轮非商业实验和研究。不得用于商业用途。

## 实验入口

- R-001 总体说明：experiments/R-001-ETH3D/README.md
- R-001 验收：04-experiments/R-001-ETH3D/ACCEPTANCE.md
- R-001 Known-Pose Dense 结果：04-experiments/R-001-ETH3D/LOCAL-DENSE-RESULTS.md
- R-001 G0 收口报告（Known-Pose 复核 + Independent SfM-Dense）：04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md
- R-001 历史首次 Dense handoff：experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md（已被 G0 收口任务单取代，不要按旧命令重跑）
- R-001 新 G0 任务单：experiments/R-001-ETH3D/G0-R001-CLOSEOUT-HANDOFF.md
- R-002 VGGT-Omega：04-experiments/R-002-VGGT-OMEGA/
- R-003 3DGS：04-experiments/R-003-3DGS/

## 快速开始

    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    py -3.11 -m pip install --upgrade pip
    py -3.11 -m unittest discover -s tests -v
    py -3.11 scripts/check_environment.py
