# Runtime v0.1 — RT-003～RT-009 可执行任务单

- **状态：** RT-001/002/003/004 已完成；RT-004 于 2026-12-23 合并；RT-005 Lite 等待 Vertical Slice 001 需求定义
- **日期：** 2026-12-23
- **阶段路线：** [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)
- **任务：** PD-009 / RT-002 Phase E 输出
- **上游：** [RUNTIME-V0.1-BACKLOG.md](RUNTIME-V0.1-BACKLOG.md)、[RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、[RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)、[ADR-0015-REVIEW-PROPOSAL.md](ADR-0015-REVIEW-PROPOSAL.md)
- **工作分支建议：** 每个任务独立分支 `feat/rt-00x-<short-name>` 或 `fix/...`，Conventional Commits，PR review + CI；不直接推 master。

## 0. 开发顺序与门禁

```text
RT-001（已进入 master，完成）
  └─ RT-002（设计交付 PR #23 已合并，`6e7a035`）
       └─ RT-003（ADR-0015 评审/批准 —— 已于 2026-12-21 ACCEPTED）
            └─ RT-004（生产契约）  ← MERGED 2026-12-23
                 └─ Stage 1：定义 Vertical Slice 001（真实输入/用户任务/验收）
                      └─ RT-005 Lite（仅切片需要的 GLB/Object ID 映射）
                           └─ 按切片需要选择 RT-006/007/008/009 的最小子集
                                └─ 端到端集成 / 真实运行 / 质量报告 / 人工验收
```

- **当前状态：** ADR-0015 已 ACCEPTED；RT-002 已通过 PR #23 合并（`6e7a035`）；RT-004 已通过 PR #24 合并（`2da814a`）；当前先定义 Vertical Slice 001，再确定 RT-005 Lite 的具体范围。
- **并行性：** 场景定义、Viewer/Runner 盘点、许可核验和 CPU/前端工作可并行；GPU 重型任务继续串行且不是 Runtime v0.1 的默认前置条件。RT-005 Lite 及其后续功能由切片需求驱动，不机械执行完整串行任务链。
- **统一 DoR（进入 READY 前）：** 需求/ADR 引用明确；输入输出与文件边界明确；测试策略与负向用例明确；验收标准可判定；风险与回滚明确；无许可/数据/GPU 阻塞。
- **统一 DoD（DONE）：** 代码完成；单测/集成/浏览器测试按要求通过；负向测试通过；文档/状态同步；证据保存（命令、输出、截图/state JSON）；无未解释回归；`python scripts/validate_program.py` 通过；PR CI 通过；人工验收状态单独记录（自动化不等于人工接受）。

---

<a id="rt-003"></a>

## RT-003 — ADR-0015 评审、修订与批准

- **Scope：** 项目负责人评审 [ADR-0015-REVIEW-PROPOSAL.md](ADR-0015-REVIEW-PROPOSAL.md) 的 R1–R8 与 DEC-025-a..d、DEC-026；决定接受（附条件）、要求修改或拒绝；记录决定并更新状态文档。**不是编码任务，AI 不得自行批准。**
- **Dependencies：** RT-002 设计包（已完成，待 review）。
- **Input：** ADR-0015（评审时点 PROPOSED；2026-12-21 已 ACCEPTED）、评审提案、设计文档、Schema/fixtures/golden、`LOCAL-EXECUTION-BASELINE.md`。
- **Output：** 明确决定记录；若接受：ADR-0015 状态 ACCEPTED（附评审决议/链接，不删原历史）、OPEN-DECISIONS DEC-025/026 RESOLVED、Backlog RT-003 DONE / RT-004 READY；若要求修改：修订清单与重评安排；若拒绝：Runtime v0.1 实现保持停止并记录原因。
- **Files expected to change：** `09-dashboard/OPEN-DECISIONS.md`、`07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md`、`00-program/RUNTIME-V0.1-BACKLOG.md`、`00-program/IMPLEMENTATION-BACKLOG-v0.2.md`（状态同步，必要时 dashboard 重新生成）。
- **Tests：** 无代码测试；`python scripts/validate_program.py`；`python scripts/generate_dashboard.py` 无意外 diff。
- **Acceptance criteria：** 决策问题逐项有明确答案；状态文档准确区分“设计完成/ADR 批准/功能实现/测试通过”；没有把 PROPOSED 误写为 ACCEPTED；R1–R8 若修改，列出需同步修改的 Schema/fixtures/golden/文档。
- **Risks：** 约定冲突未决（wxyz/row_major vs 蓝图 XYZW/column-major）；范围扩大；决策记录与代码状态不一致。
- **Rollback strategy：** 文档提交可回退；决策历史以新增记录/附录保留，不覆盖既有历史。
- **Estimated effort：** 0.5 天 + 评审等待（非编码）。

---

<a id="rt-004"></a>

## RT-004 — Runtime Scene Document Schema / validator / fixtures 生产化

- **生产契约设计记录：** [RT-004-PRODUCTION-CONTRACT.md](RT-004-PRODUCTION-CONTRACT.md)（Schema identity、Y-up/尺度字段、Python/TypeScript API、parity 与 v1 边界）

- **Scope：** 在 ADR-0015 接受后，把 RT-002 设计提升为正式生产契约：复用唯一 `runtime-scene-v0.1.schema.json` 文件并登记 `runtime_scene`；实现 Python 语义校验与 TypeScript 类型/校验器；共享 fixtures 双语言判定/错误码/JSON path parity；增加 v1 兼容回归；提供迁移框架最小占位（无实际迁移）。不实现 Viewer 加载/UI/持久化。
- **Dependencies：** RT-002 MERGED（PR #23 / `6e7a035`）+ RT-003（ADR-0015 ACCEPTED）。
- **Input：** `schemas/runtime-scene-v0.1.schema.json`、`schemas/types/runtime-scene-v0.1.d.ts`、`schemas/fixtures/{valid,invalid}/runtime-scene.v0.1.*`、`schemas/fixtures/golden/runtime-transform.golden.json`、`test_runtime_scene_design.py`、ADR-0012。
- **Output：** 生产 Schema 注册；`kynorbit_lab` 可复用的语义校验 API（稳定错误码）；`viewer/src/scene/scene-document.ts` 类型与校验函数；双语言 fixtures 一致性测试；v1 不回归证据。
- **Files expected to change：**
  - `kynorbit-lab/src/kynorbit_lab/contracts.py`（登记 `runtime_scene` 到 `SCHEMA_FILES`，必要时把语义校验委托到新模块）
  - 新增 `kynorbit-lab/src/kynorbit_lab/runtime_scene.py`（或等价模块：语义校验、ID 规则、错误码）
  - 新增 `kynorbit-lab/tests/test_runtime_scene_contract.py`（或升级设计期测试）
  - 新增 `viewer/src/scene/scene-document.ts` + `viewer/tests/scene-document.test.ts` + `viewer/scripts/runtime-scene-parity.mjs`
  - 新增 `kynorbit-lab/scripts/check_runtime_scene_parity.py`（在 Node/TypeScript 依赖安装后由 CI 调用）
  - `schemas/README.md`、`00-program/RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md`、`.github/workflows/validate.yml`（契约状态、坐标/尺度形状与 parity CI 门禁）
- **Tests：**
  - Python：全部有效 fixtures 通过；全部无效 fixtures 以预期错误码拒绝；v1 既有 fixtures/测试全过；Schema 封闭性（未知字段拒绝、`extensions` 保留）；未知 `schema_version` 拒绝；零版本（`v0000`）拒绝；真实时间戳解析（非法日期/时间/闰年/时区偏移拒绝）；语义负向（重复 ID、悬空父、自父、环、非单位四元数、arbitrary 伪米制、资产引用不一致）。
  - TypeScript：Vitest 对同一批 fixtures 的接受/拒绝集合与 Python 一致；类型编译通过。
  - `python -m unittest discover -s kynorbit-lab/tests`；`cd viewer && npm test && npm run test:server && npm run build`；`python scripts/validate_program.py`。
- **Acceptance criteria：** 生产 Schema 与 fixtures 受 CI 保护；Python/TS 对同一 fixture 集合的接受/拒绝、错误码和 JSON path 完全一致；v1 Scene Manifest 无任何字段/语义变更；无运行时加载/持久化代码提前落地；错误码文档化。
- **Risks：** Schema 接受后仍改动字段（需走版本升级）；Python/TS 两套校验漂移；过度设计迁移框架。
- **Rollback strategy：** 单 PR 可回退；回退后 Schema 仍为提案文件，不影响 v1 与现有 Viewer；无持久化数据产生。
- **Estimated effort：** 1–2 天。

---

<a id="rt-005"></a>

## RT-005 — v1 Scene Package 适配器 / GLB 节点映射 / 稳定 Object ID

**当前执行约束（2026-12-23）：** 本节是完整候选范围，不代表立即全量实施。先完成 Vertical Slice 001 规格；仅当切片需要时启动 RT-005 Lite，范围限于稳定 Object ID、必要 GLB 节点映射、Scene Graph 导入和同 Asset 多实例隔离。完整适配能力、后续选择/Transform/持久化任务须由端到端验收需求逐项启用。详见 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)。

