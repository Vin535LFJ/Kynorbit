# ADR-0015 评审提案（RT-003 决策输入，历史评审记录）

- **状态：** REVIEW PROPOSAL / 历史评审记录（ADR-0015 已于 2026-12-21 由项目负责人批准为 **ACCEPTED**；正式批准记录见 master 中 `07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md` §12 与 `09-dashboard/OPEN-DECISIONS.md`。本文件保留为 RT-002 设计评审历史，不再代表待决状态。）
- **日期：** 2026-12-21
- **任务：** PD-009 / RT-002 交付 → RT-003 决策
- **被评审文档：** [ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md](../07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md)（评审时点为 PROPOSED；2026-12-21 已 ACCEPTED，见 §7）
- **设计依据：** [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、[RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)、[runtime-scene-v0.1.schema.json](../schemas/runtime-scene-v0.1.schema.json)
- **关联待决：** DEC-025（ADR-0015 契约）、DEC-026（Runtime v0.1 范围与顺序）——均已于 2026-12-21 RESOLVED（见 §7）

> **重要：** 本文件是评审输入，不是批准记录。AI 不得自行将 ADR-0015 改为 ACCEPTED，也不得代替项目负责人决定 DEC-025/DEC-026。以下“建议”只有负责人明确接受后才生效。

## 1. 评审结论摘要

ADR-0015 的方向与 RT-002 设计一致：采用方案 B（新增独立版本化 Runtime Scene Schema，保留 v1 读取），Asset ID / Object ID 分离，Scene Manifest 与 Runtime State 分离，Save 创建新 Scene Version，不覆盖源资产。**建议：在附条件澄清后 ACCEPTED**，条件是对以下 8 项契约细节做显式确认/修订（不改变 ADR 原始历史文本，以评审决议/附录记录）。

**四状态区分：**

| 维度 | 当前状态 | 证据 |
|---|---|---|
| RT-002 技术设计 | **已完成（设计）** | 设计文档 + Schema 提案 + fixtures + golden + 设计期测试 |
| ADR-0015 批准 | 评审时点 **未完成（PROPOSED）**；2026-12-21 已 **ACCEPTED**（见 §7） | 本评审提案待 DEC-025 → 已由项目负责人批准 |
| 功能实现 | **未实现** | 无 Runtime Scene 加载/选择/变换/保存代码 |
| 功能测试 | **未运行（仅设计期 fixture/golden 测试）** | 无 Runtime 单元/集成/浏览器 E2E |

## 2. ADR-0015 与设计逐项对照

| ADR-0015 条目 | 设计落实 | 一致性 | 需确认/澄清 |
|---|---|---|---|
| §3 方案 B（独立版本化 Schema） | `kind=runtime_scene`、`schema_version=1` 独立文档 | 一致 | 确认文档契约版本号从 1 开始（与 v1 Manifest 判别方式一致） |
| §4 Asset ID / Object ID / Scene ID / Scene Version | `asset_ref.asset_id` 沿用 v1；`object_id = obj_<32hex>`；`scene_id` 跨版本稳定；`scene_version = vNNNN` | 一致 | 确认对象 ID 格式与“初始导入确定性、后续随机、不重用”规则 |
| §4 Object Transform 不改 Asset 几何 | 仅持久化 local TRS；GLB 源文件不变；几何修改需派生 Asset | 一致 | — |
| §5 必需字段（scene_id、scene_version、schema_version、coordinate_system、conventions、object_id、asset_id、parent_object_id、local_transform、visibility、name、components、renderer_hint、provenance_ref、quality_report_refs、license_ref、source_manifest_version、created_from_scene_version、extensions） | 已覆盖 `scene_id`、`version.scene_version`、`schema_version`、`coordinate_system`、`transform_convention`、`object_id`、`asset_ref.asset_id`、`parent_object_id`、`local_transform`、`visible`、`name`、`components?`、`renderer_hint?`、`source.scene_manifest_uri/sha256/source_scene_id`、`version.parent_scene_version`、`extensions?` | 部分差异 | **修订点 R1/R2**：① `provenance_ref` / `quality_report_refs` / `license_ref` 不逐对象复制，改为通过 `asset_ref → Asset Manifest/Scene Manifest` 间接解析，避免第二套注册表；② `source_manifest_version` 由 `source.scene_manifest_uri + sha256` 钉住，v1 固定；`created_from_scene_version` 由 `version.parent_scene_version` 表达；`renderer_hint`/`components` 保留可选 |
| §5 坐标/单位/尺度状态 | `coordinate_system` 沿用 v1；`scale_status` 三态；`transform_convention` 固定 | 一致但需明确 | **修订点 R3**：固定 `wxyz` + column-vector + row-major 序列化 + TRS；解决蓝图 §3.4（XYZW/column-major）与 ADR-0012 fixtures（wxyz/row_major）的冲突 |
| §6 持久化 vs 运行态 | 文档不包含选择/hover/gizmo/相机临时状态；无效 fixture 验证 `runtime_state` 被拒 | 一致 | 确认相机/环境配置是否排除在 v0.1 之外（当前排除） |
| §7 Save/Load 语义 | 不可变版本文件 + 版本索引；临时文件+fsync+原子 rename；base version 冲突 409；源包只读；校验引用/哈希/无环/Transform | 一致，更具体 | **修订点 R4**：保存位置为独立可写 scene store（不在源包内）；锁 + 乐观并发；Windows rename 语义需 RT-008 实测 |
| §7 不支持的表示显式 unsupported | 能力矩阵：GLB 可编辑、PLY 只读、Gaussian/NeRF 不承诺 Mesh 式编辑 | 一致 | 确认 v0.1 PLY 是否允许保存“对象存在/可见性”但禁止变换（当前设计：允许组织字段，禁止 transform） |
| §8 Renderer Adapter 能力模型 | 设计文档 §Q15 给出 10 项能力矩阵草案 | 一致（草案） | 能力契约细节留 RT-004/RT-006/RT-007 实现并测试 |
| §9 测试与验收 | 设计期：有效/无效 fixtures、ID 规则、Transform golden、v1 隔离测试；Runtime 测试待 RT-004+ | 部分 | 自动化通过不能替代人工接受；浏览器 E2E 尚未实现 |
| §10 后果/代价 | 新增 Schema/validator/fixtures/迁移/版本管理/持久化层 | 一致 | — |
| §12 状态与后续 | 保持 PROPOSED，等待负责人 | 一致 | 本提案不改变状态 |

## 3. 建议的修订/澄清（供 DEC-025 决定）

**R1 — 资产引用不复制元数据（推荐采纳）。** `SceneObject.asset_ref = {asset_id, manifest_uri}` 仅作指针；来源 Scene Manifest 以 `source.scene_manifest_uri + sha256` 钉住。Provenance、License、Quality 通过资产引用间接解析。理由：遵守“不另建第二套 Asset Registry/Resolver/Quality Report”，避免与 Asset Manifest 漂移。替代方案（在每个对象内嵌 provenance/license/quality 引用）会造成重复真值与同步负担，不推荐。

**R2 — 版本元数据与字段收敛（推荐采纳）。** `SceneVersionMetadata` 作为顶层 `version` 对象：`scene_version`、`parent_scene_version`、`created_at`、`created_by{name,version}`、可选 `change_summary`。`source_manifest_version` 不单列（v0.1 来源固定 Scene Manifest v1，由 `source.scene_manifest_sha256` 钉住）；未来若支持其他来源版本再扩展。`components` 为 `{component_type, version, data}[]` 可选；`renderer_hint` 仅提示；`extensions` 必须带 `version + data` 且加载/保存保留。理由：满足 ADR-0015 的扩展/版本能力，同时保持封闭 Schema 可校验。

**R3 — 固定 Transform 数学约定（必须由负责人确认，解决文档冲突）。** Runtime Scene Document v0.1 固定：
- 右手系；列向量数学；4×4 矩阵 row-major 序列化（平移在最后一列）；
- 四元数 `wxyz`；组合 `L = T * R * S`；`W_child = W_parent * L`；
- up-axis 与单位来自 `coordinate_system`，不隐式换轴/换算；
- `scale_status ∈ {METRIC_VERIFIED, ARBITRARY, UNKNOWN}`，arbitrary 不得标 METRIC_VERIFIED；
- glTF/Three.js 的 XYZW 只在资产/渲染边界转换。
理由：与已接受 ADR-0012 golden/fixtures 对齐（wxyz、声明式布局），并锁定单一约定避免跨语言错误。替代方案：改为 XYZW/column-major（与蓝图 §3.4 字面一致）——需同步修改 ADR-0012 golden/fixtures 及现有 Viewer 代码，破坏性更大，不推荐。

**R4 — 持久化边界与并发（推荐采纳）。** 新增独立可写 scene store（`scenes/<scene_id>/versions/vNNNN.runtime-scene.json` + `scene-versions.json` + `.lock`）；原 Scene Package 只读；保存使用临时文件 + fsync + 原子 rename，先写不可变版本文件再更新索引；单写者锁 + `base_scene_version`/`base_document_sha256` 乐观并发检查，冲突返回 `SCENE_VERSION_CONFLICT`；旧版本可只读加载，恢复 = 以旧版本新建版本，不覆写历史。理由：满足原子性、可回滚、不破坏源包；避免把只读 server 悄悄变成任意写接口。

**R5 — 层级删除与无效图（推荐采纳）。** 单父指针 `parent_object_id`；拒绝重复 ID、悬空父、自父、环；删除父节点时子节点重挂到祖父并保持世界变换（`L_C' = inverse(W_G) * W_C = L_P * L_C`，包括删除根节点时 `L_C' = W_C = L_P * L_C`；仅当被删节点为单位变换时才等于 `L_C`），不级联删除子树；对象 ID 不重用。理由：行为确定、无静默数据丢失。

**R6 — 身份规则（推荐采纳）。** `object_id = obj_<32 lowercase hex>`；初始导入确定性派生（SHA-256 命名空间 + scene_id + asset_id + instance_index），编辑器新建/后续实例化用随机 128-bit；绝不使用 GLB node name / 显示名 / 数组下标 / Asset ID 作为身份；持久化后不重算。理由：可复现迁移 + 稳定多实例身份，与 GLB 内部结构解耦。

**R7 — 兼容与迁移（推荐采纳）。** 新文档封闭（`additionalProperties: false`），未知 `schema_version` 拒绝；`extensions` 命名空间保留；未来字段变更递增 `schema_version` 并提供内存迁移（只读旧文件、不原地改写）；Scene Manifest v1 继续只读兼容，适配器只读生成初始 Runtime 文档。理由：符合 ADR-0012 版本化策略，避免隐式迁移破坏旧数据。

**R8 — v0.1 范围边界（推荐采纳，对应 DEC-026）。** v0.1 仅 GLB Mesh 对象级编辑闭环（load → scene tree → select → move/rotate/scale → save new version → reload → Playwright）；PLY 只读；Gaussian/NeRF 不承诺对象级 Mesh 编辑；不做数据库/微服务/ECS/C++/协同/时间轴/材质节点编辑。理由：与 Runtime Spec/Backlog 一致，控制范围。

## 4. 替代方案与后果

| 方案 | 内容 | 后果 | 建议 |
|---|---|---|---|
| A（ADR-0015 原方案 A） | 直接给 Scene Manifest v1 加对象字段 | 破坏 ADR-0012 封闭契约与现有 fixtures/消费者 | 拒绝 |
| B（推荐） | 独立 `runtime_scene` v1 文档 + 只读 v1 适配器 + 独立 scene store | 新增 Schema/validator/fixtures/持久化层；v1 保持稳定 | 接受（附 R1–R8） |
| C | 仅用 glTF 节点作为 Scene Graph | 无法承载 Kynorbit Object ID/Provenance/外部表示，GLB 节点名不稳定 | 拒绝 |
| 变体 B-XYZW | 采用蓝图字面的 XYZW/column-major | 需改 ADR-0012 golden/fixtures 与现有实现，迁移成本高 | 不推荐 |
| 变体 B-matrix | 持久化 4×4 矩阵而非 TRS | 编辑漂移、校验/回写复杂 | 不推荐 |

**若接受（附 R1–R8）：** RT-004 可立即进入 READY（将 Schema 登记进生产校验器、补语义校验、双语言 fixture 一致性测试）；随后 RT-005 → RT-006 → RT-007 → RT-008 → RT-009 按依赖推进。
**若要求修改：** 先改 Schema/fixtures/golden/设计文档并重跑设计期测试，再重新评审；Runtime 实现继续阻塞。
**若拒绝 ADR-0015：** Runtime v0.1 对象级编辑不启动；Viewer 保持只读资产查看器；不修改 ADR-0012。

## 5. 需要项目负责人回答的具体问题（DEC-025 / DEC-026）

1. **DEC-025-a：** 是否接受方案 B（独立 `kind=runtime_scene`、`schema_version=1` 文档，v1 只读兼容）？
2. **DEC-025-b：** 是否确认 R3 的 Transform 约定：右手系、column-vector、row-major 序列化、四元数 `wxyz`、`L=T*R*S`、`W_child=W_parent*L`、不隐式换轴/换算？（如要求 XYZW/column-major，请明确，将同步修改 ADR-0012 golden/fixtures 的影响评估。）
3. **DEC-025-c：** 是否接受 R1/R2：资产元数据不复制，Provenance/License/Quality 通过 `asset_ref → Asset Manifest/Scene Manifest` 间接解析；`version` 元数据字段如设计？
4. **DEC-025-d：** 是否接受 R4/R5/R6/R7：独立可写 scene store + 原子写/锁/乐观并发；删除父节点重挂子节点保持世界变换；`obj_<32hex>` 身份规则；封闭 Schema + `extensions` 保留 + 版本化迁移？
5. **DEC-026：** 是否确认 Runtime v0.1 范围与顺序（GLB 编辑闭环优先；PLY 只读；Gaussian/NeRF 不承诺 Mesh 式编辑；RT-004→RT-009 顺序）？

## 6. 批准后的状态更新动作（由负责人执行或明确授权后执行）

1. 在 `09-dashboard/OPEN-DECISIONS.md` 将 DEC-025 / DEC-026 记录为 RESOLVED（含决定内容与日期）。
2. 将 `07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md` 状态改为 ACCEPTED，并附评审决议/链接（不删除原提案历史）。
3. 更新 `RUNTIME-V0.1-BACKLOG.md`：RT-003 → DONE；RT-004 → READY；在 `IMPLEMENTATION-BACKLOG-v0.2.md` 记录 PD-009 子任务状态变化。
4. 如需修订 R1–R8，先更新 Schema/fixtures/设计文档并跑设计期测试，再进入 RT-004。

在以上动作发生前，**所有 Runtime 实现（RT-004～RT-009）保持 BLOCKED_BY_ADR**。

## 7. 后续状态同步（2026-12-21，ADR-0015 已 ACCEPTED）

- 项目负责人已于 2026-12-21 批准 DEC-025 与 DEC-026；master 中 ADR-0015 状态已为 **ACCEPTED**（见 ADR-0015 §12 与 `09-dashboard/OPEN-DECISIONS.md`）。
- 本文件 §1–§6 保留为评审历史，其中“待决定/PROPOSED”表述仅代表评审时点；R1–R8 的方向纳入已接受 ADR-0015。
- **与已接受 ADR-0015 的正式对齐：** 坐标规范目标为右手系、Y-up、米制；Column Vector、`L=T×R×S`、`W_child=W_parent×L_child`、JSON 矩阵 Row-major、四元数 wxyz；资产坐标转换必须显式适配，`UNKNOWN`/`ARBITRARY` 尺度必须保留真实状态，不得伪装为米制。R3 中“允许声明 +Z/arbitrary 并直接作为规范”的表述以 ADR-0015 §5 为准：规范目标 +Y/米，非规范来源须显式适配并保留状态。
- **边界：** RT-002 设计交付仍待 PR 评审；RT-004 尚未开始，生产 Schema/Validator/fixtures 由 RT-004 实现并验证。本文件与设计交付不声称 RT-004 已完成。
