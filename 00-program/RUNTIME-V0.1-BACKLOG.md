# Runtime v0.1 Backlog（开发就绪候选）

- **状态：PROPOSED**
- **日期：2026-12-21**
- **关联：** PROJECT-STRATEGY-v1.0、ARCHITECTURE-BLUEPRINT-v0.2、ADR-0015、RUNTIME-V0.1-IMPLEMENTATION-SPEC.md。
- **正式映射（本 PR 分支提案）：** Runtime v0.1 Epic 映射到 `00-program/IMPLEMENTATION-BACKLOG-v0.2.md` 的 **PD-009**；RT-001～RT-009 是 PD-009 的细分工作项。该映射在 PR #20 合并前仅存在于提案分支，不代表 master 已更新。PD-004 仍是只读技术 Viewer，PD-006 仍是现有 Package→Viewer E2E，不覆盖对象编辑 Runtime。

## 1. Epic 目标

交付一个可用现有 GLB Scene Package 运行的静态 3D Runtime：对象树、稳定 Object ID、独立选择、Move/Rotate/Scale、版本化 Save/Load 和 Playwright Round-trip。

## 2. 工作项

| ID | 工作项 | 状态建议 | 依赖 | 估算 | 出口 |
|---|---|---|---|---|---|
| RT-001 | Viewer/Manifest/Scene Package 代码盘点与调用图 | PARTIAL（报告已提交，待 review/CI） | 无 | 0.5–1 d | [代码盘点报告](RUNTIME-CODEBASE-INVENTORY-2026-12-21.md)；文件/模块/数据流/扩展点/测试缺口已整理，待 review/CI 收口 |
| RT-002 | Scene Graph 与 Object Instance 模型设计 | WAITING_ADR | RT-001 | 1–2 d | Type 草案、对象身份规则、层级/Transform golden cases |
| RT-003 | ADR-0015 评审、修订和批准 | WAITING_USER | RT-001/002 | 0.5 d + review | 决策状态 ACCEPTED 或明确 REJECTED |
| RT-004 | 新版本 Scene Document Schema/validator/fixtures | BLOCKED_BY_ADR | RT-003 | 1–2 d | valid/invalid fixtures、v1 compatibility tests |
| RT-005 | GLB 节点与 Object ID 映射 | BLOCKED_BY_RT004 | RT-004 | 1–2 d | 稳定映射和同 Asset 多实例测试 |
| RT-006 | Scene Tree、选择、聚焦与高亮 | BLOCKED_BY_RT005 | RT-005 | 2–3 d | Playwright selection tests |
| RT-007 | Transform Controller（Move/Rotate/Scale） | BLOCKED_BY_RT006 | RT-006 | 2–4 d | local/world、矩阵/四元数 golden tests |
| RT-008 | Scene Save/Load 与版本化持久化 | BLOCKED_BY_RT004_RT007 | RT-004/007 | 2–3 d | 新版本保存、原资产 hash 不变、round-trip |
| RT-009 | Playwright E2E、性能基线和人工验收包 | BLOCKED_BY_RT008 | RT-008 | 1–2 d | CI、冷加载/FPS/frame time/内存和人工检查 |

估算为初步工程量级，不是承诺工期；RT-001 已基于 master commit `083b30a9` 形成初步盘点报告，待 PR #20 最新 HEAD 的 CI 与项目负责人 review 后再关闭。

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

- [ ] 现有模块和调用路径均有仓库路径引用。
- [ ] Scene Manifest / Asset Manifest / GLB loader / loadedObjects / ViewerState 的关系已画清。
- [ ] 现有测试覆盖和缺口列出。
- [ ] Asset ID / Object ID 当前语义缺口已确认。
- [ ] 说明 Scene Manifest v1 的封闭约束和 ADR-0012 影响。
- [ ] 给出最小增量设计，不建议重写 Viewer。
- [ ] 无 Schema/运行时代码变更，或任何额外变更均有独立批准和测试。
- [ ] 报告提交 PR，CI 通过。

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

先执行 RT-001；基于盘点修订 RT-002/ADR-0015；ADR 获批后实现 RT-004/005/006/007/008/009。Runtime 前端和专业 GPU 实验可以并行；GPU 重型作业继续串行。