- **Scope：** 实现只读适配：现有 Scene Package（Scene Manifest v1 + Asset Manifest v1）→ Runtime Scene Document v1 初始导入；确定性 Object ID；在 Viewer 内构建 Scene Graph 运行时对象：每个 SceneObject 独立 Three.js 根对象、父子层级、local TRS、同 Asset 多实例独立实例化；暴露可供测试读取的 runtime state；声明能力矩阵（GLB 可编辑 / PLY 只读 / 其他 unsupported）。不做选择/UI/保存。
- **Dependencies：** RT-004。
- **Input：** 真实 `viewer/fixtures/synthetic-package`、Runtime valid fixture、ADR-0015 已接受的契约、现有 `viewer/src/loaders/glb.ts` / `ply.ts` / `validation.ts` / `security.ts`。
- **Output：** 适配器函数与运行时 Scene Graph 模块；`window.__KYNORBIT_STATE__.runtime`（或等价只读快照）含 `objects[]`（object_id、asset_id、parent_object_id、local_transform、world_transform、visible、capabilities）；同 Asset 两实例测试证据；GLB 源文件 SHA 不变。
- **Files expected to change：**
  - 新增 `viewer/src/scene/scene-graph.ts`（父子关系、环检测、world 计算、查找/遍历）
  - 新增 `viewer/src/scene/object-identity.ts`（确定性/随机 ID 生成与校验）
  - 新增 `viewer/src/scene/package-adapter.ts`（v1 包 → Runtime Scene Document）
  - 新增 `viewer/src/renderers/capabilities.ts`（表示能力声明）
  - 修改 `viewer/src/loaders/glb.ts`（如需要暴露根/实例化克隆策略）、`viewer/src/main.ts`（接入新 Scene Graph 加载路径，保留旧资产级路径作为只读兼容/回退）
  - 新增 `viewer/tests/scene-graph.test.ts`、`viewer/tests/package-adapter.test.ts`；必要时新增多节点/多实例 GLB fixture（`viewer/fixtures/` + `build_fixtures.py`）
