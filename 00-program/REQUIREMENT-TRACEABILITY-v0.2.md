# Kynorbit 需求追踪矩阵 v0.2（提案）

- **状态：PROPOSED**
- **日期：2026-12-21**
- **版本关系：** 继承 v0.1 的现有需求映射；新增 Runtime v0.1 需求。
- **权威边界：** 不替代 IMPLEMENTATION-BACKLOG、EXECUTION-TRACKER、实验 Registry、Schema、ADR 或人工验收记录。状态必须以最新证据为准。

## v0.1 既有需求矩阵（原文保留）

- **状态：PROPOSED**
- **日期：2026-12-21**
- **用途：** 建立 Product Goal → Capability → Requirement → ADR → Task → Test → Evidence → Acceptance 的可追踪链。
- **不替代：** `REFERENCE-BASELINE-v1.2.md`、`IMPLEMENTATION-BACKLOG`、`EXECUTION-TRACKER`、实验注册表、Dataset Registry 或人工验收记录。

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| IMPLEMENTED | 代码/文档已存在；不代表运行或质量通过 |
| VERIFIED | 有可复核的自动化/人工证据 |
| PARTIAL | 部分条件满足，缺口明确 |
| BLOCKED | 技术/资源/依赖阻塞 |
| BLOCKED_LICENSE | 权利或许可未通过 |
| PROPOSED | 仅为设计提案 |
| NOT_STARTED | 尚未开始 |
| WAITING_USER | 等待用户人工判断或决定 |

需求状态不得仅凭任务标题或代码存在推断；必须引用具体 commit、测试结果或证据文件。

## 2. 需求矩阵

| Requirement | 能力 | 需求摘要 | 现有锚点/任务 | 验证方式 | 当前判断（本提案快照） |
|---|---|---|---|---|---|
| REQ-INPUT-001 | 横切 | 输入数据必须有来源、版本、hash、许可和格式元数据 | Dataset Registry、BM-001/002/003 | Registry Schema、hash/preflight | IMPLEMENTED；各数据集权利状态独立 |
| REQ-INPUT-002 | 横切 | 训练/dev/validation/held-out 按场景/序列隔离 | ADR-0009、BM-005、G-001 M3-T0、R-003 | Split manifest + leakage audit；训练归一化、初始化和 checkpoint selection 与 held-out 隔离 | IMPLEMENTED + CI VERIFIED：PR #16 train-only normalization、train-only COLMAP tracks、held-out pixels checkpoint freeze 后加载；R-003 历史 v1 结果不代表修复后 GPU run，TR-003 仍 PARTIAL |
| REQ-RUN-001 | 横切 | 每次运行记录代码、工具、参数、环境、输入输出哈希 | Run Manifest、PD-005、PD-006 | 重跑与 manifest 校验 | IMPLEMENTED；按具体 run 核验 |
| REQ-RUN-002 | 横切 | Runner 失败不得伪装成功；缺失完整性证据必须 fail-closed | Resolver、Integrity Report | 缺失/损坏/超时负向测试 | VERIFIED（code + CI）：声明报告缺失、无效 JSON、symlink escape 均 fail-closed；未声明报告的旧 manifest 兼容行为保留 |
| REQ-SCENE-001 | 横切 | Scene/Asset/Run/Quality 使用版本化 JSON 契约 | ADR-0012、schemas/ | Schema fixtures、golden tests | IMPLEMENTED v1 |
| REQ-SCENE-002 | 横切 | 真实观测/估计/假设/生成内容 provenance 可区分 | ADR-0014、C-001/G-001 | provenance audit | IMPLEMENTED 部分管线；需持续核查 |
| REQ-COORD-001 | 横切 | 坐标、单位、相机方向、像素中心有显式契约 | ADR-0012、coordinate golden | 正反转换 golden tests | IMPLEMENTED v1；跨管线覆盖待评 |
| REQ-QUALITY-001 | 横切 | 指标必须绑定表示、方法、数据划分和参考真值 | quality-report.schema.json、ADR-0009 | Schema + report audit | IMPLEMENTED v1；扩展需求另提案 |
| REQ-QUALITY-002 | 横切 | Mesh 与 Point Cloud/Gaussian 的质量不可混用 | R-001、R-003、Quality Schema | representation mismatch invalid fixtures | IMPLEMENTED v1 |
| REQ-VIEW-001 | E | Viewer 能加载并查看真实 Scene Package/资产 | PD-004、G3 Technical Readiness、Viewer | Browser smoke、asset load | IMPLEMENTED；不同表示覆盖有限 |
| REQ-VIEW-002 | E | Viewer 展示来源、质量和限制 | PD-004、console、Quality Report | Browser assertions + manual review | PARTIAL；按当前 Viewer 证据核查 |
| REQ-EDIT-001 | A/E | 对象独立选择、编辑、保存、重载 | C-001 Pilot、G-001 M4-A | object-level edit tests + geometry normal/winding tests | PARTIAL：generator 0.1.1 的 Z-face normals 已修复并通过 CI；历史 v0.1.0 pilot GLB 未覆盖，C-001 pilot 视觉/交互验收仍 REJECTED，需独立重生成并重评 |
| REQ-R3D-001 | B | 传统 SfM/MVS 多场景可复现并按模式分别报告 | R-001、TR-005、BM-003 | 官方 evaluator + per-scene report | PARTIAL/按场景记录 |
| REQ-GS-001 | B/E | Gaussian 训练/渲染有合理 densification、held-out 和资源对照 | R-003/TR-003 | PSNR/SSIM/LPIPS/FPS/VRAM | PARTIAL；当前固定高斯结果只是基线 |
| REQ-DYN-001 | C | 人体/对象运动表示含时间、骨架/轨迹和连续性 | H-001、G-001 M3 | pose/track temporal metrics | NOT_STARTED 或按各实验最新证据更新 |
| REQ-DYN-002 | E | 动态场景真实 3D runtime 与 2D compositor 区分 | G-001 M4-A | Three.js/WebGL2 3D interaction tests | PARTIAL；M4-A 明确为 2D compositor |
| REQ-LICENSE-001 | 横切 | code/weights/data/output/commercial/redistribution 分别审查 | ADR-0010、Dataset Registry | license gate audit | IMPLEMENTED 治理规则；若具体条款不清则 BLOCKED_LICENSE |
| REQ-PERF-001 | 横切 | 每次重型运行记录峰值显存/内存/时间/磁盘 | R-003、Runner manifests | resource telemetry | PARTIAL |
| REQ-REUSE-001 | 横切 | 只有真实复用和稳定契约后才抽取公共核心 | ADR-0005～0007 | 两条管线复用证据 + profiling | DEFERRED（符合现行基线） |

