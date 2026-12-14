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
| `kynorbit-lab` | 实验编排、基准、复现脚手架 | P1 种子已准备，独立远端仓库待创建 |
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

- P0 总控仓库验收已完成：身份信息已校准，GitHub Actions 已启用。
- 远端 master 合并基线包含 76 个文件。
- 合并后的 GitHub Actions 验证已通过：注册表校验、仪表盘再生成一致性和 diff 检查全部成功。
- Lab 仓库种子位于 `templates/lab-repository/`；独立远端仓库仍待创建（见 [Issue #3](https://github.com/Vin535LFJ/Kynorbit/issues/3)）。
- R-001 已登记 ETH3D 数据来源和 CC BY-NC-SA 4.0 非商业研究条件，数据尚未下载，重建尚未运行（见 [Issue #4](https://github.com/Vin535LFJ/Kynorbit/issues/4)）。
- 没有专业项目达到拆分门槛；`kynorbit-recon` 必须等待 R-001 的真实结果。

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