- **Tests：**
  - 单元：ID 唯一/确定性/不依赖 GLB node name；环/悬空父/自父拒绝；local→world 计算与 golden 一致；父子组合。
  - 集成：synthetic package 导入生成 Runtime Scene Document 并通过 RT-004 校验；两个对象引用 `synthetic-mesh` 时生成两个独立 Three.js 根对象且 transform 独立；GLB node name 改名/重导出不改变 object_id；PLY 对象 capability 为只读；缺失资产/哈希不符/非法 Manifest 继续 fail-closed。
  - 浏览器/证据：加载 synthetic package 后 state 含对象树（若本轮不接入 UI，仍以 state JSON 证据为准）。
- **Acceptance criteria：** 适配器可重复、幂等生成初始 Runtime 文档；同 Asset 多实例独立；Object ID 与 GLB 内部节点解耦；源 GLB 字节不变；v1 旧加载路径不回归。
- **Risks：** Three.js 克隆/共享几何与材质导致实例互相影响；GLB 多 scene/skin/animation；大资产内存；旧 Viewer 行为回归。
- **Rollback strategy：** 新加载路径置于显式开关/模块后，可回退到旧资产级加载；无持久化数据；单 PR 回退。
- **Estimated effort：** 1–2 天。

---

<a id="rt-006"></a>

## RT-006 — Scene Tree、选择、聚焦与高亮

