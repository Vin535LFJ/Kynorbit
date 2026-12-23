# Kynorbit 软件工程研发工作流 v1.0

- 状态：ACCEPTED / 当前有效流程（2026-12-23 项目负责人确认）
- 日期：2026-12-21
- 目的：将项目战略转化为可执行、可验证、可审查、可发布的工程流程。

## 1. 端到端流程

**产品目标 → 需求发现 → 需求定义 → 架构/ADR → Backlog → 实现 → 自动化验证 → 真实运行/评估 → 人工验收 → 发布 → 运行反馈。**

| 阶段 | 输入 | 产物 | Gate |
|---|---|---|---|
| Discover | 用户问题/目标 | Problem Statement、价值、现状证据 | 问题真实且不重复 |
| Specify | Problem Statement | Requirement、Acceptance Criteria、优先级 | 可测试、范围清楚 |
| Design | Requirement/架构 | ADR、接口/数据流、风险 | 不破坏现有契约 |
| Plan | 已批准设计 | Epic/Story/Task、依赖、估算 | Definition of Ready |
| Implement | Ready Task | 小步变更、单元测试 | PR 可审查 |
| Verify | PR diff | CI、Schema、Unit、Integration、Browser | 自动门禁通过 |
| Validate | 可运行候选 | 真实数据/环境/性能/视觉证据 | 任务出口满足 |
| Accept | 验收包 | 人工决定与理由 | 授权人明确接受 |
| Release | Accepted change | 版本、Release Notes、迁移说明 | 发布清单通过 |
| Operate | 发布/反馈 | 监控、缺陷、回滚任务 | 反馈进入 Backlog |

## 2. 组织节奏

采用轻量 Scrum 节奏 + Kanban 流动。建议一周迭代；跨周任务拆成可验收 vertical slice。每周 Planning、异步进展、Review 和 Retrospective。GPU Queue 独立管理，不允许多个 Agent 同时启动重型 GPU 任务。

状态流：
`IDEA → DISCOVERY → SPECIFIED → ADR_PENDING/READY → READY → IN_PROGRESS → REVIEW → CI_VERIFIED → RUNTIME_VALIDATED → ACCEPTANCE_PENDING → ACCEPTED/PARTIAL/REJECTED → RELEASED`

阻塞继续使用 BLOCKED、BLOCKED_LICENSE、WAITING_USER、DEFERRED。代码状态、实验状态和人工验收状态分开记录。

## 3. 需求与交付追踪

统一追踪链：

`Product Goal → Scenario → Capability → Requirement → ADR/Contract → Module/Task → Test → Evidence → Human Acceptance → Release`

当前唯一阶段排序见 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)，唯一可执行任务见 [ACTIVE-BACKLOG.md](ACTIVE-BACKLOG.md)。历史 KF/BM/TR/PD/RT 编号作为已有实现、实验与设计证据保留，不自动形成新的执行顺序。每个新阶段从真实场景和用户 Outcome 出发，按需拆分任务。

## 4. Definition of Ready（DoR）

任务进入 READY 前必须有：
- 用户价值和问题描述；
- 关联 Capability/Requirement/Experiment/ADR；
- In-scope / Out-of-scope；
- 可判定 Acceptance Criteria；
- 依赖、风险、许可证和数据条件；
- 测试策略与证据产物；
- CPU/RAM/VRAM/磁盘/时间估算；
- 足够小的任务切片和明确出口；
- 若涉及 held-out、用户素材、商业许可、付费服务或权威基线，已获得必要批准。

## 5. Definition of Done（DoD）

工程任务 DONE：
- 变更范围受控，代码/文档完成；
- Schema、类型、单元、集成、浏览器测试按要求通过；
- 关键负向测试通过；
- 日志、错误和状态语义正确；
- README/ADR/Requirement/Backlog/Dashboard 同步；
- 格式、静态检查、构建和仓库验证通过；
- PR review findings 已处理或明确接受风险；
- 无未登记数据、权重、密钥和许可不明资产。

真实实验/产品能力 DONE 还须有 Run Manifest、commit、config hash、dataset/split hash、环境/资源、输出 hash、指标、视觉材料、known limitations 和人工验收状态。未验收不得标为产品 ACCEPTED。

## 6. Git 与 PR

分支命名：
- feat/<area>-<short-name>
- fix/<area>-<short-name>
- docs/<topic>-<version>
- exp/<experiment>-<purpose>

Commit 使用 Conventional Commits（feat/fix/docs/test/refactor/ci/chore）。一次提交聚焦一个逻辑变化。

PR 必须包含目标、Requirement/Task/ADR、变更摘要、测试命令与结果、未运行测试、数据/许可/资源/held-out 影响、证据链接和回滚/迁移说明。PR OPEN/DRAFT 不等于已合并或发布。

默认经 GitHub PR 合并；不 force-push master，不绕过 required checks。Branch protection/rulesets 需管理员配置并验证；无法读取不等于已启用。合并前重新核验 base/head SHA、checks、review thread 和 mergeability。

## 7. 测试金字塔

- T0 Contract / Schema / Golden
- T1 Unit
- T2 Integration / Runner
- T3 Browser / E2E
- T4 Benchmark / GPU / Real Data
- T5 Human Acceptance

