# Kynorbit 工程路线图与工作包

- **版本：** 1.0
- **日期：** 2026-12-21
- **目的：** 把产品战略转成可执行、可测试、可审查的工程工作。
- **权威关系：** 本文件是新成员快速理解 WP/RT 的导航摘要；详细任务与验收以 `DELIVERY-ROADMAP-v1.0.md`、`RUNTIME-V0.1-BACKLOG.md` 和 `IMPLEMENTATION-BACKLOG-v0.2.md` 为准，不另建第二套任务源。

## 1. 工作包总览

| 工作包 | 目标 | 主要出口 |
|---|---|---|
| WP-0 工程治理收口 | 基线、文档、PR/CI、决策状态和状态事实一致 | 唯一入口、可追溯证据、过时状态治理 |
| WP-1 Runtime 需求与契约 | Scene Graph、Object Instance、Transform、Persistence 设计 | 已批准 ADR、Schema/fixtures/golden tests |
| WP-2 Runtime v0.1 | GLB 对象树、选择、变换、Save/Load、E2E | 可编辑、可保存、可重载的静态场景 |
| WP-3 Multi-Representation | PLY/Gaussian/NeRF 原生表示 Adapter | capability matrix、真实 fixture、性能报告 |
| WP-4 Dynamic World | 真 3D 角色、Rig/Motion、动态状态 | 时间一致性、合法数据、3D Runtime 验收 |
| WP-5 Agentic Build-Run-Check-Repair | 受限 Agent 调用工具、检查、修复、回滚 | 确定性工作流、审计与人工批准 |

## 2. 依赖关系

```mermaid
flowchart TD
  W0[WP-0 Governance] --> W1[WP-1 Contracts / ADR]
  W1 --> W2[WP-2 Runtime v0.1 GLB]
  W2 --> W3[WP-3 Multi-Representation]
  W2 --> W4[WP-4 Dynamic World]
  EXP[专业 AI 实验] --> ADAPTER[通过证据 Gate 的 Asset Adapter]
  ADAPTER --> W2
  ADAPTER --> W3
  ADAPTER --> W4
  W2 --> W5[WP-5 Agentic Repair]
  W3 --> W5
  W4 --> W5
```

WP-0/WP-1 可与不依赖 Runtime 的专业实验准备并行；GPU 重型任务串行。WP 是工程交付组织，不替代 P0–P5/G0–G6。

## 3. 当前 Runtime backlog 解释

RT 任务是 PD-009 的细分，不是新产品阶段。当前任务边界如下：

| ID | 工作 | 当前已知状态（2026-12-21 快照） |
|---|---|---|
| RT-001 | Viewer/Manifest/Scene Package 只读盘点 | COMPLETED；报告已进入 master |
| RT-002 | Scene Graph / Object Instance 设计 | 本地交付待同步远端并评审；当前 GitHub 分支搜索未发现对应远端分支 |
| RT-003 | ADR-0015 正式落盘 | COMPLETED：ADR-0015 ACCEPTED；DEC-025/026 在 Open Decisions 记录为 RESOLVED |
| RT-004 | Runtime Scene Schema / Validator / Fixtures | BLOCKED_BY_RT002_REVIEW_AND_SYNC：ADR 决策已接受，等待 RT-002 设计交付同步/评审 |
| RT-005 | GLB Node 与 Object ID 映射 | NOT_STARTED |
| RT-006 | Scene Tree、Selection、Focus、Highlight | NOT_STARTED |
| RT-007 | Transform Controller | NOT_STARTED |
| RT-008 | Save/Load 与版本化持久化 | NOT_STARTED |
| RT-009 | Playwright E2E、性能基线和人工验收包 | NOT_STARTED |

**注意：** 本表是基于 2026-12-21 已知报告的交接快照。接手时先检查 master、远端分支、PR 和本地工作树，不能将本地未 push 的工作写成已合并。

## 4. 工程工作流

```mermaid
flowchart LR
  A[Problem / User Value] --> B[Requirement + Acceptance Criteria]
  B --> C[ADR / Contract Review]
  C --> D[Backlog + DoR]
  D --> E[Implementation]
  E --> F[Unit / Schema / Integration]
  F --> G[CI / Browser E2E]
  G --> H[Real Run / Benchmark]
  H --> I[Human Acceptance]
  I --> J[Merge / Release]
  J --> K[Status + Evidence Update]
```

状态必须区分：
- 设计完成；
- 代码实现；
- 自动测试通过；
- 真实数据/设备运行；
- 定量质量达标；
- 人工接受；
- PR 合并与发布。

其中任何一项都不能替代其他项。

## 5. Definition of Ready

任务进入 READY 前至少具备：
- 用户价值、问题和范围明确。
- Requirement/ADR/实验/工作包映射明确。
- 可判定 Acceptance Criteria。
- 依赖、许可、数据、资源和风险已识别。
- 测试与证据计划明确。
- 对 held-out、权威基线、商业许可或付费服务的影响已批准。
- 任务足够小，可独立审查和回滚。

## 6. Definition of Done

工程任务完成需有：
- 代码/文档与受控 diff；
- 适用的单元、Schema、集成、浏览器测试；
- 负向路径和 fail-closed 行为；
- 文档/ADR/Backlog/Traceability 同步；
- 实际命令、退出码和 CI run；
- PR review findings 处理记录。

真实实验或产品验收还需额外有 Run Manifest、数据/split hash、环境、资源、输出资产 hash、报告、截图/录屏及人工验收（如适用）。

## 7. Git 与协作规则

- 从最新 master 创建分支；命名遵循 `feat/<area>-<name>`、`fix/<area>-<name>`、`docs/<topic>-<version>`。
- 使用 Conventional Commits；每个提交聚焦一个逻辑变更。
- PR 描述目标、Task/ADR、变更、测试命令/结果、未运行项、许可/数据/资源影响和回滚方式。
- 不在未授权时直接改写 master；不 force-push master。
- 分支保护状态必须从 GitHub 实际配置核验，不能假设开启。
- Agent 不得伪造测试、GPU 运行、视觉检查、hash 或人工验收。
- 并行 Agent 必须划分文件边界，避免同时编辑状态文件。

## 8. 当前推荐执行顺序

1. 完成项目总入口与状态事实治理（本文件包）。
2. 将已批准 DEC-025/026 正式写入 ADR-0015、Open Decisions 和相关契约文档。
3. 完成 RT-004：Runtime Scene Schema、Validator、fixtures、TypeScript/Python 一致性与旧 v1 回归。
4. 评审 RT-002 设计交付，形成合并 PR。
5. 依序执行 RT-005～RT-009；不跳过契约与测试门。
6. 专业 AI 实验继续按数据、许可、GPU 和人工验收状态并行推进。