- **Scope：** UI 显示对象层级树（名称、Object ID、Asset ID、只读/可编辑标识）；点击树/视口选择唯一对象；`selectedObjectId` 仅存在于运行态；高亮/outline；聚焦相机；取消选择；同 Asset 多实例可独立选择；不支持 pick 的表示给出明确提示；为浏览器测试暴露状态。
- **Dependencies：** RT-005。
- **Input：** RT-005 运行时 Scene Graph 与 state 钩子；现有 `viewer/index.html`、`style.css`、`main.ts`、OrbitControls。
- **Output：** Scene Tree 面板、Selection Controller、聚焦/高亮行为、`selectedObjectId` 运行态字段、浏览器测试断言。
- **Files expected to change：**
  - 新增 `viewer/src/editor/selection-controller.ts`
  - 新增 `viewer/src/ui/scene-tree.ts`（或等价）
  - 修改 `viewer/index.html`、`viewer/src/style.css`、`viewer/src/main.ts`
  - 新增 `viewer/tests/selection.test.ts`；扩展 `viewer/scripts/browser-check.mjs`（或新增 runtime browser check 脚本）
- **Tests：**
  - 单元：选择唯一性、取消选择、同 Asset 两实例切换、聚焦目标计算、不支持 pick 的返回明确错误。
  - 浏览器（Playwright）：加载 → Scene Tree 可见含 Object ID → 选择对象 A → state.selectedObjectId 正确 → 选择同 Asset 对象 B → 状态切换且 A 不保持选中 → 聚焦相机变化 → 取消选择；截图/state JSON 证据。
  - 回归：现有资产加载/相机/错误包测试不变。
- **Acceptance criteria：** 树展示层级与稳定 ID；选择不修改持久化文档/源资产；同 Asset 多实例可独立选择；高亮可见且不改源材质（可恢复）；聚焦有效；错误表示有明确提示；无控制台错误。
- **Risks：** 拾取性能与 Points/透明材质；高亮改变材质后未恢复；OrbitControls 与点击冲突（拖拽阈值）；大场景树渲染。
- **Rollback strategy：** UI 面板与控制器可移除/隐藏；不影响加载与文档；单 PR 回退。
- **Estimated effort：** 2–3 天。

---

<a id="rt-007"></a>

## RT-007 — Transform Controller（Move / Rotate / Scale，local / world）

- **Scope：** 对选中对象执行 Move/Rotate/Scale；local（默认）/world 模式；数值 Inspector；非法输入拒绝；dirty state；Undo/Redo（SHOULD）；world 编辑回写与不可分解拒绝；删除父节点重挂子节点保持世界变换（若纳入本轮编辑操作）；只影响实例，不改源 Asset/其他实例。
- **Dependencies：** RT-006。
- **Input：** [RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)、[runtime-transform.golden.json](../schemas/fixtures/golden/runtime-transform.golden.json)、RT-005 场景图、RT-006 选择控制器。
- **Output：** Transform 数学模块（TS，与 golden 对齐）、Gizmo/Inspector 控制器、Undo/Redo 栈（至少覆盖 Transform）、dirty state、`runtime.objects[].local_transform/world_transform` 实时状态、浏览器证据。
- **Files expected to change：**
  - 新增 `viewer/src/editor/transform-math.ts`（TRS/matrix/quaternion、world/local 回写、分解、删除父节点变换保持）
  - 新增 `viewer/src/editor/transform-controller.ts`（Gizmo/输入/校验）
  - 新增 `viewer/src/editor/undo-stack.ts`
  - 修改 `viewer/src/main.ts`、`viewer/index.html`、`viewer/src/style.css`
  - 新增 `viewer/tests/transform-math.test.ts`、`viewer/tests/transform-controller.test.ts`；扩展浏览器检查脚本
- **Tests：**
  - TS golden：与 `runtime-transform.golden.json` 全部用例一致（容差：矩阵/向量 1e-9，四元数单位 1e-6）。
  - 属性/随机：可分解 TRS 矩阵往返 ≥1000 组；深层父链误差；world 模式绕枢轴旋转/缩放。
  - 负向：NaN/Infinity、0/负缩放、非单位四元数、非可分解剪切返回 `TRANSFORM_NON_DECOMPOSABLE` 且不改状态。
  - 隔离：编辑实例 A 不影响同 Asset 实例 B；源 GLB SHA-256 不变；Undo/Redo 恢复精确数值；dirty state 正确。
  - 浏览器：选中对象 → Move/Rotate/Scale → state 中 local/world transform 更新；local/world 切换行为；截图/state 证据。
