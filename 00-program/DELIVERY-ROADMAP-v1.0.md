# Kynorbit 分阶段交付路线图 v1.0

- 状态：APPROVED BY PROJECT OWNER（2026-12-23）
- 战略：长期混合 3D 世界技术平台；短期垂直切片优先
- 战略依据：[PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)（已批准）
- 总体目标依据：[GOAL-BASELINE-v1.0.md](GOAL-BASELINE-v1.0.md) 与 [goal-baseline.json](goal-baseline.json)（G01–G12、总体四阶段和第一阶段 Backlog）
- 架构参考：[ARCHITECTURE-BLUEPRINT-v0.2.md](ARCHITECTURE-BLUEPRINT-v0.2.md)（PROPOSED；不覆盖已接受 ADR / REFERENCE-BASELINE）
- 流程依据：[DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)
- 本文件是阶段排序与交付出口的单一入口；不替代 REFERENCE-BASELINE、已接受 ADR、A–E/P0–P5/G0–G6 或实验注册表。

## 1. 总体原则

Kynorbit 是长期复杂平台项目，不以短期 demo 取代总体架构，也不以完成大量基础模块代替产品交付。

**固定方法：先整体设计，再阶段化实现；每个阶段同时交付一项技术能力、一个模块和一个真实端到端场景。**

每阶段遵循：

Product Goal → Architecture / Module Boundary → Scenario Requirement → ADR / Contract → Epic / Tasks → Implement → Integrate → Test → Real Run → Evidence → Human Acceptance → Release

- 总体架构先定义职责、边界、数据流、依赖、契约和可替换点；不提前建设没有真实需求的微服务或通用引擎。
- 模块设计先明确输入/输出、错误语义、状态、资源、测试、回滚和版本兼容。
- 端到端场景从阶段开始就参与设计，不允许等所有模块完成后才第一次集成。
- 每个阶段只实现当前场景需要的最小完整能力；通用化必须由至少两个独立用例或明确架构约束证明。
- 文档是工程产物：架构、需求、接口和验收标准应先于代码；实现后只更新必要状态和证据，禁止重复生成同义规划文档。
- CI PASS、代码合并、真实数据运行、视觉验收和用户接受是不同状态，不得互相替代。

## 2. 平台总体架构边界

长期逻辑分层（逻辑层，不代表独立微服务）：

1. **Intent & Product Layer**：用户目标、场景需求、约束、验收任务。
2. **Orchestration Layer**：确定性 Pipeline/Runner、任务计划、资源队列、执行状态和回滚。
3. **Specialist Capability Layer**：感知、相机/深度、重建、程序化建模、AI 视觉、动态人体/动作等专业能力。
4. **Asset & Scene Data Layer**：Asset Registry、Scene Graph/Runtime Scene、Manifest、Provenance、License、Quality、版本和数据集引用。
5. **Representation & Runtime Layer**：GLB/Mesh、Point Cloud、Gaussian、NeRF、Rig/Motion 等原生表示的 Adapter、Renderer、Viewer、编辑和持久化。
6. **Evaluation & Feedback Layer**：几何/外观/性能指标、自动测试、人工验收、缺陷定位、Repair 和重新运行。

稳定的是层职责、数据契约、证据规则和边界；模型、算法、权重、DCC、Renderer 和具体 Adapter 可以在评估后替换。先采用模块化单体/清晰包边界，不预先拆分微服务。C++ Native Core 继续遵守 ADR-0005 准入条件。

## 3. 当前优先级与阶段

### G01–G12 总体目标路线（与 Stage 0–4 分开表示）

总体目标体系以 [GOAL-BASELINE-v1.0.md](GOAL-BASELINE-v1.0.md) 为唯一入口：

| 总体阶段 | 目标 | 当前状态 | Gate |
|---|---|---|---|
| 第一阶段：产品与技术基础 | G01、G03、G04、G09 | IN_PROGRESS | NOT_PASSED；需负责人复核 |
| 第二阶段：3D 重建和成果处理能力 | G05、G06、G07、G08 | PLANNED | NOT_PASSED；Stage 3 执行仍需单独授权 |
| 第三阶段：专业 Viewer 与端到端应用 | G02、G10 | IN_PROGRESS | NOT_PASSED；VS001 仅为受限闭环 |
| 第四阶段：工程成熟度 | G11、G12 | IN_PROGRESS | NOT_PASSED；跨阶段约束持续执行 |

