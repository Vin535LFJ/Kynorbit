# START HERE — Kynorbit

## 项目定位

Kynorbit 是 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

权威基线：[REFERENCE-BASELINE-v1.2.md](00-program/REFERENCE-BASELINE-v1.2.md)。

规划提案（v0.1，保留细节与实施计划；已确认的稳定原则已固化 ADR-0005～ADR-0011，未确认细节仍属 Proposal）：

- [Benchmark Suite 规划 v0.1](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)
- [总体架构与技术栈提案 v0.1](00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)
- [统一实施任务清单 v0.2：技术路线 + 五档数据 + 产品化](00-program/IMPLEMENTATION-BACKLOG-v0.2.md)（当前可执行任务基线）
- [Dataset 交付、存储与完整性规范](05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md)
- [五档 Benchmark 机器可读状态登记](05-datasets/BENCHMARK-TIER-REGISTRY.json)
- [开发计划 v0.1：G3 首个端到端 Vertical Slice 的初始设计](00-program/DEVELOPMENT-PLAN-v0.1.md)（历史设计细节；执行顺序以统一任务清单 v0.2 为准）

已固化 ADR（2026-12-17，详见 [07-decisions/ADR](07-decisions/ADR/)）：

- [ADR-0005 长期技术分工与 C++ 原生核心启动条件](07-decisions/ADR/ADR-0005-LANGUAGE-DIVISION-AND-NATIVE-CORE-GATE.md)
- [ADR-0006 第一阶段运行形态与跨语言接口边界](07-decisions/ADR/ADR-0006-RUNTIME-FORM-AND-INTERFACE-BOUNDARY.md)
- [ADR-0007 资产与场景表示格式策略](07-decisions/ADR/ADR-0007-ASSET-AND-REPRESENTATION-FORMATS.md)
- [ADR-0008 Benchmark Suite 分层、ETH3D B1 场景角色与最小数据包](07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)
- [ADR-0009 Benchmark 评估纪律与多场景统计](07-decisions/ADR/ADR-0009-BENCHMARK-EVALUATION-DISCIPLINE.md)
- [ADR-0010 研究/商业可用数据双轨制与商业数据预算](07-decisions/ADR/ADR-0010-RESEARCH-AND-COMMERCIAL-READY-DATA-TRACKS.md)
- [ADR-0011 C-001 Procedural Task Suite 前置条件与首轮 Pilot](07-decisions/ADR/ADR-0011-C001-PROCEDURAL-TASK-SUITE-PREREQUISITE.md)

待评审 ADR（PROPOSED）：

- [ADR-0012 最小 Manifest 契约与 Schema 版本化策略](07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)（DP0 已配套实现 4 个 JSON Schema、有效/无效 fixtures、golden tests 与校验器；等待评审后转 ACCEPTED）

DP0 / G3 技术准备入口：

- [G3 Technical Readiness Packet v0.1](02-architecture/G3-TECHNICAL-READINESS-PACKET-v0.1.md)（环境/真实资产核对、ADR-0012、Schema、真实 R-001 包登记、Viewer 技术验证与浏览器证据、B1.1 缺口、DP1–DP3 拆分）
- [Schemas 与 fixtures](schemas/README.md)
- [最小 Viewer 技术验证](viewer/README.md)（`viewer/`，非完整 G3 应用）

## 长期能力 A–E

- A · Create：从自然语言、参考图和参数创造可编辑三维资产/场景。
- B · Reconstruct：从多视角图像、视频、LiDAR 和点云恢复空间。
- C · Dynamic Human：恢复人体、骨骼、动作并驱动角色。
- D · AI Visual Generation：图像、视频、材质、修复和视觉内容生成。
- E · Experience：渲染、浏览、编辑和交互。

实验 ID 与能力域分开：D-001 是 KITTI-360 动态道路重建；G-001 是单视频/参考图到可编辑可玩场景。

## 仓库约定

- GitHub：<https://github.com/Vin535LFJ/Kynorbit>
- 默认分支：master。
- 当前采用 monorepo；kynorbit-lab/ 是自包含实验目录，不是独立远端仓库。
- 不因单个实验提前创建 kynorbit-core、kynorbit-studio 或专业仓库。
- 有权限访问本机仓库的 Agent 必须自行检查分支与工作树；只有远端权限时不得声称已检查用户电脑。

## Program Roadmap P0–P5

- P0 总控初始化：DONE。
- P1 实验基础设施：DONE。
- P2 R/H/D/C 能力验证，增加 G-001 跨领域实验：IN_PROGRESS。
- P3 专业项目拆分：DEFERRED。
- P4 公共底座提取：DEFERRED。
- P5 Studio：DEFERRED。

Engineering Gates G0–G6 见 [ROADMAP.md](00-program/ROADMAP.md)，与 P0–P5 是两套不同编号。

## 当前实验状态

