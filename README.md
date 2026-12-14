# Kynorbit

**AI-native 3D World Creation & Reconstruction**

Kynorbit 是面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

- 总控仓库：[Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- 默认分支：`master`
- 项目 ID：`KYN-PROGRAM`

本仓库是总控与唯一项目索引，不承载所有专业项目代码，也不存放大型数据集或模型权重。

## 从哪里开始

1. 阅读 [START_HERE.md](START_HERE.md)。
2. 阅读项目章程和范围。
3. 查看项目、实验、数据集注册表。
4. 查看当前总控状态。
5. 运行 `python scripts/validate_program.py`。

## 项目拓扑

| 仓库 | 职责 | 状态 |
|---|---|---|
| `kynorbit-lab` | 实验编排、基准、复现脚手架 | P1 建立中，仓库尚未创建 |
| `kynorbit-recon` | 静态实景重建 | 由 R-001 结果决定 |
| `kynorbit-motion` | 动态重建 | PLANNED |
| `kynorbit-forge` | 程序化创造 | PLANNED |
| `kynorbit-core` | 稳定公共契约 | DEFERRED |
| `kynorbit-studio` | 预览、编辑和验收工作台 | DEFERRED |

## 核心原则

- 问题驱动，不追逐名词。
- Mesh、Point Cloud、Gaussian、SDF、Rig、Motion、Video 多表示并存。
- 先实验，后抽象。
- 静态检查、真实运行、GPU 渲染和视觉/几何验收分别记录。
- 数据、模型、纹理和代码依赖分别登记来源与许可。
- 不把计划、实现和验证结果混为一谈。

## 当前状态

- 总控远端已存在，默认分支为 `master`。
- 远端审计确认 64 个原始文件、4 项实验、3 个数据集登记。
- P0 身份校准与 CI 在独立 PR 中推进。
- Lab 种子模板放在 `templates/lab-repository/`，独立远端仓库待创建。
- R-001 已登记 ETH3D 数据来源与许可，数据尚未下载，重建尚未运行。
- 没有专业项目达到拆分门槛。

## 本地验证

```bash
python scripts/validate_program.py
python scripts/generate_dashboard.py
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
