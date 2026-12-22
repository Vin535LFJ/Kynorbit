# RT-002 交付审查报告（Scene Graph 与 Object Instance 数据模型设计）

- **状态：** RT-002 = MERGED（仅设计交付；Runtime 功能仍未实现；RT-004 已进入实施）
- **日期：** 2026-12-21（2026-12-22 同步最新 master、完成一致性修正并提交 PR；2026-12-22 二次审查修正 F-11/F-12）
- **分支：** `feat/runtime-rt-002-scene-graph-design`
- **基线：** `master` @ `e0af0d802eac0b1eed7c3e9dd1fa702e1479c2dd`（PR #22 已合并）
- **PR：** [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23)（Base `master`；Head `feat/runtime-rt-002-scene-graph-design`；OPEN / WAITING_REVIEW；未合并）
- **边界：** 本报告只审查 RT-002 设计交付；**不声称 RT-004 已完成**，不声称 Runtime 功能已实现或已通过人工验收。

## 1. 交付范围

RT-002 的目标是 **Scene Graph 与 Object Instance 数据模型设计**，为 RT-004 生产契约提供已审查的设计输入：

- 独立于 Scene Manifest v1 的 Runtime Scene Document v1 **设计提案**（`kind = "runtime_scene"`、`schema_version = 1`）。
- Asset ID 与 Object ID 分离、稳定对象身份规则、同 Asset 多实例、父子层级、Transform 约定与版本化持久化设计。
- Schema 提案（`PROPOSED`，未登记生产契约）、TypeScript 类型草案、有效/无效 fixtures、Transform golden 数值与设计期测试。
- 交付审查报告（本文件）。

**不在本次交付范围：** RT-004 生产契约实现（生产 Schema 登记、Python/TypeScript 生产 Validator、跨语言 parity 测试、v1 compatibility 生产测试）；RT-005～RT-009（GLB 适配器、Scene Tree/选择、Transform Controller、Save/Load、Playwright E2E）；任何 Viewer 运行时重构。

## 2. 实际文件清单（相对 `origin/master`）

**新增文档（`00-program/`）**
- `RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md`：15 个设计问题、数据结构、ID 规则、持久化/迁移、能力矩阵、Python/TS 契约分析。
- `RUNTIME-V0.1-TRANSFORM-CONTRACT.md`：Transform 数学约定、local/world 回写、删除父节点变换保持、浮点规则、golden 规格。
- `ADR-0015-REVIEW-PROPOSAL.md`：ADR-0015 历史评审提案（ADR-0015 已于 2026-12-21 ACCEPTED；文件保留为评审历史）。
- `RUNTIME-V0.1-IMPLEMENTATION-TASKS.md`：RT-003～RT-009 可执行任务单（含 Scope/依赖/I/O/预计改动文件/测试/验收/风险/回滚/估算）。
- `LOCAL-EXECUTION-BASELINE.md`：RT-002 启动时点的本地仓库/测试/文档差异基线（历史快照）。
- `RT-002-DELIVERY-REVIEW.md`：本报告。

**修改文档**
- `00-program/README.md`：索引新增 RT-002 文档；描述与 ADR-0015 ACCEPTED 状态对齐。
- `00-program/RUNTIME-V0.1-BACKLOG.md`：RT-002 交付链接/状态；RT-003 COMPLETED；RT-004 保持 `BLOCKED_BY_RT002_REVIEW_AND_SYNC`（不声称开始/完成）。
- `00-program/REQUIREMENT-TRACEABILITY-v0.2.md`：新增 §9 RT-002 设计阶段映射（所有 REQ-RT 仍为 PROPOSED/未实现）与 §10 增补记录。
- `00-program/ARCHITECTURE-BLUEPRINT-v0.2.md` §3.4：追加修订记录，将旧“column-major / XYZW”冲突表述纠正为 ADR-0015 已批准的 Column Vector + Row-major JSON + wxyz（保留历史文本，不修改 ADR-0015）。

