# Kynorbit

**AI-native 3D World Creation & Reconstruction**

Kynorbit 是面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

- 总控仓库：[Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- 默认分支：`master`
- 项目 ID：`KYN-PROGRAM`

本仓库负责总控与唯一项目索引。当前 `kynorbit-lab/` 作为完整、自包含的专业项目目录暂存在这里；用户准备好时再将目录内容推送为独立仓库。

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| [`kynorbit-lab/`](kynorbit-lab/) | 实验编排、基准、复现脚手架 | 已建立并通过 CI；独立远端由用户稍后推送 |
| `kynorbit-recon` | 静态实景重建 | 等待 R-001 真实几何/视觉证据 |
| `kynorbit-motion` | 动态重建 | PLANNED |
| `kynorbit-forge` | 程序化创造 | PLANNED |
| `kynorbit-core` | 稳定公共契约 | DEFERRED |
| `kynorbit-studio` | 预览、编辑和验收 | DEFERRED |

## 当前状态

- P0 总控基线已完成并通过 GitHub Actions。
- P1 `kynorbit-lab/` 正式目录已经合并到 master。
- 用户确认 ETH3D 本轮只用于非商业实验研究。
- R-001 实际下载探测确认只需两个官方归档：图像包中包含 COLMAP calibration；scan_eval 包中包含 scan_alignment.mlp、scan1.ply、scan2.ply。
- GitHub 临时 Runner 曾真实下载两个归档并记录 SHA-256；当前 PR 正把真实解压与数据 preflight 自动化。
- 用户本机环境、COLMAP 重建、官方几何评价和视觉验收尚未宣称完成。
- `kynorbit-recon` 必须等 R-001 实际证据达到拆分门槛后再创建。

## 本地验证

~~~bash
python scripts/validate_program.py
python -m unittest discover -s kynorbit-lab/tests -v
~~~

## 重要入口

- [START HERE](START_HERE.md)
- [技术地图](01-knowledge/TECHNOLOGY-MAP.md)
- [项目注册表](03-projects/PROJECT-REGISTRY.json)
- [实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)
- [数据集注册表](05-datasets/DATASET-REGISTRY.json)
- [质量门槛](06-quality/ACCEPTANCE-GATES.md)
- [总控状态](09-dashboard/PROGRAM-STATUS.md)
