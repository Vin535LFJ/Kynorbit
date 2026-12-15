# Kynorbit

**AI-native 3D World Creation & Reconstruction**

Kynorbit 是面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

- 总控仓库：https://github.com/Vin535LFJ/Kynorbit
- 默认分支：master
- 项目 ID：KYN-PROGRAM

本仓库负责总控与唯一项目索引。当前 kynorbit-lab/ 作为完整、自包含的专业项目目录暂存在这里；用户准备好时再将目录内容推送为独立仓库。这里不存放大型数据集或模型权重。

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| kynorbit-lab/ | 实验编排、数据、基准、复现和结果评估 | 正式目录已建立；独立远端由用户稍后推送 |
| kynorbit-recon | 静态实景重建 | 等待 R-001 真实证据，不提前创建 |
| kynorbit-motion | 动态重建 | PLANNED |
| kynorbit-forge | 程序化创造 | PLANNED |
| kynorbit-core | 稳定公共契约 | DEFERRED |
| kynorbit-studio | 预览、编辑和验收 | DEFERRED |

## 当前状态

- P0 总控仓库验收通过。
- P1 实验工作区已在 kynorbit-lab/ 建立，独立仓库拆分按用户安排暂缓。
- 用户已于 2026-12-15 确认本轮 ETH3D R-001 仅用于非商业实验和研究；这不授权商业使用。
- P2 有三归档下载器、真实数据预检器、COLMAP MVS runner、scan_alignment MLP 变换保留器和固定源码 commit 的 ETH3D 官方 evaluator Dockerfile。
- 上一版本的模拟数据与安全测试通过 CI；当前 MVS/evaluator 变更以 PR CI 为准。
- 真实 ETH3D 数据尚未下载，COLMAP 尚未运行，官方几何指标和视觉验收均不存在。助手执行容器对 www.eth3d.net DNS 解析失败；用户本机网络可独立尝试。
- P3 kynorbit-recon 必须等待真实 R-001 重建、官方几何评分和实际预览结果。

## 本地验证

~~~powershell
python scripts/validate_program.py
python scripts/generate_dashboard.py
python -m unittest discover -s kynorbit-lab/tests -v
~~~

详细执行说明见 kynorbit-lab/START_HERE.md。
