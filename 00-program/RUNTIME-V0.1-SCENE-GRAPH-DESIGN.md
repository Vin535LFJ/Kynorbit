# Runtime v0.1 — Scene Graph 与 Object Instance 设计（RT-002）

- **状态：** RT-002 设计交付 / MERGED（PR [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23)，合并提交 `6e7a035`；ADR-0015 ACCEPTED；RT-004 正在将设计 Schema 提升为生产契约；Runtime 加载/编辑/持久化仍未实现）
- **日期：** 2026-12-21
- **任务：** PD-009 / RT-002
- **工作分支：** `feat/runtime-rt-002-scene-graph-design`（已基于最新 `master` @ `e0af0d8` 重建）
- **权威输入：** `00-program/RUNTIME-V0.1-IMPLEMENTATION-SPEC.md`、`00-program/RUNTIME-CODEBASE-INVENTORY-2026-12-21.md`、ADR-0012（ACCEPTED）、ADR-0015（ACCEPTED，2026-12-21）
- **配套产物：**
  - Schema 提案：[schemas/runtime-scene-v0.1.schema.json](../schemas/runtime-scene-v0.1.schema.json)
  - TypeScript 类型草案：[schemas/types/runtime-scene-v0.1.d.ts](../schemas/types/runtime-scene-v0.1.d.ts)
  - Transform 契约：[RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)
  - Transform golden：[schemas/fixtures/golden/runtime-transform.golden.json](../schemas/fixtures/golden/runtime-transform.golden.json)
  - ADR 评审提案（历史记录）：[已接受 ADR-0015](../07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md)
  - 交付审查：[RT-002-DELIVERY-REVIEW.md](RT-002-DELIVERY-REVIEW.md)
  - 执行基线：[START_HERE](../START_HERE.md)
  - 后续任务单：[当前活动 Backlog](ACTIVE-BACKLOG.md)

> **状态边界（四件事不可混淆）：** ① RT-002 设计交付已完成并通过 PR #23 合并；② ADR-0015 已于 2026-12-21 由项目负责人批准为 **ACCEPTED**；③ Runtime 功能**尚未实现**（Viewer 仍是资产级只读技术预览）；④ 设计期 Schema/fixture/Transform 数学测试已通过；RT-004 正在实现生产 Schema/Validator，尚未完成；**没有** Runtime 加载、编辑、持久化或浏览器 E2E 测试。

## 1. 设计目标与不可违反约束

1. **不改 Scene Manifest v1**（ADR-0012 封闭契约 `additionalProperties: false`）；Runtime 文档使用独立 `kind = "runtime_scene"` 与独立 `schema_version = 1`。
2. **Asset ID 与 Object ID 分离**：Asset 是可复用资产本体；Object 是场景中的实例。同一 Asset 可有多个 Object；对象身份不依赖 GLB node name。
3. **Manifest 与 Runtime State 分离**：持久化文档只包含对象实例、层级、变换、可见性、版本与来源引用；选中、hover、gizmo 临时状态、未保存预览不入文档。
4. **复用现有资产体系**：不新建第二套 Asset Registry / Resolver / Quality Report。资产本体、哈希、许可、来源、质量仍由 Scene Manifest v1 + Asset Manifest v1 + Quality Report v1 提供。
5. **表示原生性**：v0.1 只对 GLB Mesh 做完整对象级编辑；PLY 只读；Gaussian/NeRF 不承诺 Mesh 式编辑，未来通过 Renderer Adapter 接入。
6. **不过度架构**：不引入数据库、微服务、通用 ECS、C++ Core、节点式编辑器、协同/云同步。持久化使用本地文件 + 原子写 + 版本索引。
7. **设计期隔离**：本 Schema 未加入 `contracts.SCHEMA_FILES`，未被 `viewer/` 引用，未接入任何加载/保存路径；RT-004 起才在 ADR-0015 批准后提升为生产契约。

## 2. 概念模型

```text
Scene Package (read-only, ADR-0012 v1)
  scene.json (Scene Manifest v1) ── assets[] ──> Asset Manifest v1 ──> GLB / PLY 原生文件
        │                                              │
        │ scene_manifest_uri + sha256                  │ provenance / rights / quality_report_uris
        ▼                                              ▼
Runtime Scene Document (kind=runtime_scene, schema_version=1)   ← 独立持久化契约（本设计）
  scene_id, version{scene_version,parent_scene_version,...}
  source{scene_manifest_uri, scene_manifest_sha256, source_scene_id}
  coordinate_system, transform_convention, scale_status
  objects[] ── SceneObject
      object_id        (obj_ + 32 hex, 稳定身份)
      asset_ref        (asset_id + manifest_uri，指向既有 Asset Registry，不复制资产元数据)
      parent_object_id (单父指针，null 表示根)
      local_transform  (TRS: translation / rotation(wxyz) / scale)
      visible, name, renderer_hint?, components[]?, extensions?
  extensions? (命名空间扩展，必须带 version + data，加载/保存时保留)
```

**Runtime State（不持久化）**：`selectedObjectId`、hover、gizmo 模式与临时增量、拖拽中的未提交变换、相机临时状态、帧缓存、GPU buffer、性能采样。它们由 Viewer 内存状态或测试钩子 `window.__KYNORBIT_STATE__` 暴露，不写入 Runtime Scene Document。

## 3. 十五个设计问题的回答

### Q1. Runtime Scene Document 的顶层结构是什么？