**Schema / 类型 / Fixtures / Golden（设计提案，非生产契约）**
- `schemas/runtime-scene-v0.1.schema.json`：Runtime Scene Document v1 设计提案（`PROPOSED`，未加入 `contracts.SCHEMA_FILES`）。
- `schemas/types/runtime-scene-v0.1.d.ts`：TypeScript 类型草案。
- `schemas/fixtures/valid/runtime-scene.v0.1.valid.json`、`runtime-scene.v0.1.minimal.valid.json`：2 个有效设计 fixtures。
- `schemas/fixtures/invalid/runtime-scene.v0.1.*.invalid.json`：18 个无效设计 fixtures（重复 ID、悬空父、环、自父、未知资产、manifest_uri 不一致、0 缩放、四元数长度/非单位、未知 schema_version、运行态字段混入、绝对 URI、arbitrary 伪米制、缺 asset_ref、版本自父、坏时间戳、零版本 `zero-scene-version`、不存在的日期时间 `invalid-timestamp-value`）。
- `schemas/fixtures/golden/runtime-transform.golden.json`：10 组 Transform golden 用例。
- `schemas/README.md`：说明 PROPOSED 提案与设计期测试命令。

**Python 设计期支持与测试**
- `kynorbit-lab/src/kynorbit_lab/contracts.py`：仅新增通用 JSON Schema 关键字 `exclusiveMinimum` / `exclusiveMaximum` / `maxItems` 支持（Draft 2020-12 数值开区间语义，bool 不作为 number；纯增量，不影响 v1 Schema；未登记 `runtime_scene`，不是 Runtime v0.1 生产化）。
- `kynorbit-lab/tests/test_contracts.py`：共享 validator 通用关键字测试（`SchemaKeywordTests`：`exclusiveMinimum`/`exclusiveMaximum` 数值边界、bool 类型拒绝、整数类型、不登记 `runtime_scene`）；全文件 22 tests（1 skipped：Windows 无 symlink 权限）。
- `kynorbit-lab/tests/test_runtime_scene_design.py`：16 项设计期测试（Schema/fixtures/ID 规则/golden/v1 隔离/零版本拒绝/真实时间戳解析/正负向时间戳）。

**未修改（已核验）**
- Scene Manifest / Asset Manifest / Quality Report / Run Manifest v1 Schema 与 `viewer/src/main.ts`、`viewer/src/validation.ts`、`viewer/src/loaders/` 均未修改。
- ADR-0015 与 `09-dashboard/OPEN-DECISIONS.md` 采用 master 已接受版本，本 PR 未修改其决策内容。

## 3. 关键数据模型

- **RuntimeSceneDocument（设计提案）：** `schema_version = 1`、`kind = "runtime_scene"`、`scene_id`、`source`（`scene_manifest_uri` + `scene_manifest_sha256` + 可选 `source_scene_id`）、`coordinate_system`、`transform_convention`、`scale_status`、`version`（`SceneVersionMetadata`）、`objects[]`、可选 `extensions`；封闭对象（`additionalProperties: false`），不包含选中/hover/gizmo/相机等运行态。
- **SceneObject：** `object_id`（`obj_` + 32 hex）、`name`（仅显示名）、`asset_ref`（`asset_id` + `manifest_uri`，仅指针不复制资产元数据）、`parent_object_id`（单父指针，`null` 为根）、`local_transform`、`visible`、可选 `renderer_hint`/`components`/`extensions`。
- **ObjectTransform：** `translation[3]`（有限数）、`rotation[4]`（单位四元数 wxyz，容差 1e-6）、`scale[3]`（有限且 > 0）。
- **AssetReference：** 指向 Scene Manifest v1 `assets[]` + Asset Manifest v1；Provenance/License/Quality 通过该引用间接解析，不复制副本。
- **SceneVersionMetadata：** `scene_version`（`vNNNN`，从 `v0001` 起，`v0000` 及全零版本拒绝）、`parent_scene_version`（`null` 或 `vNNNN`，同样拒绝零版本）、`created_at`（ISO 8601 时间戳，需通过真实日期/时间/时区偏移校验）、`created_by{name,version}`、可选 `change_summary`。
- **身份规则：** 初始 v1 包导入使用确定性 `obj_<sha256前32hex>`（命名空间 + scene_id + asset_id + instance_index）；编辑器新建/后续实例使用随机 128-bit；持久化后不重算、不重用；禁止使用 GLB node name / Asset ID / Three.js uuid 作为身份。
- **层级规则：** 单父指针；拒绝重复 ID、悬空父、自父、环；删除父节点时子节点重挂到父节点的父/根并保持 world transform（`L_C' = inverse(W_G) * W_C = L_P * L_C`；删除根节点时 `L_C' = W_C = L_P * L_C`，仅当 `L_P` 为单位变换时才等于 `L_C`）。