| 实验 | 状态 | 说明 |
|---|---|---|
| R-001 | Known-Pose Dense 与 Independent SfM-Dense（1200/2400px）均已运行并完成官方 fused 点云评价；用户视觉验收 PENDING | 见 G0-CLOSEOUT-REPORT.md；Mesh 不套用 fused 分数 |
| R-002 | PLANNED | VGGT-Omega；先审核确切权重许可，再做 4–6 图 Smoke Test |
| R-003 | PLANNED | Splatfacto / gsplat；先冻结 train / validation / held-out split |
| G-001 | M1 进行中（第二步完成） | 已完成背景板配准、房间语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转证据、深度不确定性代理、30 帧静态背景时序一致性；**焦距未确定（仅候选范围）、无绝对尺度锚点（接受 Arbitrary Scene Units）、未做多帧深度融合、未进入 M2**；`RENDER-FIDELITY-TESTSET.json` 未冻结 |
| C-001 | PLANNED | AI 程序化环境；正式实验前必须先建立 [C-001 Procedural Task Suite](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)（5 个任务，首轮 2–3 个 Pilot；本轮不登记数据集条目） |
| H-001 | PLANNED | AIST++ 动作恢复与 Rig Retargeting |
| D-001 | PLANNED | KITTI-360 动态道路场景 |

## 当前执行队列（统一任务基线 v0.2）

当前不采用“完整做完一个大阶段才进入下一个阶段”的串行方式。技术路线验证、五档 Benchmark 数据建设和产品纵切片作为三条任务主线，按明确依赖并行推进。

- **执行任务源：** [IMPLEMENTATION-BACKLOG-v0.2.md](00-program/IMPLEMENTATION-BACKLOG-v0.2.md)，每项用 Task ID、状态与证据管理。
- **数据规则：** [DATASET-DELIVERY-AND-INTEGRITY.md](05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md)。小型 Fixtures 可随仓库；真实数据放项目本地 `data/datasets/`；大型/受限数据按官方链接显式获取；下载、归档、解压和语义预检全部通过后才能供实验加载。
- **现在并行推进：** Dataset/Scene 契约、数据完整性与 Resolver；R-001 统一数据接入与用户视觉验收；Smoke/Small 数据包；G3 Scene Package/Viewer/Runner；ETH3D 多场景工具参数化与 B1.1 准备。
- **后续按数据门槛推进：** office/courtyard Dev → facade held-out；R-003/R-002 算法对照；G-001 测试集冻结与 M2–M5；C-001 T01/T04/T05 Pilot；AIST++ / KITTI-360 权利核验与最小序列；Large-scale 批次。
- **资源纪律：** 数据准备、校验、CPU 工作和前端开发可并行；高负载 GPU 作业串行。所有 held-out 测试必须在配置冻结后运行。

P2 仍为 IN_PROGRESS，P3/P4/P5 仍按基线 DEFERRED。上面的任务顺序只调整执行组织，不改变长期 A–E 能力边界和正式阶段状态。

## R-001 重要入口

- [R-001 实验说明](kynorbit-lab/experiments/R-001-ETH3D/README.md)
- [G0 收口报告](04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md)
- [Known-Pose Dense 实测结果](04-experiments/R-001-ETH3D/LOCAL-DENSE-RESULTS.md)
- [统一验收标准](04-experiments/R-001-ETH3D/ACCEPTANCE.md)
- [历史首次 Dense handoff（已取代）](kynorbit-lab/experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md)
- [G0 新收口任务单](kynorbit-lab/experiments/R-001-ETH3D/G0-R001-CLOSEOUT-HANDOFF.md)

R-001 的官方 Dense 分数只评价 fused point cloud，不评价 Poisson Mesh。Independent SfM → Dense 必须用独立对齐模型新跑，不能复制 Known-Pose Dense 成绩。

## G-001 重要入口

- [实验说明](04-experiments/G-001-VIDEO-GAME-SCENE/README.md)
- [验收标准](04-experiments/G-001-VIDEO-GAME-SCENE/ACCEPTANCE.md)
- [渲染一致性协议](04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-PROTOCOL.md)
- [M2 前测试集预注册](04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json)

G-001 当前先做 VR（视频 + 匹配参考图）；V-only 和 I-only 不阻塞当前交付。M1 保持 **IN_PROGRESS**：第二步已完成背景板配准、静态语义分割、30 帧猫/人手实例掩码、相机地平线/消失点/滚转证据、深度不确定性代理（非 calibrated confidence）、30 帧静态背景时序一致性。尚未解决：**焦距未确定**（仅候选范围，不是真实相机标定）、**没有绝对尺度锚点**（当前接受 Arbitrary Scene Units 作为明确限制，不作米制几何精度声明）、**未实施多帧深度融合**（逐帧深度尺度漂移约 33%，未对齐前禁止直接融合）、未进行 M2 资产创建/运行时开发、Render Fidelity Test Set 尚未冻结；冻结前不得进入 M2。用户授权公开上传供专家讨论不等于上游内容许可或商业使用许可。

## 研发纪律

- 每项实验预先定义问题、输入、许可、工具/权重版本、配置、资源、指标、阈值和失败条件。
- 代码许可、模型权重许可、数据许可、输出和 API 条款分别核验。
- Runtime PASS 不等于 Quality PASS；人工视觉验收由用户决定。
- 只有实际复用才提取公共底座；只有稳定职责边界和维护收益才拆分仓库。
- CI 只说明该次 Workflow 实际执行的步骤通过；被 skip 的重型实验不能算作已重跑。
