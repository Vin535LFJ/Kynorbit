# Kynorbit

**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

Kynorbit 长期建设混合式三维世界技术平台，组合专业创建/重建算法、原生场景表示、资产与场景组织、渲染交互和质量评估。短期采用 **Hybrid Platform + Vertical Slice First**：总体架构先行，分阶段落地；每个阶段同时交付一项技术能力、一个模块和一个真实端到端场景。

## 项目可视化首页

- [Kynorbit 项目指挥台](https://vin535lfj.github.io/Kynorbit/)：以时间线、阶段卡片、任务状态和架构图查看项目当前进度（源码 [`docs/index.html`](docs/index.html)，GitHub Pages 已部署）。
- [核心文档一致性审计](00-program/DOCUMENT-CONSISTENCY-AUDIT-2026-12-23.md)：权威文档分工、已发现冲突和当前状态口径。

## 唯一项目入口

- [START HERE](START_HERE.md)：新成员与 AI Agent 的最短接手路径。
- [项目战略](00-program/PROJECT-STRATEGY-v1.0.md)：长期方向、产品价值与边界。
- [总体架构蓝图（PROPOSED）](00-program/ARCHITECTURE-BLUEPRINT-v0.2.md)：长期架构参考；已接受约束以 ADR / REFERENCE-BASELINE 为准。
- [分阶段交付路线图](00-program/DELIVERY-ROADMAP-v1.0.md)：当前唯一阶段排序和 Gate。
- [当前活动 Backlog](00-program/ACTIVE-BACKLOG.md)：唯一可执行任务入口。
- [研发工作流](00-program/DEVELOPMENT-WORKFLOW-v1.0.md)：DoR、DoD、测试、证据、验收和发布规则。
- [规划变更记录](00-program/PLAN-CHANGELOG.md)：项目路线和执行策略的连续变更记录。
- [知识索引](01-knowledge/INDEX.md)：技术知识、工程经验、实验和决策索引。

## 核心事实入口

- [权威长期基线](00-program/REFERENCE-BASELINE-v1.2.md)、[项目章程](00-program/CHARTER.md)、[范围边界](00-program/SCOPE.md)、[愿景与 A–E 能力](00-program/VISION.md)。
- [接受的架构决策](07-decisions/ADR/)。
- 项目、实验和数据状态：03-projects、04-experiments、05-datasets 中的机器可读登记。
- [质量门槛](06-quality/ACCEPTANCE-GATES.md)、[人工验收状态](09-dashboard/HUMAN-ACCEPTANCE.json)及其证据。
- [自动生成的项目看板](09-dashboard/PROJECT-OVERVIEW.md)仅汇总 Registry 和状态文件，不代表实时 GitHub 状态。

## 不可违反的开发原则

1. 先设计总体职责、模块边界、接口契约和验收，再实现。
2. 每阶段必须有真实场景；模块没有接入场景，不算阶段交付。
3. 尽早集成；CI、真实运行、质量评估、可复现性和人工验收分开记录。
4. Mesh、Point Cloud、Gaussian、NeRF、Rig/Motion 等表示按各自能力保留，不强行统一成 Mesh。
5. 权重、数据、代码、素材、标注和输出分别核验许可。
6. 不创建重复规划文档或第二套状态 Tracker；规划变化追加到 PLAN-CHANGELOG 并更新权威文件。

## 当前阶段

RT-004 Runtime Scene 生产契约已合并。当前阶段为 Stage 2 — Vertical Slice 001 实现：Runtime Scene v0.1 builder 与 Viewer 只读接入已合并，下一步是用户本机真实 Scene Package 重建、浏览器 E2E 和人工视觉验收。RT-005 不自动全量启动；只有切片明确需要时才实施最小范围。当前阶段和任务以 Delivery Roadmap 与 Active Backlog 为准。

## 本地基础验证

本地基础验证命令见研发工作流及子项目说明；不要把 CI 检查写成 GPU 或真实场景运行证据。

仓库中保留的实验报告、数据清单、测试 Fixtures 和人工验收材料是证据，不应当作过时过程文档批量删除。