## 4. Transform 数学约定

- 坐标系：右手系；规范目标 **Y-up、米制**；Column Vector 数学约定。
- 局部变换：`L = T × R × S`；`p_parent = t + R(q) · (s ⊙ p_local)`。
- 世界变换：`W_child = W_parent × L_child`（派生值不持久化）；`q_world = q_parent ⊗ q_child`。
- JSON 矩阵序列化：**Row-major**（4×4 行优先，平移在最后一列）；**Matrix storage order 与 vector multiplication convention 明确区分**；Three.js/glTF 的 column-major 存储与 XYZW 四元数由适配层显式转换。
- 四元数 JSON 顺序：**wxyz**；单位范数容差 `1e-6`；`q` 与 `-q` 等价；编辑后归一化。
- Local 编辑：平移分量在父坐标系表达（`t' = t + delta`）；local 轴旋转为右乘 `q' = normalize(q ⊗ q_delta)`，绕父/世界轴旋转才是左乘 `q_delta ⊗ q`（本次审查修正了原文档把 local 轴旋转写成左乘的错误）。
- 删除父节点保持世界变换：`L_C' = inverse(W_G) * W_C = L_P * L_C`；删除根节点时 `W_G = I`，故 `L_C' = W_C = L_P * L_C`（本次审查修正了原文档“根删除时 `L_C' = L_C` 不变”的错误）。
- 单位与尺度：`scale_status` 区分 `METRIC_VERIFIED` / `ARBITRARY` / `UNKNOWN`；`ARBITRARY`/`UNKNOWN` 必须保留真实状态，不得伪装成米制；非规范坐标轴/单位必须由显式 Asset Coordinate Adapter 转换，不得隐式换轴或按文件扩展名猜测。
- Golden 覆盖：identity、TRS、父子组合、非均匀缩放+子旋转、三层链、逆变换、world 位移回写、q 符号等价、glTF XYZW 转换、+Z up 不隐式换轴。

## 5. 与 ADR-0015 的一致性

ADR-0015 已于 2026-12-21 获项目负责人批准（master 状态 **ACCEPTED**；DEC-025/DEC-026 RESOLVED）。本 PR **不修改** ADR-0015 或 OPEN-DECISIONS 决策内容。

| ADR-0015 约束 | RT-002 设计落实 | 结论 |
|---|---|---|
| Scene Manifest v1 不变、封闭 | 未修改 v1 Schema/validator；Runtime 文档独立 `kind`/`schema_version`；测试验证互不兼容 | 一致 |
| 独立版本化 Runtime Scene Document | 设计提案 `kind=runtime_scene`、`schema_version=1`（PROPOSED，生产化留 RT-004） | 一致（设计） |
| Asset ID / Object ID 严格分离 | `asset_ref.asset_id` 与 `object_id` 分离；`obj_<32hex>` 身份规则 | 一致（设计） |
| 同 Asset 多实例 | 有效 fixture 含两个 `synthetic-mesh` 实例、不同 Object ID/Transform | 一致（设计） |
| Transform 不改源 Asset | 仅持久化 local TRS；源 GLB 不变；几何修改需派生 Asset | 一致（设计） |
| 父子层级 | 单父指针 `parent_object_id`；环/悬空/自父负向 fixtures | 一致（设计） |
| 删除父节点重挂并保持 world transform | 设计给出 `L_C' = inverse(W_G) * W_C = L_P * L_C`（含删除根节点 `L_C' = W_C = L_P * L_C`）；本次审查修正了原“根删除时 `L_C' = L_C` 不变”的错误 | 一致（设计，未实现；无自动化 golden 覆盖） |
| 右手系、Y-up、米制目标、Column Vector、`L=T×R×S`、`W_child=W_parent×L_child`、Row-major、wxyz | Transform 契约逐项定义；Blueprint §3.4 已追加修订记录纠正旧冲突文本 | 一致（设计；Blueprint 修订在本 PR） |
| 显式资产坐标适配、不隐式换轴 | 设计明确 Asset Coordinate Adapter 与禁止按扩展名猜测；生产 Schema 是否固定规范帧留 RT-004 决定 | 一致（设计边界待 RT-004 定稿） |
| UNKNOWN / ARBITRARY 不得伪装米制 | `scale_status` 三态；语义负向 fixture 拒绝 arbitrary 标 `METRIC_VERIFIED` | 一致（设计） |
| 资产元数据经 Asset Reference 间接解析 | `asset_ref` 仅指针；来源 manifest URI+SHA-256 钉住；不复制 Provenance/License/Quality | 一致（设计） |
| GLB 完整对象编辑；PLY 只读；Gaussian/NeRF 原生 | 能力矩阵草案：GLB 可编辑、PLY 只读、Gaussian/NeRF 不承诺 Mesh 式编辑 | 一致（设计） |