## 3. 已知执行映射

以下是映射锚点，不是对任务当前状态的重新判定：

- KF / BM：数据、基准和输入完整性。
- TR：专业管线和技术路线验证。
- PD：Manifest、Scene Package、Viewer、Runner 和端到端纵切片。
- C-001 / G-001：程序化创建、对象级编辑、动态状态和 Runtime。
- H-001 / D-001：动态人物、多传感器动态场景。
- ADR：稳定决策与不可静默改变的约束。
- Human Acceptance Packet / HUMAN-ACCEPTANCE.json：人工验收唯一记录入口。

## 4. 每项需求必须维护的证据字段

后续纳入自动化需求台账时，每项至少包含：

- `requirement_id`
- `capability_id`（A/B/C/D/E/CROSS）
- `statement`
- `priority`（MUST/SHOULD/COULD）
- `status`
- `source_baseline` / `adr_refs`
- `implementation_refs`（路径、commit）
- `test_refs`（命令、CI workflow/run）
- `evidence_refs`（manifest、报告、截图、日志）
- `acceptance_owner` / `human_acceptance`
- `known_gaps` / `last_verified_at`

## 5. 维护规则

1. 不复制已有任务成为新任务；在现有 Task ID 上建立映射。
2. 新需求先写 requirement，再决定是现有任务扩展还是新增任务。
3. 任务 DONE 只代表该任务定义的完成条件满足，不自动代表产品能力整体通过。
4. 修改质量阈值必须有 ADR/用户决定，并在评价前冻结。
5. 所有历史状态保留时间与证据来源；禁止把 WAITING_USER 或 REJECTED 自动改为 ACCEPTED。
6. 本表为初始人工映射，必须在 Phase A 对照当前分支 HEAD 逐项校验后才能标记 VERIFIED。


## 6. Runtime v0.1 新增需求（架构决策已批准；实现需求仍 PROPOSED）

ADR-0015 已于 2026-12-21 ACCEPTED，DEC-025/026 已在 `09-dashboard/OPEN-DECISIONS.md` 记录为 RESOLVED。此批准只确立架构/契约约束，不代表下列需求已经实现或验证；每项仍需对应代码、测试和证据后才能更新状态。

