# Kynorbit 统一实施任务清单 v0.2

- **状态：** 用户采纳后的统一执行任务基线；逐项实施，不再把三个历史阶段写成互相等待的阶段门。
- **日期：** 2026-12-17
- **权威项目基线：** `00-program/REFERENCE-BASELINE-v1.2.md`（不升级、不改写 A–E、P0–P5、G0–G6 与六层架构）。
- **关键决策：** ADR-0005 至 ADR-0011。
- **配套数据规范：** `05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md`。
- **初始远端基线：** `2d69f625f164009c48ebee9c4b6a2b53e35b7945`（执行分支创建时）。
- **重要边界：** 本文件是可执行 Backlog，不表示所有任务已经完成。每项任务必须有实际代码、数据、日志、Manifest、测试或人工验收证据，才能改为 DONE。

---

## 0. 执行策略

用户要求把三项工作完整实现：

1. **技术路线证明**：真实数据上跑通各条关键技术路线，得到可复现指标、视觉证据与适用边界。
2. **Benchmark 数据体系**：不再只有五档文字定义，而是建立五档可获取、可校验、可加载、可评价的数据包。
3. **产品化工作流**：把数据、实验、资产、运行、质量报告和 Viewer 串成可重复使用的 Kynorbit 工作流。

这三项是三个并行工作流，不是三个依次等待的封闭大阶段。按任务依赖推进：公共数据契约和完整性工具优先；Smoke/Small、DP0–DP3、B1.1 准备并行实施；Medium、算法对照、Long Sequence 和 Large-scale 在各自数据/许可/资源前提满足后继续。不得以“计划已完成”替代运行证据。

### 状态定义

- `DONE`：有仓库证据，任务出口条件已通过。
- `PARTIAL`：已有部分真实结果，但验收/组成部分未结束。
- `READY`：条件清楚，可由 Agent 开始实施。
- `WAITING_USER`：必须等待用户视觉验收、用途确认或明确授权。
- `BLOCKED`：有明确许可、数据、技术或资源阻塞。
- `NOT_STARTED`：尚未实施。
- `DEFERRED`：按基线规则暂不启动（如 C++ Core / Studio），不能擅自提前。

## 1. 三条主线的整体完成定义

### 主线 A — 证明技术路线能跑通

出口条件：

- 传统 SfM/MVS：R-001 从图像输入到官方点云评价可重复运行；Known-Pose 与 Independent SfM-Dense 分开记录；Mesh 单独诊断；人工视觉验收完成。
- AI 几何恢复：R-002 完成许可核验、Smoke、可复现运行与与传统方法可比的报告；无法采用时也要有证据化 DEFER/REJECT。
- 神经场景表示：R-003 完成训练/验证/保留视角划分、3DGS 训练/导出、新视角评价与资源记录。
- 视频到场景：G-001 完成自身 M1–M5 硬门槛；源视角渲染保真、可编辑性、可玩性分开验收。
- 程序化创造：C-001 先完成版本化 Task Suite，至少 Pilot T01/T04/T05；生成、编辑、复现与交付均可测。
- 动态人体与多传感器：H-001、D-001 在许可允许的最小数据集上各完成受控实验，不能把它们的指标和 ETH3D 静态 F1 混为一个结果。

### 主线 B — 五档 Benchmark 数据实际建成

出口条件：

- 每档都有至少一个明确的数据包或任务包，而不是只在表格里有候选数据名称。
- 每个数据包都有 Dataset/Subet Manifest、许可、来源链接/版本、预期与实际字节数、SHA-256、成员清单、解压完整性与语义预检报告。
- 每个 Benchmark 有明确能力映射、指标、评价协议和 Dev/Validation/Held-out 划分；held-out 在配置冻结前不得使用。
- 数据通过项目统一 Resolver 按 `dataset_id + subset + version` 加载；缺失时给出明确下载指引或用户显式下载。
- 能离线跑的小型 Fixture 随项目提交；大数据不提交 Git，保存在项目本地 `data/datasets/`；受限数据只保留链接和授权状态。

### 主线 C — 产品纵切片与工作流

出口条件：

- 真实数据集通过 Dataset Resolver 发现、下载/校验和加载。
- Python Runner 记录输入/输出哈希、配置、环境、日志和失败状态。
- Scene / Asset / Run / Quality Manifest 有版本化 Schema 和有效/无效 Fixtures。
- 真实 R-001 Point Cloud 与 Mesh 作为不同表示被 Scene Package 管理。
- Three.js Viewer 可以打开真实 Scene Package、切换 Point Cloud/Mesh、查看来源/许可/哈希/单位/质量报告。
- 一个明确命令可完成 `RunSpec → Runner → Scene Package → Viewer → Quality Report`。
- 多场景数据能复用同一资产与运行接口，而不是每个场景一份硬编码脚本。