- **Acceptance criteria：** golden 全过；local/world 语义符合契约；非法输入全部拒绝；同 Asset 实例互不影响；源资产未改；Undo/Redo 与 dirty state 可用（若 SHOULD 项未做需在 PR 明确记录并征得同意）；浏览器证据完整。
- **Risks：** Three.js TransformControls 使用 Y-up/XYZW 约定，边界转换错误；world 模式非均匀缩放链剪切；Gizmo 与 OrbitControls 事件冲突；浮点漂移；撤销栈与 UI 状态不同步。
- **Rollback strategy：** Gizmo 功能可开关；未保存编辑不落盘；单 PR 回退，文档格式不变。
- **Estimated effort：** 2–4 天。

---

<a id="rt-008"></a>

## RT-008 — Scene Save / Load 与版本化持久化

- **Scope：** 独立可写 scene store；不可变版本文件 + 版本索引；原子写（临时文件 + fsync + rename）；单写者锁 + `base_scene_version`/`base_document_sha256` 乐观并发；Viewer 写接口（仅白名单 store、路径/来源校验、不改只读 package 服务语义）；Load 已有版本/旧版本；Save 生成新版本（`vNNNN`）；保存前校验；原始 Scene Package/GLB 不变；错误处理与恢复。
- **Dependencies：** RT-004（Schema/validator）、RT-007（可编辑 Transform 状态）。
- **Input：** 设计文档 §9/§Q10–Q12、RT-004 校验器、RT-005 运行时状态、RT-007 编辑状态。
- **Output：** `scene-store` 模块（Node 服务端 + 浏览器客户端）；`scenes/<scene_id>/versions/vNNNN.runtime-scene.json` 与 `scene-versions.json`；写接口与错误码；Save/Load round-trip 测试与证据。
- **Files expected to change：**
  - 新增 `viewer/server/scene-store.mjs`（store 路径解析、锁、原子写、版本索引、并发检查）
  - 修改 `viewer/server/serve.mjs`（新增受限写路由，保留 GET/HEAD 与只读 package 边界；或独立 runtime server 入口）
  - 新增 `viewer/src/persistence/scene-store.ts`（客户端 save/load）
  - 修改 `viewer/src/main.ts`（保存按钮/版本加载/恢复）
  - 新增 `viewer/tests/scene-store.test.mjs`、`viewer/tests/persistence.test.ts`；新增集成测试脚本/证据
- **Tests：**
  - 服务端（Node test runner）：原子写失败/中断不产生半成品索引；索引不指向不存在文件；并发保存（两个 base 相同）一个成功一个 `SCENE_VERSION_CONFLICT`（409）；锁与 stale 处理；路径穿越/符号链接/非法 scene_id 拒绝；只读 package root 不可写；写路由仅允许白名单 store。
  - 集成/浏览器：load → 编辑 → save 新版本（`v0002`，parent `v0001`）→ reload → Object ID/层级/Transform/Asset 引用/来源一致；旧版本仍可加载；从旧版本恢复生成新版本不覆写历史；保存后源 `scene.json` 与 GLB/PLY SHA-256 不变；错误包（缺失资产/hash mismatch）不写入。
  - Windows 文件系统 rename/锁行为实测记录（本地 Windows + CI Linux 差异如实标注）。
  - `python scripts/validate_program.py`、Lab 测试、Viewer 测试、build 全过。
- **Acceptance criteria：** 版本化 Save/Load round-trip 通过；原子性与并发冲突有测试；源包/源资产未修改；写入边界安全；错误码明确；旧版本可读；无静默丢字段（`extensions` 保留）；CI 通过。
- **Risks：** Windows rename 语义/杀毒/文件锁差异；并发与崩溃恢复边界；写接口安全（CSRF/本地其他进程）；磁盘满；大文档性能；索引与孤儿文件清理。
- **Rollback strategy：** 写接口可用配置关闭，Viewer 回到只读模式；版本文件不可变，回滚 = 加载旧版本或新建版本；单 PR 回退不破坏源包。
- **Estimated effort：** 2–3 天。

---

<a id="rt-009"></a>

## RT-009 — Playwright E2E、性能基线与人工验收包

