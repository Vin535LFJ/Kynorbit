# ADR-0012：最小 Manifest 契约与 Schema 版本化策略（ACCEPTED）

- 状态：ACCEPTED（2026-12-18 用户通过 `HUMAN-ACCEPTANCE-PACKET.html` 决定摘要接受；记录见 `09-dashboard/HUMAN-ACCEPTANCE.json#ADR-0012`，决定摘要生成时间 2026-12-18T10:51:19Z）
- 日期：2026-12-17（提出）/ 2026-12-18（接受）
- 相关：ADR-0005～ADR-0011、[DEVELOPMENT-PLAN-v0.1.md](../../00-program/DEVELOPMENT-PLAN-v0.1.md) DP0、[ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md) §5

## 背景

DP0 需要先冻结 G3 第一段纵切片（R-001 `delivery_area` 资产包 → 本地 Viewer）所需的最小机器可校验契约。当前仓库只有 `schemas/project-registry.schema.json`，没有 Scene / Asset / Run / Quality Manifest 的 Schema 实现。本 ADR 只定义第一段纵切片真正需要的字段，不一次性设计全部未来字段。

## 决策

### 1. 版本与 Schema 文件

- 所有 Manifest 使用 **JSON + JSON Schema Draft 2020-12**，语言中立、UTF-8 编码。
- 每个 Manifest 必须包含整数 `schema_version`，v1 固定为 `1`；同时包含 `kind`（`scene` / `asset` / `run` / `quality`）作为类型判别。
- Schema 文件位于 `schemas/`：
  - `scene-manifest.schema.json`
  - `asset-manifest.schema.json`
  - `run-manifest.schema.json`
  - `quality-report.schema.json`
- v1 Schema 为封闭契约（`additionalProperties: false`），任何新增/删除/改义字段都必须递增 `schema_version` 并同步更新 Schema、fixtures 与校验器；读取方遇到不支持的 `schema_version` 必须明确报错，不得静默忽略。
- **向后兼容规则**：同一 `schema_version` 内不改变已有字段语义；破坏性变更必须升级版本。v1 不承诺接受未知字段；未来若需要兼容扩展，必须通过新 ADR 明确 optional 字段策略并同步更新所有读取方。

### 2. Scene Manifest（`kind = "scene"`）

最小必需字段：

- `schema_version`、`kind`、`scene_id`、`name`
- `coordinate_system`：`frame_id`、`handedness`（v1 固定 `right_handed`）、`up_axis`（`+Y` / `+Z`）、`unit`（`m` / `cm` / `mm` / `arbitrary`）
- `conventions`：`transform_layout`（`row_major` / `column_major`）、`pose_direction`（`T_wc` / `T_cw`）、`quaternion_order`（`wxyz` / `xyzw`）、`pixel_center`（`half_integer` / `integer`）
- `assets`：非空数组，每项为 `{ asset_id, manifest_uri }`，`manifest_uri` 指向同包内 Asset Manifest 的相对 URI
- `quality_report_uris`：非空数组，每项为同包内 Quality Report 的相对 URI（点云与 Mesh 报告分开登记，不得合并为一个跨表示报告）
- `source`：`dataset_id`、`rights`（含 `status` 与 `license`），可选 `source_run_id`、`notes`

### 3. Asset Manifest（`kind = "asset"`）

最小必需字段：

- `schema_version`、`kind`、`asset_id`
- `representation_type`：`point_cloud` / `mesh` / `gaussian` / `nerf` / `colmap` / `rig_motion` / `video` / `image` / `procedural` / `other`
- `native_format`：`ply` / `glb` / `gltf` / `colmap_model` / `gaussian` / `nerf` / `rig_motion` / `video` / `image` / `other`
- `uri`：相对 URI；`bytes`（正整数）；`sha256`（64 位小写十六进制）
- `coordinate_system`：同 Scene 定义
- `rights`：`status`（`RESEARCH_ONLY` / `COMMERCIAL_READY` / `RIGHTS_NOT_INDEPENDENTLY_VERIFIED` / `UNKNOWN`）、`license`
- `provenance`：`source_dataset_id`、`pipeline`、`tool`、`tool_version`，可选 `source_run_id`、`code_commit`
- 派生资产（`is_derived: true`）必须提供 `derived_from`：`source_uri`、`source_sha256`、`tool`、`tool_version`、`parameters`（记录转换/简化参数）；派生资产不得覆盖源资产。

### 4. Run Manifest（`kind = "run"`）

最小必需字段：

- `schema_version`、`kind`、`run_id`、`pipeline_id`
- `status`：`SUCCESS` / `FAILED` / `PARTIAL` / `BLOCKED` / `RUNNING` / `PLANNED`；`status = FAILED` 时必须提供 `failure`（`stage`、`message`）
- `started_at`（ISO 8601 date-time），可选 `ended_at`
- `code_commit`（7–40 位十六进制）、`tool`（`name`、`version`）、`config_hash`（SHA-256）
- `inputs`、`outputs`：`{ uri, bytes, sha256 }` 数组；`environment`（对象）；`logs`（相对 URI 数组）

