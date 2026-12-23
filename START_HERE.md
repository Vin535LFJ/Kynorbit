# START HERE — Kynorbit

> **新成员 / 新 Agent 的推荐入口（2026-12-21 更新）**
>
> 先阅读 [总体架构总览](00-program/KYNORBIT-OVERALL-ARCHITECTURE.md)，再按需阅读 [系统上下文与数据流](00-program/KYNORBIT-SYSTEM-CONTEXT.md)、[技术路线](00-program/KYNORBIT-TECHNOLOGY-ROADMAP.md)、[产品阶段路线](00-program/KYNORBIT-PRODUCT-ROADMAP.md)、[工程工作包](00-program/KYNORBIT-ENGINEERING-ROADMAP.md)、[A–E 能力矩阵](00-program/KYNORBIT-CAPABILITY-MATRIX.md)、[当前项目状态](00-program/KYNORBIT-PROJECT-STATUS.md) 和 [风险登记册](00-program/KYNORBIT-RISK-REGISTER.md)。
>
> **最快上手顺序：** ①理解项目是什么 → ②理解 A–E 与 P0–P5 → ③看当前状态与未解决问题 → ④读相关 ADR/Backlog → ⑤检查 Git/CI/本地工作树 → ⑥只领取满足 DoR 的任务。
>
> **状态纪律：** 本页下方保留的部分历史实验摘要和状态快照可能过时。实时接手时以项目状态文档指引的 Registry、Run Manifest、Quality Report、Human Acceptance、当前 GitHub HEAD/PR/CI 为准；不得把设计完成、CI 通过、真实运行、人工验收和 PR 合并混为一谈。


## 项目定位

Kynorbit 是 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

权威基线：[REFERENCE-BASELINE-v1.2.md](00-program/REFERENCE-BASELINE-v1.2.md)。

## 当前战略与开发入口（2026-12-23，项目负责人已确认）

本轮统一修订的文档入口：
- [项目战略 v1.0](00-program/PROJECT-STRATEGY-v1.0.md)：长期混合 3D 平台 + 垂直切片优先。
- [总体架构蓝图 v0.2](00-program/ARCHITECTURE-BLUEPRINT-v0.2.md)：Scene Graph、Asset/Object 身份、Manifest/Runtime State 和多表示边界。
- [技术调研报告 v1.1](00-program/KYNORBIT-TECHNICAL-RESEARCH-REPORT-v1.1.md)：仓库实时核验和技术路线修订。
- [分阶段交付路线图 v1.0](00-program/DELIVERY-ROADMAP-v1.0.md)：长期架构分层、垂直切片、RT-005 Lite、Qoder 建议采纳矩阵和阶段 Gate。
- [软件工程研发工作流 v1.0](00-program/DEVELOPMENT-WORKFLOW-v1.0.md)：DoR/DoD、PR/CI、测试、验收和发布。
- [Runtime v0.1 开发规格](00-program/RUNTIME-V0.1-IMPLEMENTATION-SPEC.md)：第一条 GLB 编辑纵切片。
- [Runtime v0.1 Backlog](00-program/RUNTIME-V0.1-BACKLOG.md)：任务切片、依赖、READY 条件和 DoD。
- [RT-001 代码盘点报告](00-program/RUNTIME-CODEBASE-INVENTORY-2026-12-21.md)：当前 Viewer/Scene Package 的实际能力、缺口与增量扩展边界。
- [ADR-0015 Scene Graph/Persistence](07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md)：ACCEPTED（2026-12-21）；Scene Manifest v1 仍保持封闭，新契约由 RT-004 落地。
- [2026-12-21 仓库状态快照](00-program/PROJECT-STATUS-BASELINE-2026-12-21.md)：时间点证据，不是实时状态。

当前决策状态：[待决事项与决策记录](09-dashboard/OPEN-DECISIONS.md)。DEC-025/026 已 RESOLVED；实现状态仍以 Backlog/CI/Run Evidence 为准。

项目执行优先级已由项目负责人确认；以 DELIVERY-ROADMAP-v1.0.md 为阶段入口，Backlog 和 RT 任务已按该路线更新。路线图不替代 REFERENCE-BASELINE-v1.2、已接受 ADR、A–E、P0–P5、G0–G6 或既有实验编号。


规划提案（v0.1，保留细节与实施计划；已确认的稳定原则已固化 ADR-0005～ADR-0011，未确认细节仍属 Proposal）：