## 6. Schema 与 fixture 测试结果（实际执行）

执行环境：Windows + Git Bash；Node `v22.23.4`；npm `10.9.9`；Python `3.13.14`（CI 使用 Python 3.11 / Node 22）。

| 命令 | 实际结果 |
|---|---|
| `python -m unittest kynorbit-lab/tests/test_runtime_scene_design.py -v` | **16 tests OK**（设计期 Schema/fixtures/ID/golden/v1 隔离/零版本/真实时间戳正负向） |
| `python -m unittest kynorbit-lab/tests/test_contracts.py -v` | **22 tests OK (skipped=1)**（共享 validator 关键字 + 既有 v1 回归；跳过项为 Windows symlink 权限测试） |
| `python -m unittest discover -s kynorbit-lab/tests` | **Ran 272 tests, OK (skipped=2)**（含既有 v1 Scene/Asset/Quality/Run 回归） |
| `cd viewer && npm test` | **3 files / 8 tests passed**（validation/security/ply） |
| `cd viewer && npm run test:server` | **4 tests pass** |
| `cd viewer && npm run build` | **PASS**（tsc + vite） |
| `npx --prefix viewer tsc --noEmit --strict schemas/types/runtime-scene-v0.1.d.ts` | **exit 0** |
| `python scripts/validate_program.py` | **PASS**（Markdown 链接/注册表校验） |
| `git diff --check origin/master...HEAD` | **PASS** |

**未运行：** 浏览器 E2E（`browser-check.mjs` 需要本机 Chrome/Edge，且不在 CI validate.yml 中）；Runtime 加载/选择/Transform/Save/Load 测试（无实现）；GPU/真实数据实验。

**二次审查新增验证（F-11/F-12 与共享 validator）：**
- `zero-scene-version` fixture 被 Schema `scene_version` 模式拒绝（`SCHEMA_PATTERN`），且直接调用设计期语义函数对 `scene_version`/`parent_scene_version = "v0000"` 返回 `RT_SCENE_VERSION_ZERO`；`v0001`/`v0002`/`v10000` 仍通过。
- `invalid-timestamp-value` fixture（`2026-99-99T12:00:00Z`）通过词法模式但被语义层真实日历解析拒绝（`RT_TIMESTAMP_INVALID`）；正向覆盖 UTC、带偏移 `+08:00`/`-05:30`/`+14:00`、小数秒、闰日 `2024-02-29`；负向覆盖不存在日期、非法时/分/秒、非法时区偏移（`+24:00`/`+08:60`/`-99:99`）。
- 共享 validator 关键字测试已从 RT-002 测试文件移入 `test_contracts.py`：验证 `exclusiveMinimum`/`exclusiveMaximum` 的 Draft 2020-12 数值开区间语义、bool 不被当作 number（仅 `SCHEMA_TYPE`，无 `SCHEMA_EXCLUSIVE_*`）、整数类型边界，并断言 `runtime_scene` 未登记 `SCHEMA_FILES`。

**重要边界：** 上述测试仅验证设计期 Schema 提案/fixtures/golden 与既有 v1 回归；**没有**生产 Python Validator、**没有** TypeScript 运行时 Validator/parity 测试、**没有**将 `runtime_scene` 登记进 `contracts.SCHEMA_FILES`，因此不代表 RT-004 已完成。

## 7. 发现的问题及处理情况