### 5. Quality Report（`kind = "quality"`）

最小必需字段：

- `schema_version`、`kind`、`report_id`
- `subject_asset_id`、`evaluated_representation`
- `evaluation_method`：`name`、`version`，可选 `commit`
- `reference`：`type`（`ground_truth_scan` / `official_benchmark_reference` / `diagnostic_only` / `none`）、可选 `description`
- `metrics`：每项 `name`、`value`、`metric_family`（`point_cloud_geometry` / `mesh_topology` / `mesh_geometry` / `visual_quality` / `performance` / `other`）、`representation_type`；可选 `unit`、`tolerance`（`{value, unit}`）、`higher_is_better`、`notes`
- `known_limitations`（字符串数组）
- `automated_visual_review`：`NOT_RUN` / `PASS` / `PARTIAL` / `FAIL`
- `human_acceptance`：`PENDING` / `ACCEPTED` / `REJECTED`；AI 不得代用户写入 `ACCEPTED`

**表示绑定规则**：每条 metric 的 `representation_type` 必须等于报告的 `evaluated_representation`；当 `evaluated_representation = mesh` 时，`metric_family` 不允许为 `point_cloud_geometry`。ETH3D 官方 fused 点云 F1/Accuracy/Completeness 只能出现在 `evaluated_representation = point_cloud` 的报告中；Mesh 只能报告拓扑/连通性/边界/面积等独立诊断，不得把点云 F1 填入 Mesh 质量字段。

### 6. 相对 URI 与本地资产根目录

- Scene Package 内所有 `uri` / `manifest_uri` / `quality_report_uris` 必须是**相对 URI**，相对于包根目录解析；不得使用绝对路径、盘符、URL scheme、反斜杠、`.`/`..` 路径段、百分号编码或空路径段。
- 本地资产根目录由启动参数/本地配置提供，不写入便携 Manifest。
- 解析后必须规范化并校验仍位于包根目录内（含符号链接逃逸检查）；任何越界一律拒绝并返回明确错误。
- 大文件不通过 JSON 内嵌；Manifest 只记录相对 URI、字节数与 SHA-256。

### 7. 坐标、单位、相机与变换约定

- 规范坐标系：右手系；`+Y` 或 `+Z` 向上必须显式声明；单位 `m` / `cm` / `mm` 必须显式声明；未知尺度必须写 `arbitrary`，不得冒充米制。
- 变换矩阵必须声明布局（行优先/列优先）；位姿必须声明方向（`T_cw` 世界→相机 或 `T_wc` 相机→世界）；四元数必须声明顺序（`wxyz` 或 `xyzw`）。
- 相机像素中心约定必须声明 `half_integer`（像素中心在 `i+0.5`）或 `integer`（像素中心在整数坐标）；主点坐标转换按约定显式平移 ±0.5。
- 单位换算、刚体逆变换、位姿方向转换、主点约定转换必须有 golden tests（见 `schemas/fixtures/golden/coordinate-conversions.golden.json`）。

### 8. 缺失文件、无效哈希与未知表示的处理

- **缺失文件**：校验/加载返回明确错误（如 `ASSET_FILE_MISSING`），Viewer 显示错误面板，不得静默跳过或显示空白场景。
- **无效哈希/字节数**：校验返回 `ASSET_HASH_MISMATCH` / `ASSET_SIZE_MISMATCH`；Viewer 在加载时校验并显示错误，不得将损坏文件标记为已加载。
- **未知/不支持表示**：未知 `representation_type` 或 `native_format` 由 Schema 直接拒绝（`SCHEMA_VALIDATION_FAILED`）；Schema 合法但当前 Viewer 未实现的表示（如 `gaussian`、`nerf`）显示 `UNSUPPORTED_REPRESENTATION`，不得崩溃或伪装成已渲染。
- 校验结果必须区分 schema 错误、语义绑定错误、文件/哈希错误和运行时加载错误，并保留错误代码与路径。

## 原因

第一段 G3 纵切片需要一个可机器验证、可版本化、语言中立的最小契约，避免在 Viewer/Runner 实现中各自发明字段或依赖本机绝对路径。把点云指标与 Mesh 质量在 Schema 和语义校验两层绑定分离，可防止 R-001 官方 F1 被误写成 Mesh 质量。

## 后果

- 新增 `schemas/*.schema.json`、有效/无效 fixtures、Python 标准库校验器与 golden tests；不引入新的运行时依赖。
- 本 ADR 已于 2026-12-18 由用户 ACCEPTED（含下方 KF-002 修订附录的五类 Dataset / Benchmark v1 契约、fixtures、golden 与校验器）。DP1–DP3 可按本契约推进；未确认的未来字段（Evaluation Protocol 等）仍不在本 ADR 范围内，后续单独决策。
- Viewer 仅需实现 `point_cloud`（PLY）与 `mesh`（GLB）两种表示；其他合法表示返回明确的 unsupported 错误。
- 现有 R-001 历史结果与实验定义不变；Manifest 只登记/引用真实证据，不修改原始运行目录。

