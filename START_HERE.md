# START HERE — Kynorbit

> **第一次了解 Kynorbit：先看项目门户。** [项目门户](https://vin535lfj.github.io/Kynorbit/) 从使命、长期目标、A–E 能力版图、总体路线、系统架构、专业实验和项目组合开始介绍，再说明当前 VS001 交付。若本机预览或 Pages 尚未更新，可从 [docs/index.html](docs/index.html) 查看门户源码入口；本页及下列权威文档用于详细定义。

本页是新成员和 AI Agent 的唯一快速接手入口。请按顺序阅读，不要先遍历全部历史文档。

## 1. 先理解项目

1. [项目章程](00-program/CHARTER.md)：使命、长期愿景和不做什么。
2. [范围边界](00-program/SCOPE.md)：技术、数据和外部资源范围。
3. [权威长期基线 v1.2](00-program/REFERENCE-BASELINE-v1.2.md)：长期能力和平台约束。
4. [项目战略 v1.0](00-program/PROJECT-STRATEGY-v1.0.md)：长期平台方向 + 垂直切片优先。
5. [总体目标基线 v1.0](00-program/GOAL-BASELINE-v1.0.md)：G01–G12 状态、成熟度、依赖、四阶段总体路线与第一阶段 Backlog；机器可读源为 [goal-baseline.json](00-program/goal-baseline.json)。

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

## 4. 当前项目状态（截至 2027-01-01）

- **G01–G12 总体目标体系已激活：** 12 项目标、四条主线、39 条依赖、四阶段总体路线和第一阶段 9 项任务已由 [GOAL-BASELINE-v1.0.md](00-program/GOAL-BASELINE-v1.0.md) 与 [goal-baseline.json](00-program/goal-baseline.json) 统一管理；门户 Strategy、Roadmap 与 Projects 从同一数据渲染。G01、G03、G04、G09 仍为 PARTIAL，G10 仅在 VS001 非商业只读范围 ACHIEVED，其余目标均为 PARTIAL；四个总体阶段 Gate 均为 NOT_PASSED。
- RT-004 Runtime Scene Document 生产契约已经通过 CI 并合并到 master。
- Stage 1 已于 2026-12-23 通过：Vertical Slice 001 选定 ETH3D delivery_area 室内场景，限定为 CC BY-NC-SA 4.0 非商业研究用途。
- Stage 2（Vertical Slice 001 实现）已于 **2026-12-31 完成（DONE）**：Runtime Scene v0.1 builder 与 Viewer 只读接入已合并（PR [#26](https://github.com/Vin535LFJ/Kynorbit/pull/26)）；VS2-03 真实 package 重建与本机浏览器 E2E 已于 2026-12-25 通过（[证据](viewer/evidence/vs001-runtime-scene/README.md)，代码基线 `3d39443`）；PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41)（XYZ 三态轴与图层透明度/颜色/独立 Reset）已合并为 `eab52bb`。
- VS2-04 人工视觉审查曾于 2026-12-27 记录为 PARTIAL（原记录完整保存在 [HUMAN-ACCEPTANCE.json](09-dashboard/HUMAN-ACCEPTANCE.json) 的 `previous_decision_2026_12_27`）。2026-12-31 负责人在合并后的 Viewer 上完成复验并确认“效果目前都符合要求，都按照你的建议推进吧”：当前生效结论为 **VS2-04 = ACCEPTED（任务 DONE）**，第 1、2、3、6、7 项 **PASS**，第 4、5 项已知点云/Mesh 限制正式接受并保留 **PARTIAL**（接受限制不等于质量改判 PASS），整体决定 **PASS**。
- 合并后的 Viewer 提供相机联动 XYZ 三态轴（toward / in-plane / away）与逐层透明度、颜色、独立 Reset；自动 E2E 与负责人目视复验均已通过。受 Git 跟踪的[候选复验材料](viewer/evidence/vs001-runtime-scene/candidate-review/README.md)保留为合并前证据快照；历史 `review-packet/` 保持原貌。本机只读 Viewer 入口为 `http://127.0.0.1:4173/?package=/package/`。
- 审查入口（记录已生成，保留为审查工具快照）：[交互审查页](viewer/evidence/vs001-runtime-scene/review-packet/REVIEW-ENTRY.html)；本机推荐在仓库根目录运行 `python scripts/serve_review.py --open`（或双击 `scripts\open_review.cmd`）后打开 `http://127.0.0.1:4174/`（说明见[审查包](viewer/evidence/vs001-runtime-scene/review-packet/README.md)第 0 节；不要以 `review-packet/` 为根目录起服务，否则跨目录预览图会 404）。审查包含 20 张多视角/面板截图（Reference Grid 默认关闭、含 grid 关/开对照）、质量报告 Family 列截断修复、只读 [PLY/GLB 几何一致性审计](viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md)。
- **Stage 2 Gate = PASS（机器字段 `PASSED`）：** 该 PASS 仅覆盖 VS001 非商业研究型只读场景审查切片，**不代表** R-001 视觉质量 PASS 或第 4、5 项质量改判 PASS。R-001-VISUAL（`known_pose` / `independent_sfm`）与 `R-001-MESH-GATE` 保持 **PARTIAL**；VS2-05 原始 Poisson 原生渲染保持 **DEFERRED**（负责人确认当前 GLB 预览满足审查任务）；任务 [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**（关闭须负责人单独明确授权）。
- **下一阶段（Stage 3 — 重建能力验证）为 `PLANNED`：** 最小启动方案与预检已更新到 2027-01-01（[STAGE-3-MINIMUM-START-PLAN.md](04-experiments/STAGE-3-MINIMUM-START-PLAN.md)、[stage3-preflight.json](04-experiments/stage3-preflight.json)）：固定 `courtyard` Dev，比较 COLMAP 3.13.0、DA3-SMALL 与 VGGT 路线；VGGT-Omega 416-Reproduction 已完成公开元数据、许可与显存预检，作为 manual gate 放行后的条件式首要研究候选，VGGT-1B 保留为非商业 fallback，先做目标机 1–2 帧 smoke。`facade` 保持未下载/未接触，旧 `delivery_area` held-out 不复用。预检不等于开工，未申请/下载 gate 权重、未启动 GPU，须经负责人明确授权后执行。
- 通用对象编辑、Save/Load 和 RT-005 Lite 不在当前切片范围；只有真实用户任务证明必要时再启动。
- R-002 已完成公开元数据、许可与显存表预检，但 manual gate、checkpoint SHA-256、目标机 1–2 帧 smoke 与执行授权仍未完成；R-003 新实验使用新的 Dev run，不复用已消耗的 held-out；G-001 素材权利风险保持显式状态；C-001 历史人工验收 REJECTED 不得自动改写。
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