| 问题 | 处理情况 | 状态 |
|---|---|---|
| 本地旧分支包含前一轮产生的 RT-004 实现提交（`00105d3`、`b1e6b15`）及状态提交（`e86c1da`），与当前“仅 RT-002、不授权 RT-004”范围及最新 master 治理状态冲突 | 旧状态完整保留在本地备份分支 `backup/rt-004-local-work-b1e6b15`（未推送、未混入本 PR）；本分支从 `origin/master`（`e0af0d8`）重建，仅移植 RT-002 两个提交并解决冲突 | 已处理 |
| 与最新 master 冲突：`RUNTIME-V0.1-BACKLOG.md`、ADR-0015、`OPEN-DECISIONS.md`、README、Traceability | ADR-0015 / OPEN-DECISIONS 保留 master ACCEPTED 版本；旧 ADR §13“PROPOSED”附注未带入；Backlog 保留 master 治理状态（RT-004 仍 `BLOCKED_BY_RT002_REVIEW_AND_SYNC`）；README/Traceability 状态与 ADR ACCEPTED 对齐 | 已处理 |
| Blueprint §3.4 旧“column-major / XYZW”与 ADR-0015 冲突 | 追加修订记录并纠正有效文本为 Column Vector + Row-major JSON + wxyz；未修改 ADR-0015 决策 | 已处理 |
| F-02/F-03/F-04（旧交付审查中的状态同步/措辞/版本标签问题） | IMPLEMENTATION-BACKLOG 与 Backlog 已在 master 更新；本 PR 修正 Backlog 措辞与 Traceability §10 标题为“v0.2 增补记录” | 已处理 |
| F-05：Schema 文件位于 `schemas/` 且 `$id` 为 `urn:kynorbit:schema:runtime-scene:v1`，虽标题/描述/README 标注 PROPOSED，仍可能被误认作生产契约 | 保留显式 PROPOSED 标注；本 PR 不登记生产契约；正式位置/注册/命名由 RT-004 评审决定 | **留给 RT-004** |
| F-06：`contracts.py` 新增 `exclusiveMaximum` 关键字支持但设计期测试未覆盖该关键字 | 通用关键字测试已归入 `test_contracts.py` 的 `SchemaKeywordTests`，覆盖 `exclusiveMinimum`/`exclusiveMaximum` 数值开区间边界、等号边界拒绝、bool 不作为 number 参与比较、整数类型；`maxItems` 仍由 `wrong-quaternion-length` fixture 覆盖。该能力是通用 validator 增量，不是 Runtime v0.1 生产化 | 已处理（本 PR） |
| F-07：设计文档 Q9、Transform 契约 §4.3、ADR-0015 评审提案 R5 写“删除根父节点时子节点局部变换 `L_C' = L_C` 不变”，与“保持世界变换”及公式 `L_C' = L_P * L_C` 矛盾（根节点 `L_P` 非单位变换时错误） | 三处均修正为：`L_C' = inverse(W_G) * W_C = L_P * L_C`；删除根节点时 `W_G = I`，故 `L_C' = W_C = L_P * L_C`（仅当 `L_P` 为单位变换时才等于 `L_C`） | 已处理（文档）；自动化 golden 覆盖留 RT-007/RT-008 |
| F-08：Transform 契约 §4.1 将 local 轴旋转写为左乘 `q' = normalize(q_delta ⊗ q)`，与 Column Vector 约定矛盾（左乘是绕父/世界轴旋转；local 轴旋转应为右乘） | 修正为 `q' = normalize(q ⊗ q_delta)`（`q_delta` 以对象局部轴表达），并明确绕父/世界轴旋转才是左乘 `q_delta ⊗ q`；Move 明确平移分量在父坐标系表达 | 已处理（文档）；RT-007 需补 local/world 旋转测试 |
| F-09：Schema `description`、TS 类型草案头注释、`schemas/README.md`、设计期测试 docstring 仍写 “until ADR-0015 is ACCEPTED”，与 ADR-0015 已 ACCEPTED 的状态不一致 | 统一改为：ADR-0015 已于 2026-12-21 ACCEPTED，但 Schema/TS 类型仍是 PROPOSED 设计提案，未登记生产契约，生产化由 RT-004 完成 | 已处理（本 PR） |
| F-10：设计文档 §4.1 示例 JSON 使用 `"objects": []`，违反 Schema `minItems: 1` | 示例改为包含 1 个合法 `SceneObject` 的最小文档，与 `runtime-scene.v0.1.minimal.valid.json` 一致 | 已处理（本 PR） |
| F-11：`scene_version` 模式 `^v[0-9]{4,}$` 允许 `v0000`，但版本必须从 `v0001` 开始 | Schema 模式改为 `^v(?!0+$)[0-9]{4,}$`，拒绝 `v0000` 及全零版本；设计期语义函数同步检查 `scene_version`/`parent_scene_version`，返回 `RT_SCENE_VERSION_ZERO`；新增 `runtime-scene.v0.1.zero-scene-version.invalid.json` 与正负向测试 | 已处理（本 PR） |
| F-12：`timestamp` 仅用正则检查形状，无法排除 `2026-99-99` 等不存在的日期或非法时/分/秒/时区偏移 | Schema 保留词法模式并添加 `format: date-time` 标注（自定义 validator 不依赖 format assertion）；设计期语义函数用真实 `datetime` 日历解析校验日期/时间/闰年与偏移范围（`RT_TIMESTAMP_INVALID`）；新增 `runtime-scene.v0.1.invalid-timestamp-value.invalid.json` 与正负向测试（UTC、偏移、小数秒、闰日） | 已处理（本 PR） |
| 坐标系/尺度状态最终生产字段形状（声明式来源帧 vs 固定规范帧） | RT-002 设计保持声明式 `coordinate_system` + `scale_status` 三态，并遵循 ADR-0015 规范目标 + 显式适配 + 保留 UNKNOWN/ARBITRARY；最终 Schema 由 RT-004 定稿 | **留给 RT-004** |

