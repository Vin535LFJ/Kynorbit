# START HERE — Kynorbit

> **第一次了解 Kynorbit：先看项目门户。** [项目门户](https://vin535lfj.github.io/Kynorbit/) 从使命、长期目标、A–E 能力版图、总体路线、系统架构、专业实验和项目组合开始介绍，再说明当前 VS001 交付。若本机预览或 Pages 尚未更新，可从 [docs/index.html](docs/index.html) 查看门户源码入口；本页及下列权威文档用于详细定义。

本页是新成员和 AI Agent 的唯一快速接手入口。请按顺序阅读，不要先遍历全部历史文档。

## 1. 先理解项目

1. [项目章程](00-program/CHARTER.md)：使命、长期愿景和不做什么。
2. [范围边界](00-program/SCOPE.md)：技术、数据和外部资源范围。
3. [权威长期基线 v1.2](00-program/REFERENCE-BASELINE-v1.2.md)：长期能力和平台约束。
4. [项目战略 v1.0](00-program/PROJECT-STRATEGY-v1.0.md)：长期平台方向 + 垂直切片优先。

## 2. 理解整体设计和当前执行

1. [总体架构蓝图 v0.2（PROPOSED）](00-program/ARCHITECTURE-BLUEPRINT-v0.2.md)：长期架构参考；已接受约束以 ADR / REFERENCE-BASELINE 为准。
2. [分阶段交付路线图 v1.0](00-program/DELIVERY-ROADMAP-v1.0.md)：唯一阶段顺序、阶段 Gate、Qoder 建议采纳结果。
3. [当前活动 Backlog](00-program/ACTIVE-BACKLOG.md)：当前阶段任务、依赖、状态和完成标准。
4. [研发工作流](00-program/DEVELOPMENT-WORKFLOW-v1.0.md)：从需求到发布的工程过程。
5. [架构决策记录](07-decisions/ADR/)：已接受的技术边界不可静默更改。

## 3. 开始编码前

- 阅读根目录 AGENTS.md 和相关子目录的 AGENTS.md。
- 检查实际分支、HEAD、工作树、远端和 CI；没有本地访问权限时不得声称已检查本机状态。
- 读取目标项目/实验/数据集 Registry、相关 README、Schema、ADR、质量门槛和最近证据。
- 核实数据、模型、资产、代码和输出的来源/许可；资源需求和硬件可行性必须有实测或一手依据。
- 先确认任务属于研究 Spike、设计、实现、集成、验证、人工验收还是发布。

## 4. 当前项目状态（截至 2026-12-28）

- RT-004 Runtime Scene Document 生产契约已经通过 CI 并合并到 master。
- Stage 1 已于 2026-12-23 通过：Vertical Slice 001 选定 ETH3D delivery_area 室内场景，限定为 CC BY-NC-SA 4.0 非商业研究用途。
- 当前处于 Stage 2：Runtime Scene v0.1 builder 与 Viewer 只读接入已合并（PR [#26](https://github.com/Vin535LFJ/Kynorbit/pull/26)）；VS2-03 真实 package 重建与本机浏览器 E2E 已于 2026-12-25 通过（[证据](viewer/evidence/vs001-runtime-scene/README.md)，代码基线 `3d39443`），状态为 DONE。
- VS2-04 人工视觉审查已于 2026-12-27 由项目负责人记录为 **PARTIAL**（第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL；R-001 维持既有 PARTIAL；权威记录见 [HUMAN-ACCEPTANCE.json](09-dashboard/HUMAN-ACCEPTANCE.json)）。该决定记录时的 Viewer 缺少 XYZ 轴方向指示与图层透明度/颜色区分控制；PR #41 随后补齐这两类显示能力，但不回溯改写人工结论。其余已知限制保持不变：fused 点云含 0.749% 离群点与局部覆盖限制；原始 Poisson Mesh 非水密且 Viewer 不原生渲染；派生 GLB 为简化预览。
- PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 已合并为 `eab52bb`。合并后的 Viewer 提供相机联动 XYZ 三态轴（toward / in-plane / away）与逐层透明度、颜色、独立 Reset；合并前候选基线的合成包、5 个负向包、真实包 E2E 与双图层独立 Reset 自动验证已通过，且运行时代码与合并后的 master 一致。受 Git 跟踪的[复验材料](viewer/evidence/vs001-runtime-scene/candidate-review/README.md)保留为合并前证据快照；负责人仍需在最新 master 上复验第 2、6、7 项，并另行决定第 4、5 项限制。本机入口为 `http://127.0.0.1:4175/?package=/package/` 或 `http://127.0.0.1:4173/?package=/package/`。
- 审查入口（记录已生成，保留为审查工具快照）：[交互审查页](viewer/evidence/vs001-runtime-scene/review-packet/REVIEW-ENTRY.html)；本机推荐在仓库根目录运行 `python scripts/serve_review.py --open`（或双击 `scripts\open_review.cmd`）后打开 `http://127.0.0.1:4174/`（说明见[审查包](viewer/evidence/vs001-runtime-scene/review-packet/README.md)第 0 节；不要以 `review-packet/` 为根目录起服务，否则跨目录预览图会 404）。审查包含 20 张多视角/面板截图（Reference Grid 默认关闭、含 grid 关/开对照）、质量报告 Family 列截断修复、只读 [PLY/GLB 几何一致性审计](viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md)。
- **VS2-04 记录 PARTIAL 后：** Stage 2 Gate 仍为 **NOT_PASSED**，Stage 2 保持 IN_PROGRESS；任务 [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 OPEN；R-001 既有点云/Mesh 人工结论保持 PARTIAL。第 2、6 项的 Viewer 显示缺口已由 PR #41 修复并进入 master，等待负责人合并后目视复验；代码合并与自动验证不自动改变人工结论或 Gate。是否启动 VS2-05 原始 Poisson 原生渲染仍待负责人另行决定。
- 通用对象编辑、Save/Load 和 RT-005 Lite 不在当前切片范围；只有真实用户任务证明必要时再启动。
- R-002 权重许可和资源需要核验；R-003 新实验使用新的 Dev run，不复用已消耗的 held-out；G-001 素材权利风险保持显式状态；C-001 历史人工验收 REJECTED 不得自动改写。
- 当前具体任务看 [ACTIVE-BACKLOG.md](00-program/ACTIVE-BACKLOG.md)，项目优先级看 [DELIVERY-ROADMAP-v1.0.md](00-program/DELIVERY-ROADMAP-v1.0.md)。

## 5. 状态和证据优先级

1. GitHub 当前 master/PR/Commit/Actions 的实时信息。
2. 机器可读 Registry、Run Manifest、Integrity Report、Quality Report 和 Human Acceptance 记录。
3. 已接受 ADR、权威基线、项目战略、架构蓝图、交付路线图和活动 Backlog。
4. 实验 README 和有日期的研究/验收报告。
5. 历史执行 Tracker、过程记录和聊天摘要只用于追溯，不作为当前状态依据。

## 6. 知识和经验

- [知识索引](01-knowledge/INDEX.md)：技术基础、实验、架构决策和证据入口。
- [工程经验与教训](01-knowledge/ENGINEERING-LESSONS.md)：从过去的偏差、缺陷和实验总结出的长期规则。
- [规划变更记录](00-program/PLAN-CHANGELOG.md)：只记录战略和路线的正式调整。

不要新建内容重复的规划、Tracker、交接说明或“当前状态”副本。更新对应的唯一权威文件即可。