---

## 修订附录（2026-12-17，KF-002 review-ready）：Dataset / Benchmark 契约扩展

**状态：ACCEPTED（2026-12-18）。** 本附录记录在统一实施任务（`EXECUTION-PLAN-v0.3.md`）中补充的五类 v1 契约；2026-12-18 用户通过人工验收包决定摘要接受 ADR-0012（`ACCEPTED`），附录内容随主 ADR 一并生效。

### A. 新增 Schema（与 DP0 四类契约同一体系）

| Schema | `kind` | 用途 |
|---|---|---|
| `schemas/dataset-manifest.schema.json` | `dataset` | 数据集级登记：来源、许可、能力、档位、subset 引用 |
| `schemas/dataset-subset-manifest.schema.json` | `dataset_subset` | 可寻址 subset：归档、相对存储布局、完整性/预检状态、split 角色、许可门禁 |
| `schemas/split-manifest.schema.json` | `split` | Dev / Validation / Held-out / Test 划分与冻结哈希 |
| `schemas/benchmark-definition.schema.json` | `benchmark_definition` | 档位、能力、数据引用、评价协议、指标、held-out 策略 |
| `schemas/dataset-integrity-manifest.schema.json` | `dataset_integrity` | 归档测试、成员清单、逐文件 SHA-256、语义预检证据 |

五类 Schema 均使用 Draft 2020-12、`schema_version = 1`、封闭 `additionalProperties: false` 与本地 `$ref`，由同一个标准库校验器 `kynorbit_lab.contracts` 校验；不引入第二套不兼容结构。

### B. 语义规则（Schema 之外强制校验）

1. **许可一致性**：`rights.status = USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION` 不得同时声明 `commercial_use_allowed = true`；`license_gates.commercial_use / redistribution = ALLOWED` 不得与 `rights` 冲突；`LEGAL_REVIEW_REQUIRED` 不得把 `license_gates.data` 标为 `ALLOWED`。
2. **校验值来源**：上游未发布 SHA-256 时只能使用 `LOCAL_HASH_PINNED*`，`official_checksum = true` 必须配非本地 `checksum_source` 与已固定 SHA-256；`sha256 = null` 只允许 `PENDING_FIRST_ACQUISITION`。
3. **状态不夸大**：`preflight.status = PREFLIGHT_PASSED*` 要求归档均已固定 SHA-256 且 `integrity.status` 为 `EXTRACTED_TREE_VERIFIED` / `PREFLIGHT_PASSED`。
4. **Split 防泄漏**：四个 group 的 `item_id` 必须全局唯一且互斥；冻结的 split 必须有 `frozen_at`、`frozen_by` 与与内容一致的 `content_sha256`（按 `groups` 规范化 JSON 计算）。
5. **Held-out 纪律**：Benchmark 含 `role = HELD_OUT` 数据引用时，`held_out_policy.requires_config_freeze` 与 `single_evaluation` 必须为 `true`。
6. **指标与表示分离**：`applies_to = mesh` 的指标不得复用点云 `F1/Accuracy/Completeness` 名称；评价汇总只允许 `PER_SCENE_ONLY` 或 `PER_SCENE_PLUS_MACRO_AVERAGE_AND_MEDIAN`。
7. **完整性生命周期**：`RESOLVABLE` 要求归档测试 `PASSED`、解压文件非空、全部预检项 `PASSED` 且无 `errors`；`official_checksum_published = true` 时禁止 `LOCAL_HASH_PINNED` 来源；成员/解压路径必须是相对路径，禁止绝对路径、盘符、`..` 段、符号链接和重复路径。

### C. 兼容规则

- 旧的 v0.1 subset manifest（`manifest_schema_version: "0.1.0"`）不再被 `DatasetResolver` 接受；迁移为 v1 后字段保持可追溯（归档、许可、存储路径、split 角色、已知限制）。
- v1 为封闭契约：新增字段必须递增 `schema_version` 并保留旧版本解析；禁止在 v1 内静默新增未登记字段。

### D. Review 证据

- Fixtures：`schemas/fixtures/valid/` 5 个新有效样例；`schemas/fixtures/invalid/` 9 个新无效样例（绝对路径、伪官方校验值、许可门禁冲突、split 泄漏、冻结哈希错误、held-out 无冻结策略、Mesh 复用点云指标、RESOLVABLE 含失败预检、路径穿越）。
- 测试：`kynorbit-lab/tests/test_dataset_contracts.py`、`kynorbit-lab/tests/test_dataset_manager.py`（含真实 7z 归档的测试/解压/预检/解析全链路）。
- 真实数据证据：`05-datasets/reports/DS-ETH3D/delivery_area.integrity.json` 与 `delivery_area.preflight.json`（44 图、1 相机、44 位姿、3 扫描文件、50 文件 / 789,997,954 bytes）。
