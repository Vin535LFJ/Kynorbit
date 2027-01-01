# Kynorbit 活动 Backlog

- 状态：当前唯一可执行任务入口
- 战略依据：[PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)
- 总体目标与第一阶段任务依据：[GOAL-BASELINE-v1.0.md](GOAL-BASELINE-v1.0.md)、[goal-baseline.json](goal-baseline.json)
- 阶段依据：[DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)
- 场景与接口依据：[VERTICAL-SLICE-001.md](VERTICAL-SLICE-001.md)
- 能力盘点：[VS1-04-CAPABILITY-INVENTORY.md](VS1-04-CAPABILITY-INVENTORY.md)
- 流程依据：[DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)

## 状态定义

- READY：范围、输入、依赖、权限和验收明确，可开工。
- IN_PROGRESS：已有执行者和实际工作记录（包括活动 PR）。
- WAITING_USER：需要项目负责人在本机运行、提供人工验收或作出决定。
- PARTIAL：人工验收或任务结果部分通过、带明确保留与已知限制；不得视为 PASS 或 DONE。任务标为 `DONE` 表示该任务的流程出口已达成，不等同于被审查产物的每项质量指标都 PASS（例如 VS2-04 审查任务已完成，而第 4、5 项点云/Mesh 质量限制仍保留 PARTIAL）。
- BLOCKED：有明确技术、资源、许可或依赖阻塞。
- DEFERRED：有意延后，不得作为当前任务领取。
- DONE：任务定义的出口证据齐全；不自动代表整体产品验收。

## G01–G12 总体目标第一阶段

总体阶段与现有 Stage 0–4 分开管理。当前总体阶段为 IN_PROGRESS，Gate 为 NOT_PASSED；第一阶段完整任务字段与验收标准见 [GOAL-BASELINE-v1.0.md](GOAL-BASELINE-v1.0.md) §6 和 [goal-baseline.json](goal-baseline.json)。

| ID | 优先级 | 状态 | 任务 | 依赖 |
|---|---|---|---|---|
| G01-01 | P0 | DONE | 修复门户当前状态矛盾并加入防回退校验 | 无 |
| G01-02 | P0 | DONE | 发布 12 项目标矩阵、依赖拓扑与技术标杆基线 | G01-01 |
| G03-01 | P0 | DONE | 建立项目工作空间关系模型与 VS001 可追溯实例 | 无 |
| G03-02 | P1 | READY | 将 Artifact/Run 纳入可查询的关系索引 | G03-01 |
| G04-01 | P1 | DONE | 机器化空间契约已支持/缺失清单 | 无 |
| G04-02 | P1 | READY | 设计地理坐标与多路线 Asset Coordinate Adapter 契约 | G04-01 |
| G09-01 | P0 | DONE | 发布机器可读统一评估协议 v1.0 | G04-01 |
| G09-02 | P1 | READY | 实现只读 Evaluator Registry 与统一结果校验 | G09-01 |
| G01-03 | P1 | READY | 补齐门户可访问性与性能自动化预算 | G01-02 |

`DONE` 表示任务出口证据齐全，不自动代表对应 G 目标或总体阶段 Gate 通过。当前优先顺序为 G01-03、G03-02、G09-02；G04-02 等待首个真实地理坐标或新格式任务证明必要性。

## Stage 1 — Vertical Slice 001 定义与预检

**状态：DONE — Stage 1 Gate 于 2026-12-23 通过。** Gate 仅覆盖 ETH3D delivery_area 非商业研究型、只读场景审查切片；R-001 视觉验收仍为 PARTIAL。

