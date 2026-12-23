# RT-004 — Runtime Scene Document 生产契约说明

- **状态：** IMPLEMENTATION IN PROGRESS（分支 `feat/rt-004-runtime-scene-contract`）
- **基线：** RT-002 PR #23 merge `6e7a035beafdb1050e5cd211f9a0219d2128d961`
- **权威决策：** ADR-0012（Scene Manifest v1 封闭契约）、ADR-0015（Runtime Scene / Transform 决策）
- **范围：** 生产 Schema、Python/TypeScript Validator、fixtures parity、v1 回归；不包含 Runtime 加载/UI/编辑/持久化。

## 1. Schema 身份与版本

RT-004 沿用 RT-002 已审查的唯一 Schema 路径：

- 文件：`schemas/runtime-scene-v0.1.schema.json`
- `$id`：`urn:kynorbit:schema:runtime-scene:v1`
- `kind`：`runtime_scene`
- JSON `schema_version`：整数 `1`
- 产品/Runtime 文档版本：v0.1

产品版本 v0.1 与 Schema 契约版本 1 是两个独立概念。后续仅在兼容规则允许时维持 Schema v1；破坏性字段或语义变化必须升级 schema_version，并保留旧版本读取策略。Python `SCHEMA_FILES["runtime_scene"]` 指向该文件。TypeScript Validator 接收并使用同一 JSON Schema，不维护第二份结构副本。

## 2. Runtime 坐标系与尺度字段

ADR-0015 固定 Runtime 规范坐标目标：右手系、+Y-up、米制；Column Vector；`L=T×R×S`；父子世界矩阵 `W_child=W_parent×L_child`；JSON Row-major；四元数 wxyz。

RT-004 将该决策落实为以下字段规则：

| 字段 | 生产规则 | 理由 |
|---|---|---|
| `coordinate_system.handedness` | const `right_handed` | ADR-0015 |
| `coordinate_system.up_axis` | const `+Y` | Runtime Scene 是规范运行坐标，不再把来源资产坐标混入 Runtime Scene |
| `coordinate_system.unit` | `m` / `arbitrary` / `unknown` | cm/mm 等来源单位必须由显式 Adapter 换算后进入 Runtime |
| `scale_status` | `METRIC_VERIFIED` / `ARBITRARY` / `UNKNOWN` | 保留尺度可信度，不把任意尺度伪装为米 |
| `scale_source` | 可选的证据说明 | 记录尺度来源，不代替状态字段 |

必须满足一致性映射：

| scale_status | coordinate_system.unit | 解释 |
|---|---|---|
| METRIC_VERIFIED | m | 尺度已验证，Runtime 长度单位为米 |
| ARBITRARY | arbitrary | 任意尺度，不能做米制物理量解释 |
| UNKNOWN | unknown | 尺度未知，不能推断为米 |

Runtime Scene 不接受 +Z、cm 或 mm 作为规范坐标状态。来源资产可以保留其原始坐标/单位元数据于 Asset Manifest/Provenance；进入 Runtime Scene 前必须经显式 Asset Coordinate Adapter 转换。未验证尺度不得仅因单位字段可换算就标记为 METRIC_VERIFIED。

## 3. 生产校验入口

### Python

模块：`kynorbit_lab.runtime_scene`

入口：

```python
validate_runtime_scene_document(document, source_scene_manifest=None)
```

返回 `RuntimeSceneIssue[]`；每个 issue 包含稳定 `code`、JSON `path` 和可读 `message`。空列表代表通过。Schema 结构校验复用 `kynorbit_lab.contracts`，语义校验覆盖版本、真实日期时间、坐标/尺度一致性、Object ID、父子图、Transform、组件唯一性和可选来源 Asset Registry 绑定。

迁移扩展点 `migrate_runtime_scene_document` 当前只接受 v1 原样通过；不支持的版本 fail-closed，不执行历史数据迁移。

### TypeScript

模块：`viewer/src/scene/scene-document.ts`

入口：

```ts
validateRuntimeSceneDocument(document, sourceSceneManifest, schema)
```

TypeScript 接收同一份 canonical JSON Schema，返回与 Python 相同的 `code` 与 `path`。模块同时导出 Runtime Scene 类型声明和 fail-closed migration extension point。该模块不接入 Viewer 加载路径；RT-005 才负责包适配器。

## 4. Python / TypeScript parity

- 共享输入：`schemas/fixtures/valid/` 与 `schemas/fixtures/invalid/` 中全部 `runtime-scene.v0.1.*.json`。
- Node runner：`viewer/scripts/runtime-scene-parity.mjs`，通过仓库安装的 TypeScript 编译器转译 Validator。
- Python orchestrator：`kynorbit-lab/scripts/check_runtime_scene_parity.py`。
- 比较：fixture 集合、错误码集合、JSON path；有效样例要求两端都返回空诊断，无效样例要求两端诊断一致。
- CI：`.github/workflows/validate.yml` 在安装 Viewer 依赖后执行 parity 脚本。

## 5. v1 不回归边界

- 不修改 Scene Manifest v1、Asset Manifest v1、Run Manifest v1、Quality Report v1 的字段或语义。
- `scene` 仍解析 `scene-manifest.schema.json`；`runtime_scene` 使用独立 Schema。
- Runtime Scene Document 必须被 Scene Manifest v1 Validator 拒绝。
- 现有 Viewer Scene Package 加载路径不接入 Runtime Scene Validator。
- RT-004 不实现 GLB/Object 映射、选择、Transform UI、Save/Load 或 E2E。

## 6. 错误码与边界

结构错误沿用 Schema Validator 的 `SCHEMA_*` 代码。语义错误包括：

- `RT_SCENE_VERSION_ZERO`
- `RT_TIMESTAMP_INVALID`
- `RT_SCALE_STATUS_UNIT_CONFLICT`
- `RT_COORDINATE_FRAME_INVALID`
- `RT_OBJECT_ID_DUPLICATE`
- `RT_PARENT_DANGLING` / `RT_PARENT_SELF` / `RT_GRAPH_CYCLE`
- `RT_TRANSFORM_NON_FINITE` / `RT_QUATERNION_NOT_UNIT` / `RT_SCALE_NON_POSITIVE`
- `RT_ASSET_REF_UNKNOWN` / `RT_ASSET_REF_MANIFEST_MISMATCH` / `RT_SOURCE_ASSET_ID_DUPLICATE` (ambiguous source registry IDs are rejected)
- `RT_SOURCE_SCENE_ID_MISMATCH` / `RT_VERSION_SELF_PARENT` / `RT_COMPONENT_DUPLICATE_TYPE`
- `RT_MIGRATION_UNSUPPORTED` / `RT_MIGRATION_SOURCE_INVALID`

## 7. 验收状态

实现、自动化测试、CI 和人工接受必须分开记录。RT-004 PR 合并前必须满足 Python/TypeScript parity、所有 Runtime Scene fixtures、v1 回归、全量 Lab/Viewer 测试与 CI；人工验收不由自动化或 Agent 代填。