> 说明：`LOCAL-EXECUTION-BASELINE.md` 与 `RUNTIME-CODEBASE-INVENTORY-2026-12-21.md` 是带日期的历史快照，其中 “ADR-0015 PROPOSED” 是当时状态，保留不改；当前状态以 master 中 ADR-0015（ACCEPTED）与 `09-dashboard/OPEN-DECISIONS.md` 为准。

## 8. 尚未解决的风险

1. **Schema 仍是设计提案：** 未登记生产契约、无生产 Python/TypeScript Validator、无跨语言一致性测试；任何把本 PR 当作生产契约完成的解读都是错误的。
2. **ADR-0015 约束到 Schema 的最终映射需 RT-004 定稿：** 特别是规范坐标系固定程度、`scale_status` 合法组合、资产坐标适配层接口与错误码。
3. **Transform 实现未验证：** golden 只验证数学/参考实现；Three.js/glTF 适配层往返、随机属性测试、world 模式不可分解情形等由 RT-007 实现并测试。本次修正的 local 轴旋转右乘约定尚无自动化 golden 用例，RT-007 必须补 local/world 旋转对比测试。
4. **层级删除/持久化/并发未实现：** 删除父节点重挂公式（含删除根节点时 `L_C' = W_C = L_P * L_C`）、独立 Scene Store、原子写、版本冲突检查由 RT-008 实现并做 Windows/POSIX 实测；删除后世界变换保持需补矩阵对比测试。
5. **浏览器 E2E 缺口：** 当前 CI 不含 Playwright；RT-009 需解决或如实标注。
6. **Schema 提案与 master ADR 的坐标/尺度细节：** RT-004 必须在保持 ADR-0015 决策不变的前提下完成字段定稿与兼容测试。
7. **时间戳/零版本检查仍是设计期参考语义：** 真实日历解析与零版本拒绝目前只在 `test_runtime_scene_design.py` 的参考语义函数中执行，未进入生产 Validator；`format: date-time` 仅作 Schema 标注，自定义 validator 不执行 format assertion。RT-004 必须把等价校验实现到生产 Python/TypeScript Validator 并做跨语言一致性测试。

## 9. RT-004 的明确输入与边界

**RT-004 输入（本 PR 提供）：**
- 已接受 ADR-0015（master，`e0af0d8`）的架构约束：独立 Runtime Scene Document v1、Asset/Object 分离、Transform 约定、层级/删除规则、Scene Store 与版本并发、能力边界。
- RT-002 设计文档（本 PR）：15 问回答、ID 规则、持久化/迁移、能力矩阵、Python/TS 契约分析。
- Schema 提案与 TS 类型草案、2 valid + 20 invalid fixtures、10 组 Transform golden、设计期测试 `test_runtime_scene_design.py`（16 tests）、共享 validator 关键字测试 `test_contracts.py`（22 tests，含 `exclusiveMinimum`/`exclusiveMaximum`）。
- 本报告 §5 一致性表、§7 待处理问题（F-05/坐标系与尺度定稿）与本次修正的 local 旋转/根删除公式、F-11/F-12 版本与时间戳规则。

