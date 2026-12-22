# Runtime v0.1 Backlog（开发就绪候选）

- **状态：ACTIVE BACKLOG / ADR-0015 ACCEPTED；实现状态按各 RT 项和证据更新**
- **日期：** 2026-12-21（2026-12-22 RT-002 PR #23 提交同步更新）
- **关联：** PROJECT-STRATEGY-v1.0、ARCHITECTURE-BLUEPRINT-v0.2、ADR-0015、RUNTIME-V0.1-IMPLEMENTATION-SPEC.md。
- **正式映射：** Runtime v0.1 Epic 已映射到 `00-program/IMPLEMENTATION-BACKLOG-v0.2.md` 的 **PD-009**；RT-001～RT-009 是 PD-009 的细分工作项。该映射已随 PR #20 进入 master。PD-004 仍是只读技术 Viewer，PD-006 仍是现有 Package→Viewer E2E，不覆盖对象编辑 Runtime。
- **RT-002 设计交付（待评审）：** [LOCAL-EXECUTION-BASELINE.md](LOCAL-EXECUTION-BASELINE.md)、[RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、[RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)、[ADR-0015-REVIEW-PROPOSAL.md](ADR-0015-REVIEW-PROPOSAL.md)、[RUNTIME-V0.1-IMPLEMENTATION-TASKS.md](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md)、[RT-002-DELIVERY-REVIEW.md](RT-002-DELIVERY-REVIEW.md)、`schemas/runtime-scene-v0.1.schema.json` 与 fixtures。设计交付 ≠ 功能实现 ≠ 人工验收；Schema 仍为设计提案（PROPOSED），生产契约由 RT-004 落地。

## 1. Epic 目标

交付一个可用现有 GLB Scene Package 运行的静态 3D Runtime：对象树、稳定 Object ID、独立选择、Move/Rotate/Scale、版本化 Save/Load 和 Playwright Round-trip。

## 2. 工作项

| ID | 工作项 | 状态建议 | 依赖 | 估算 | 出口 |
|---|---|---|---|---|---|
| RT-001 | Viewer/Manifest/Scene Package 代码盘点与调用图 | COMPLETED | 无 | 0.5–1 d | [代码盘点报告](RUNTIME-CODEBASE-INVENTORY-2026-12-21.md) 已进入 master；RT-001 只读盘点完成 |
| RT-002 | Scene Graph 与 Object Instance 模型设计 | REMOTE_PR_OPEN / WAITING_REVIEW（PR #23；已推送，未合并；未评审） | RT-001 | 1–2 d | [设计文档](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、[Transform 契约](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)、[Schema 提案](../schemas/runtime-scene-v0.1.schema.json)、[TS 类型草案](../schemas/types/runtime-scene-v0.1.d.ts)、valid/invalid fixtures、[Transform golden](../schemas/fixtures/golden/runtime-transform.golden.json)、[ADR-0015 评审提案](ADR-0015-REVIEW-PROPOSAL.md)、[交付审查](RT-002-DELIVERY-REVIEW.md)；设计期测试 `test_runtime_scene_design.py` 16 tests OK（共享 validator 关键字测试 `test_contracts.py` 22 tests）；PR [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23)（二次审查 F-11/F-12 修正） |
| RT-003 | ADR-0015 评审、修订和批准 | COMPLETED / ACCEPTED（2026-12-21） | RT-001/002 | 0.5 d + review | 项目负责人已批准 DEC-025/026；正式决策已记录于 ADR-0015 与 09-dashboard/OPEN-DECISIONS.md |
| RT-004 | 新版本 Scene Document Schema/validator/fixtures | BLOCKED_BY_RT002_REVIEW_AND_SYNC | RT-002/003 | 1–2 d | 先将 RT-002 设计同步并完成评审；随后交付正式 valid/invalid fixtures、Python Validator、TypeScript 类型/验证接口、跨语言一致性与 v1 compatibility tests（任务单见 [RT-004](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md#rt-004)） |
| RT-005 | GLB 节点与 Object ID 映射 | BLOCKED_BY_RT004 | RT-004 | 1–2 d | 稳定映射和同 Asset 多实例测试 |
| RT-006 | Scene Tree、选择、聚焦与高亮 | BLOCKED_BY_RT005 | RT-005 | 2–3 d | Playwright selection tests |
| RT-007 | Transform Controller（Move/Rotate/Scale） | BLOCKED_BY_RT006 | RT-006 | 2–4 d | local/world、矩阵/四元数 golden tests |
| RT-008 | Scene Save/Load 与版本化持久化 | BLOCKED_BY_RT004_RT007 | RT-004/007 | 2–3 d | 新版本保存、原资产 hash 不变、round-trip |
| RT-009 | Playwright E2E、性能基线和人工验收包 | BLOCKED_BY_RT008 | RT-008 | 1–2 d | CI、冷加载/FPS/frame time/内存和人工检查 |

估算为初步工程量级，不是承诺工期。RT-001 报告已进入 master 并完成；此前 `083b30a9` 是盘点时的历史代码基线，不再代表当前 master。RT-002 已基于最新 master 重建并同步 ADR-0015 约束，已推送并创建 PR [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23) 等待仓库级评审；RT-004 尚未开始，不得把 RT-002 设计交付或设计期测试写成 RT-004 完成。

## 3. RT-001 Definition of Ready

RT-001 可在当前仓库开始，不需要改变任何 Schema 或用户决策。执行者必须：
- 从最新 master 创建工作分支。
- 读取 viewer/src、schemas、Scene Package Builder、Runner、fixtures 和 tests。
- 记录 Scene Manifest v1 的数据流和类型映射。
- 确认 GLTFLoader 当前输出 Group/THREE.Object3D 结构，识别现有 assetId 到 Object3D 的映射边界。
- 检查现有 Viewer 是否已暴露测试状态/浏览器自动化钩子。
- 不修改代码或 Schema；若盘点过程中发现最小 Spike 有必要，先提出独立 Task。
- 输出调用图、现有复用清单、缺口表、风险和 RT-002 建议。

## 4. RT-001 Definition of Done

- [x] 现有模块和调用路径均有仓库路径引用。
- [x] Scene Manifest / Asset Manifest / GLB loader / loadedObjects / ViewerState 的关系已画清。
- [x] 现有测试覆盖和缺口列出。
- [x] Asset ID / Object ID 当前语义缺口已确认。
- [x] 说明 Scene Manifest v1 的封闭约束和 ADR-0012 影响。
- [x] 给出最小增量设计，不建议重写 Viewer。
- [x] 无 Schema/运行时代码变更，或任何额外变更均有独立批准和测试。
- [x] 报告提交并进入 master；相关项目验证通过。

## 5. 全局开发约束

1. 不修改 Scene Manifest v1；ADR-0012 保持 ACCEPTED。
2. 不把 GLB Asset 内部节点自动等同 Scene Object Instance。
3. Object Transform 不修改源 Asset；源几何修改必须产生派生 Asset 和 Provenance。
4. PLY 首期可只读；Gaussian/NeRF 不承诺 Mesh 式编辑。
5. Save 产生新的 Scene Version，不覆盖原始 Scene Package。
6. 不引入数据库、微服务或 C++ Core。
7. 缺失资产、hash mismatch、无效层级和 unsupported 操作必须 fail-closed。
8. 人工交互验收与自动化测试分开记录。

## 6. 开发顺序

RT-001 已完成；DEC-025/026 与 ADR-0015 已接受。下一步先同步并评审 RT-002 本地设计交付，再执行 RT-004 Schema/Validator/fixtures。RT-005～RT-009 依赖 RT-004 和前序实现。Runtime 前端与专业 GPU 实验可以并行；GPU 重型作业继续串行。

## 7. RT-002 设计交付与后续任务单（2026-12-21）

- **Phase A 基线：** [LOCAL-EXECUTION-BASELINE.md](LOCAL-EXECUTION-BASELINE.md)（历史快照：RT-002 启动时 HEAD、工作区、PR #16/#18/#19/#20 合并事实、测试结果、文档/代码差异、风险）。
- **设计文档：** [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)（15 个设计问题、数据结构、ID 规则、持久化/迁移、能力矩阵、Python/TS 契约分析）。
- **Transform 契约：** [RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md) + [golden JSON](../schemas/fixtures/golden/runtime-transform.golden.json)。
- **Schema 设计提案（PROPOSED，未登记生产契约）：** [schemas/runtime-scene-v0.1.schema.json](../schemas/runtime-scene-v0.1.schema.json)、[TS 类型草案](../schemas/types/runtime-scene-v0.1.d.ts)、`schemas/fixtures/valid/runtime-scene.v0.1.*.json`、`schemas/fixtures/invalid/runtime-scene.v0.1.*.invalid.json`。
- **ADR 评审：** [ADR-0015-REVIEW-PROPOSAL.md](ADR-0015-REVIEW-PROPOSAL.md)（历史评审提案）；ADR-0015 已于 2026-12-21 由项目负责人批准为 ACCEPTED（master 已记录，见 ADR-0015 与 `09-dashboard/OPEN-DECISIONS.md`）。
- **交付审查：** [RT-002-DELIVERY-REVIEW.md](RT-002-DELIVERY-REVIEW.md)。
- **RT-003～RT-009 可执行任务单：** [RUNTIME-V0.1-IMPLEMENTATION-TASKS.md](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md)（含 Scope、依赖、I/O、预计改动文件、测试、验收、风险、回滚、估算）。
- **当前边界：** RT-003 已 DONE；RT-004 尚未开始，需等待 RT-002 设计评审/同步完成并另行授权；RT-005～RT-009 依赖 RT-004。设计期测试 `python -m unittest kynorbit-lab/tests/test_runtime_scene_design.py -v` 仅验证设计提案契约与数学，不代表 Runtime 已实现或生产契约已完成。