- **Scope：** 固定 fixture 的端到端自动化：load → select → transform（move/rotate/scale）→ save → reload；校验 Object ID、层级、Transform、Asset 引用、Provenance/许可摘要一致；错误路径（invalid manifest / missing asset / hash mismatch / unsupported）浏览器断言；记录冷加载时间、帧时间、FPS、内存、包大小、设备/浏览器信息；输出截图与 state JSON 证据；准备人工交互验收清单（操作可理解性、视觉/交互质量）并单独记录 ACCEPTED/PARTIAL/REJECTED。
- **Dependencies：** RT-008。
- **Input：** RT-004～RT-008 产物；固定 synthetic package 与 Runtime fixtures；本机 Chrome/Edge（`playwright-core`，不下载浏览器）。
- **Output：** E2E 脚本与证据目录（截图、state JSON、性能 JSON）；CI 集成决定与记录；人工验收包更新。
- **Files expected to change：**
  - 新增 `viewer/scripts/runtime-e2e.mjs`（或扩展 `browser-check.mjs` 并保持原用例）
  - 新增 `viewer/evidence/runtime-v0.1/`（截图、state、perf JSON；体积控制，不提交大二进制）
  - `.github/workflows/validate.yml`（若加入 headless 浏览器测试；需评估 runner WebGL2 可用性，不能则明确标注未在 CI 运行）
  - `HUMAN-ACCEPTANCE-PACKET.md` / `.html`、`09-dashboard/HUMAN-ACCEPTANCE.json`（仅新增待人工评审条目，不自动写 ACCEPTED）
  - `00-program/RUNTIME-V0.1-BACKLOG.md`、`REQUIREMENT-TRACEABILITY-v0.2.md`（证据更新）
- **Tests：**
  - 自动化：完整 E2E 断言通过（0 console/page error）；重载后 ID/层级/Transform/来源一致；原 GLB SHA 不变；错误路径断言；性能 JSON 生成。
  - CI：本地运行记录；若加入 CI，记录真实 workflow run 结果；若因 WebGL2 限制未加入，PR/报告中明确“未在 CI 运行”，不得写成 CI 覆盖。
  - 人工：提交截图/证据给项目负责人评审；记录决定与理由。
- **Acceptance criteria：** E2E 自动化证据齐全；性能基线有真实数值与环境信息；错误路径有可见错误；人工验收独立记录且未由 AI 代填 ACCEPTED；未运行项如实标注。
- **Risks：** CI headless WebGL2 不可用/不稳定；性能数据受机器影响；截图/证据体积；人工验收拖延；把自动化通过误写成人工接受。
- **Rollback strategy：** 脚本/证据可回退；不影响已保存版本与源包；人工验收状态只追加不篡改历史。
- **Estimated effort：** 1–2 天。

---

## 1. 第一个可直接交给编码 Agent 的任务

**RT-004**（前提：RT-003 已由项目负责人明确 ACCEPTED，且 R1–R8 若有修订已同步到设计产物）。

交接时必须附带：
- 已批准的 ADR-0015 决定记录与修订清单（如有）；
- 本设计包路径（Schema、TS 类型、fixtures、golden、设计期测试）；
- 明确边界：只做契约/校验/类型/fixtures 测试，不实现 Viewer 加载/UI/保存；
- 验收命令与证据要求：Lab unittest、Viewer Vitest/server/build、`validate_program.py`，以及 Python/TS 对同一批 fixtures 接受/拒绝一致。

## 2. 下一阶段风险（汇总）

1. **ADR 未决风险：** DEC-025/026 未定前 RT-004 不能开始；若修改 Transform 约定，Schema/fixtures/golden/TS 类型需同步返工。
2. **约定漂移风险：** 蓝图 §3.4（XYZW/column-major）与 ADR-0012 fixtures（wxyz/row_major）冲突；必须在 RT-003 锁定并由 RT-004/RT-007 双语言 golden 锁定。
3. **GLB/坐标风险：** glTF 为 +Y/米，Scene 可能 +Z/arbitrary；导入/渲染边界必须显式处理并记录 `scale_status`。
4. **持久化安全/原子性风险：** 写接口、锁、Windows rename、崩溃恢复需 RT-008 专门测试；不得放宽现有只读 server。
5. **测试真实性风险：** 当前 CI 不含浏览器 E2E；RT-009 需解决或如实标注；设计期测试通过不等于 Runtime 功能通过。
6. **范围风险：** v0.1 仅 GLB 编辑闭环；PLY 只读、Gaussian/NeRF 不承诺 Mesh 式编辑；不引入数据库/微服务/ECS/C++。