## 2. 任务清单 — 公共基础与完整性（优先实施，可并行）

| Task ID | 任务 | 当前状态 | 交付物 / 完成标准 |
|---|---|---|---|
| **KF-001** | 同步仓库、保护工作树、盘点规则和环境 | PARTIAL | 远端 master 已核对；本机 branch/worktree、Windows/WSL、Python/Node/GPU/磁盘必须由本地 Agent 实查；不得声称远端检查等于本机检查 |
| **KF-002** | Dataset Manifest / Subset Manifest 契约 | PARTIAL | JSON Schema、版本策略、官方 URL、许可证、归档、SHA-256、成员、解压清单、场景/序列信息、split、GT 和验证状态 |
| **KF-003** | 数据完整性与存储规则 | PARTIAL | 本规范已建立；还需实现下载器、校验器、解压安全检查、Integrity Manifest 和测试 |
| **KF-004** | Dataset Resolver / Data Manager | PARTIAL | 统一按 ID/Subset/Version 查找本机项目 data root；支持配置现有 D:\\KynorbitData；提供 list/fetch/verify/preflight；默认不静默下载 |
| **KF-005** | 项目本地数据目录与 Git ignore | PARTIAL | `data/datasets/`、cache、runs 等本机数据目录可用并被忽略；`data/README.md` 说明规则；元数据仍受 Git 跟踪 |
| **KF-006** | 许可门禁 | READY | 下载、预检和训练前检查精确 package/version 与用途；AIST++ 视频/SMPL 分开审核；KITTI-360 申请/许可未通过则阻断 |
| **KF-007** | Benchmark Coverage 自动汇总 | PARTIAL | 从 Dataset Registry、Benchmark Definitions、Experiment Registry 生成五档 × A–E × 数据/实验/指标/许可覆盖表；不得把 planned 统计成 acquired |

## 3. 主线 A — 技术路线验证任务

| Task ID | 任务 | 当前状态 | 交付物 / 完成标准 |
|---|---|---|---|
| **TR-001** | R-001 传统 SfM/MVS 基线收口 | PARTIAL | 数值实验和官方 fused 点云评价已有证据；待用户检查 Known-Pose/Independent 预览并给 PASS/PARTIAL/FAIL；Mesh 单独给出质量判定 |
| **TR-002** | R-001 纳入统一 Dataset Resolver | PARTIAL | 不重复下载现有约 600.6 MB 归档；通过 `KYNORBIT_DATA_ROOT` 接入 D:\\KynorbitData；重跑 SHA/完整性预检并输出统一 Dataset Manifest |
| **TR-003** | R-003 3DGS 技术验证 | READY | 核验代码/依赖/模型权利；冻结训练/验证/held-out 视角；先 delivery_area smoke，再选择一个 Dev 场景；记录 held-out 视觉质量、时间、FPS、显存和资产大小 |
| **TR-004** | R-002 VGGT-Omega 技术验证 | BLOCKED | 核对精确代码仓库、checkpoint 权利与硬件；通过后做 4–6 图 Smoke；失败/不适用则留存证据化 DEFER/REJECT |
| **TR-005** | B1.1 多场景传统重建 | READY（工具参数化前不可下载运行） | download/preflight/Runner 支持 scene ID、expected image count、archive list 和 output root；office/courtyard 分别 1200 px、分别评价、分别预览 |
| **TR-006** | B1.2 held-out facade 最终验证 | BLOCKED（依赖配置冻结） | facade 不参与调参；仅当 Runner、split、config、metrics/evaluator 哈希冻结后下载和评一次，完整报告失败案例 |
| **TR-007** | G-001 M1 收口与 M2–M5 | PARTIAL | 改进 f_020/f_021/f_026 mask；记录 focal ESTIMATED/ASSUMED 或 NOT_DETERMINED；维持 arbitrary units 限制；冻结 render testset 后再进入 M2；完成静态、动态、运行时、编辑与可玩验收 |
| **TR-008** | C-001 Procedural Task Suite 与 Pilot | READY（正式实验依赖任务集） | 建立 T01–T05 任务规格/版本/seed/哈希/自动检查/视觉 rubric；先 Pilot T01+T04+T05；任务数据包正式登记后才开展正式实验 |
| **TR-009** | H-001 AIST++ 动态人体 | BLOCKED_LICENSE | 先分开审核 annotation/video/SMPL 权利；选 1–2 个 synchronized 9-view sequence；按受试者官方 split；输出 Pose、动作、Rig/Retarget 与接触评价 |
| **TR-010** | D-001 KITTI-360 多传感器重建 | BLOCKED_LICENSE | 完成条款/注册/隐私审核后只取一个短序列和必要传感器包；检查相机-LiDAR-位姿同步与坐标，不把静态 ETH3D F1 直接套用 |

