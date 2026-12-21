# Kynorbit 项目当前状态与进展

- **文档版本：** 1.0
- **状态：** 可更新的项目状态说明；历史快照不覆盖。
- **已知核验基线：** master `7d159b828f209d16baa193bea263702470711cac`（2026-12-21 上下文中最后确认）
- **重要：** 本文不是实时 GitHub dashboard。接手工作前必须重新检查 master HEAD、PR、CI、工作树、实验 Registry 和 Human Acceptance。

## 1. 一页总览

| 领域 | 状态 | 事实说明 |
|---|---|---|
| 项目方向与权威基线 | ESTABLISHED | REFERENCE-BASELINE-v1.2、A–E、P0–P5、G0–G6 保持权威 |
| GitHub 文档/治理 | PARTIAL | PR #19/#20 已合并；master post-merge Program Validation Run #221 曾核验 SUCCESS |
| Scene Package / Viewer | IMPLEMENTED | 当前是技术预览/只读 Viewer，不是对象级编辑 Runtime |
| Runtime 设计 | PARTIAL | RT-001 盘点已进入 master；RT-002 本地设计分支已交付，尚未确认 push/PR/merge |
| DEC-025/026 | USER APPROVED / NOT YET PERSISTED | 项目负责人已明确批准；需将正式状态同步到 ADR-0015、Open Decisions 和关联文档 |
| RT-004 | NOT VERIFIED COMPLETE | 尚无本状态基线之后的实际执行报告；不能标为完成 |
| RT-005–RT-009 | NOT STARTED | 依赖 RT-004 和前序实现 |
| 专业 AI 实验 | MIXED / PARTIAL | 各实验按自己的 Registry、Run、License 和 Human Acceptance 记录 |
| P0–P5 | P0/P1 DONE; P2 IN_PROGRESS; P3–P5 DEFERRED | 详见既有 ROADMAP.md |
| 分支保护 | UNVERIFIED | 之前查询未证明 branch protection/rulesets 已启用 |

## 2. 最近已确认的 GitHub 交付

- PR #19、#20 均已 squash merge。
- master HEAD：`7d159b828f209d16baa193bea263702470711cac`。
- PR #19：C-001 Pilot Regeneration 的技术修复/重生成工作合并；**不代表 C-001 视觉验收通过**。历史 v0.1.0 Pilot 仍为 REJECTED；新 v0.1.1 输出需要独立人工复评。
- PR #20：战略、架构、研发工作流、交付路线图、状态基线等文档合并；文档被合并不自动表示其中所有 PROPOSED 方案都成为 ACCEPTED。
- master post-merge Program Validation Run #221：此前已核验 SUCCESS。
- 当前远端 Open PR 状态在上述最后核验时为 0；接手时重新检查。
- branch protection/rulesets 未被证明已启用；不要宣称 master 已受到 required checks 保护。

## 3. Runtime 进展

### 已完成：RT-001
只读盘点已合并进 master。当前 Viewer 有：
- Scene/Asset/Quality 元数据加载和校验；
- Asset bytes/SHA-256 检查；
- PLY 点云和 GLB 网格显示；
- 相机 Orbit/Zoom/Pan/Fit/Reset；
- Asset 级 visibility toggle；
- Playwright 浏览器加载与相机交互等已有测试。

当前数据登记以 Asset 为主，GLB 作为整体 Group 登记；尚无完整 Object Instance 身份层。

### 本地已交付、尚未确认合并：RT-002
已知本地分支 `feat/runtime-rt-002-scene-graph-design` 曾包含：
- `437555e`：Runtime Scene v0.1 contract、fixtures、golden tests；
- `7dccfb7`：Scene Graph 设计、Transform Contract、ADR-0015 review proposal；
- `00-program/RT-002-DELIVERY-REVIEW.md`：审查报告（当时未提交）。

该分支在之前报告中未 push、未建 PR、未 merge。**不要假设它现在仍在本机或远端；接手者必须重新检查。**

### 决策与下一步
项目负责人已批准 DEC-025/026 推荐方案：
- Scene Manifest v1 保持不变；Runtime Scene 使用独立版本化文档。
- Asset ID 与 Object ID 严格分离。
- 右手系、Y-up、米；Column Vector；(L=T\times R\times S)；父子世界变换 (W_c=W_p\times L_c)。
- JSON 矩阵序列化 Row-major；Quaternion wxyz。
- 资产坐标显式适配，不允许隐式换轴。
- Scene Persistence 独立 Scene Store、原子写入、版本检查。
- 删除父节点时子节点重挂并保持世界变换。
- GLB 完整对象编辑闭环；PLY 首期只读；Gaussian/NeRF 保留原生表示，不承诺 Mesh 式编辑。

