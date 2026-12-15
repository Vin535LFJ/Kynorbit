# Kynorbit

**AI-native 3D World Creation & Reconstruction**

Kynorbit 是面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

- 总控仓库：[Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- 默认分支：`master`
- 项目 ID：`KYN-PROGRAM`

本仓库负责总控与唯一项目索引。当前 `kynorbit-lab/` 作为一个完整、自包含的专业项目目录暂存在这里，方便先推进实验；用户准备好时再将目录内容推送为独立仓库。这里不存放大型数据集或模型权重。

## 从哪里开始

1. 阅读 [START_HERE.md](START_HERE.md)。
2. 阅读项目章程和范围。
3. 查看项目、实验、数据集注册表。
4. 查看当前总控状态。
5. 运行 `python scripts/validate_program.py`。

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| [`kynorbit-lab/`](kynorbit-lab/) | 实验编排、基准、复现脚手架 | 项目目录已建立；独立远端由用户稍后推送 |
| `kynorbit-recon` | 静态实景重建 | 由 R-001 结果决定，不提前创建 |
| `kynorbit-motion` | 动态重建 | PLANNED |
| `kynorbit-forge` | 程序化创造 | PLANNED |
| `kynorbit-core` | 稳定公共契约 | DEFERRED |
| `kynorbit-studio` | 预览、编辑和验收 | DEFERRED |

## 核心原则

- 问题驱动，不追逐名词。
- Mesh、Point Cloud、Gaussian、SDF、Rig、Motion、Video 多表示并存。
- 先实验，后抽象。
- 静态检查、真实运行、GPU 渲染和视觉/几何验收分别记录。
- 数据、模型、纹理和代码依赖分别登记来源与许可。
- 不把计划、实现和验证结果混为一谈。

## 当前状态

- P0 总控基线已完成。
- `kynorbit-lab/` 已合并到 master，包含环境检查、ETH3D 下载许可/路径保护和对应测试；合并后的 GitHub Actions 已通过（[run 49483027867](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49483027867)）。
- R-001 已登记 ETH3D 数据来源和 CC BY-NC-SA 4.0 条件；数据尚未下载，重建尚未运行（见 [Issue #4](https://github.com/Vin535LFJ/Kynorbit/issues/4)）。
- 没有专业项目达到拆分门槛；`kynorbit-recon` 必须等待 R-001 的真实结果。

## 本地验证

~~~bash
python scripts/validate_program.py
python scripts/generate_dashboard.py
python -m unittest discover -s kynorbit-lab/tests -v
~~~

## 重要入口

- [START HERE](START_HERE.md)
- [技术地图](01-knowledge/TECHNOLOGY-MAP.md)
- [参考架构](02-architecture/REFERENCE-ARCHITECTURE.md)
- [项目注册表](03-projects/PROJECT-REGISTRY.json)
- [实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)
- [数据集注册表](05-datasets/DATASET-REGISTRY.json)
- [质量门槛](06-quality/ACCEPTANCE-GATES.md)
- [总控状态](09-dashboard/PROGRAM-STATUS.md)