封闭对象（`additionalProperties: false`），必需字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `schema_version` | 整数常量 `1` | Runtime Scene Document 契约版本（独立于 Scene Manifest v1） |
| `kind` | 常量 `"runtime_scene"` | 与 Scene/Asset/Run/Quality 的 `kind` 判别一致 |
| `scene_id` | id | 逻辑场景身份，跨 Scene Version 保持不变；初始导入时等于来源 Scene Manifest 的 `scene_id` |
| `name?` / `description?` | string | 展示用，不承担身份 |
| `source` | object | 来源 Scene Package：`scene_manifest_uri`（相对包根）、`scene_manifest_sha256`、可选 `source_scene_id`、`notes` |
| `coordinate_system` | object | 与 v1 同构：`frame_id`、`handedness: right_handed`、`up_axis: +Y`、`unit: m/arbitrary/unknown`；Runtime 固定右手系/+Y-up，尺度状态与单位必须一致，非规范来源须经显式适配 |
| `transform_convention` | object | 固定常量：`column_vector`、`row_major`、`wxyz`、`TRS`（见 Transform 契约） |
| `scale_status` | enum | `METRIC_VERIFIED` / `ARBITRARY` / `UNKNOWN`；`ARBITRARY`/`UNKNOWN` 必须保留真实状态，不得伪装成米制 |
| `scale_source?` | string | 尺度依据说明 |
| `version` | `SceneVersionMetadata` | 场景版本元数据（版本号、父版本、创建时间/工具、变更摘要） |
| `objects` | array（≥1） | `SceneObject[]`；数组顺序不承担身份语义 |
| `extensions?` | map | 命名空间扩展：key → `{version, data}`；未知扩展必须保留 |

顶层**不允许** `runtime_state`、`selection`、`camera` 等运行态字段；无效 fixture `runtime-scene.v0.1.unknown-field.invalid.json` 验证了这一点。

### Q2. Object Instance 的身份如何生成和保持稳定？

- **格式：** `obj_` + 32 位小写十六进制（128 bit），例如 `obj_c10d4a73d63cee8ee40d3e94c6353e89`，匹配 Schema `^obj_[0-9a-f]{32}$`。
- **作用域：** 在同一 `scene_id` 的所有 Scene Version 内唯一且稳定；不跨 Scene 复用。
- **初始导入（v1 包 → 首个 Runtime Scene Document）：** 确定性派生：
  `object_id = "obj_" + first32hex(SHA-256("kynorbit.object.v1\n" + scene_id + "\n" + asset_id + "\n" + decimal(instance_index)))`
  其中 `instance_index` 是同一 Asset 在本次导入计划中的 0 基出现序号（不是 GLB node name、不是显示名）。这样同一 Scene Package 的迁移可复现、幂等；碰撞时追加 `\ncollision:<n>` 重哈希直至唯一。
- **编辑器新建/后续实例化：** 使用 128-bit 密码学随机数（`crypto.randomUUID()` 去掉连字符）生成 `obj_<32hex>`，**不**从名称、GLB node、数组下标或 Asset ID 派生。后续手动重新添加同一 Asset 也使用新随机 ID，避免复用已删除对象的身份。
- **持久化后：** ID 一旦写入文档，加载/保存不得重新计算或改写；显示名 `name` 可随意改，不影响 ID。
- **删除：** 删除对象后其 ID 不在同一 Scene 中重新发放（v0.1 不持久化 tombstone 列表；随机 ID 使意外重用概率可忽略，确定性派生仅用于每个 Scene Package 的首次导入）。
- **禁止：** 使用 GLB node name、Asset ID、Three.js `object.uuid`（每次加载变化）或数组索引作为身份。

### Q3. 如何引用现有 Asset Registry？

Kynorbit 当前没有独立全局资产数据库；**Scene Manifest v1 的 `assets[]` + 同包 Asset Manifest v1 文件就是 Asset Registry**。Runtime 文档只保存：

- 顶层 `source.scene_manifest_uri` + `source.scene_manifest_sha256`：把整个来源包钉死；
- 每个对象 `asset_ref = { asset_id, manifest_uri }`：指向 Scene Manifest v1 中已声明的资产条目。

语义规则（加载/保存都校验）：
1. `asset_ref.asset_id` 必须存在于来源 Scene Manifest v1 的 `assets[]`；
2. `asset_ref.manifest_uri` 必须与来源 Scene Manifest 中该 `asset_id` 的 `manifest_uri` 完全一致；
3. 来源 Scene Manifest 文件 SHA-256 必须等于 `source.scene_manifest_sha256`；
4. 资产文件存在性、bytes、SHA-256、坐标系统一致性继续由现有校验器/加载器 fail-closed 处理（`ASSET_FILE_MISSING`、`ASSET_SIZE_MISMATCH`、`ASSET_HASH_MISMATCH`、`COORDINATE_SYSTEM_MISMATCH` 等）；
5. 许可、来源、质量报告通过 `asset_ref → Asset Manifest v1 / Scene Manifest v1` 间接解析，**不在 Runtime 文档复制**（避免第二套注册表与漂移）。

### Q4. 如何支持同一个 Asset 的多个实例？

- 多个 `SceneObject` 可以拥有**相同 `asset_ref`**、不同 `object_id`，各自拥有独立的 `parent_object_id`、`local_transform`、`visible`、`name`。
- 运行时为每个 `SceneObject` 创建独立的 Three.js 根对象（`Group`/`Object3D`），加载同一 Asset 时共享几何/纹理资源或按需克隆；对象变换只作用于该实例根对象，不修改源 Asset 几何/材质，也不修改其他实例。
- 有效 fixture `schemas/fixtures/valid/runtime-scene.v0.1.valid.json` 含两个 `synthetic-mesh` 实例（`obj_c10d...` 父节点与 `obj_411f...` 子节点），Asset ID 相同、Object ID 不同、Transform 不同；设计测试断言了这一点。
- 保存时只写入对象实例字段；原始 GLB 文件字节与 SHA-256 保持不变。