## 4. 主线 B — 五档 Benchmark 数据建设任务

| Task ID | 档位 | 任务 | 当前状态 | 数据包建设与验收 |
|---|---|---|---|---|
| **BM-001** | Smoke | ETH3D 固定 4–6 图子集 + 小型自制 PLY/GLB Fixtures | PARTIAL | 固定图像名和校准/位姿依赖，写 subset manifest 与哈希；自制小型点云/网格样本随项目提交；离线通过 Loader/Schema/Viewer 冒烟 |
| **BM-002** | Small | ETH3D delivery_area 44 图正式数据包 | PARTIAL | 原始数据已经本机获取并跑过 R-001；补齐统一 Dataset Manifest、逐文件清单、Resolver 接入与完整性预检；G-001 单独标记为权利待核实的视频资产 |
| **BM-003** | Medium | ETH3D office + courtyard Dev 数据包 | READY | 下载前复查空间/许可；下载官方两个最小归档；SHA/7z/文件清单/语义预检；固定 Dev split；分别跑 1200 px 和逐场景评价 |
| **BM-004** | Medium / Held-out | ETH3D facade 最终保留场景 | BLOCKED | 不能和 BM-003 同时当作 Dev；待 config/Runner/evaluator 冻结后下载；只评一次，不据此调参 |
| **BM-005** | Long Sequence | G-001 361 帧正式 Render-Fidelity Test Set | PARTIAL | 源素材在仓库，但上游权利未独立核实；M1 剩余项完成，固定 frame IDs、mask、camera/crop/color 条件、pilot threshold、hash；禁止相邻帧泄漏 |
| **BM-006** | Long Sequence | AIST++ 最小同步序列包 | BLOCKED_LICENSE | Annotation、视频、SMPL 分别审权；申请条件完成后获取 1–2 段 9 视角序列；冻结 subject/sequence split、时间戳和标注完整性 |
| **BM-007** | Long Sequence | KITTI-360 最小短序列包 | BLOCKED_LICENSE | 完成注册/用途/隐私/许可；只获取所需相机、LiDAR、位姿、标注；冻结 sequence/time split |
| **BM-008** | Large-scale | ETH3D 高分辨率训练场景扩展 | NOT_STARTED | 首批场景稳定后按批次增加训练场景；优先只取所需 undistorted + scan_eval；每场景独立哈希、预检、运行与报告 |
| **BM-009** | Large-scale | AIST++ 多 subject 与 KITTI-360 多序列扩展 | NOT_STARTED | 先完成 BM-006/BM-007 小规模实验；再根据资源与授权确定批次；采用分块 Manifest、断点续传与批量资源统计 |
| **BM-010** | Smoke / Small / Medium | C-001 程序化任务数据包 | READY | T01–T05 五种任务版本化；首轮 T01/T04/T05；自有任务规格 + 自动断言 + 视觉 rubric + deterministic seed；可从源码重建，不依赖未授权模型资产 |
| **BM-011** | All tiers | Benchmark Coverage Matrix | READY | 五档每格标记 `NOT_PLANNED / PLANNED / LINKED / ACQUIRED / VERIFIED / PREFLIGHTED / EVALUATED / ACCEPTED`；每个状态引用证据，不可手工夸大 |

## 5. 主线 C — 产品化与工程任务

