# Kynorbit 核心文档一致性审计（2026-12-23）

## 审计范围与结论

本轮审计聚焦当前执行会直接依赖的核心治理文件：根 README、START HERE、项目战略、架构蓝图、Delivery Roadmap、Active Backlog、Vertical Slice 001、VS1-04 能力盘点、PROJECT-STATUS.json、Dashboard 和 Runtime v0.1 实现规格。**这不是对所有实验报告、历史日志和知识文档的逐行全库审计。**

结论：长期方向基本一致，但当前阶段与状态曾存在明确的时间差；不同文档混合了已批准决策、提案、历史快照和当前执行状态。已在本次 PR 中先统一核心执行入口，并建立可视化指挥台。剩余实验报告/旧过程文档应按需继续分批审计，不应批量删除证据。

## 当前唯一事实层级

| 层级 | 权威文件 | 只负责什么 |
|---|---|---|
| 长期战略 | `PROJECT-STRATEGY-v1.0.md` | Kynorbit 是什么、长期方向和近期原则 |
| 已接受约束 | `REFERENCE-BASELINE-v1.2.md` + 已接受 ADR | 不得静默改变的数据/接口/架构约束 |
| 架构提案 | `ARCHITECTURE-BLUEPRINT-v0.2.md`（PROPOSED） | 供评审的整体架构参考，不覆盖已接受 ADR |
| 阶段排序 | `DELIVERY-ROADMAP-v1.0.md` | 当前阶段、阶段目标、Gate 和优先顺序 |
| 可执行任务 | `ACTIVE-BACKLOG.md` | 当前任务状态、依赖、完成条件 |
| 场景与验收 | `VERTICAL-SLICE-001.md` | VS001 的真实输入、用户任务、边界和验收 |
| 机器状态 | `03-projects/PROJECT-STATUS.json` | 当前阶段状态快照与 Dashboard 数据 |
| 展示层 | `docs/index.html` | 将机器状态可视化；不是新的事实来源 |
| 证据层 | Registry、Run Manifest、Quality Report、Human Acceptance、CI | 证明某项事实，不由摘要文档替代 |
| 变更历史 | `PLAN-CHANGELOG.md` | 记录决策和路线变更，不作为实时状态 Tracker |

编号体系不要混用：Stage 0–4 = 当前垂直切片交付顺序；P0–P5 = 长期 Program 成熟度；G0–G6 = 技术能力验证关卡；A–E = 长期能力域。

## 本轮发现并修正

| 文件 / 问题 | 发现 | 修正原则 |
|---|---|---|
| 根 `README.md` | 仍称 Stage 1 定义/预检为当前第一优先级 | 改为 Stage 2 真实 package 验证与人工验收 |
| `DELIVERY-ROADMAP` | PR #26 仍写成待审查/待合并 | 更新为已合并；CI synthetic E2E 通过；真实 package 仍待执行 |
| `ACTIVE-BACKLOG` | VS2-01/02 仍 IN_PROGRESS | 更新为 DONE；VS2-03/04 保持 WAITING_USER |
| `PROJECT-STATUS.json` | master SHA、PR、CI、下一 Gate 仍指向合并前状态 | 更新到合并后的 master；保留旧实验事实和验收状态 |
| `PROGRAM-STATUS.md` | 长篇历史执行流水账容易被误读为当前状态 | 收敛为当前快照，并指向 Registry/Report 历史证据 |
| `RUNTIME-V0.1-IMPLEMENTATION-SPEC.md` | 早期广义编辑器规格包含选择、Transform、Save/Load，与当前只读切片范围易混淆 | 标记为历史性/PROPOSED 产品规格；当前范围服从 Roadmap/VS001 |
| `ARCHITECTURE-BLUEPRINT-v0.2.md` | 文件本身标记 PROPOSED，但导航曾将其作为无条件权威蓝图 | 明确它是提案参考；已接受约束仍由 ADR / REFERENCE-BASELINE 定义 |
| 项目导航 | 主要依赖多份 Markdown 和生成表格，缺少一眼可读的阶段视图 | 新增 `docs/index.html` 可视化指挥台，数据由 PROJECT-STATUS.json 生成 |

## 对项目负责人本次上传方案的状态判定

《Kynorbit 技术路线综合建议与阶段执行方案》（2026-12-23）明确标记为 `PROPOSED`，且写明不自动修改已批准路线或代码。它应被视为决策输入，不应被误认为当前执行基线。

- 其中“选择一间经授权的真实室内空间”是当时的建议；项目随后已经通过 Stage 1 Gate，正式选定 ETH3D `delivery_area`。因此该场景建议已被实际决议取代。
- Genie 4 的创意预览 Spike、DLSS 5 的未来 Renderer 观察，以及其它建议，不因出现在该提案中就自动成为批准任务；只有经路线/Backlog/ADR 明确采纳后才进入执行。
- 该文件保留其研究价值，但它不是 Delivery Roadmap 的替代品，也不应和已批准决策并列展示为当前路线。

## 当前统一状态（截至 2026-12-23）

- Stage 0：DONE。
- Stage 1：DONE，Gate PASS；范围仅限 ETH3D delivery_area 非商业研究型只读场景审查。
- Stage 2：IN_PROGRESS。
  - VS2-01 Runtime Scene builder：DONE，PR #26 已合并。
  - VS2-02 Viewer Runtime Scene adapter：DONE，PR #26 已合并，CI 与 synthetic Chromium E2E PASS。
  - VS2-03 真实 delivery_area package rebuild + browser E2E：WAITING_USER。
  - VS2-04 人工视觉验收：WAITING_USER。
- Stage 2 Gate 尚未通过；R-001 既有点云/Mesh 人工验收仍为 PARTIAL。
- ETH3D CC BY-NC-SA 4.0；当前仅非商业研究授权，商业用途未授权。

## 下一轮建议审计

1. 逐个审查实验 README / closeout / Run Manifest 是否与 Experiment Registry、Dataset Registry 和 Human Acceptance 一致。
2. 对历史状态快照统一添加“历史/已被取代”标识，不删除有价值的失败记录和证据。
3. 建立自动检查：当前阶段/任务只允许从权威状态源读取；发现已合并 PR 仍标 IN_PROGRESS、旧 master SHA 或互相矛盾的 Stage 状态时 CI 失败。


## GitHub Pages 发布故障与修复（2026-12-23）

- 用户已在仓库 Settings → Pages 将 Source 设为 GitHub Actions。
- 首次部署 run [51322862736](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51322862736) 在 Pages 未启用时返回 404；用户随后完成 Pages 设置。
- 对同一 run 重试时，部署动作发现两个同名 `github-pages` artifacts，报错 `Multiple artifacts named "github-pages"`。这是重试产生同名产物冲突，不是仓库全局 Workflow permissions 不足。
- 修复方案：用户已在仓库 Settings → Pages 选择 GitHub Actions；当前工作流不再需要额外启用步骤。上传与部署分别使用 `name` / `artifact_name`，并同时包含 `github.run_id` 和 `github.run_attempt` 的唯一 artifact name，避免重试冲突。
- 在成功部署并通过 HTTP 检查之前，网站状态必须保持 NOT_DEPLOYED / PENDING，不能仅凭 Source 设置或构建产物上传成功宣称上线。
- 2026-12-24 验证结果：PR #30 合并为 `10e0d33`；部署 run [51498832731](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51498832731) 成功，`https://vin535lfj.github.io/Kynorbit/` 与 `/data/project-dashboard.json` 均返回 HTTP 200，且内容与提交 `10e0d33` 一致；发布状态已更新为 `DEPLOYED`。
