# Kynorbit

**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

Kynorbit 长期建设混合式三维世界技术平台，组合专业创建/重建算法、原生场景表示、资产与场景组织、渲染交互和质量评估。短期采用 **Hybrid Platform + Vertical Slice First**：总体架构先行，分阶段落地；每个阶段同时交付一项技术能力、一个模块和一个真实端到端场景。

## 项目门户

- [Kynorbit 项目门户](https://vin535lfj.github.io/Kynorbit/)：面向第一次接触项目的完整入口，介绍使命、目标、A–E 能力版图、Stage 0–4 路线、六层架构、七个专业实验、项目组合、当前 VS001 交付和术语 FAQ。
- 门户采用静态多页面结构；解释性内容位于 [`docs/data/portal-content.json`](docs/data/portal-content.json)，项目/实验/数据/人工验收状态由权威 Registry 和 Status 文件在构建时汇总。生成与校验命令见 [`docs/README.md`](docs/README.md)。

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

**Stage 0 / Stage 1 / Stage 2 均已完成，Stage 1 Gate 与 Stage 2 Gate 均已 PASS（Stage 2 Gate 于 2026-12-31 通过，机器字段 `PASSED`）。** Runtime Scene Builder 与 Viewer Adapter 已合并（PR #26），真实 ETH3D `delivery_area` Scene Package 重建与本机浏览器 E2E（VS2-03）已完成；PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 已将相机联动 XYZ 三态轴、逐层透明度/颜色与独立 Reset 带入 master。VS2-04 人工视觉审查在 2026-12-27 的 PARTIAL 历史记录之后，由项目负责人于 **2026-12-31** 完成合并后复验并确认效果符合要求：记录为 **ACCEPTED**、任务 **DONE**（第 1、2、3、6、7 项 PASS；第 4、5 项点云/Mesh 已知质量限制正式接受并保留 **PARTIAL**；整体决定 PASS）。Stage 2 Gate PASS 仅针对 VS001 非商业研究型只读审查切片：**R-001 原有视觉结论保持 PARTIAL**，第 4、5 项质量限制不消失，VS2-05 保持 **DEFERRED**，Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**（关闭须单独授权）。下一阶段 **Stage 3（重建能力验证）为 `PLANNED`**，需先制定对照与预检方案并获负责人明确开工授权。RT-005 不自动启动。当前阶段和任务以 [Delivery Roadmap](00-program/DELIVERY-ROADMAP-v1.0.md) 与 [Active Backlog](00-program/ACTIVE-BACKLOG.md) 为准。

## 本地基础验证

本地基础验证命令见研发工作流及子项目说明；不要把 CI 检查写成 GPU 或真实场景运行证据。

仓库中保留的实验报告、数据清单、测试 Fixtures 和人工验收材料是证据，不应当作过时过程文档批量删除。
