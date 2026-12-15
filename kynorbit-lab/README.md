# Kynorbit Lab

**实验编排、数据基准、可复现执行与结果评估工作区。**

本目录是一个完整、自包含的 Lab 项目目录，目前暂存在总控仓库 `Vin535LFJ/Kynorbit` 中。它不是 GitHub 独立仓库；用户计划在需要时从本目录创建并推送独立的 `kynorbit-lab` 仓库。

## 职责

- 管理实验定义、数据版本与许可证记录。
- 提供环境盘点、下载校验、数据 preflight 和可复现运行脚本。
- 分别记录运行结果、几何精度、视觉质量、性能和失败原因。
- 原始数据、模型权重、缓存和生成结果留在仓库外部。

## 当前实验

- `R-001`：ETH3D `delivery_area` 室内多视角重建基线。
- 必需输入：预去畸变图像、匹配的 COLMAP 标定、独立 scan_eval 参考扫描。
- 当前状态：预检工具的合成数据测试已通过 CI；真实数据未下载，真实数据 preflight、COLMAP、几何和视觉验收均未执行。
- 数据许可：CC BY-NC-SA 4.0；仅在用户确认符合非商业研究用途后才可下载和使用。
- 独立 calibration 归档的候选地址已登记，但尚未用真实下载验证其可用性。

## 入口

1. 阅读 `START_HERE.md` 和 `AGENTS.md`。
2. 检查 `PROJECT_STATUS.json`。
3. 运行 `python scripts/check_environment.py`。
4. 运行 `python -m unittest discover -s tests -v`。
5. 阅读 `experiments/R-001-ETH3D/README.md` 后再决定是否启动数据获取。

## 独立仓库拆分

本目录保持为普通目录，不在其中嵌套 `.git`。以后创建独立仓库时，将本目录内容（不包含父仓库的 Git 元数据）复制到新仓库根目录，推送后再把真实 URL、默认分支和初始 Commit 回填总控仓库的项目注册表。不要把尚不存在的 URL 或 Commit 写入注册表。