### Q5. 如何表达父子层级？

- 每个对象有单一 `parent_object_id: ObjectId | null`；`null` 表示根对象。不使用 `children[]` 冗余数组，避免双向链接不一致。
- 语义约束：ID 唯一；父必须存在；禁止自父；禁止任何环（包括多跳环）。校验顺序固定：schema → ID 唯一 → 父存在/非自父 → 环检测 → 资产引用 → 变换语义。
- 场景可包含多个根对象；根对象世界变换等于其局部变换。
- 世界变换为派生值：`W = W_parent * L`（列向量约定），不持久化。

### Q6. local Transform 和 world Transform 如何定义？

- `local_transform` 是相对父对象坐标系（根对象相对场景世界坐标系）的 TRS，持久化唯一来源。
- `world_transform` 是由父链实时计算的 4×4 刚体/仿射变换，仅用于渲染、拾取、Inspector 显示和测试，不写入文档。
- 数学约定见 [RUNTIME-V0.1-TRANSFORM-CONTRACT.md](RUNTIME-V0.1-TRANSFORM-CONTRACT.md)：`p_parent = T + R(q) * (S * p_local)`；`W_child = W_parent * L_child`；`L = T * R * S`。
- local 编辑直接修改 TRS；world 编辑先算 `W' = D * W`，再算 `L' = inverse(W_parent) * W'` 并分解回 TRS；不可分解（如非均匀缩放链产生剪切）时显式返回 `TRANSFORM_NON_DECOMPOSABLE`，不静默丢分量。

### Q7. Transform 的矩阵布局、四元数顺序、坐标手性、up-axis 和单位如何确定？

| 项 | v0.1 固定约定 | 依据/说明 |
|---|---|---|
| 手性 | `right_handed` | ADR-0012、glTF、Three.js 均右手系 |
| 向量/矩阵 | `column_vector` 数学；4×4 序列化为 `row_major`（平移在最后一列） | 与 ADR-0012 golden 的 row-major 示例一致；明确写死避免歧义 |
| 四元数顺序 | `wxyz`（`[w,x,y,z]`） | 与 ADR-0012 golden/现有 fixtures 的 `quaternion_order: "wxyz"` 一致；glTF/Three.js 的 XYZW 在边界显式转换 |
| 组合顺序 | `TRS`：`T * R * S` | 先缩放、再旋转、再平移 |
| up-axis | 规范目标 `+Y`；`coordinate_system.up_axis` 固定为 `+Y`；非 +Y 来源由显式 Asset Coordinate Adapter 转换后进入 Runtime Scene | 不隐式换轴；非 +Y 来源由显式 Asset Coordinate Adapter 转换并保留来源状态 |
| 单位 | 规范目标 `m`；`coordinate_system.unit` 只能为 `m` / `arbitrary` / `unknown`；输入 cm/mm 必须由显式 Adapter 换算为米，未验证/任意尺度不得声明为 m | 不隐式换算；`scale_status` 单独声明尺度可信度；`ARBITRARY`/`UNKNOWN` 不得标 `METRIC_VERIFIED` |
| 缩放 | 每分量有限且 `> 0` | 拒绝 0/负缩放（负缩放会翻转手性/绕序，v0.1 不支持） |
| 旋转 | 单位四元数，`abs(norm - 1) <= 1e-6`；`q` 与 `-q` 等价 | 加载校验；编辑后归一化；持久化保留原符号 |

> **与 ADR-0015 对齐（2026-12-21 ACCEPTED）：** ADR-0015 §5 已确认右手系、Y-up、米制目标、Column Vector、`L=T×R×S`、`W_child=W_parent×L_child`、JSON 矩阵 Row-major、四元数 wxyz，并要求资产坐标显式适配、保留 `ARBITRARY`/`UNKNOWN` 尺度真实状态。本设计遵循该约束；`ARCHITECTURE-BLUEPRINT-v0.2.md §3.4` 的旧“column-major/XYZW”文本已由本 PR 修订记录纠正。生产 Schema 字段形状由 RT-004 固化；Runtime 场景坐标采用右手系 +Y-up，尺度可信度通过 unit 与 scale_status 一致表达，来源资产通过显式 Adapter 转换。

### Q8. 如何避免浮点误差和父子变换错误？

1. **单一持久化来源：** 只存局部 TRS，不存 world 矩阵/缓存矩阵，避免多份数据漂移。
2. **双精度：** JS/Python 均使用 IEEE 754 binary64；JSON 文本保留完整 double 精度（`JSON.stringify`/`json.dumps`），不使用 float32 存储。
3. **四元数：** 组合用四元数乘法（`q_world = q_parent * q_child`，wxyz 顺序）；每次旋转编辑后归一化；避免 Euler 往返；`q` 与 `-q` 等价但保存时保留作者符号。
4. **固定组合顺序：** `W = W_parent * L`，`L = T * R * S`；矩阵运算用列向量公式，禁止混用行/列向量。
5. **数值容差：** 矩阵/向量 golden 容差 `1e-9`；四元数单位容差 `1e-6`；非有限值（NaN/Inf）一律拒绝（`RT_TRANSFORM_NON_FINITE` / Schema 类型拒绝）。
6. **父子链：** 每次从根到叶重算 world；不在子节点缓存父矩阵；循环/悬空引用在校验阶段拒绝。
7. **world 编辑：** 通过 `L' = inverse(W_parent) * D * W_parent * L` 精确回写；分解 TRS 后验证重构误差，超差拒绝（`TRANSFORM_NON_DECOMPOSABLE`）。
8. **测试锁定：** golden 覆盖 identity、TRS、父子组合、非均匀缩放+子旋转、三层链、逆变换、world 位移回写、q 符号等价、glTF XYZW 转换、显式坐标适配（不隐式换轴）；RT-007 还必须加属性/随机往返测试。