| Task ID | 任务 | 当前状态 | 交付物 / 完成标准 |
|---|---|---|---|
| **PD-001** | DP0 / 数据契约扩展 | PARTIAL | Scene/Asset/Run/Quality 四个基础 Schema、fixtures、golden tests 与校验器已在 master 6b77bb8；仍需 Dataset/Subset/Split/Benchmark/Integrity Schema 和对应测试 |
| **PD-002** | DP1：R-001 Asset Ingestion / Scene Package | PARTIAL | 从原始 Run Manifest、fused.ply、Poisson mesh、evaluation 和 diagnostics 生成真实 Scene Package；来源与派生资产分开；不覆盖源资产 |
| **PD-003** | Dataset Resolver 集成 | PARTIAL | Runner/Viewer/实验脚本均按 Dataset ID/URI 使用数据；缺失时明确错误或调用显式 fetch；不写死用户机器路径 |
| **PD-004** | DP2：Browser Viewer v0.1 | PARTIAL | TypeScript + Three.js；真实 PLY 点云与 GLB 网格分开展示；Orbit/Pan/Zoom/Fit/Visibility；显示来源、哈希、单位、许可、Quality Report；记录冷/热加载和 FPS |
| **PD-005** | DP3：Runner v0 | READY | 一个 allowlisted 的 `r001.scene-package` workflow；参数数组调用子进程；独立 Run 目录；状态 SUCCESS/FAILED/PARTIAL/BLOCKED；记录输入输出哈希和日志 |
| **PD-006** | G3 端到端验收 | READY | `RunSpec → Runner → verified Scene Package → Viewer → Quality Report` 可由文档化命令重复完成；至少一次关闭/重开一致性验证 |
| **PD-007** | 多场景数据与 Viewer/Runner 集成 | READY | 使用同一个接口打开 delivery_area、office、courtyard 的不同 package；facade 仅作为 held-out 报告输入，不进入调参流程 |
| **PD-008** | Dashboard / 状态同步 | READY | 展示任务、数据下载/完整性/预检、实验运行、人类验收和 P2 状态；CI skipped 的 GPU 作业必须显式显示未运行 |

## 6. 推荐的执行队列（任务级并行，不是阶段门）

### 现在立刻开始的工作

- **Track 1（基础合同）：** KF-001 → KF-002 / PD-001（Schema 可以先以最小字段落地，避免泛化设计）。
- **Track 2（数据完整性）：** KF-003 / KF-004 / KF-005；先实现 Fixtures + Registry Resolver + 校验器，再连接现有 ETH3D 数据。
- **Track 3（已有实验收口）：** TR-001 用户视觉评审与 TR-002 统一数据接入；人工验收由用户完成。
- **Track 4（产品纵切片）：** PD-002 → PD-004 → PD-005 → PD-006；可与 BM-001/BM-002 并行开发。
- **Track 5（Medium 数据准备）：** 先参数化 ETH3D 脚本、加回归测试、冻结 split/config，再开始 BM-003；不要提前获取 facade。
- **Track 6（独立研究）：** TR-003 R-003 与 TR-004 R-002 可准备许可/环境，但 GPU 高负载任务串行执行。
- **Track 7（长序列/程序化/人体/多传感器）：** TR-007 / TR-008 先处理测试集/任务集契约；AIST++、KITTI-360 在许可门槛通过前保持阻断。

### 不允许的顺序错误

- 不得先拿 facade 调参再把它写成 held-out。
- 不得在多场景 Runner 还硬编码 44 张图时直接下载并运行 office/courtyard。
- 不得把首次本地 SHA-256 称为官方 checksum。
- 不得把数据下载完成等同于 preflight 通过。
- 不得把 Smoke Fixture CI 通过等同于真实 ETH3D 数据集已验证。
- 不得将 ETH3D fused point-cloud F1 赋给 Poisson Mesh、3DGS 或视频。
- 不得把 R-001 的用户视觉验收、G-001 的来源权利或 AIST++/KITTI-360 许可由 AI 自动标为通过。
- 不得为追求“全部实现”而同时运行多个 GPU 重任务；GPU 实验串行，数据下载/CPU 预检/代码实现可并行。
- 不得提前创建 C++ Core、Studio 或专业仓库；遵守 ADR-0005 与 P0–P5。
- 不得提交受限原始数据、未核实权利的视频/数据、模型权重或个人数据。

## 7. 每个任务的统一完成记录

完成任务时同步更新：

1. Task ID 和状态；
2. 仓库 Commit / 文件列表；
3. 实际命令及退出码；
4. 数据集 ID、版本、subset、权利状态、SHA-256；
5. 环境（OS、Python/Node、工具版本、GPU/driver）；
6. 测试通过/失败/跳过；
7. GPU、渲染器或真实数据是否实际运行；
8. 输出路径、Manifest、日志、报告与预览；
9. 人工验收状态（如需用户决定则保持 WAITING_USER）；
10. 剩余限制和下一项依赖任务。

任务从 `READY` 改成 `DONE` 的依据必须是上述证据，不得因为文档写完、PR 合并或静态 CI 通过就自动完成。

## 8. 总体当前状态快照（执行分支最初盘点；后续以第 9 节为准）

### 8.1 本轮已落地的代码与验证

