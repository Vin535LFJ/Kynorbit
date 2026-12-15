# Kynorbit Lab

**实验编排、数据基准、可复现执行与结果评估工作区。**

本目录是完整、自包含的 Lab 项目目录，暂存在总控仓库 Vin535LFJ/Kynorbit 中。不是独立 GitHub 仓库；用户计划在准备好时自行将其拆出并推送。

## 职责

- 管理实验定义、数据版本与许可证记录。
- 提供环境盘点、数据获取、SHA-256 校验、数据 preflight 和可复现执行脚本。
- 分开记录运行结果、几何精度、视觉质量、性能和失败原因。
- 原始数据、模型权重、缓存、重建输出和 Docker 镜像留在仓库外。

## 当前实验：R-001

- ETH3D delivery_area 静态室内重建。
- 输入：预去畸变图像、COLMAP 标定和独立 scan_eval 激光扫描。
- 工具：COLMAP PatchMatch MVS + ETH3D 官方 Multi-View Evaluation。
- 许可：用户已于 2026-12-15 确认本轮限非商业实验/研究；商业使用不在授权范围内。
- 当前状态：下载器、真实数据 preflight、MVS 运行器、官方 evaluator Dockerfile 和模拟测试已实现。真实 ETH3D 数据尚未下载，COLMAP 和几何/视觉验收尚未执行。
- 助手执行容器对 www.eth3d.net DNS 解析失败；这不是官方站点不可用的证据。应在目标 Windows 工作站运行下载命令并记录结果。

## 入口

1. 阅读 START_HERE.md 和 AGENTS.md。
2. 检查 PROJECT_STATUS.json。
3. 运行 python scripts/check_environment.py。
4. 运行 python -m unittest discover -s tests -v。
5. 按 experiments/R-001-ETH3D/README.md 获取数据并执行基线。

## 独立仓库拆分

本目录保持为普通目录，不在其中嵌套 .git。用户准备好时，将本目录内容复制到独立仓库根目录（不复制父仓库 .git），推送后把真实 URL、默认分支和初始 Commit 回填总控项目注册表。不要虚构尚不存在的远端信息。