| ID | 任务 | 状态 | 依赖 | 完成证据 |
|---|---|---|---|---|
| VS1-01 | 选定真实场景与输入素材 | DONE | 无 | ETH3D delivery_area；44 张 DSLR 图像、官方标定/位姿、scan1/scan2 参考；用户既有数据授权覆盖该子集 |
| VS1-02 | 定义用户任务和产品结果 | DONE | VS1-01 | 审查者浏览点云与 GLB 预览，查看来源、坐标/尺度、哈希和质量证据 |
| VS1-03 | 完成素材与依赖许可审查 | DONE（范围受限） | VS1-01 | 官方 ETH3D CC BY-NC-SA 4.0；用户确认非商业研究；商业用途未授权 |
| VS1-04 | 盘点端到端代码、Viewer、Runner、Scene Package 和测试 | DONE | 可与 VS1-01 并行 | [VS1-04 能力盘点](VS1-04-CAPABILITY-INVENTORY.md)，含源码入口、测试范围和 CI 证据 |
| VS1-05 | 确定重建基线与评估协议 | DONE | VS1-01, VS1-03, VS1-04 | COLMAP 3.13 Independent SfM-Dense 2400 px 已真实运行；官方 fused point cloud F1@5cm 0.824972；Mesh 与点云分开评价 |
| VS1-06 | 完成场景系统/模块设计和接口冻结 | DONE | VS1-02 至 VS1-05 | [VS001 场景、数据流、契约和验收定义](VERTICAL-SLICE-001.md) |
| VS1-07 | Stage 1 设计 Gate 评审 | DONE — PASS | VS1-06 | Gate 决议见 VERTICAL-SLICE-001.md §9；不改变 R-001 PARTIAL 人工验收 |

## Stage 2 — 实现 Vertical Slice 001（DONE — Stage 2 Gate PASSED，2026-12-31）

**进度：** VS2-01/VS2-02 已随 PR #26 合并；VS2-03 已于 2026-12-25 在本机工作站完成真实 package 重建与浏览器 E2E（见 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md)）。VS2-04 人工视觉审查先由项目负责人于 2026-12-27 记录为 PARTIAL（历史结论保留在 [`HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json) 的 `previous_decision_2026_12_27`）；PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 合并为 `eab52bb`、PR [#42](https://github.com/Vin535LFJ/Kynorbit/pull/42) 合并为 `a16f0d9` 后，负责人于 **2026-12-31** 基于合并后的 Viewer 完成复验并确认“效果目前都符合要求，都按照你的建议推进吧”：第 1、2、3、6、7 项 **PASS**，第 4、5 项已知点云/Mesh 限制正式接受并保留 **PARTIAL**，整体决定 **PASS**，**Stage 2 Gate = PASS（机器字段 `PASSED`）**，审查任务 **VS2-04 = DONE**。

**当前范围：** Runtime Scene v0.1 生成、Viewer 只读接入与 PR #41 显示修复均已进入 master；真实 package 技术运行与 VS2-04 人工审查均已完成，Stage 2 Gate 已通过。第 4、5 项点云/Mesh 质量限制经负责人正式接受后保留 PARTIAL，R-001 维持既有 PARTIAL；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 OPEN（关闭须负责人单独授权）。暂不开发通用编辑器、语义物体编辑、Save/Load，也不自动启动 VS2-05 或 Stage 3 重型实验。

| ID | 任务 | 状态 | 依赖 | 完成标准 |
|---|---|---|---|---|
| VS2-01 | Runtime Scene Document builder | DONE — PR #26 已合并，CI PASS | Stage 1 Gate | Scene Package Spec 显式声明 runtime_scene；Scene Package Builder 同次生成/验证 runtime-scene.json；显式 scale status；精确 source hash；+Z→+Y 转换；Python tests |
| VS2-02 | Viewer Runtime Scene adapter | DONE — PR #26 已合并，CI + synthetic Chromium E2E PASS | VS2-01 | 校验 Schema/source hash；应用对象层级、TRS、visible；多实例隔离；旧 Scene Manifest fallback |
| VS2-03 | 在真实 delivery_area package 上生成 Runtime Scene 并执行浏览器 E2E | DONE（2026-12-25 本机运行；[证据](../viewer/evidence/vs001-runtime-scene/README.md)） | VS2-01, VS2-02 | 本机真实 package 加载 fused PLY + GLB preview；质量报告、hash、source/scale 正确；无 console errors；记录 cold load/FPS |
| VS2-04 | 真实场景人工视觉审查 | DONE（2026-12-31 负责人合并后复验完成并记录 `ACCEPTED`；[HUMAN-ACCEPTANCE.json](../09-dashboard/HUMAN-ACCEPTANCE.json)；Issue #27 保持 OPEN） | VS2-03 | 已完成人工审查并明确处置全部限制：第 1、2、3、6、7 项 PASS；第 4、5 项点云/Mesh 已知质量限制由负责人正式接受并保留 PARTIAL（接受限制不等于质量 PASS）；整体决定 PASS，Stage 2 Gate = PASS（`PASSED`）；R-001 维持 PARTIAL；VS2-05 保持 DEFERRED |
| VS2-05 | 原始 Poisson PLY Mesh 原生渲染 | DEFERRED | VS2-03 / VS2-04 用户反馈 | 负责人已于 2026-12-31 确认当前派生 GLB 预览满足本切片只读审查任务，并正式接受原始 Poisson 不原生渲染的限制；只有后续真实任务证明 GLB 预览不足时，才另行立项评估 |
| VS2-06 | 语义对象选择/编辑/保存 | DEFERRED | 新的明确用户任务与对象身份证据 | 当前数据没有语义分割/对象级验收需求，不启动通用 RT-005 编辑器 |