当前第一阶段 9 项任务与完成证据见目标基线 §6；G01-01、G01-02、G03-01、G04-01、G09-01 已完成，G01-03、G03-02、G04-02、G09-02 为 READY。该表不改变下方 Stage 0–4 的既有状态与 Gate。

### Stage 0 — RT-004 收口与平台基线（已完成核心交付）

**目标：** 建立 Runtime Scene 的生产契约，并将其纳入主线。

- RT-004 已于 2026-12-23 合并至 master，merge commit `2da814a8f1d2ddaa94f515be8575e747bf6e8d5d`。
- CI Run `51273879214` 成功。
- Python/TypeScript parity、Schema、fixtures 和 v1 回归进入 master。
- 这只代表契约生产化完成，不代表 Viewer Runtime、对象编辑或持久化已经完成。

**出口：** RT-004 合并与 CI 完成。状态：DONE。

### Stage 1 — Vertical Slice 001 定义与预检（DONE — Gate PASSED，2026-12-23）

**选定场景：** ETH3D `delivery_area` 室内多视图重建审查。用户此前已授权该子集用于非商业研究。场景、权利、基线、接口和验收详见 [VERTICAL-SLICE-001.md](VERTICAL-SLICE-001.md)；代码盘点详见 [VS1-04-CAPABILITY-INVENTORY.md](VS1-04-CAPABILITY-INVENTORY.md)。

- 输入：44 张 6208×4135 undistorted DSLR 图像、官方标定/位姿、scan1/scan2 和 scan_alignment.mlp。
- 许可：CC BY-NC-SA 4.0；仅非商业实验/研究；commercial_use_authorized=false。
- 基线：COLMAP 3.13 independent SfM 44/44 注册、15,773 稀疏点；对齐 mean 3.877 mm / median 3.522 mm；Independent Dense 2400 px fused cloud 3,368,012 点，F1@5cm 0.824972。
- 已有 E2E：2026-12-17 Scene Package Runner + Viewer 真实 package 运行成功；资产 hash 校验、点云/GLB preview、Quality Reports 和相机交互通过。
- 已知限制：R-001 用户视觉验收仍 PARTIAL；原始 Poisson PLY Mesh 不受 Viewer v1 渲染；真实 package 和原始数据在用户工作站仓库外。
- Gate：**PASS**，只授权本文件定义的研究型只读场景审查切片；不代表视觉质量 PASS、商业许可 PASS 或平台最终架构冻结。

### Stage 2 — Vertical Slice 001 实现（DONE — Gate PASSED，2026-12-31）

**目标：** 将 RT-004 的生产 Runtime Scene v0.1 契约接入已有 Scene Package 与 Viewer，使真实 delivery_area package 能以版本化 Scene Graph 加载、应用 +Y-up 坐标和对象层级，并检查资产来源/质量。