### Q9. 如何处理删除父节点、循环引用和无效引用？

- **删除父节点（v0.1 策略）：** 直接子节点重新挂到被删节点的父节点（被删节点是根则子节点成为根），并**保持世界变换不变**：设被删节点 `P` 的父为 `G`（根则 `W_G = I`），子节点 `C` 的新局部变换为 `L_C' = inverse(W_G) * W_C = L_P * L_C`；若 `P` 是根，则 `L_C' = W_C = L_P * L_C`（仅当 `L_P` 为单位变换时才等于 `L_C`）。不级联删除子树，避免静默数据丢失。删除操作在 UI/服务层实现，不改变文档 Schema；删除后的对象 ID 不再重用。
- **循环引用：** 校验阶段用三色 DFS/父链遍历检测，返回 `RT_GRAPH_CYCLE`；自父单独返回 `RT_PARENT_SELF`。加载与保存都拒绝，不尝试自动修复。
- **悬空父引用：** `RT_PARENT_DANGLING`，拒绝加载/保存。
- **无效资产引用：** 未知 `asset_id` → `RT_ASSET_REF_UNKNOWN`；`manifest_uri` 与来源 Scene Manifest 不一致 → `RT_ASSET_REF_MANIFEST_MISMATCH`；来源包缺失/哈希不符/资产文件缺失/哈希不符沿用现有 fail-closed 错误码。
- **重复对象 ID：** `RT_OBJECT_ID_DUPLICATE`，拒绝。
- **失败行为：** 全部 fail-closed，返回稳定错误码与 JSON 路径；不静默丢弃对象、不自动重命名 ID、不把损坏文档加载成部分场景。

### Q10. 如何保存场景版本？

- **不可变版本：** 每次 Save 创建新文件 `vNNNN.runtime-scene.json`，永不覆盖已有版本或原始 Scene Package/GLB。
- **版本号：** `^v(?!0+$)[0-9]{4,}$`（`v0001` 起，拒绝 `v0000` 及全零版本）；同一 `scene_id` 线性递增；`parent_scene_version` 指向保存前的版本（首个版本为 `null`）。
- **版本元数据（`SceneVersionMetadata`）：** `scene_version`、`parent_scene_version`、`created_at`（ISO 8601，需通过真实日期/时间/闰年/时区偏移校验，不能只做词法正则）、`created_by {name, version}`、可选 `change_summary`。
- **版本索引：** 可写 scene store 中 `scenes/<scene_id>/scene-versions.json` 记录 `latest_scene_version` 与每个版本的 `metadata`、`document_uri`、`document_sha256`、`object_count`（`SceneVersionIndexEntry`）。
- **保存前校验：** Schema/版本、语义图（唯一 ID、父存在、无环）、Transform 合法性、资产引用与来源 Manifest 哈希、Provenance/许可引用可解析；失败不写入任何可见版本。
- **保存内容边界：** 只持久化文档字段；不写选中/hover/gizmo/相机临时状态；源包只读。

### Q11. 如何保证原子写入？

1. 在目标目录（同一文件系统/卷）创建唯一临时文件（`<name>.tmp-<pid/random>`），独占创建。
2. 写入完整 JSON 字节，`fsync` 文件；关闭。
3. 目标版本文件必须不存在；使用原子 rename（POSIX `rename(2)` 同目录原子；Windows 需确认目标不存在后 rename，并处理 EEXIST 冲突）。
4. `fsync` 父目录（POSIX），确保目录项落盘。
5. 版本文件就绪后，再以同样“临时文件 + fsync + rename”更新 `scene-versions.json`。
6. 崩溃恢复：若版本文件已落盘但索引未更新，该版本是未被引用的孤儿文件（不破坏一致性，可清理或由索引修复任务纳入）；若索引已更新，其指向的版本文件必然已存在。任何时刻不存在“索引指向半写入 JSON”的状态。
7. 原始包目录不参与写入；保存后用 SHA-256 断言原始 `scene.json` 与资产文件未变（RT-008 测试）。

### Q12. 如何处理并发保存和旧版本加载？

- **并发保存：** 单写者文件锁（`scenes/<scene_id>/.lock`，独占创建，带 stale timeout 与明确 `SCENE_STORE_LOCKED` 错误）+ 乐观并发检查：Save 请求携带 `base_scene_version` 与 `base_document_sha256`；服务端在锁内读取最新索引，若与 base 不一致返回 `SCENE_VERSION_CONFLICT`（HTTP 409），不覆盖、不自动合并。锁内完成版本号分配 + 原子写 + 索引更新。
- **v0.1 范围：** 本地单用户；不做多人协同/云同步/自动 merge。并发冲突由用户显式重新加载/另存新版本解决。
- **旧版本加载：** 版本文件不可变，任何已保存版本都可按 `scene_version` 加载；加载器校验其 `schema_version`、语义与来源包哈希（来源包不可变，旧版本仍可验证）。从旧版本“恢复”不覆写历史：以旧版本内容为基础创建新版本（`parent_scene_version = 当前 latest`），形成线性历史。
- **索引缺失/损坏：** 返回明确错误（`SCENE_VERSION_INDEX_MISSING` / `SCENE_VERSION_INDEX_INVALID`），不静默重建覆盖；可选修复工具另行设计。

### Q13. 如何向后兼容未来 Scene Document Schema？

