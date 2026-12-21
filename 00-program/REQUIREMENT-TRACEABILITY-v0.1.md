# Kynorbit 需求追踪矩阵 v0.1

- **状态：PROPOSED**
- **日期：2026-12-21**
- **用途：** 建立 Product Goal → Capability → Requirement → ADR → Task → Test → Evidence → Acceptance 的可追踪链。
- **不替代：** `REFERENCE-BASELINE-v1.2.md`、`IMPLEMENTATION-BACKLOG`、`EXECUTION-TRACKER`、实验注册表、Dataset Registry 或人工验收记录。

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| IMPLEMENTED | 代码/文档已存在；不代表运行或质量通过 |
| VERIFIED | 有可复核的自动化/人工证据 |
| PARTIAL | 部分条件满足，缺口明确 |
| BLOCKED | 技术/资源/依赖阻塞 |
| BLOCKED_LICENSE | 权利或许可未通过 |
| PROPOSED | 仅为设计提案 |
| NOT_STARTED | 尚未开始 |
| WAITING_USER | 等待用户人工判断或决定 |

需求状态不得仅凭任务标题或代码存在推断；必须引用具体 commit、测试结果或证据文件。

## 2. 需求矩阵

| Requirement | 能力 | 需求摘要 | 现有锚点/任务 | 验证方式 | 当前判断（本提案快照） |
|---|---|---|---|---|---|
| REQ-INPUT-001 | 横切 | 输入数据必须有来源、版本、hash、许可和格式元数据 | Dataset Registry、BM-001/002/003 | Registry Schema、hash/preflight | IMPLEMENTED；各数据集权利状态独立 |
| REQ-INPUT-002 | 横切 | 训练/dev/validation/held-out 按场景/序列隔离 | ADR-0009、BM-005、G-001 M3-T0、R-003 | Split manifest + leakage audit；训练归一化、初始化和 checkpoint selection 与 held-out 隔离 | IMPLEMENTED + CI VERIFIED：PR #16 train-only normalization、train-only COLMAP tracks、held-out pixels checkpoint freeze 后加载；R-003 历史 v1 结果不代表修复后 GPU run，TR-003 仍 PARTIAL |
| REQ-RUN-001 | 横切 | 每次运行记录代码、工具、参数、环境、输入输出哈希 | Run Manifest、PD-005、PD-006 | 重跑与 manifest 校验 | IMPLEMENTED；按具体 run 核验 |
| REQ-RUN-002 | 横切 | Runner 失败不得伪装成功；缺失完整性证据必须 fail-closed | Resolver、Integrity Report | 缺失/损坏/超时负向测试 | VERIFIED（code + CI）：声明报告缺失、无效 JSON、symlink escape 均 fail-closed；未声明报告的旧 manifest 兼容行为保留 |
| REQ-SCENE-001 | 横切 | Scene/Asset/Run/Quality 使用版本化 JSON 契约 | ADR-0012、schemas/ | Schema fixtures、golden tests | IMPLEMENTED v1 |
| REQ-SCENE-002 | 横切 | 真实观测/估计/假设/生成内容 provenance 可区分 | ADR-0014、C-001/G-001 | provenance audit | IMPLEMENTED 部分管线；需持续核查 |
| REQ-COORD-001 | 横切 | 坐标、单位、相机方向、像素中心有显式契约 | ADR-0012、coordinate golden | 正反转换 golden tests | IMPLEMENTED v1；跨管线覆盖待评 |
| REQ-QUALITY-001 | 横切 | 指标必须绑定表示、方法、数据划分和参考真值 | quality-report.schema.json、ADR-0009 | Schema + report audit | IMPLEMENTED v1；扩展需求另提案 |
| REQ-QUALITY-002 | 横切 | Mesh 与 Point Cloud/Gaussian 的质量不可混用 | R-001、R-003、Quality Schema | representation mismatch invalid fixtures | IMPLEMENTED v1 |
| REQ-VIEW-001 | E | Viewer 能加载并查看真实 Scene Package/资产 | PD-004、G3 Technical Readiness、Viewer | Browser smoke、asset load | IMPLEMENTED；不同表示覆盖有限 |
| REQ-VIEW-002 | E | Viewer 展示来源、质量和限制 | PD-004、console、Quality Report | Browser assertions + manual review | PARTIAL；按当前 Viewer 证据核查 |
| REQ-EDIT-001 | A/E | 对象独立选择、编辑、保存、重载 | C-001 Pilot、G-001 M4-A | object-level edit tests + geometry normal/winding tests | PARTIAL：generator 0.1.1 的 Z-face normals 已修复并通过 CI；历史 v0.1.0 pilot GLB 未覆盖，C-001 pilot 视觉/交互验收仍 REJECTED，需独立重生成并重评 |
| REQ-R3D-001 | B | 传统 SfM/MVS 多场景可复现并按模式分别报告 | R-001、TR-005、BM-003 | 官方 evaluator + per-scene report | PARTIAL/按场景记录 |
| REQ-GS-001 | B/E | Gaussian 训练/渲染有合理 densification、held-out 和资源对照 | R-003/TR-003 | PSNR/SSIM/LPIPS/FPS/VRAM | PARTIAL；当前固定高斯结果只是基线 |
| REQ-DYN-001 | C | 人体/对象运动表示含时间、骨架/轨迹和连续性 | H-001、G-001 M3 | pose/track temporal metrics | NOT_STARTED 或按各实验最新证据更新 |
| REQ-DYN-002 | E | 动态场景真实 3D runtime 与 2D compositor 区分 | G-001 M4-A | Three.js/WebGL2 3D interaction tests | PARTIAL；M4-A 明确为 2D compositor |
| REQ-LICENSE-001 | 横切 | code/weights/data/output/commercial/redistribution 分别审查 | ADR-0010、Dataset Registry | license gate audit | IMPLEMENTED 治理规则；若具体条款不清则 BLOCKED_LICENSE |
| REQ-PERF-001 | 横切 | 每次重型运行记录峰值显存/内存/时间/磁盘 | R-003、Runner manifests | resource telemetry | PARTIAL |
| REQ-REUSE-001 | 横切 | 只有真实复用和稳定契约后才抽取公共核心 | ADR-0005～0007 | 两条管线复用证据 + profiling | DEFERRED（符合现行基线） |