代码实现：[PR #26](https://github.com/Vin535LFJ/Kynorbit/pull/26) **已合并**（merge commit `e5092631761f97d0008c3602ddd94ebab123d668`）；任务跟踪：[Issue #27 — VS2-001](https://github.com/Vin535LFJ/Kynorbit/issues/27)。

本阶段最小模块：
- Scene Package Spec 声明可选 `runtime_scene` 配置；Scene Package Builder 在同一次 package build 中生成并校验 `runtime-scene.json`；scale status 显式；保存 source manifest SHA-256；将源 +Z-up 转换为 Runtime +Y-up。旧 package 可用独立 CLI 生成。
- Viewer Runtime Scene adapter：校验 production schema 和 source hash；实例化对象父子关系、TRS、visibility；同一 Asset 的多 Object 实例互相独立。
- Viewer 保持 Scene Manifest v1 fallback；旧 package 不因缺少 Runtime Scene 而无法打开。
- PR #26 已合并；CI Run [51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) SUCCESS，包含 Chromium synthetic browser E2E。真实 package 本机 browser check 已于 2026-12-25 通过（fused point cloud、GLB preview、质量/来源、console errors、交互、cold load 和 FPS 证据见 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md)）。PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 已合并为 `eab52bb`（XYZ 三态轴、图层透明度/颜色与独立 Reset）；VS2-04 人工审查经 2026-12-27 PARTIAL 记录后，由项目负责人于 **2026-12-31** 完成合并后复验并正式记录通过。

**明确不做：** 语义分割、任意对象编辑、undo/redo、Save/Load、通用 Studio、直接 Poisson PLY Mesh renderer、商业演示。只有真实用户任务证明需要对象级编辑，才另立 RT-005 Lite。

**Stage 2 Gate：** 新 Runtime Scene 在真实 delivery_area package 上成功加载；来源/资产 hash、坐标/尺度、Quality Report、运行日志、性能和人工验收证据齐全。CI PASS、PR merge 不等于 Stage 2 Gate 通过。**当前状态（2026-12-31）：PASS（机器字段 `PASSED`）。** 真实 `delivery_area` Runtime Scene 已在 Viewer 成功加载，上述来源/hash/坐标/尺度/质量报告/日志/性能与负向路径证据齐全（VS2-03 DONE）；VS2-04 人工审查经合并后复验于 2026-12-31 由负责人确认效果符合要求并记录 **ACCEPTED**（第 1、2、3、6、7 项 PASS；第 4、5 项已知点云/Mesh 质量限制正式接受并保留 PARTIAL），审查任务 **VS2-04 = DONE**。该 PASS 仅覆盖 VS001 非商业研究型只读场景审查切片，**不代表** R-001 视觉质量 PASS（R-001 仍 PARTIAL）、第 4、5 项质量改判 PASS 或商业许可；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 OPEN（关闭须负责人单独明确授权）。Stage 2 状态为 **DONE**。

### Stage 3 — Reconstruction Capability Validation

**目标：** 确定 Kynorbit 应长期支持的重建能力组合。

- 在同一场景和统一协议下比较 COLMAP、DA3、VGGT。
- 明确相机内外参、坐标手性、up axis、尺度、单位和对齐方式；不得把相对深度直接宣称为米制尺度。
- 复用 R-001 evaluator，但区分点云、Mesh、Gaussian 和渲染质量指标。
- R-003 使用新 Dev run 测试标准 densification/pruning；不得重用已消耗 held-out 数据形成新结论。
- 核验具体 checkpoint、权重许可、商用限制、VRAM、耗时和硬件环境。
- 2027-01-01 预检补充：VGGT-Omega 416-Reproduction 作为 manual gate 放行后的条件式首要研究候选，VGGT-1B 保留为非商业 fallback；先做目标机 1–2 帧 smoke，再决定 6 帧窗口。两者均未下载、未运行。

**Stage 3 Gate：** 对照实验可复现，能解释优劣和适用边界；至少有一条路线在目标场景中优于或明确补足平凡基线。

### Stage 4 — Platform Capability Expansion

按真实场景需求逐步扩展：
- Multi-Representation：PLY/Gaussian/NeRF 原生 Renderer 与能力声明。
- Dynamic World：Rig、Motion、时间一致性和动态场景。
- Procedural / Parametric Creation：Blender/bpy 与结构化资产。
- Agentic Build-Run-Check-Repair：受限工具、可审计计划、验证和回滚。

每个新增能力都必须配一个使用该能力的真实场景；未被场景使用的模块留在研究/Spike，不进入主干产品路线。

## 4. Qoder 外部复核建议的采纳矩阵

| 建议 | 决定 | 执行方式 |
|---|---|---|
| 垂直切片与真实用户验证 | ACCEPT | Stage 1/2；用户反馈与技术验收分开 |
| DA3/VGGT/COLMAP 对照 | ACCEPT WITH PROTOCOL | 统一相机、坐标、尺度、指标和许可 |
| R-003 标准 densification 重跑 | ACCEPT | 新 Dev run；保护已消耗 held-out |
| G-001 源视频权利风险 | ACCEPT / HIGH PRIORITY | 公开分发/继续使用前先确认权利；权利不清时隔离或替换素材 |
| 选定 LICENSE | ACCEPT AS DECISION TASK | 先明确代码/文档/数据/权重/输出的权利边界；不擅自选择许可证 |
| 1.3GB 跟踪文件治理 | ACCEPT | 盘点大文件、区分源码/fixture/实验产物；制定 LFS 或仓库外 manifest 迁移方案，不破坏 Git 历史 |
| 外部技术核验任务化 | ACCEPT | 一手来源、模型/版本、许可证、显存、用途、截止日期和决策结果 |
| Issue #3/#4 状态收敛 | ACCEPT | 对照实际验收证据更新；不自动关闭未确认事项 |
| 合并/归档四个 Web Apps | MODIFY | 先盘点职责、调用者和独立价值；无真实用户价值再归档，不盲目合并 |
| 冻结 RT-005+ 直到 3 个场景 | MODIFY | RT-005 Lite 可由首个切片驱动；通用扩展等待多场景证据 |
| 删除死分支 | ACCEPT | 只删除确认已被取代、无独有提交/未合并工作且 PR 已关闭的分支 |
| 停止所有 ADR/治理 | REJECT AS WRITTEN | 架构边界变化仍需 ADR；普通实现不新增 ADR/DEC；避免重复状态文档 |
| 纯文档提交必须低于 10% | MODIFY | 不设机械比例；架构/需求先于代码，之后以必要状态更新为主 |
| 把 30+ 规划文档压成两页 | MODIFY | 不批量删除；指定本路线图为阶段入口，保留 ADR、研究、实验和证据的权威历史 |

## 5. 近期执行队列

P0（Stage 2 / VS001 — 已于 2026-12-31 完成）：
1. **DONE：** Runtime Scene builder / Viewer adapter 已合并（PR #26），CI 与 Chromium synthetic browser E2E 通过。
2. **DONE（2026-12-25）：** 已使用 `g3-r001-independent-2400.spec.json` 在本机重新构建 delivery_area Scene Package（`D:/KynorbitScenes/vs001-delivery-area-runtime`，仓库外）；Spec 的 `runtime_scene` 配置自动生成 `runtime-scene.json`（v0001、3 对象、`METRIC_VERIFIED`，依据 ETH3D 官方 scan alignment 和米制坐标链路），package validation 与 source/asset hash 全部通过。
3. **DONE（2026-12-25）：** 已在本机 Chrome 执行 `viewer/scripts/browser-check.mjs --real-package ... --scale-status METRIC_VERIFIED`；Runtime Scene 状态、资产哈希、+Y 坐标与 scale、0 console errors、cold load（951 ms）、FPS（21.64，headless Intel UHD）、JS heap 内存与截图均保存于 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md)，另有 5 个负向错误包证据。
4. **DONE（2026-12-31 合并后复验完成）：** VS2-04 曾于 2026-12-27 记录为 PARTIAL（该历史记录原样保留在 [`HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json) 的 `previous_decision_2026_12_27`）。PR #41 合并为 `eab52bb` 补齐 XYZ 三态轴、逐层透明度/颜色与独立 Reset 后，负责人于 2026-12-31 完成合并后目视复验并原话确认“效果目前都符合要求，都按照你的建议推进吧”：第 1、2、3、6、7 项 **PASS**；第 4、5 项点云/Mesh 已知限制正式接受并保留 **PARTIAL**；整体决定 **PASS**，VS2-04 记录为 `ACCEPTED`、任务状态 `DONE`，**Stage 2 Gate = PASS（`PASSED`）**。R-001 维持既有 PARTIAL；VS2-05 保持 `DEFERRED`。
5. **Issue 与边界：** Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**——Stage 2 Gate 通过不自动关闭 Issue，关闭须获得项目负责人的单独明确授权。点云 F1@5cm（0.824972）只属于 fused point cloud，绝不作为 Mesh 指标；ETH3D `CC BY-NC-SA 4.0` 仅限非商业研究。

**当前状态更新（2026-12-31）：** Stage 0、Stage 1、Stage 2 均为 **DONE**，Stage 1 Gate 与 Stage 2 Gate 均已 **PASS**。VS2-01/02/03/04 任务均为 **DONE**；VS2-04 人工记录为 **ACCEPTED**（第 4、5 项已知质量限制保留 **PARTIAL**，R-001 保持 **PARTIAL**）。VS2-05 保持 **DEFERRED**，VS2-06 保持 **DEFERRED**。本阶段结论 PR [#43](https://github.com/Vin535LFJ/Kynorbit/pull/43) 已由项目负责人明确授权合并入 `master`（merge commit `4ed3c80`），master CI（run `52972241783`）与线上 Pages 部署（run `52972241678`）均 SUCCESS 并已实测刷新。

**下一阶段计划（Phase 6 / Stage 3 — 状态 PLANNED，须负责人明确授权开工后才启动）：**
1. **最小启动包（先方案后重跑）：** 先编写 Stage 3 最小启动方案，提交负责人审批，不直接启动 GPU 重型实验。方案包括：
   - **统一协议对照设计：** 在明确的 Dev 场景子集上按统一相机/坐标/手性/up axis/尺度对齐与 evaluator 协议比较 COLMAP（现有基线）、DA3、VGGT（CROSS-01）；不触碰已消耗的 facade held-out。
   - **权重与资源预检：** 逐一核实 DA3/VGGT 精确 checkpoint、模型与权重许可、商用限制、VRAM 占用（本机 RTX 4060 Laptop 8GB）与预计耗时，形成可证伪的预检表。
   - **R-003 新 Dev run 协议（CROSS-02）：** 使用全新 Dev run 验证标准 densification/pruning，严格隔离 train/val/test，不复用已消耗 held-out 形成新结论。
2. **优先保证 VS001 闭环与后续真实场景衔接：** VS001 审查链路已闭环；后续是否扩展 Scene Package 可复用性、多表示或对象级能力，由下一阶段真实场景任务驱动，不预先开发通用 Studio 或编辑器。
3. **VS2-05 与编辑器不自动启动：** 负责人已确认派生 GLB 预览满足当前审查任务，VS2-05 保持 `DEFERRED`；RT-005 Lite 仅在出现明确对象级选择/编辑/保存用户任务时另行定义。

P1（仅由 VS001 反馈驱动）：
1. 若 GLB preview 无法满足审查任务，再实现 Poisson PLY Mesh 原生渲染。
2. 若真实用户任务需要对象级语义选择/编辑，再单独定义 RT-005 Lite 和 Object ID / Save-Load 验收。
3. 需要商业验证时，先选取有商业使用权的自采或明确授权数据，不能复用 ETH3D delivery_area 商业用途。

P2（并行但受控）：
1. DA3/VGGT/COLMAP 受控比较。
2. R-003 新 Dev run。
3. License 与数据/权重/输出权利清单。
4. 大文件治理计划与外部技术核验。

P3（暂缓）：
- 非切片必需的 RT-006～RT-009 通用功能扩展。
- 全量 Gaussian/NeRF 编辑、完整 Studio、微服务、C++ Core。
- 没有用户任务或可证伪假设支撑的模型探索。

## 6. 阶段交付模板（所有阶段必填）

- **Outcome：** 用户/系统最终能完成什么任务？
- **Scenario：** 使用哪一个真实场景、输入数据和运行环境？
- **Capability：** 本阶段新增哪项技术能力？
- **Module：** 哪个模块负责，输入/输出/边界是什么？
- **Architecture:** 依赖哪些层、接口、契约和 ADR？
- **Acceptance:** 可判定的成功/失败条件。
- **Tests:** 单元、集成、浏览器、真实数据、性能和负向测试。
- **Evidence:** Commit、配置、数据/资产 hash、日志、报告、截图/视频。
- **License:** code、weights、dataset、assets、outputs 的使用/分发限制。
- **Risks / Rollback:** 失败影响和回退方式。
- **Human Acceptance:** 谁验收、结果是什么；未验收不得标 ACCEPTED。

## 7. 变更控制

- 本路线图定义优先级，不自动批准付费服务、云算力、数据下载、许可证选择、商业用途或人工验收。
- 修改已接受 ADR、held-out split、实验身份、权威基线或公开数据权利，仍按既有审批规则。
- 新技术先做可证伪 Spike；未证明价值前不进入核心架构。
- 每阶段复盘实际耗时、返工、用户反馈、质量和可复现性，允许调整下一阶段，不允许无记录地改变验收标准。