- [Benchmark Suite 规划 v0.1](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)
- [总体架构与技术栈提案 v0.1](00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)
- [统一实施任务清单 v0.2：技术路线 + 五档数据 + 产品化](00-program/IMPLEMENTATION-BACKLOG-v0.2.md)（当前可执行任务基线）
- [Dataset 交付、存储与完整性规范](05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md)
- [五档 Benchmark 机器可读状态登记](05-datasets/BENCHMARK-TIER-REGISTRY.json)
- [开发计划 v0.1：G3 首个端到端 Vertical Slice 的初始设计](00-program/DEVELOPMENT-PLAN-v0.1.md)（历史设计细节；执行顺序以统一任务清单 v0.2 为准）
- [**下一阶段执行战略 v0.4**](00-program/EXECUTION-STRATEGY-v0.4.md)（PROPOSED，2026-12-19：从基础设施转向核心三维能力验证；P0–P5、三条主线、P1-A/P1-B/P2 任务分解、依赖与 GPU 串行、风险审计、PR-A..PR-E 组织；待决 DEC-021..DEC-024）
- [PR #16 收口审查（P0）](00-program/PR-16-REVIEW.md)（PR-16-A 来源更正、PR-16-B 状态同步、PR-16-C 许可/Git 边界、PR-16-D CI 与分支保护）

已固化 ADR（2026-12-17，详见 [07-decisions/ADR](07-decisions/ADR/)）：

- [ADR-0005 长期技术分工与 C++ 原生核心启动条件](07-decisions/ADR/ADR-0005-LANGUAGE-DIVISION-AND-NATIVE-CORE-GATE.md)
- [ADR-0006 第一阶段运行形态与跨语言接口边界](07-decisions/ADR/ADR-0006-RUNTIME-FORM-AND-INTERFACE-BOUNDARY.md)
- [ADR-0007 资产与场景表示格式策略](07-decisions/ADR/ADR-0007-ASSET-AND-REPRESENTATION-FORMATS.md)
- [ADR-0008 Benchmark Suite 分层、ETH3D B1 场景角色与最小数据包](07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)
- [ADR-0009 Benchmark 评估纪律与多场景统计](07-decisions/ADR/ADR-0009-BENCHMARK-EVALUATION-DISCIPLINE.md)
- [ADR-0010 研究/商业可用数据双轨制与商业数据预算](07-decisions/ADR/ADR-0010-RESEARCH-AND-COMMERCIAL-READY-DATA-TRACKS.md)
- [ADR-0011 C-001 Procedural Task Suite 前置条件与首轮 Pilot](07-decisions/ADR/ADR-0011-C001-PROCEDURAL-TASK-SUITE-PREREQUISITE.md)
- [ADR-0012 最小 Manifest 契约与 Schema 版本化策略](07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)（**ACCEPTED 2026-12-18**：DP0 四类 Schema + 五类 Dataset/Benchmark v1 契约、fixtures、golden tests 与校验器随主 ADR 一并生效；可进入 DP1–DP3）
- [ADR-0014 模型纹路与真实参考一致性要求](07-decisions/ADR/ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE.md)（**ACCEPTED 2026-12-18**：用户硬性要求“模型的纹路一定要跟真实一致”；观测表面必须使用真实参考像素，未观测区域只能标 inferred；必须提供纹理保真审计；M5 人工验收含纹路一致性项）

待评审 ADR（PROPOSED）：

- [ADR-0013 统一本地控制台——阶段一只读显示台与阶段二写操作边界](07-decisions/ADR/ADR-0013-LOCAL-CONSOLE-READ-ONLY-PHASE1.md)（阶段一 `console/` 只读控制台已实现并验证，等待追认；阶段二写操作未实现，等待批准）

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

> **状态提示：** 下方实验摘要和执行队列保留历史交接信息，可能早于当前仓库 HEAD。当前状态请优先查阅 [实验 Registry](04-experiments/EXPERIMENT-REGISTRY.json)、[Human Acceptance](09-dashboard/HUMAN-ACCEPTANCE.json)、[Open Decisions](09-dashboard/OPEN-DECISIONS.md) 和 [2026-12-21 状态快照](00-program/PROJECT-STATUS-BASELINE-2026-12-21.md)。不要将本页历史段落当作实时状态。

## 当前实验状态

| 实验 | 状态 | 说明 |
|---|---|---|
| R-001 | 点云视觉 **PARTIAL**（Known-Pose / Independent 均 PARTIAL，2026-12-18）；Mesh 门槛 **PARTIAL**（仅展示资产带保留地接受） | Known-Pose 与 Independent SfM-Dense（1200/2400px）均完成官方 fused 点云评价；B1.1 courtyard 独立多相机 SfM-Dense 1200（2026-12-19）38/38 注册、F1@5cm 0.736094（与 Known-Pose 分开记账）；**TR-005 A–D 已完成 → DONE**（2026-12-20 TR-005-D：office/courtyard 固定视角+新视角预览与 Mesh 诊断、三场景统一报告 `04-experiments/R-001-ETH3D/TR-005-MULTI-SCENE-REPORT.md`；TR-006 facade held-out 仍 `BLOCKED`）；见 G0-CLOSEOUT-REPORT.md、`04-experiments/R-001-ETH3D/artifacts/courtyard-independent-dense-1200/` 与 `09-dashboard/HUMAN-ACCEPTANCE.json`；Mesh 不套用 fused 分数 |
| R-002 | PLANNED | VGGT-Omega；先审核确切权重许可，再做 4–6 图 Smoke Test |
| R-003 | PARTIAL | delivery_area 受控运行完成（固定 27,440 高斯，held-out 一次：PSNR 18.363 / SSIM 0.6968，LPIPS train 0.7114 / val 0.7272，渲染模糊）；许可审计完成（ALLOWED_RESEARCH_ONLY，再分发/商用 BLOCKED）；Dev 场景运行未开始，视觉验收 PENDING |
| G-001 | **M4-A 运行时首增量已交付 / M3 IN_PROGRESS**（M1/M2 COMPLETE 2026-12-18；M2-A gate ACCEPTED per DEC-018——静态背景阈值 + 视觉检查验收、full_frame PSNR 判定移至 M3；M2-B 静态分件对象 manifest 已交付、纹理审计 10/10 精确；**M3-A 动态主体资产与 dev 动态基线已交付**：三视图猫角色 2D 抠图 + 17 个 build 帧猫/手抠图 + 启发式 idle/walk/pet/roll 状态轨 + dev 动态基线，dynamic_subject 阈值已冻结 PSNR≥13.0 / SSIM≥0.399 / LPIPS≤0.305（DEC-019）；ADR-0014 纹路真实性硬性要求生效（猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26）；**M3-B 首增量已交付**：2D 骨架 LBS 绑定（真实 build 帧纹理）+ 可触发 idle/walk/pet/roll 状态机 + 11 个观测阴影 sprite，dev 绑定渲染 7/9 阈值通过、2 项未过（static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；M4 后续/M5 未开始） | 背景板配准、房间语义分割、30 帧猫/人手掩码、相机证据、深度不确定性代理、时序一致性、`RENDER-FIDELITY-TESTSET.json` 冻结（11 build / 8 dev / 8 held-out / 3 mask-limited；PSNR/SSIM/LPIPS 阈值）；M2 规划焦距 `ESTIMATED/ASSUMED`（FOV_x 55°，候选 35°–75°，±20°；非标定）；**M2-A**：仅 build 帧构造规范静态背景纹理（`g001_m2_static_scene.py`），dev 全过、held-out 单次评价静态全过 / full_frame PSNR 差 0.037 dB（无动态主体与阴影），held-out 已消耗；**M2-B**：10 个静态对象分件（`g001_m2_objects.py` → `artifacts/m2/objects/scene_static.json`），代理几何 + view-dependent 纹理 + provenance，dev 无损复现 M2-A；**M3-A**：三视图猫角色 2D 抠图 + 11 build 帧猫/6 个手抠图 + 启发式状态轨 + dev 动态基线（`g001_m3_dynamic_subject.py` → `artifacts/m3/m3a_scene_summary.json`；dynamic 阈值已冻结 13.0/0.399/0.305 per DEC-019）；**ADR-0014 纹路真实性**（观测表面必须真实参考像素；`g001_texture_fidelity_audit.py` 审计 M2-B 10/10、M3-A 17/17 抠图逐像素精确，猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26，观测视角以视频像素为准）；**M3-B 首增量**：2D 骨架 LBS 绑定（front_sitting=f_001 / side_standing=f_016，真实 build 帧像素）+ 可触发 idle/walk/pet/roll 状态机（与状态轨对齐，roll 姿态推断）+ 11 个 build 帧观测阴影（`artifacts/m3b/m3b_scene_summary.json`）；dev 绑定渲染 7/9 阈值通过（fail static PSNR、dynamic LPIPS）；无绝对尺度锚点（Arbitrary Scene Units） |
| C-001 | PILOT **REJECTED**（2026-12-18），正式实验未开始 | [C-001 Procedural Task Suite](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/README.md) v0.1（T01–T05）已冻结；首轮 Pilot T01/T04/T05 自动断言全过（9/9、14/14、13/13）且 Viewer 加载验证通过；但用户视觉 rubric 三项均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1（后两项低于 ≥2 门槛）→ 记录 REJECTED，需返工 editability / reproducibility 证据后重评 |
| H-001 | PLANNED | AIST++ 动作恢复与 Rig Retargeting |
| D-001 | PLANNED | KITTI-360 动态道路场景 |

## 当前执行队列（统一任务基线 v0.2）

当前不采用“完整做完一个大阶段才进入下一个阶段”的串行方式。技术路线验证、五档 Benchmark 数据建设和产品纵切片作为三条任务主线，按明确依赖并行推进。

- **下一阶段路线（v0.4，2026-12-19）：** [EXECUTION-STRATEGY-v0.4.md](00-program/EXECUTION-STRATEGY-v0.4.md)（P0 收口 → P1 TR-005/C-001 恢复 → P2 G-001 M3-C/M3-D → P3 M4-B 3D Runtime → P4 M5 → P5 有条件扩展；PR-A..PR-E）；P0 审查见 [PR-16-REVIEW.md](00-program/PR-16-REVIEW.md)；待用户决定 DEC-021（PR #16 转 Ready/合并/分支保护）、DEC-022（M3-C Blender+GLB 路线）、DEC-023（新独立验证数据）、DEC-024（C-001 重评）。
- **执行任务源：** [IMPLEMENTATION-BACKLOG-v0.2.md](00-program/IMPLEMENTATION-BACKLOG-v0.2.md)，每项用 Task ID、状态与证据管理。
- **数据规则：** [DATASET-DELIVERY-AND-INTEGRITY.md](05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md)。小型 Fixtures 可随仓库；真实数据放项目本地 `data/datasets/`；大型/受限数据按官方链接显式获取；下载、归档、解压和语义预检全部通过后才能供实验加载。
- **当前执行状态：** [EXECUTION-TRACKER-v0.3.md](00-program/EXECUTION-TRACKER-v0.3.md)（37 项任务，自动生成）；人工验收入口：[HUMAN-ACCEPTANCE-PACKET.html](HUMAN-ACCEPTANCE-PACKET.html)（网页版，推荐） / [HUMAN-ACCEPTANCE-PACKET.md](HUMAN-ACCEPTANCE-PACKET.md)；统一本地控制台：[console/README.md](console/README.md)（`node console/server.mjs` → `http://127.0.0.1:8140/console/index.html`，只读显示台：总览 / 人工验收 / 3D 评审 / 任务 / 基准 / 实验 / 数据集 / 后台管理）；3D 交互评审：[review3d/README.md](review3d/README.md)。
- **最近记录的人工验收（2026-12-18）：** R-001-VISUAL = PARTIAL；R-001-MESH-GATE = PARTIAL；ADR-0012 = ACCEPTED；G-001-RUBRIC = ACCEPTED；C-001-PILOT-RUBRIC = REJECTED（需返工重评）；**G-001-M2A-GATE = ACCEPTED**（DEC-018：静态背景阈值 + 视觉检查验收，full_frame PSNR 判定移至 M3）；**G-001-DYNAMIC-THRESHOLDS = ACCEPTED**（DEC-019：冻结 dynamic_subject 阈值 13.0/0.399/0.305）；**G-001-TEXTURE-REALISM = HARD_REQUIREMENT**（ADR-0014：模型纹路必须与真实参考一致）。原始记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`。
- **现在并行推进：** G-001 M4-A 运行时已交付（零构建浏览器运行时、scene.json、18/18 浏览器断言；非 Three.js/WebGL2）；M3（M3-A 已交付；M3-B 首增量已交付，dev 7/9 阈值通过；下一步：像素级状态检测/定位、姿态/视角改进以通过 dev dynamic SSIM 与 static PSNR、3D rig/手绑定/3D 阴影，全程遵守 ADR-0014 纹路真实性要求）；C-001 pilot 返工证据已准备（`c001-edit/` 交互编辑验证 + 逐字节复现校验），等待用户重评；TR-005 已 DONE（2026-12-20 TR-005-D：office/courtyard 预览 + Mesh 诊断 + 统一报告 `TR-005-MULTI-SCENE-REPORT.md`；courtyard 多相机 independent SfM-Dense 1200 于 2026-12-19 记录 38/38 注册、F1@5cm 0.736094；TR-006 facade held-out 仍 BLOCKED）；R-003 Dev 场景运行；B1.2 facade held-out（配置冻结后一次，未下载）；ADR-0013 控制台阶段二待批准。
- **后续按数据门槛推进：** G-001 M2–M5；C-001 正式实验（pilot 通过后）；AIST++ / KITTI-360 权利核验与最小序列；Large-scale 批次（未建）。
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

G-001 当前先做 VR（视频 + 匹配参考图）；V-only 和 I-only 不阻塞当前交付。**M1 已 COMPLETE（2026-12-18）；M2 IN_PROGRESS（M2-A 静态背景层已评价：dev 6/6 阈值通过，held-out 单次评价静态 3/3 通过、full_frame PSNR 22.963 dB 差 0.037 dB，held-out 已消耗；M2-B 静态分件对象 manifest 已交付（10 个对象：`wall_back`/`baseboard`/`floor_wood`/`rug`/`cabinet_wood`/`plant_basket`/`plant_foliage`/`sofa`/`cushion`/`blanket_knit`，代理几何 + view-dependent 纹理 + provenance；dev 无损复现 M2-A，held-out 未重评）；**M3-A 动态主体资产与 dev 动态基线已交付**（三视图猫角色 2D 抠图 `cat_character/`、17 个 build 帧猫/手抠图、启发式状态轨 idle/walk/pet/roll、dev 动态基线 dynamic_subject PSNR 13.499 / SSIM 0.4000 / LPIPS 0.3042；DEC-019 冻结阈值 13.0/0.399/0.305；ADR-0014 纹路真实性要求生效；**M3-B 首增量已交付**：2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 11 个观测阴影 sprite（6f69a92 roll-to-crouch 精修后 dev full 25.321/0.9348/0.1021、static 29.491/0.9648/0.0629、dynamic 14.184/0.3930/0.2906；7/9 阈值通过、2 项未过：static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；**M4 IN_PROGRESS：M4-A 代码原生运行时首增量已交付**（`runtime/scene.json` + 零构建浏览器运行时 + 18/18 浏览器断言；2D canvas compositor，非 Three.js/WebGL2 3D runtime）；M4 后续/M5 未开始））**：用户已确认 5 项 M1 收口条件（`G-001-RUBRIC` = ACCEPTED），M2 规划焦距假设已记录为 `ESTIMATED/ASSUMED`（FOV_x 55°，候选 35°–75°，±20°；f≈1229 px @1280×720；非标定，未用 held-out 帧，写入 `RENDER-FIDELITY-TESTSET.json` 的 `planning_focal_assumption` 与 [G-001-M1-CLOSEOUT-PLAN.md](04-experiments/G-001-VIDEO-GAME-SCENE/G-001-M1-CLOSEOUT-PLAN.md) §2.1）。背景板配准、静态语义分割、30 帧猫/人手实例掩码、相机地平线/消失点/滚转证据、深度不确定性代理（非 calibrated confidence）、30 帧静态背景时序一致性均完成；**Render Fidelity Test Set 已冻结**（`RENDER-FIDELITY-TESTSET.json`，361 帧枚举、30 个 2fps 采样帧划分为 11 build / 8 dev / 8 held-out / 3 mask-limited，背景板基线 PSNR/SSIM/LPIPS 阈值已写入）。仍存在的限制：**焦距未标定**（仅 `ESTIMATED/ASSUMED` 规划假设）、**没有绝对尺度锚点**（Arbitrary Scene Units，不作米制几何精度声明）、**未实施多帧深度融合**（逐帧深度尺度漂移约 33%，未对齐前禁止直接融合）、f_020 excluded / f_026 mask-limited、M4-A 运行时首增量已交付（2D canvas compositor；真 3D 漫游/角色替换/加载时间与内存记录未实现）；最终 M5 视觉验收仍 PENDING。用户授权公开上传供专家讨论不等于上游内容许可或商业使用许可。

## 研发纪律

- 每项实验预先定义问题、输入、许可、工具/权重版本、配置、资源、指标、阈值和失败条件。
- 代码许可、模型权重许可、数据许可、输出和 API 条款分别核验。
- Runtime PASS 不等于 Quality PASS；人工视觉验收由用户决定。
- 只有实际复用才提取公共底座；只有稳定职责边界和维护收益才拆分仓库。
- CI 只说明该次 Workflow 实际执行的步骤通过；被 skip 的重型实验不能算作已重跑。