| Requirement | 能力 | 需求摘要 | ADR/架构锚点 | 验证方式 | 初始状态 |
|---|---|---|---|---|---|
| REQ-RT-001 | E | Viewer 能从现有 Scene Package 加载 Scene Graph 并显示对象层级 | ADR-0012、ADR-0015（ACCEPTED） | Contract + Browser tests | PROPOSED |
| REQ-RT-002 | E | Asset ID 与 Object ID 分离；同 Asset 多实例可独立识别 | ADR-0015 | Unit/golden tests | PROPOSED |
| REQ-RT-003 | E | 对象实例支持选择、聚焦和明确选中状态 | ADR-0015、Runtime Spec | Playwright | PROPOSED |
| REQ-RT-004 | E | GLB 对象实例支持 Move/Rotate/Scale，Transform 不修改源 Asset | ADR-0015 | Transform golden + integration tests | PROPOSED |
| REQ-RT-005 | E | Runtime Scene Save/Load 保持 ID、层级、Transform 和 Provenance | ADR-0015 | Round-trip tests | PROPOSED |
| REQ-RT-006 | CROSS | Schema v1 保持兼容；新 Scene Graph 使用独立版本化契约 | ADR-0012、ADR-0015 | v1 compatibility + migration tests | PROPOSED |
| REQ-RT-007 | E | Renderer Adapter 对 load/render/pick/transform/edit/animate/persist 能力显式声明 | ADR-0007、ADR-0015 | Capability matrix + unsupported tests | PROPOSED |
| REQ-RT-008 | CROSS | Runtime 对缺失资产、hash mismatch、非法层级和不支持操作 fail-closed | ADR-0003、ADR-0015 | Negative tests | PROPOSED |
| REQ-RT-009 | E | Runtime E2E 覆盖 load → select → transform → save → reload | Benchmark Strategy T-008/T-010 | Playwright | PROPOSED |
| REQ-RT-010 | CROSS | Runtime 记录冷加载、帧时间、FPS、内存和场景包大小 | REQ-PERF-001 | Performance report | PROPOSED |

## 7. 新增需求的实施规则

1. 新需求在用户批准战略/ADR 后纳入正式 Backlog。
2. RT-001 先做现状盘点，不预设现有 Viewer 必须重构。
3. ADR-0015 已 ACCEPTED；REQ-RT-006 仍须通过 RT-004 Schema/compatibility tests，任何实现都不得直接改变 Scene Manifest v1。
4. REQ-RT-002/004/005 是 Runtime 的核心不变量，必须先建立测试再扩展 UI。
5. REQ-RT-007 逐表示声明能力；PLY 首期可只读，Gaussian/NeRF 不假设支持对象级 Mesh 编辑。
6. 每项需求的状态要带 commit、test、evidence、last_verified_at；架构决策获批不自动改变需求实现状态。

## 8. v0.2 变更记录

- 保留 v0.1 的所有既有需求和状态定义。
- 新增 REQ-RT-001 至 REQ-RT-010。
- 明确 Runtime 需求不改变现有实验编号和 A–E 能力定义。
- 明确 Scene Manifest v1 的兼容边界。

## 9. RT-002 设计阶段映射（2026-12-21，PROPOSED）

> 状态说明：本节仅记录 RT-002 设计交付对需求的覆盖证据。**所有 REQ-RT-* 仍为 PROPOSED，未实现、未运行、未人工验收**；设计完成不等于实现或接受。ADR-0015 已于 2026-12-21 获项目负责人批准为 ACCEPTED（见 master 中 ADR-0015 与 OPEN-DECISIONS）；RT-004 尚未开始，Schema/Validator 生产实现与测试仍待 RT-004。