**下一步顺序：**
1. 将 DEC-025/026 批准状态落盘到 ADR-0015、Open Decisions、Blueprint、Traceability 和 Backlog。
2. 评审并收口 RT-002 本地设计交付。
3. 执行 RT-004：Schema、Python Validator、TypeScript 类型/验证接口、valid/invalid fixtures、跨语言一致性和旧 Manifest v1 回归。
4. 之后才开始 RT-005–RT-009。

## 4. 专业实验状态：不可用单一总进度覆盖

| 实验 | 已知状态 | 当前限制/下一步 |
|---|---|---|
| R-001 | PARTIAL；TR-005 多场景结果已有 | 点云评价与 Mesh 评价分开；TR-006 held-out facade 仍受冻结条件约束；视觉/Mesh Gate 不能仅凭 CI 接受 |
| R-002 | PLANNED / 前置审查 | 精确代码、权重与许可、硬件预算核验后再 Smoke |
| R-003 | PARTIAL | controlled baseline 已有；held-out 已评价一次且不可回流调参；需新 Dev run |
| C-001 | 历史 v0.1.0 Pilot REJECTED；v0.1.1 技术工作合并 | 需要独立人工视觉复评，不把 PR/CI 成功写成 ACCEPTED |
| G-001 | M1/M2 COMPLETE；M3 IN_PROGRESS；M4-A 首增量已交付 | M4-A 是代码原生 2D Canvas Compositor（18/18 浏览器断言），不是真 3D Runtime；M3 动态主体/绑定 dev 阈值仍有未通过项，M4 后续/M5 未开始 |
| H-001 | PLANNED / BLOCKED_LICENSE 相关前置 | AIST++ video/annotation/SMPL 分开审权 |
| D-001 | PLANNED / BLOCKED_LICENSE 相关前置 | KITTI-360 用途、注册、隐私和许可先审查 |

具体状态必须以 `04-experiments/EXPERIMENT-REGISTRY.json`、Run Manifest、Quality Report、`09-dashboard/HUMAN-ACCEPTANCE.json` 和最新运行报告为准。

## 5. 现有问题与风险焦点

1. **项目入口分散：** 新成员容易把提案、权威基线、历史快照和当前状态混淆。
2. **Runtime 契约尚未完成落盘：** DEC-025/026 已批准，但必须更新 ADR 与相关索引。
3. **Viewer 能力边界易被误解：** 只读技术预览不等于对象编辑 Runtime。
4. **多表示支持复杂：** 不同表示的选择/变换/编辑能力必须显式声明。
5. **历史快照过时：** 老文档中的 HEAD、PR 状态和阶段描述不能直接当作实时事实。
6. **验收状态分层：** CI、真实运行、视觉质量、人工验收和合并发布必须分别记录。
7. **数据与许可：** 权重、数据、标注、输出、商业使用和再分发分别审查。
8. **资源约束：** RTX 4060 Laptop 8GB；GPU 重任务串行。

## 6. 新成员接手前的 10 分钟核验

1. `git status --short --branch`：确认本地分支与工作树。
2. `git fetch origin` 和 `git log -1 --oneline origin/master`：确认远端 HEAD。
3. `gh pr list --state open`：确认 PR 状态。
4. 检查最近 master CI / Program Validation。
5. 阅读 `START_HERE.md`、本文件和 `00-program/OPEN-DECISIONS.md`。
6. 检查 `04-experiments/EXPERIMENT-REGISTRY.json`。
7. 检查 `09-dashboard/HUMAN-ACCEPTANCE.json`。
8. 检查 ADR-0015 是否已正式更新。
9. 检查 RT-002 分支是否仍存在、是否有未 push 的本地提交。
10. 不运行 GPU 重任务，先确认队列、资源和数据许可。

## 7. 状态更新规则

每次更新状态至少记录：
- 核验时间、分支、HEAD SHA；
- PR/CI URL 与结论；
- 实际执行命令、退出码；
- 测试通过/失败/跳过；
- GPU/真实数据是否实际运行；
- 输出资产、Manifest、报告和 hash；
- 人工验收者与结论；
- 未解决问题、依赖和下一步。

本文件可随状态更新；历史时间点快照应保留，不覆盖旧证据。