CI 负责快速、确定、低成本测试。GPU 训练、真实数据长任务和人工视觉验收不得伪装为 CI 覆盖。

Runtime 回归至少包括：ID 唯一、父子无环、Transform 坐标约定、单实例编辑隔离、Save/Load Round-trip、Schema 兼容、缺失/哈希错误/unsupported fail-closed。

## 8. 架构变更控制

以下变化必须先形成 ADR：Schema 破坏性变化、坐标/单位/Transform、Scene Graph/Persistence、Renderer/Representation 边界、新引擎/服务、模型权重/数据/商业使用、质量阈值/split/held-out、C++ Core/微服务/数据库/仓库拆分。

ADR 生命周期：PROPOSED → ACCEPTED / REJECTED / SUPERSEDED。已接受 ADR 不改写历史结论，用新 ADR 替代。

## 9. 数据与许可流程

Identity → Rights → Purpose → Budget → Integrity → Semantics → Split → Registration → Approval。

code/dependency/weights/dataset/annotation/outputs/redistribution/commercial/hosted service 分开审查。held-out 配置冻结后按约定评价，消费后不得调参。大型数据/权重/运行目录放仓库外；Git 只跟踪 manifest、脚本、轻量 fixture 和证据索引。

## 10. 发布与版本

Schema/Manifest 显式版本化；Viewer/Runtime 声明支持的 Schema 范围。发布包包含版本、commit、依赖、资产清单、许可证摘要、Quality Report 和限制。破坏性迁移提供迁移脚本和旧包回归。发布不能自动更改 PARTIAL/REJECTED 人工状态。

## 11. Agent 工作规则

先读取 AGENTS.md、START_HERE、CHARTER、SCOPE、Registry、相关 ADR 和任务证据；先查现有实现；不得消耗 held-out、下载许可不明数据、采购或扩大素材授权；不得伪造运行/测试/hash/验收；修改后运行测试、更新状态、检查 diff。Agent 可准备提案和 PR，但不能自行批准用户决策、许可或人工验收。

## 12. 流程健康指标

PR lead time、review latency、返工率、缺陷逃逸率、CI flaky rate、DoR/DoD 完整率、需求证据追踪率、许可阻塞时长、GPU 等待时间和 Runtime 核心任务成功率。先观测建立基线，不虚构当前值。


## 13. 平台项目的阶段交付规则（2026-12-23）

本项目采用“长期总体架构 + 垂直切片驱动的阶段化交付”。每阶段必须同时有：

1. 一个真实用户/系统 Outcome 和端到端 Scenario；
2. 一项技术 Capability；
3. 一个边界清楚、可测试、可替换的 Module；
4. 明确的接口/数据契约、依赖、资源和 License 条件；
5. 自动化测试 + 真实运行 + 可追溯 Evidence；
6. Human Acceptance 和阶段 Release/复盘。

**顺序：** 先定义平台层次、模块职责和关键接口，再定义当前场景及验收，随后拆分任务并实现；在模块完成前后尽早集成，不把集成推迟到阶段末尾。

**阶段门：**
- Gate A Architecture Ready：职责、边界、数据流、接口和 ADR 清楚。
- Gate B Scenario Ready：真实输入、用户任务、成功标准、数据/素材权利清楚。
- Gate C Implementation Ready：任务足够小，依赖、测试、资源和回滚明确。
- Gate D Integrated：模块已在真实端到端路径中连接。
- Gate E Verified：CI/测试、真实运行、质量指标和复现证据按范围通过。
- Gate F Accepted & Released：人工验收决定明确，限制与发布说明完整。

禁止把模块单独“完成”当作阶段完成。任何阶段若没有真实场景集成证据，只能标记为模块完成或 Spike 完成，不得标记阶段交付完成。

**文档治理：** 架构、需求、契约和验收设计应在编码前完成；实现后只更新权威状态和证据。普通实现不重复创建 ADR/DEC；仅改变架构边界、契约、坐标/尺度、持久化、安全、许可政策或质量门槛时新增 ADR。阶段入口统一指向 DELIVERY-ROADMAP-v1.0.md，不再创建平行路线图。


## 14. 单一权威文档与知识治理

- 唯一战略、总体架构、阶段路线、活动 Backlog 和研发工作流分别由项目战略、架构蓝图、Delivery Roadmap、Active Backlog、本文件负责。
- 正式路线调整追加到 [PLAN-CHANGELOG.md](PLAN-CHANGELOG.md)，并同步修改受影响的权威文件。
- 技术与工程经验追加到 [ENGINEERING-LESSONS.md](../01-knowledge/ENGINEERING-LESSONS.md)，入口由 [知识索引](../01-knowledge/INDEX.md)维护。
- 实验过程日志、临时交接、旧分支 Tracker 和一次性审查材料在结果确认后可以压缩为决策/教训/证据索引；原始数据、可复现结果、有效 ADR、Registry、Run Manifest、测试 Fixtures 和人工验收记录必须保留。
- 不创建同义 Roadmap、Execution Plan、状态快照或第二套当前任务 Tracker。当前状态以 Git/CI、Registry、Manifest、质量报告和人工验收记录为准。