| Requirement | 设计覆盖 | 设计证据 | 设计期测试 | 当前状态 |
|---|---|---|---|---|
| REQ-RT-001（Scene Graph/对象层级） | 设计文档 §Q1/Q5/Q14；`SceneObject.parent_object_id`；顶层 `objects[]` | [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、[Schema](../schemas/runtime-scene-v0.1.schema.json) | valid fixture 含父子层级；无效 dangling/cycle/self-parent 被拒 | PROPOSED（设计完成，未实现） |
| REQ-RT-002（Asset ID / Object ID 分离、多实例） | §Q2/Q3/Q4/Q6；`object_id = obj_<32hex>`；`asset_ref`；确定性导入规则 | 设计文档、TS 类型草案、valid fixture 两实例共享 `synthetic-mesh` | `test_valid_fixture_demonstrates_shared_asset_instances`、`test_valid_fixture_object_ids_follow_import_rule`、重复 ID 负向 fixture | PROPOSED（设计完成，未实现） |
| REQ-RT-003（选择、聚焦、选中状态） | 设计文档 §2（Runtime State 不入文档）、§Q15 能力矩阵；UI/Selection Controller 留给 RT-006 | 设计文档；[任务单 RT-006](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md#rt-006) | 未运行（无 Runtime/浏览器测试） | PROPOSED（仅设计，未实现） |
| REQ-RT-004（Move/Rotate/Scale，不改源 Asset） | §Q6/Q7/Q8 + [Transform 契约](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)；local TRS 持久化、world 派生、glTF 边界转换 | 设计文档、Transform 契约、golden JSON | `test_runtime_scene_design.py` 10 组 golden 通过（设计期参考数学） | PROPOSED（设计完成，未实现） |
| REQ-RT-005（Save/Load 保持 ID/层级/Transform/Provenance） | §Q10/Q11/Q12 + §9 持久化布局；不可变版本 + 索引 + 原子写 + 并发冲突；Provenance 经 `asset_ref` 间接解析 | 设计文档、[任务单 RT-008](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md#rt-008) | 未运行（无 Save/Load 代码） | PROPOSED（仅设计，未实现） |
| REQ-RT-006（v1 兼容 + 独立版本化契约） | §Q13/§10 迁移策略；`kind=runtime_scene`、`schema_version=1`、封闭 Schema + `extensions`；未注册进 `SCHEMA_FILES` | Schema 提案、设计文档、ADR-0015 评审提案 R7 | `test_schema_is_not_registered_as_production_contract`、`test_runtime_document_is_rejected_as_scene_manifest_v1`、未知版本负向 fixture | PROPOSED（设计完成，未实现） |
| REQ-RT-007（Renderer Adapter 能力声明） | §Q15 能力矩阵草案（GLB 可编辑 / PLY 只读 / Gaussian、NeRF 不承诺 Mesh 式编辑） | 设计文档 §Q15、ADR-0015 评审提案 R8 | 未运行（能力契约实现留 RT-004/RT-006/RT-007） | PROPOSED（仅设计，未实现） |
| REQ-RT-008（fail-closed 负向行为） | §Q9、§5 错误码目录、无效 fixtures 18 个（含零版本 `v0000`、不存在的日期时间） | 设计文档、`schemas/fixtures/invalid/runtime-scene.v0.1.*.invalid.json` | 18 个无效 fixture 均按预期错误码拒绝（Schema 或参考语义层）；零版本与真实时间戳正负向测试 | PROPOSED（设计完成，未实现） |
| REQ-RT-009（Playwright E2E） | [任务单 RT-009](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md#rt-009)；未设计测试脚本 | 设计文档 §11 明确未覆盖 | 未运行（无 Runtime、无 E2E 脚本） | PROPOSED（未实现） |
| REQ-RT-010（性能记录） | 设计文档 §11 未覆盖；任务单 RT-009 包含冷加载/FPS/frame time/内存基线 | [任务单 RT-009](RUNTIME-V0.1-IMPLEMENTATION-TASKS.md#rt-009) | 未运行 | PROPOSED（未实现） |

### 9.1 维护说明

- 本节不修改 §2 既有需求判断，也不把任何 REQ-RT 状态提升为 IMPLEMENTED/VERIFIED。
- ADR-0015 已于 2026-12-21 ACCEPTED；RT-004 尚未开始，完成后将本节映射升级为正式契约测试与实现引用（commit、命令、证据）。
- 人工验收（T5）仍未进行；自动化/设计测试通过不能替代人工接受。

## 10. v0.2 增补记录（RT-002 设计阶段，2026-12-21）

- 保留 v0.1/v0.2 全部内容与状态；本文文件名与标题保持 v0.2，本节为 v0.2 文件内增补记录（不另建 v0.3 文件）。
- 新增 §9 RT-002 设计阶段映射：记录 10 条 REQ-RT 需求的设计覆盖、设计证据与设计期测试；状态仍全部为 PROPOSED。
- 明确 ADR-0015 已 ACCEPTED、RT-002 设计交付待评审、RT-004 尚未开始，Runtime 功能未实现，浏览器 E2E 与性能测试未运行。