- **显式版本：** `schema_version` 为整数，`kind = "runtime_scene"`；未知版本拒绝 `SCENE_SCHEMA_VERSION_UNSUPPORTED`，不猜测字段。
- **封闭契约 + 扩展命名空间：** 顶层与对象字段默认 `additionalProperties: false`；未来未知扩展只能放入 `extensions`（key 命名空间 + `version` + `data`），加载/保存必须原样保留，不得静默丢弃。未知组件类型同样保留在 `components[]`。
- **未来升级流程：** 任何新增/改义字段递增 `schema_version`；提供内存迁移函数 `vN → vN+1`（只读旧文件，不原地改写），保存时写新版本；保留旧版本解析回归测试与 fixtures。v0.1 尚无迁移，迁移框架在 RT-004/RT-008 按需实现，不在文档里预埋脚本。
- **v1 Scene Package 兼容：** 旧 Scene Manifest v1 仍由现有 Viewer 只读加载；Runtime 适配器只读生成初始 Runtime Scene Document，不向 v1 写字段。Scene Manifest v1 与 Runtime 文档可共存于同一包/存储，互不修改。

### Q14. GLB 内部 Node 与 Kynorbit Object Instance 的关系是什么？

- **v0.1：** 一个 `SceneObject` 绑定一个 GLB Asset 的**整个根**（`gltf.scene` Group）。GLB 内部节点/网格/材质/skin/animation 仍是 Asset 内部结构，不自动成为 Scene Object；对对象的 Move/Rotate/Scale 作用于整个 GLB 根，不单独变换内部节点。
- **身份隔离：** GLB node name 可缺失、重复、随重导出变化，**绝不**用作 Object ID；`asset_ref` + `object_id` 是唯一绑定。
- **多实例：** 同一 GLB 被多个对象引用时，各自有独立 Three.js 根对象与变换；共享/克隆策略在 RT-005 实现并测试（源 GLB 文件不变）。
- **未来节点级编辑（不在 v0.1）：** 如需选择/变换 GLB 内部节点，必须新增显式绑定（例如组件/扩展中记录基于 glTF `nodes[]` 索引路径的稳定 node path，并用 Asset SHA-256 钉住来源），且修改几何必须产生**派生 Asset + Provenance**，不得静默改源 GLB。GLB 多 scene、skin/animation、材质实例化策略在 RT-005 作为显式支持范围逐项记录。

### Q15. 如何在未来接入 PLY / Gaussian / NeRF？

- **统一组织层：** `SceneObject` 与 `asset_ref` 不绑定表示类型；表示类型由 Asset Manifest 的 `representation_type`/`native_format` 决定。
- **Renderer Adapter 能力声明：** 每种表示声明 `load / unload / render / camera_control / pick / transform / edit_attributes / animate / persist / export` 能力；UI 只对 `transform/edit` 为 true 的表示开放编辑，否则返回明确 `UNSUPPORTED_OPERATION`，不产生虚假成功状态。
- **v0.1 能力矩阵（设计目标，RT-004/006/007 实现并测试）：**

| 表示 | load/render | pick | transform | 编辑几何/属性 | 持久化对象组织 |
|---|---|---|---|---|---|
| GLB Mesh | 已有 | v0.1 新增 | v0.1 支持 | 仅实例变换；几何编辑不支持 | v0.1 支持 |
| PLY Point Cloud | 已有 | 可选（后续） | 只读（不开放 gizmo） | 不支持 | 可保存对象存在/可见性（若纳入场景） |
| Gaussian Splatting | 未来原生 Adapter | 未来 | 不承诺 Mesh 式编辑 | 不支持 | 未来 |
| NeRF | 未来原生 Adapter | 未来 | 不承诺 Mesh 式编辑 | 不支持 | 未来 |

- **不得**强迫所有资产转为 Mesh；Runtime 文档不包含几何数据，仅引用 Asset。

## 4. 数据结构（与 Schema 对应）

### 4.1 `RuntimeSceneDocument`

```json
{
  "schema_version": 1,
  "kind": "runtime_scene",
  "scene_id": "synthetic-viewer-fixture",
  "name": "Synthetic Viewer Fixture — Runtime Scene v0001",
  "source": {
    "scene_manifest_uri": "scene.json",
    "scene_manifest_sha256": "8f136914d0b613bcf40854cb769df5d4ac8023bc6fb9381b6516ead86fbb4bbd",
    "source_scene_id": "synthetic-viewer-fixture"
  },
  "coordinate_system": {
    "frame_id": "synthetic_fixture_frame",
    "handedness": "right_handed",
    "up_axis": "+Y",
    "unit": "m"
  },
  "transform_convention": {
    "vector_convention": "column_vector",
    "matrix_layout": "row_major",
    "quaternion_order": "wxyz",
    "composition_order": "TRS"
  },
  "scale_status": "UNKNOWN",
  "version": {
    "scene_version": "v0001",
    "parent_scene_version": null,
    "created_at": "2026-12-21T12:00:00Z",
    "created_by": { "name": "kynorbit-runtime-design", "version": "0.1.0-proposal" }
  },
  "objects": [
    {
      "object_id": "obj_c10d4a73d63cee8ee40d3e94c6353e89",
      "name": "Synthetic mesh A",
      "asset_ref": {
        "asset_id": "synthetic-mesh",
        "manifest_uri": "assets/synthetic-mesh.asset.json"
      },
      "parent_object_id": null,
      "local_transform": {
        "translation": [0.0, 0.0, 0.0],
        "rotation": [1.0, 0.0, 0.0, 0.0],
        "scale": [1.0, 1.0, 1.0]
      },
      "visible": true
    }
  ]
}
```

完整有效示例见 [schemas/fixtures/valid/runtime-scene.v0.1.valid.json](../schemas/fixtures/valid/runtime-scene.v0.1.valid.json) 与最小示例 [runtime-scene.v0.1.minimal.valid.json](../schemas/fixtures/valid/runtime-scene.v0.1.minimal.valid.json)。

