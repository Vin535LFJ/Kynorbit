# Kynorbit 活动 Backlog

- 状态：当前唯一可执行任务入口
- 战略依据：[PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)
- 阶段依据：[DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)
- 场景与接口依据：[VERTICAL-SLICE-001.md](VERTICAL-SLICE-001.md)
- 能力盘点：[VS1-04-CAPABILITY-INVENTORY.md](VS1-04-CAPABILITY-INVENTORY.md)
- 流程依据：[DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)

## 状态定义

- READY：范围、输入、依赖、权限和验收明确，可开工。
- IN_PROGRESS：已有执行者和实际工作记录（包括活动 PR）。
- WAITING_USER：需要项目负责人在本机运行、提供人工验收或作出决定。
- PARTIAL：人工验收或任务结果部分通过、带明确保留与已知限制；不得视为 PASS 或 DONE。
- BLOCKED：有明确技术、资源、许可或依赖阻塞。
- DEFERRED：有意延后，不得作为当前任务领取。
- DONE：任务定义的出口证据齐全；不自动代表整体产品验收。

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

## Stage 2 — 实现 Vertical Slice 001

**进度：** VS2-01/VS2-02 已随 PR #26 合并；VS2-03 已于 2026-12-25 在本机工作站完成真实 package 重建与浏览器 E2E（见 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md)）。VS2-04 人工视觉审查已于 2026-12-27 由项目负责人记录为 **PARTIAL**（第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL；R-001 维持既有 PARTIAL；见 [`HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json)）。PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 已合并为 `eab52bb`，把第 2、6 项对应的 Viewer XYZ 三态轴、逐层透明度/颜色与独立 Reset 带入 master；[合并前复验证据包](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md) 与自动 E2E 均保留。负责人仍需在最新 master 上复验第 2、6、7 项并单独决定第 4、5 项限制。Stage 2 Gate 仍未通过；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 保持 OPEN。

**当前范围：** Runtime Scene v0.1 生成、Viewer 只读接入与 PR #41 显示修复均已进入 master；真实 package 技术运行已通过，VS2-04 人工验收已记录 PARTIAL，等待负责人基于合并后的 Viewer 复验第 2、6、7 项并决定第 4、5 项限制（Stage 2 Gate 未通过，Issue #27 OPEN）。暂不开发通用编辑器、语义物体编辑或 Save/Load。

| ID | 任务 | 状态 | 依赖 | 完成标准 |
|---|---|---|---|---|
| VS2-01 | Runtime Scene Document builder | DONE — PR #26 已合并，CI PASS | Stage 1 Gate | Scene Package Spec 显式声明 runtime_scene；Scene Package Builder 同次生成/验证 runtime-scene.json；显式 scale status；精确 source hash；+Z→+Y 转换；Python tests |
| VS2-02 | Viewer Runtime Scene adapter | DONE — PR #26 已合并，CI + synthetic Chromium E2E PASS | VS2-01 | 校验 Schema/source hash；应用对象层级、TRS、visible；多实例隔离；旧 Scene Manifest fallback |
| VS2-03 | 在真实 delivery_area package 上生成 Runtime Scene 并执行浏览器 E2E | DONE（2026-12-25 本机运行；[证据](../viewer/evidence/vs001-runtime-scene/README.md)） | VS2-01, VS2-02 | 本机真实 package 加载 fused PLY + GLB preview；质量报告、hash、source/scale 正确；无 console errors；记录 cold load/FPS |
| VS2-04 | 真实场景人工视觉审查 | PARTIAL（2026-12-27 项目负责人结论；[HUMAN-ACCEPTANCE.json](../09-dashboard/HUMAN-ACCEPTANCE.json)；Issue #27 保持 OPEN） | VS2-03 | 项目负责人已记录七项判断：1、3 PASS；2、4、5、6、7 PARTIAL；R-001 维持 PARTIAL。PR #41 已合并为 `eab52bb`，补齐第 2、6 项对应的 XYZ 三态轴、逐层透明度/颜色与独立 Reset；自动验证和合并前证据包不替代人工复验。负责人仍需基于合并后的 Viewer 决定第 2、6、7 项及第 4、5 项限制；Stage 2 Gate 仍未通过 |
| VS2-05 | 原始 Poisson PLY Mesh 原生渲染 | DEFERRED | VS2-03 用户反馈 | 只有 GLB preview 无法满足审查任务时再立独立任务；是否启动本项须在负责人完成 PR #41 合并后复验并明确判断后另行决定 |
| VS2-06 | 语义对象选择/编辑/保存 | DEFERRED | 新的明确用户任务与对象身份证据 | 当前数据没有语义分割/对象级验收需求，不启动通用 RT-005 编辑器 |

**Stage 2 Gate：** 真实 package 使用新 Runtime Scene 在 Viewer 端到端运行成功；source/asset hash、坐标/尺度、质量报告、运行日志、性能和失败路径证据齐全；人工视觉验收单独记录。CI PASS 或 PR merge 不能代替真实数据运行和人工验收。**当前状态（2026-12-28）：PR #41 已合并为 `eab52bb`，合并后的 Viewer 已具备第 2、6 项复验技术条件；VS2-04 仍为 PARTIAL，等待负责人合并后复验第 2、6、7 项并决定第 4、5 项限制。Stage 2 Gate 仍为 NOT_PASSED，Stage 2 保持 IN_PROGRESS，Issue #27 保持 OPEN。**

## 横向受控任务（不得挤占当前切片）

| ID | 任务 | 当前规则 |
|---|---|---|
| CROSS-01 | DA3 / VGGT / COLMAP 比较 | 统一相机/坐标/尺度/split；核实精确模型、权重许可、VRAM 和性能；不阻塞已有基线 |
| CROSS-02 | R-003 标准 densification | 使用新的 Dev run；不复用已消耗 held-out；训练/验证/测试隔离 |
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