**Stage 2 Gate：** 真实 package 使用新 Runtime Scene 在 Viewer 端到端运行成功；source/asset hash、坐标/尺度、质量报告、运行日志、性能和失败路径证据齐全；人工视觉验收单独记录。CI PASS 或 PR merge 不能代替真实数据运行和人工验收。**当前状态（2026-12-31）：PASS（机器字段 `PASSED`）。** 真实 `delivery_area` Runtime Scene 已在 Viewer 成功加载，来源/hash/坐标/尺度/Quality Report/运行日志/性能/负向路径与人工验收证据齐全（VS2-03 DONE；VS2-04 经合并后复验完成，第 1、2、3、6、7 项 PASS，第 4、5 项限制正式接受并保留 PARTIAL），Stage 2 状态为 **DONE**。该 PASS 仅覆盖 VS001 非商业研究型只读审查切片，不代表 R-001 视觉质量 PASS 或第 4、5 项质量改判 PASS；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 OPEN。

## 横向受控任务（不得挤占当前切片）

| ID | 任务 | 当前规则 |
|---|---|---|
| CROSS-01 | DA3 / VGGT / COLMAP 比较 | **预检完成、未获准执行（Stage 3 = PLANNED）：** 最小协议、版本/许可、8GB VRAM 预算与 `courtyard` Dev 输入核验见 [STAGE-3-MINIMUM-START-PLAN.md](../04-experiments/STAGE-3-MINIMUM-START-PLAN.md) 与 [stage3-preflight.json](../04-experiments/stage3-preflight.json)。VGGT-Omega 416-Reproduction 是 manual gate 放行后的条件式首要研究候选，VGGT-1B 为已审阅非商业 fallback；先做目标机 1–2 帧 smoke。未申请/下载权重、未启动 GPU。 |
| CROSS-02 | R-003 标准 densification | **方案完成、实现与执行未授权（见同一预检方案）：** 使用 `courtyard` 的新 Dev 拆分（拟 30 train / 4 validation / 4 evaluation-only，需先批准冻结），不复用 `delivery_area` 已消耗 held-out，`facade` 保持未下载/未接触；当前 `run_r003_3dgs.py` 尚无 densification/pruning，实现与 CPU/契约测试是执行前置门槛。 |
| CROSS-03 | G-001 媒体来源权利 | 保持 BLOCKED/限制状态，直到上游内容权利独立核实；不扩大公开或商业用途 |
| CROSS-04 | 代码/依赖/数据/模型/输出 License 决策 | 分类型清单和权利审查，不擅自选择统一许可证 |
| CROSS-05 | Git 大文件与实验产物治理 | 盘点源码、fixture、真实数据、生成产物和历史对象；另行制定迁移方案，不破坏历史 |
| CROSS-06 | Web Apps 职责评估 | 逐个核实调用者、独立价值与复用，再决定保留/归档/整合 |
| CROSS-07 | 项目 Registry / Issue 状态收敛 | 只按可查验的实现、许可和人工验收证据更新 |

## 明确延后

- RT-005 通用编辑功能只在用户任务需要对象级身份、选择、编辑和保存时另行拆分 Lite。
- RT-006 至 RT-009 不按旧任务顺序自动启动。
- 完整通用对象编辑器、Gaussian/NeRF 编辑、完整 Studio、微服务、C++ Core、通用 World Orchestrator 不属于 VS001。
- 没有用户任务或可证伪假设支撑的能力留在研究/Spike，不进入主干实施。

## 每个阶段必须交付

Outcome（用户任务）／Scenario（真实输入与环境）／Capability（新增技术能力）／Module（边界与接口）／Architecture（依赖和 ADR）／Acceptance（成功失败条件）／Tests（单元、集成、E2E、负向）／Evidence（commit、配置、哈希、日志、报告、截图）／License／Risks & Rollback／Human Acceptance。