### 4.2 `SceneObject`

| 字段 | 必需 | 说明 |
|---|---|---|
| `object_id` | 是 | `obj_` + 32 hex |
| `name` | 是 | 显示名（可改，不作身份） |
| `asset_ref` | 是 | `{ asset_id, manifest_uri }` |
| `parent_object_id` | 是 | `ObjectId \| null` |
| `local_transform` | 是 | `{ translation[3], rotation[4], scale[3] }` |
| `visible` | 是 | boolean |
| `renderer_hint?` | 否 | 仅提示，不用于身份/能力判断 |
| `components?` | 否 | `{ component_type, version, data }[]`；未知类型保留 |
| `extensions?` | 否 | 命名空间扩展，保留 |

### 4.3 `ObjectTransform`

`translation: [x,y,z]`、`rotation: [w,x,y,z]`、`scale: [sx,sy,sz]`；均有限数；`scale > 0`；旋转单位四元数（容差 1e-6）。无矩阵/欧拉角持久化字段。

### 4.4 `AssetReference`

`{ asset_id, manifest_uri }`：仅指针，不复制 Asset Manifest 的 bytes/sha256/rights/provenance。语义校验与来源 Scene Manifest 一致。

### 4.5 `SceneVersionMetadata`

`{ scene_version, parent_scene_version, created_at, created_by{name,version}, change_summary? }`。索引条目 `SceneVersionIndexEntry` 额外含 `document_uri`、`document_sha256`、`object_count`（见 TypeScript 类型草案）。

## 5. Schema 契约与校验分层

- **文件：** `schemas/runtime-scene-v0.1.schema.json`，`$id: urn:kynorbit:schema:runtime-scene:v1`，JSON Schema Draft 2020-12。
- **状态：** RT-004 生产化实施中：同一 Schema 文件作为唯一契约源；生产登记与 Validator 已进入独立 RT-004 分支，合并前仍以 master 为生产基线。
- **校验分层：**
  1. **Schema 层（语言中立）：** 类型、必需字段、封闭对象、枚举、ID/版本/URI/时间戳词法模式、向量长度（`minItems`/`maxItems`）、scale `exclusiveMinimum: 0`、`kind`/`schema_version` 常量；`scene_version` 模式拒绝 `v0000`；时间戳带 `format: date-time` 标注，但自定义 validator 不依赖 format assertion。
  2. **语义层（Schema 无法表达）：** 对象 ID 唯一、父存在、非自父、无环、四元数单位范数、有限数、`scale_status` 与 `unit` 一致、`source_scene_id` 与 `scene_id` 一致、`parent_scene_version != scene_version`、零版本拒绝（`RT_SCENE_VERSION_ZERO`）、时间戳真实日历/时钟/时区偏移解析（`RT_TIMESTAMP_INVALID`）、资产引用与来源 Scene Manifest 一致、组件类型不重复。
  3. **来源包/资产层（复用现有校验器）：** Scene Manifest v1、Asset Manifest v1、文件存在、bytes、SHA-256、坐标一致、Quality Report 绑定。
  4. **运行时/渲染层（RT-005 起）：** 能力矩阵、不支持操作 fail-closed、加载失败不显示半成品。
- **本轮新增的校验器关键字支持：** 为用仓库 stdlib 校验器验证提案 Schema，在 `kynorbit-lab/src/kynorbit_lab/contracts.py` 增加 Draft 2020-12 的 `maxItems`、`exclusiveMinimum`、`exclusiveMaximum` 支持（纯增量，不影响现有 v1 Schema；通用关键字测试位于 `kynorbit-lab/tests/test_contracts.py` 的 `SchemaKeywordTests`）。该能力是共享 validator 增量扩展；RT-004 正在将 Runtime Scene Schema 正式登记并加入生产语义校验。
- **设计期参考语义：** 历史设计期参考语义保留在 `test_runtime_scene_design.py`；生产等价实现已新增于 `kynorbit_lab.runtime_scene`，TypeScript 对应实现位于 `viewer/src/scene/scene-document.ts`，跨语言 parity 由 RT-004 CI 门禁验证。

### 错误码目录（设计期）

| 层 | 错误码 | 触发 |
|---|---|---|
| Schema | `SCHEMA_CONST` / `SCHEMA_ENUM` / `SCHEMA_REQUIRED` / `SCHEMA_ADDITIONAL_PROPERTY` / `SCHEMA_PATTERN` / `SCHEMA_MAX_ITEMS` / `SCHEMA_EXCLUSIVE_MINIMUM` / `SCHEMA_EXCLUSIVE_MAXIMUM` | 结构/类型/版本/长度/数值非法 |
| 语义 | `RT_OBJECT_ID_DUPLICATE` | 对象 ID 重复 |
| 语义 | `RT_PARENT_DANGLING` / `RT_PARENT_SELF` / `RT_GRAPH_CYCLE` | 悬空父/自父/环 |
| 语义 | `RT_QUATERNION_NOT_UNIT` / `RT_TRANSFORM_NON_FINITE` / `RT_SCALE_NON_POSITIVE` | 变换非法 |
| 语义 | `RT_SCALE_STATUS_UNIT_CONFLICT` | arbitrary 宣称 METRIC_VERIFIED 或米制宣称 ARBITRARY |
| 语义 | `RT_SOURCE_SCENE_ID_MISMATCH` / `RT_VERSION_SELF_PARENT` / `RT_SCENE_VERSION_ZERO` | 来源/版本链非法（含零版本） |
| 语义 | `RT_TIMESTAMP_INVALID` | 时间戳词法形状正确但日期/时间/闰年/时区偏移非法 |
| 语义 | `RT_ASSET_REF_UNKNOWN` / `RT_ASSET_REF_MANIFEST_MISMATCH` | 资产引用无效 |
| 语义 | `RT_COMPONENT_DUPLICATE_TYPE` | 同对象重复组件类型 |
| 未来 RT-004/008 | `SCENE_SCHEMA_VERSION_UNSUPPORTED` / `SCENE_VERSION_CONFLICT` / `SCENE_STORE_LOCKED` / `TRANSFORM_NON_DECOMPOSABLE` / `UNSUPPORTED_OPERATION` | 版本/并发/分解/能力（本轮仅定义，未实现） |