- 已加入 `kynorbit-lab/src/kynorbit_lab/datasets.py`：按 Dataset ID / subset / version 读取 Manifest、列出数据集、显式下载、检查归档字节数与 SHA-256 / sidecar；兼容 legacy ETH3D 数据根；对下载许可、HTTPS 域名、重定向源、端口和路径穿越做限制。
- 已加入 `kynorbit-lab/scripts/dataset_manager.py`，提供 `list / fetch / verify / resolve` 命令；下载必须显式给出非商业许可确认，普通导入和 CI 不会自动下载。
- 已加入 `kynorbit-lab/tests/test_dataset_manager.py`，覆盖许可确认、未批准域名/重定向、下载原子性、Content-Length、SHA-256、路径穿越和旧目录兼容。
- GitHub Actions PR #14 Workflow #137：**PASS**；Lab 测试 **47 tests OK**；注册表/必需文件/Markdown 链接、Dashboard、compile、JSON/TOML 和 whitespace 均通过。R-001 下载、COLMAP 与官方 evaluator 步骤为 **SKIPPED**。
- 本轮没有下载 office/courtyard/facade，没有运行 GPU 重建或本地 Viewer。
- **剩余完整性任务仍未完成：** 7z 归档测试与成员清单、安全解压、解压后精确文件集合和逐文件 SHA-256、Dataset semantic preflight 与本地状态登记。当前代码不会把仅下载完成的数据当成已通过数据预检。

| 范围 | 当前判断 |
|---|---|
| P0 / P1 | DONE |
| P2 | IN_PROGRESS |
| 第一条传统重建路线 R-001 | 数值实验基本完成；用户视觉验收待定 |
| R-002 / R-003 | 未完成 |
| Benchmark 五档定义 | 已有 |
| Benchmark 五档真实数据建设 | Smoke 子集待整理；Small 的 delivery_area 已有实验数据；Medium、Long Sequence、Large-scale 未完成 |
| Benchmark B0 | DONE |
| B1.1 office/courtyard | 未下载、工具多场景参数化待做 |
| G-001 | M1 进行中；M2 未开始 |
| DP0–DP3 产品纵切片 | Dataset Manager 初版代码已实现并通过 CI；Schema、Scene Package、Viewer、Runner 尚未实现 |
| Five-tier Resolver / Integrity Pipeline | 初版 Resolver/CLI 与归档 hash 校验已实现；安全解压、解压树校验和语义 preflight 待完成 |
| P3–P5 | 按基线 DEFERRED |

**本清单的目标不是再产生更多规划文件，而是用 Task ID 驱动代码、数据、真实实验、预览、验收逐项落地。**


## 9. master 6b77bb8 DP0 状态同步（2026-12-17）

本节以当前 master `6b77bb8fbc59febd5b1ef5419bc5da2bcefd9fb2` 和 DP0 实际交付提交 `5af956c1b437e5ba1632b78ee5e813edb2791826` 为准，覆盖第 8 节中早于 DP0 的旧快照：

- **DP0 技术准备：DONE。** 已有 ADR-0012（仍 PROPOSED）、四个 Scene/Asset/Run/Quality JSON Schema、6 个有效 + 8 个无效 fixtures、坐标/单位/相机 golden tests、stdlib 校验器和 20 项契约测试（19 passed、1 个 Windows symlink 权限受限 skip）。
- **真实 R-001 Scene Package：DONE（技术包级）。** Independent 2400 px 资产已在 Git 外构建并校验；含 fused PLY、源 Poisson PLY、派生 GLB、独立 Point Cloud / Mesh Quality Reports。不是 G3 产品验收或用户视觉验收。
- **Viewer 技术验证：DONE（prototype 级）。** Three.js/WebGL2 已用合成包和真实包完成浏览器检查；npm 单测 8 项、server 测试 4 项、TypeScript/Vite build PASS。不是完整 G3 Viewer；真实视觉验收仍 WAITING_USER。
- **DP1：PARTIAL。** 已有可复现的 R-001 readiness-package 构建脚本和真实包，但通用 Asset Ingestion / Registry 尚需完善。
- **DP2：PARTIAL。** 有 Viewer 技术验证，不等于完整产品 Viewer。
- **DP3：NOT_STARTED。** Runner v0 和完整 `RunSpec → Runner → Scene Package → Viewer → Quality Report` 端到端仍未完成。
- DP0 GitHub Actions #140 PASS；该 CI 包含 56 项 Lab/DP0 合同测试、Viewer npm tests/server tests、TypeScript/Vite build 和静态检查；R-001 GPU-heavy workflows skipped。
- DP0 环境记录为 2026-12-17 当时实测值，不可当成当前实时磁盘/GPU 状态；本地 Agent 执行时必须重新检查。
- 五档 Benchmark、完整 Dataset Integrity Pipeline 和 office/courtyard 实际下载仍未完成；没有任何 B1.1 新场景下载由 DP0 CI 证明。