**RT-004 范围内（尚未开始）：**
- 将 Runtime Scene Document Schema 正式登记为生产契约（独立 `schema_version`、封闭 Schema、`extensions` 机制），并与 ADR-0015 对齐定稿。
- 生产 Python Validator（Schema + 语义：ID 唯一、父子/环、Asset Reference、Transform、版本兼容；错误可定位；不影响 v1）。
- TypeScript 类型与验证接口；Python/TypeScript 对同一 fixtures 结果一致。
- 补齐边界测试：`exclusiveMaximum`/`exclusiveMinimum`/`maxItems`（共享 validator 已覆盖基础关键字，生产化后转为正式回归）、四元数归一化、Transform 数值边界、层级环/悬空/重复 ID、未知 schema_version、零版本（`v0000`）、真实时间戳解析（非法日期/时间/时区偏移）；v1 Scene/Asset/Quality/Viewer 回归。

**RT-004 边界外（不得越界）：** RT-005～RT-009 功能实现（GLB 适配器、Scene Tree/选择、Transform Controller、Save/Load、E2E）；修改 Scene Manifest v1/ADR-0012；修改 ADR-0015 决策；重构 Viewer；数据库/微服务/C++ Core；任何人工验收状态修改。

## 10. 设计内容 vs 已有自动化验证

| 内容 | 性质 | 自动化验证 |
|---|---|---|
| Scene Graph/Object Instance 设计、ID 规则、持久化/迁移方案、能力矩阵 | 设计（待评审） | 无（文档评审） |
| ADR-0015 约束一致性 | 设计核对 | 无（文档核对） |
| Schema 提案与 TS 类型草案 | 设计提案（PROPOSED，未登记生产） | 设计期测试 `test_runtime_scene_design.py`（16 tests） |
| 2 valid + 18 invalid fixtures | 设计期 fixtures | 设计期测试断言接受/拒绝与错误码（含零版本、非法日期时间） |
| 共享 validator 关键字 `exclusiveMinimum`/`exclusiveMaximum`/`maxItems` | 通用 validator 增量（非 Runtime 生产化） | `test_contracts.py` `SchemaKeywordTests`（22 tests，含 bool/整数/边界） |
| 零版本拒绝与真实时间戳解析 | 设计期参考语义（非生产 Validator） | 设计期正负向测试通过；生产化留 RT-004 |
| Transform golden 数学（TRS/层级/逆/world 回写/q/glTF 边界） | 设计期数学规格 | 设计期测试 10 组 golden 通过（参考实现） |
| 删除父节点重挂（含根删除）与 local/world 旋转约定 | 设计约定（本次修正数学表述） | 无自动化用例；RT-007/RT-008 补矩阵对比测试 |
| 既有 Scene Manifest / Asset / Quality / Run v1 | 已接受生产契约 | 既有测试全部通过（Lab 272 OK / skipped 2，Viewer 8/8 + server 4/4 + build PASS） |
| Runtime 加载/选择/Transform/Save/Load | 未实现 | 未运行 |
| 浏览器 E2E/性能基线/人工验收 | 未实现 | 未运行 |

**结论（历史交付时点）：** RT-002 设计交付经 PR #23 完成审查并已合并；合并后状态以本报告末尾的 Post-merge Update 为准。


## Post-merge Update — 2026-12-22

- PR #23 已于 2026-12-22 Squash Merge，合并提交：`6e7a035beafdb1050e5cd211f9a0219d2128d961`。
- F-11（零版本）与 F-12（真实时间戳）已在合并前完成修正、fixture 和设计期测试；旧 review threads 已解决。
- RT-002 = MERGED；RT-003 = ACCEPTED；RT-004 已在独立分支 `feat/rt-004-runtime-scene-contract` 开始实施。
- 本报告前文中“WAITING_REVIEW”“RT-004 尚未开始”等描述保留为当时审查过程的历史记录，不再代表当前状态。
