# Kynorbit 项目治理与规划文档索引

## 决策与架构约束

- [待决事项与决策记录](../09-dashboard/OPEN-DECISIONS.md)：DEC-001～DEC-026 的决策状态与项目负责人批准记录。
- [ADR-0015：Scene Graph、Object Instance 与 Runtime Persistence](../07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md)：ACCEPTED；定义 Runtime Scene Document、身份、Transform 和持久化边界。

## 新成员必读：项目全景与上手路径

| 顺序 | 文档 | 你将了解什么 |
|---|---|---|
| 1 | [总体架构总览](KYNORBIT-OVERALL-ARCHITECTURE.md) | 项目目标、整体架构、核心对象、产品闭环 |
| 2 | [系统上下文与数据流](KYNORBIT-SYSTEM-CONTEXT.md) | 用户、外部工具、数据流、系统边界和失败边界 |
| 3 | [技术路线图](KYNORBIT-TECHNOLOGY-ROADMAP.md) | 技术栈、技术演进、选型准入条件 |
| 4 | [产品阶段路线图](KYNORBIT-PRODUCT-ROADMAP.md) | A–E 能力、P0–P5 阶段与用户可见里程碑 |
| 5 | [工程路线图](KYNORBIT-ENGINEERING-ROADMAP.md) | WP-0–WP-5、RT 任务、DoR/DoD 和执行顺序 |
| 6 | [能力矩阵](KYNORBIT-CAPABILITY-MATRIX.md) | A–E 当前证据、成熟度和主要缺口 |
| 7 | [项目当前状态](KYNORBIT-PROJECT-STATUS.md) | Git/PR/CI、Runtime、实验进展、接手检查清单 |
| 8 | [风险登记册](KYNORBIT-RISK-REGISTER.md) | 架构、数据、许可、质量与协作风险 |


先从本页进入项目文档。权威基线和 ACCEPTED ADR 不得直接覆写；路线图确定阶段顺序，ADR 确定架构约束。

## 权威与规范
- [REFERENCE-BASELINE-v1.2.md](REFERENCE-BASELINE-v1.2.md)：权威长期基线。
- [CHARTER.md](CHARTER.md)：使命与愿景。
- [SCOPE.md](SCOPE.md)：范围和边界。
- [../AGENTS.md](../AGENTS.md)：Agent 执行约束。
- [../07-decisions/ADR/](../07-decisions/ADR/)：架构决策。

## 已批准战略与架构
- [PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)：长期混合 3D 平台方向 + 垂直切片优先。
- [ARCHITECTURE-BLUEPRINT-v0.2.md](ARCHITECTURE-BLUEPRINT-v0.2.md)：总体架构、Scene Graph、Runtime 与多表示。
- [KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md](KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md)：技术调研与仓库事实修订。
- [ARCHITECTURE-BLUEPRINT-v0.2.md](ARCHITECTURE-BLUEPRINT-v0.2.md)：总体架构、Scene Graph、Runtime 与多表示。
- [KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md](KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md)：技术调研与仓库事实修订。

## 交付规划与研发流程
- [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)：唯一阶段执行入口；包含垂直切片路线、RT-005 Lite 条件和 Qoder 建议采纳矩阵。
- [DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)：需求到发布、DoR/DoD、PR/CI。
- [RUNTIME-V0.1-IMPLEMENTATION-SPEC.md](RUNTIME-V0.1-IMPLEMENTATION-SPEC.md)：Runtime v0.1 开发规格。
- [RUNTIME-V0.1-BACKLOG.md](RUNTIME-V0.1-BACKLOG.md)：Runtime v0.1 可开发任务切片和 DoR/DoD。
- [RUNTIME-CODEBASE-INVENTORY-2026-12-21.md](RUNTIME-CODEBASE-INVENTORY-2026-12-21.md)：RT-001 对现有 Viewer、Manifest、Scene Package、测试和 Runtime 扩展点的只读盘点。
- [REQUIREMENT-TRACEABILITY-v0.2.md](REQUIREMENT-TRACEABILITY-v0.2.md)：现有需求映射和 Runtime 新需求（§9 为 RT-002 设计阶段映射）。
- [PROJECT-STATUS-BASELINE-2026-12-21.md](PROJECT-STATUS-BASELINE-2026-12-21.md)：核验事实快照。
- [LOCAL-EXECUTION-BASELINE.md](LOCAL-EXECUTION-BASELINE.md)：RT-002 启动时的本地仓库/测试/文档差异核验基线（历史快照）。
- [RT-002-DELIVERY-REVIEW.md](RT-002-DELIVERY-REVIEW.md)：RT-002 交付审查报告（设计范围、文件清单、ADR-0015 一致性、测试证据、RT-004 输入/边界；不声称 RT-004 完成）。
- [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)：RT-002 Scene Graph / Object Instance / 持久化设计（设计交付待评审；遵循 ADR-0015 ACCEPTED；Runtime 未实现）。
- [RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)：Runtime Transform 数学约定与 golden 测试规格（设计交付待评审；遵循 ADR-0015 ACCEPTED：右手系、Y-up、米制目标、列向量、row-major、wxyz、TRS）。
- [ADR-0015-REVIEW-PROPOSAL.md](ADR-0015-REVIEW-PROPOSAL.md)：ADR-0015 历史评审提案（ADR-0015 已于 2026-12-21 ACCEPTED；保留为设计审查记录）。
- [RUNTIME-V0.1-IMPLEMENTATION-TASKS.md](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md)：RT-003～RT-009 可执行任务单（RT-004 已合并；RT-005 Lite 等待切片需求）。

## 维护规则
1. PROPOSED 不自动成为 ACCEPTED。
2. 权威基线和 ACCEPTED ADR 不直接覆写；通过新版本/新 ADR 提案。
3. 状态必须引用真实 commit/run/evidence。
4. 每次更新同步本索引和变更记录。
5. 规划日期是目标，不是完成事实。
