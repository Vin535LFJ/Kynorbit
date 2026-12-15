# Kynorbit

**AI-native 3D World Creation & Reconstruction**

Kynorbit 是面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

- 总控仓库：https://github.com/Vin535LFJ/Kynorbit
- 默认分支：`master`
- 项目 ID：`KYN-PROGRAM`

本仓库负责总控与唯一项目索引。当前 `kynorbit-lab/` 是完整、自包含的项目目录；用户准备好时再将目录内容推送为独立仓库。原始数据、模型权重和实验输出不进入 Git。

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| [`kynorbit-lab/`](kynorbit-lab/) | 实验编排、数据、基准、复现和评估 | 正式目录已建立；独立远端由用户稍后推送 |
| `kynorbit-recon` | 静态实景重建 | 等待 Dense MVS、可复现预览和用户视觉验收 |
| `kynorbit-motion` | 动态重建 | PLANNED |
| `kynorbit-forge` | 程序化创造 | PLANNED |
| `kynorbit-core` | 稳定公共契约 | DEFERRED |
| `kynorbit-studio` | 预览、编辑和验收 | DEFERRED |

## 当前状态（2026-12-15）

- P0 总控仓库验收通过。
- P1 `kynorbit-lab/` 实验工作区已建立并通过 CI；用户以后自行拆出独立仓库。
- 用户已确认 ETH3D 本轮仅用于 CC BY-NC-SA 4.0 许可范围内的非商业实验和研究。
- P2 已在临时 GitHub Actions runner 上真实下载 ETH3D 两个官方归档，并通过 44 张图像、PINHOLE 标定、44 条位姿和两个 scan_eval PLY 的真实数据预检。
- 原始数据没有进入 Git，也没有被保留为用户本地副本。
- R-001 已完成真实 CPU COLMAP sparse SfM：44/44 图像注册、15,820 点、参考相机中心对齐 mean 3.798 mm，并通过官方 ETH3D sparse geometry evaluator。
- Dense MVS、dense 官方几何评价、Mesh/纹理输出和用户视觉验收尚未完成。
- `kynorbit-recon` 仍不提前创建；待 Dense MVS、预览与用户验收形成证据闭环后再拆分。

## 项目原则

- 问题驱动，不追逐名词。
- Mesh、Point Cloud、Gaussian、SDF、Rig、Motion、Video 多表示并存。
- 先实验，后抽象。
- 静态检查、真实运行、GPU 渲染和视觉/几何验收分开记录。
- 数据、模型、纹理和代码依赖分别登记来源与许可。
- 不把计划、代码实现、模拟测试和真实结果混为一谈。

## 本地验证

```powershell
py -3.11 scripts/validate_program.py
py -3.11 scripts/generate_dashboard.py
py -3.11 -m unittest discover -s kynorbit-lab/tests -v
```

## 重要入口

- [START HERE](START_HERE.md)
- [技术地图](01-knowledge/TECHNOLOGY-MAP.md)
- [参考架构](02-architecture/REFERENCE-ARCHITECTURE.md)
- [项目注册表](03-projects/PROJECT-REGISTRY.json)
- [实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)
- [数据集注册表](05-datasets/DATASET-REGISTRY.json)
- [质量门槛](06-quality/ACCEPTANCE-GATES.md)
- [总控状态](09-dashboard/PROGRAM-STATUS.md)
- [本机 R-001 执行任务单](kynorbit-lab/experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md)
