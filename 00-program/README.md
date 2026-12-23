# Kynorbit 项目文件索引

本目录集中维护权威规划、架构设计、技术契约和长期基线。当前阶段/任务不从历史快照推断。

## 唯一权威执行入口

> 术语和状态优先级：战略（WHY）→ 架构提案/已接受 ADR（HOW / 约束）→ Delivery Roadmap（阶段顺序）→ Active Backlog（当前任务）→ Registry / Evidence / Human Acceptance（事实证据）。README、START HERE 和 Dashboard 只做导航/展示，不建立第二套事实。

| 文件 | 职责 |
|---|---|
| [PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md) | 长期平台定位、能力版图与当前策略 |
| [ARCHITECTURE-BLUEPRINT-v0.2.md](ARCHITECTURE-BLUEPRINT-v0.2.md) | PROPOSED 架构参考；不取代已接受 ADR / REFERENCE-BASELINE |
| [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md) | 唯一阶段顺序、阶段 Gate 与优先级 |
| [ACTIVE-BACKLOG.md](ACTIVE-BACKLOG.md) | 唯一当前可执行任务入口 |
| [DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md) | DoR/DoD、工程流程、测试、证据和发布 |
| [PLAN-CHANGELOG.md](PLAN-CHANGELOG.md) | 正式路线和规划变更的连续记录 |

## 文档一致性与导航

- [核心文档一致性审计](DOCUMENT-CONSISTENCY-AUDIT-2026-12-23.md)：当前权威层级、冲突修正和后续审计范围。

## 长期基线与系统设计

- [REFERENCE-BASELINE-v1.2.md](REFERENCE-BASELINE-v1.2.md)：长期权威技术/产品基线。
- [CHARTER.md](CHARTER.md)、[VISION.md](VISION.md)、[SCOPE.md](SCOPE.md)：使命、能力愿景、范围边界。
- [KYNORBIT-SYSTEM-CONTEXT.md](KYNORBIT-SYSTEM-CONTEXT.md)：系统上下文、外部参与者和端到端数据流。
- [KYNORBIT-RISK-REGISTER.md](KYNORBIT-RISK-REGISTER.md)：长期技术、资源和许可风险。
- [GLOSSARY.md](GLOSSARY.md)：统一术语。
- [REQUIREMENT-TRACEABILITY-v0.2.md](REQUIREMENT-TRACEABILITY-v0.2.md)：需求到 ADR、模块、测试和证据的映射。

## Runtime 设计与契约

- [RUNTIME-V0.1-IMPLEMENTATION-SPEC.md](RUNTIME-V0.1-IMPLEMENTATION-SPEC.md)：Runtime v0.1 产品目标与范围。
- [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)：Scene Graph、Object Instance 与持久化设计。
- [RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)：Transform 数学和坐标约定。
- [RT-004-PRODUCTION-CONTRACT.md](RT-004-PRODUCTION-CONTRACT.md)：Runtime Scene 生产契约设计与验证边界。
- Schema / Fixtures 位于 schemas/；实现和测试位于 kynorbit-lab/ 与 viewer/。

## 决策、研究和事实证据

- 已接受 ADR：[07-decisions/ADR](../07-decisions/ADR/)。
- 技术研究：[KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md](KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md)。
- 实验事实：04-experiments/ 的 Experiment Registry、实验 README、Run Manifest 和报告。
- 数据与许可：05-datasets/ 的 Registry、Manifest、Split、Integrity 和 License Gate。
- 质量与验收：06-quality/、09-dashboard/HUMAN-ACCEPTANCE.json、HUMAN-ACCEPTANCE-PACKET.md。
- [知识索引](../01-knowledge/INDEX.md)和[工程经验](../01-knowledge/ENGINEERING-LESSONS.md)。

历史执行 Tracker、日期状态快照、一次性交接与审查材料不再作为当前状态来源；需要审计时查看 Git 历史、PR 和对应实验原始证据。
