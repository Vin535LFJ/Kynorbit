# ADR-0012：最小 Manifest 契约与 Schema 版本化策略（PROPOSED）

- 状态：PROPOSED
- 日期：2026-12-17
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
- 本 ADR 为 PROPOSED；DP0 实现完成并经用户评审后可改为 ACCEPTED。未确认的未来字段（Dataset Manifest、Benchmark Definition、Split Manifest、Evaluation Protocol 等）不在本 ADR 范围内，后续单独决策。
- Viewer 仅需实现 `point_cloud`（PLY）与 `mesh`（GLB）两种表示；其他合法表示返回明确的 unsupported 错误。
- 现有 R-001 历史结果与实验定义不变；Manifest 只登记/引用真实证据，不修改原始运行目录。