## 6. 稳定 ID 规则与示例

- `scene_id`：沿用来源 Scene Manifest v1 的 `scene_id`；保存新版本不改变。
- `asset_id`：完全沿用 Asset Manifest v1；Runtime 不重命名、不派生。
- `object_id`：`obj_` + 32 hex；初始导入确定性派生（见 Q2），新实例随机；持久化后永不重算；同 Scene 内不重用。
- `scene_version`：`v0001`、`v0002`…（`v0000` 及全零版本非法）；不可变；`parent_scene_version` 构成线性链。
- 有效 fixture 的三个 ID：
  - `synthetic-mesh` instance 0 → `obj_c10d4a73d63cee8ee40d3e94c6353e89`
  - `synthetic-mesh` instance 1 → `obj_411f6751dde24b9fd3098ef00116ad91`
  - `synthetic-point-cloud` instance 0 → `obj_0bceef067048ad751744d16845c33c17`
  测试用同一公式独立重算并断言一致。

## 7. Fixtures 与 Transform Golden 测试方案

- **有效 fixtures（2）：** `schemas/fixtures/valid/runtime-scene.v0.1.valid.json`（3 对象：共享 mesh 两实例 + 父子链 + PLY 只读对象 + 扩展/组件）、`runtime-scene.v0.1.minimal.valid.json`。
- **无效 fixtures（21）：** `schemas/fixtures/invalid/runtime-scene.v0.1.*.invalid.json`，覆盖重复 ID、悬空父、环、自父、未知资产、manifest_uri 不一致、0 缩放、四元数长度错误、未知 schema_version、运行态字段混入、绝对 URI、非单位四元数、arbitrary 伪米制、缺 asset_ref、版本自父、坏时间戳（词法）、零版本 `zero-scene-version`、不存在的日期时间 `invalid-timestamp-value`。
- **Golden：** `schemas/fixtures/golden/runtime-transform.golden.json`，10 组用例，详见 Transform 契约 §9。
- **测试：** `kynorbit-lab/tests/test_runtime_scene_design.py`（16 tests，stdlib）：
  - Schema 接受有效/拒绝无效 fixtures 并断言预期错误码；
  - 有效 fixture 的 source manifest SHA-256 与真实 `viewer/fixtures/synthetic-package/scene.json` 一致，v1 Scene Manifest 仍合法；
  - Runtime 文档被 Scene Manifest v1 校验拒绝（证明契约隔离）；
  - 同 Asset 两实例不同 Object ID；
  - 初始导入 ID 规则可复现；
  - 零版本 `v0000` 被 Schema 与语义层拒绝；合法 `v0001`/`v0002`/`v10000` 通过；
  - 真实时间戳正向（UTC/时区偏移/小数秒/闰日）与负向（非法日期/时间/偏移）校验；
  - Transform golden 数值与契约一致；
  - Schema 未注册进生产 `SCHEMA_FILES`。
- **未覆盖（明确留待后续）：** Runtime 加载、三.js 场景图构建、选择/拾取、Gizmo、保存/重载、浏览器 E2E、性能基线。

## 8. Python 端是否需要共享契约的分析

- **结论：** v0.1 不新增 Python 运行时数据类/重复 Schema；以 `schemas/runtime-scene-v0.1.schema.json` 为语言中立单一事实来源。
- **Python 侧职责：** ① 复用现有 `kynorbit_lab.contracts.validate_schema` 做 Schema 校验（ADR-0015 已 ACCEPTED，RT-004 将把 `runtime_scene` 登记进 `SCHEMA_FILES` 并补语义校验函数）；② 场景包构建器/校验器读取 Runtime 文档时只做校验与只读引用解析，不复制资产注册表；③ 未来 Python 工具若需写入 Scene Version，必须走同一 Schema + 语义校验 + fixtures 回归，避免第二套模型漂移。
- **TypeScript 侧职责：** `schemas/types/runtime-scene-v0.1.d.ts` 为设计草案；RT-004 在 `viewer/src/scene/` 落地正式类型与运行时校验器（手写或生成），并用同一批 fixtures 做双语言一致性测试（Python 接受/拒绝集合与 TypeScript 一致）。
- **不做的：** 不引入 pydantic/jsonschema 等新依赖；不在 Python 与 TS 各写一份独立规则。

## 9. 持久化布局与 Save/Load 协议（RT-008 实现依据）

```text
<read-only package root>/                 # 原始 Scene Package，永不写入
  scene.json                              # Scene Manifest v1
  assets/...                              # GLB / PLY 等原生资产
  reports/...                             # Quality Reports

<writable scene store root>/              # 由 Viewer server 显式配置，与包根分离
  scenes/<scene_id>/
    .lock                                 # 独占锁（保存期间）
    scene-versions.json                   # 版本索引（latest + entries）
    versions/
      v0001.runtime-scene.json            # 不可变 Runtime Scene Document
      v0002.runtime-scene.json
```

