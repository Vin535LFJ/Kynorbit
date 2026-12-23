# Kynorbit

> **第一次接触 Kynorbit？** 从 [总体架构总览](00-program/KYNORBIT-OVERALL-ARCHITECTURE.md) 开始；再看 [当前项目状态](00-program/KYNORBIT-PROJECT-STATUS.md) 和 [START_HERE](START_HERE.md)。完整的新成员文档入口见 [项目文档索引](00-program/README.md)。


**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

Kynorbit 是一个 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

它通过 AI Agent、专业三维算法、AI 建模/重建工具、场景资产管理和实时渲染，将自然语言、图片、视频和传感器数据转化为可浏览、可组织、可评价、可迭代和可交互的数字世界。

## 项目原则

- 长期能力保持 A–E：创造、静态重建、动态人物、AI 视觉生成、渲染与交互。
- AI-First、Human-Directed：AI 执行建模和工具工作流，人负责目标、约束、反馈和最终验收。
- 使用成熟专业工具，不重复实现 COLMAP、MVS、3DGS、Blender 或渲染引擎。
- 原生表示并存：Mesh、Point Cloud、Gaussian、NeRF、Rig、Motion、Video 不强制统一成 Mesh。
- 先实验、后抽象；先有可验证交付，再提取平台模块。
- 运行成功不等于质量合格，自动视觉检查不等于人工验收。

## 当前基线

- [Kynorbit 最终定位与研发执行基线 v1.2](00-program/REFERENCE-BASELINE-v1.2.md)
- [愿景与能力目标 A–E](00-program/VISION.md)
- [Program Roadmap P0–P5 与 Engineering Gates G0–G6](00-program/ROADMAP.md)
- [技术地图](01-knowledge/TECHNOLOGY-MAP.md)
- [参考架构](02-architecture/REFERENCE-ARCHITECTURE.md)
- [实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)
- [数据集注册表](05-datasets/DATASET-REGISTRY.json)
- [统一质量门槛](06-quality/ACCEPTANCE-GATES.md)

## 当前战略与阶段交付路线

长期方向已确定为混合 3D 世界技术平台；当前执行采用垂直切片优先。阶段入口和优先级以 [分阶段交付路线图](00-program/DELIVERY-ROADMAP-v1.0.md) 为准；项目战略见 [PROJECT-STRATEGY-v1.0](00-program/PROJECT-STRATEGY-v1.0.md)，总体架构见 [ARCHITECTURE-BLUEPRINT-v0.2](00-program/ARCHITECTURE-BLUEPRINT-v0.2.md)，研发门禁见 [DEVELOPMENT-WORKFLOW-v1.0](00-program/DEVELOPMENT-WORKFLOW-v1.0.md)。

以下是保留的设计、研究和审查材料，不代表当前阶段优先级：

- [混合式三维世界平台总体设计提案 v0.1](00-program/HYBRID-3D-PLATFORM-PROPOSAL-v0.1.md)
- [需求追踪矩阵 v0.1](00-program/REQUIREMENT-TRACEABILITY-v0.1.md)
- [Benchmark 与测试策略 v0.1](04-experiments/BENCHMARK-AND-TEST-STRATEGY-v0.1.md)
- [数据集扩展与许可计划 v0.1](05-datasets/DATASET-EXPANSION-PLAN-v0.1.md)
- [AI / 开发者交接协议 v0.1](08-operations/AI-HANDOFF-PROTOCOL-v0.1.md)
- [PR #16 finding 历史审查快照与修复记录 v0.1](00-program/PR-16-CURRENT-HEAD-REVIEW-v0.1.md)（保留 95e6f5b 审查证据，并记录三个 finding 的修复与 CI 验证）

既有规划提案与决策：

- [Benchmark Suite 规划 v0.1](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)
- [总体架构与技术栈提案 v0.1](00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)
- [已固化 ADR](07-decisions/ADR/)
- [Schemas 与 fixtures](schemas/README.md)
- [Viewer 技术验证](viewer/README.md)
- [统一本地控制台](console/README.md)

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| kynorbit-lab/ | 实验编排、数据、基准、复现和评估 | monorepo 内自包含目录；独立远端暂缓 |
| kynorbit-recon | 静态实景与场景重建 | PLANNED，按实验结果决定是否拆分 |
| kynorbit-motion | 动态人物与对象 | PLANNED |
| kynorbit-forge | AI 程序化创造 | PLANNED |
| kynorbit-core | 稳定公共契约 | DEFERRED |
| kynorbit-studio | 预览、编辑与验收工作台 | DEFERRED |

## 当前状态

项目状态以当前分支的实验注册表、执行看板、Run Manifest、Quality Report 和人工验收记录为准。README 中的历史状态快照不得覆盖更新的证据。

## 当前明确不做

- 不训练通用大型 World Model。
- 不建设完整 World Orchestrator、World State 数据库或分布式 GPU 调度。
- 不开发通用物理引擎或大型自研游戏引擎。
- 不因热门模型发布而改变长期愿景。
- 不立即拆分多个独立仓库或建设完整 Studio。
- 不把神经网络设为唯一技术路线；经典 CV、几何算法、参数化建模和专业 DCC 工具都可协同。

## 本地验证

```powershell
py -3.11 scripts/validate_program.py
py -3.11 scripts/generate_dashboard.py
py -3.11 -m unittest discover -s kynorbit-lab/tests -v
```

本仓库是总控与唯一项目索引；具体实验状态以实验注册表、Run Manifest、质量报告和最新验证证据为准。