## 3. 已知执行映射

以下是映射锚点，不是对任务当前状态的重新判定：

- KF / BM：数据、基准和输入完整性。
- TR：专业管线和技术路线验证。
- PD：Manifest、Scene Package、Viewer、Runner 和端到端纵切片。
- C-001 / G-001：程序化创建、对象级编辑、动态状态和 Runtime。
- H-001 / D-001：动态人物、多传感器动态场景。
- ADR：稳定决策与不可静默改变的约束。
- Human Acceptance Packet / HUMAN-ACCEPTANCE.json：人工验收唯一记录入口。

## 4. 每项需求必须维护的证据字段

后续纳入自动化需求台账时，每项至少包含：

- `requirement_id`
- `capability_id`（A/B/C/D/E/CROSS）
- `statement`
- `priority`（MUST/SHOULD/COULD）
- `status`
- `source_baseline` / `adr_refs`
- `implementation_refs`（路径、commit）
- `test_refs`（命令、CI workflow/run）
- `evidence_refs`（manifest、报告、截图、日志）
- `acceptance_owner` / `human_acceptance`
- `known_gaps` / `last_verified_at`

## 5. 维护规则

1. 不复制已有任务成为新任务；在现有 Task ID 上建立映射。
2. 新需求先写 requirement，再决定是现有任务扩展还是新增任务。
3. 任务 DONE 只代表该任务定义的完成条件满足，不自动代表产品能力整体通过。
4. 修改质量阈值必须有 ADR/用户决定，并在评价前冻结。
5. 所有历史状态保留时间与证据来源；禁止把 WAITING_USER 或 REJECTED 自动改为 ACCEPTED。
6. 本表为初始人工映射，必须在 Phase A 对照当前分支 HEAD 逐项校验后才能标记 VERIFIED。