- **Load 流程：** 读取版本索引/指定版本文件 → Schema + 语义校验 → 解析来源 Scene Manifest（URI 限包内、SHA-256 匹配、v1 校验）→ 构建只读 Asset Registry 视图 → 校验每个 `asset_ref` → 按表示能力加载资产（现有 GLB/PLY loader，校验 bytes/SHA-256）→ 每个 SceneObject 建立独立 Three.js 根对象并挂父子层级、应用 local TRS → 暴露测试状态。
- **Save 流程：** 客户端提交候选文档 + `base_scene_version` + `base_document_sha256` → 服务端校验 Schema/语义/引用 → 获取锁 → 检查 base 仍为 latest（否则 409）→ 分配新 `scene_version` 并设置 `parent_scene_version` → 规范化序列化（UTF-8、稳定键顺序、LF、末尾换行）→ 临时文件 + fsync + 原子 rename 写版本文件 → 同样原子更新索引 → 返回新版本元数据与文档 SHA-256 → 释放锁。
- **安全边界：** 只写 scene store 白名单目录；scene_id 必须匹配现有索引/合法 ID 模式；拒绝路径穿越/符号链接逃逸；只允许本地 loopback；写接口方法/来源检查在 RT-008 设计并测试。现有 `viewer/server/serve.mjs` 只读 GET/HEAD 行为不悄悄放宽。
- **不写源包：** 保存后断言源 `scene.json` 与 GLB/PLY 字节/SHA-256 未变。

## 10. 迁移策略

1. **v1 Scene Package → Runtime Scene Document v1（RT-005 适配器）：** 只读导入；对 Scene Manifest `assets[]` 中每个资产生成一个根对象，identity transform，`visible: true`，确定性 `object_id`（见 Q2）；`version = v0001 / parent null`；`source` 钉住来源 manifest URI + SHA-256；`scale_status` 默认 `UNKNOWN`（除非来源有明确尺度证据，不自动宣称 `METRIC_VERIFIED`）。
2. **Runtime Document v1 内部：** 不原地改写；新增版本文件。
3. **未来 schema_version 1 → 2：** 读取时按注册迁移函数在内存中升级，校验后使用；保存写新版本；旧文件保留；未知更高版本拒绝。迁移函数必须配旧 fixtures 回归测试；无迁移函数时明确报错，不猜测。
4. **回滚：** 文档变更以新版本文件落盘，回滚 = 加载旧版本或以其为基础创建新版本；不删除历史版本文件（清理策略另行决定）。

## 11. RT-002 完成证据与未完成项

| 项 | 状态 | 证据 |
|---|---|---|
| 代码/文档基线核验 | 完成 | 2026-12-21 历史代码/文档核验快照（Git 历史可追溯） |
| 15 个设计问题回答 | 完成（设计） | 本文 §3 |
| Schema | RT-004 生产化中 | `schemas/runtime-scene-v0.1.schema.json` |
| TS 类型声明 | 已同步生产字段形状 | `schemas/types/runtime-scene-v0.1.d.ts` |
| 有效/无效 fixtures | 完成（设计期） | `schemas/fixtures/{valid,invalid}/runtime-scene.v0.1.*.json` |
| Transform 契约 + golden | 完成（设计期） | `RUNTIME-V0.1-TRANSFORM-CONTRACT.md` + golden JSON |
| ADR-0015 review proposal | 完成（历史评审记录） | 已接受 ADR-0015（正式记录见 07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md） |
| Requirement Traceability / Backlog 更新 | 完成（设计阶段映射） | 对应文档 §9 / RT-002 行 |
| 设计期测试 | 通过（仅设计） | `test_runtime_scene_design.py` 16 tests OK；`test_contracts.py` 22 tests OK（共享 validator 关键字） |
| RT-002 设计交付评审 | **已合并（MERGED）** | PR [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23)，merge `6e7a035` |
| ADR-0015 批准 | **已完成（2026-12-21 ACCEPTED）** | master 中 ADR-0015 与 OPEN-DECISIONS |
| RT-004 生产契约实现 | **进行中** | `feat/rt-004-runtime-scene-contract`；生产 Validator 与跨语言 parity 开发中 |
| Runtime 实现/浏览器 E2E/性能 | **未完成** | RT-004～RT-009 未开始 |
| 人工验收 | **未完成** | 设计交付不等于人工接受 |

## 12. 风险与待决事项

1. **Schema 仍为设计提案：** ADR-0015 已 ACCEPTED，但 Schema/Validator/fixtures 的生产化由 RT-004 负责；本 PR 不将 `runtime_scene` 登记进生产 `contracts.SCHEMA_FILES`，不得把设计期测试当作生产契约验证。
2. **蓝图冲突已在本 PR 纠正：** `ARCHITECTURE-BLUEPRINT-v0.2.md §3.4` 原“column-major/XYZW”与 ADR-0015 冲突；本 PR 通过修订记录改为 column-vector + row-major JSON + wxyz，保留 ADR-0015 原文不变。
3. **尺度/坐标风险：** 规范目标为右手系、Y-up、米制；GLB 为 glTF 规范（右手、+Y、米），G-001 为 Arbitrary Scene Units；非规范来源必须由显式适配层转换并保留 `scale_status`（`ARBITRARY`/`UNKNOWN` 不得伪装米制）。
4. **保存写接口风险：** 独立 Scene Store、原子写、版本并发检查、Windows rename/锁语义由 RT-008 专门测试；不得直接扩展现有只读 server。
5. **测试缺口：** 当前 CI 不含浏览器 E2E；RT-009 需解决或如实标注未运行项；设计期测试通过不代表 Runtime 功能通过。
6. **版本索引与锁：** 需 RT-008 实测，不能只按 POSIX 假设。
