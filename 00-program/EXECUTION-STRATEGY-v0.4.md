# Kynorbit 下一阶段执行战略 v0.4（Execution Strategy v0.4）

- **文档状态**：PROPOSED（规划与风险审计；不替代 `REFERENCE-BASELINE-v1.2.md`，不升级架构基线）
- **日期**：2026-12-19
- **起点**：执行分支 `execution/unified-kf-bm-tr-pd-v0.3` 头提交 `053f3d8`（PR #16，Draft，49 commits，CI success；P0 审查见 [PR-16-REVIEW.md](PR-16-REVIEW.md)）
- **上位原则**：`AGENTS.md`、`START_HERE.md`、`00-program/CHARTER.md`、`00-program/SCOPE.md`、`REFERENCE-BASELINE-v1.2.md`、ADR-0002/0003/0004/0006/0007/0012/0014
- **一句话目标**：从“工程基础设施 + 实验脚本 + Dashboard”转向“**能否真正创造、重建、理解、编辑和运行一个三维世界**”；首次令人信服地展示：从一段视频和参考图出发，构建出纹理真实、对象独立、角色可动、场景可编辑、可保存并重新加载的三维世界。

## 0. 长期目标与五项核心能力（保持不变）

AI-native 3D World Creation & Reconstruction。长期保留：

| 能力 | 名称 | 本阶段对应工作 |
|---|---|---|
| A | Create | C-001 Pilot Recovery（P1-B）；G-001 场景/角色资产构建（P2） |
| B | Reconstruct | TR-005 多相机、多场景、独立 SfM（P1-A） |
| C | Dynamic Human | G-001 M3-C/M3-D 动态角色与自动驱动（P2）；H-001 仍许可阻塞 |
| D | AI Visual Generation | 不作为本阶段主线；G-001 仅允许观测表面使用真实参考像素（ADR-0014） |
| E | Experience | G-001 M4 Runtime（P3）→ M5 验收（P4） |

不混为一谈：AI 生成、传统图形渲染、程序化建模、摄影测量、LiDAR、NeRF、Gaussian Splatting、动态人体重建是不同能力；允许 Mesh / Point Cloud / Gaussian / SDF / Rigged Character / Motion / Video 共存；不为统一 Viewer 强行转换表示（ADR-0007）。**统一的是 Scene / Asset Representation（Manifest 契约，ADR-0012），不是底层几何格式。**

## 1. 六阶段与三条主线

| 阶段 | 主题 | 主要交付 | 出口 |
|---|---|---|---|
| P0 | 工程批次收口 | PR #16 审查、证据修正、状态同步、CI/分支保护核验、主分支集成 | 稳定 master 基线；后续开发不再依赖长期悬挂的大分支 |
| P1 | 基础能力强化 | **P1-A** TR-005 多相机/多场景重建；**P1-B** C-001 Pilot Recovery | 三场景统一工具链 + 独立评价/失败原因/预览；C-001 重评通过或明确返工点 |
| P2 | 核心突破 | **G-001 M3-C** 真正 3D 动态角色；**M3-D** 自动检测/跟踪/状态驱动；测试集重规划 | 可多视角观察、真实纹理、带骨架与可触发动画的 3D 猫 + 独立阴影；无 Oracle 依赖；独立验证数据冻结 |
| P3 | 产品纵切片升级 | **G-001 M4-B** 3D 可编辑可运行 Runtime（Scene Graph / Camera / Object / Material / Character / Persistence） | 用户能编辑场景、保存、重载并继续交互（3D 视角，ADR-0012 Manifest 契约） |
| P4 | 综合能力验收 | **G-001 M5** 六维度验收 + 性能测试 + 路线决策 | 用户给出 PASS / PARTIAL / FAIL |
| P5 | 有条件的产品化与扩展 | R-002/R-003/Long Sequence/Large Scale 路线决策；Studio / C++ Core / 专业仓库保持 DEFERRED | 每条路线有 ADOPT / DEFER / REJECT 证据 |

三条并行主线：

| 主线 | 任务 | 能力 | 资源特征 |
|---|---|---|---|
| 重建主线 | TR-005 多相机 COLMAP、office 诊断、courtyard 独立 SfM、3DGS validation | B | GPU/CPU 混合，COLMAP 密集步骤吃 GPU 与磁盘 |
| 场景创造主线 | C-001 修复与重评、G-001 M3-C 3D 角色、M3-D 自动驱动 | A、C、D | Blender 离线构建（CPU/GPU 渲染）+ 检测/分割推理（GPU 小任务） |
| 产品主线 | M4-B Runtime、M5 验收、Scene Package | E | 纯前端/Node/浏览器，CPU，可与 GPU 作业并行 |

**硬约束**：本机 RTX 4060 Laptop 8 GB，采用 **GPU 作业串行调度**（同一时刻只跑一个大显存/长时作业），并记录峰值显存；CPU/前端/文档工作可并行。

## 2. P0：v0.3 Execution Batch 收口（本轮已执行审查）

依据：[PR-16-REVIEW.md](PR-16-REVIEW.md)。

- PR-16-A（已修正）：C-001 pilot provenance 由误记的 `d76ef24` 更正为真实生成器 commit `b5c1038`；复现脚本 v2 在干净 worktree 无标签重跑，18/18 字节一致、`label_injection_used=false`。
- PR-16-B（已修正）：清理 START_HERE / README / ROADMAP / G-001 README / CLOSEOUT-PLAN 中 5 处过时的 “M4/M5 未开始” 表述；未改任何验收/实验状态。
- PR-16-C（通过，4 项保留项）：无权重/原始数据入库；无敏感文件；最大新增二进制 556 KB；权利登记完整；`LICENSE-DECISION` 仍 OPEN（DEC-003）；G-001 视频权利保持 `RIGHTS_NOT_INDEPENDENTLY_VERIFIED`。
- PR-16-D：CI（run 50333796990）success；本地测试通过；**master 分支保护/rulesets 需认证，未核实** → 用户动作。
- **不合并 PR、不改 master**。等待用户决定 DEC-021（转 Ready + 合并方式 + 分支保护确认）。

## 3. P1-A：TR-005 多相机与多场景（PR-A）

**目标**：`delivery_area / office / courtyard` 三场景可用同一套工具链各自完成实验，有独立评价、失败原因与预览；随后冻结配置，启动 `facade` held-out 最终验证（facade 禁止调参）。

| Task | 内容 | 交付 | 验收标准 | 依赖 | 资源 |
|---|---|---|---|---|---|
| TR-005-A | COLMAP 多相机输入支持：支持不同图像不同 `camera_id` 与标定参数；shared-camera 与 multi-camera 两种配置；保持相机模型/图像参数/位姿对应；新增四相机合成测试（防内参错误合并） | `run_colmap_sparse.py` 多相机支持 + 合成 fixture 测试 | 合成四相机测试注册率 100%、内参逐相机匹配、shared-camera 路径回归不退化；单测 stdlib 可跑（无 GPU 依赖） | 无 | CPU，纯代码/测试 |
| TR-005-B | office 失败诊断：19/26 注册、F1@5cm 0.292；分析匹配/注册/纹理/遮挡/重叠率/配置，先定因再决定是否调参 | `04-experiments/R-001-ETH3D/OFFICE-FAILURE-DIAGNOSIS.md` + 诊断脚本/证据 | 给出至少 3 类候选原因与量化证据（匹配数、注册失败图像列表、重叠率、特征点分布），明确“可修复/不可修复/数据限制”，**不在诊断阶段改阈值** | 无 | GPU 小任务（COLMAP 稀疏），可排 P1-A 首位 |
| TR-005-C | courtyard Independent SfM：Known-Pose Dense 已有（F1@5cm 0.736，38 图 4 相机）；多相机支持后跑真正独立 Sparse → Alignment → Dense → 官方 Evaluation | 新独立运行目录 + 结果 JSON + 预览 | 独立 SfM 注册率、Sparse 点云、Dense、官方 Accuracy/Completeness/F1@1/2/5/10/20/50cm 全部独立记录；**不混用 Known-Pose 结果**；**不把点云 F1 当 Mesh 质量**；固定视角+新视角预览 | TR-005-A | GPU（COLMAP dense，需串行，显存/磁盘峰值记录） |
| TR-005-D | 每场景独立记录与统一报告：相机注册率、Sparse/Dense 质量、官方指标、Mesh 拓扑完整性、运行时间/资源、预览 | 每场景报告 + 汇总（不混合点云） | 三场景各自报告齐全、可复跑命令、配置 SHA-256；无跨场景点云合并 | TR-005-B/C | CPU |
| TR-005-E | 配置冻结 + B1.2 facade held-out（TR-006） | 冻结记录 + 一次性评价 | 仅在 A–D 完成后冻结；facade 只评一次；结果不用于调参 | TR-005-D | GPU（下载后一次运行） |

**PR-A 出口**：三场景统一工具链 + 独立评价 + 失败原因 + 预览；`TR-005` 可从 `IN_PROGRESS` 推进；`TR-006` 解除 BLOCKED（仍需下载 facade 数据）。

## 4. P1-B：C-001 Pilot Recovery（PR-B）

**当前真实状态**：`C-001-PILOT-RUBRIC = REJECTED`（instruction_following=2、visual_quality=2、editability=0、reproducibility=1；后两项低于 ≥2 门槛）。正式实验与 `DS-C001-PROCEDURAL-TASKS` 登记保持未启动。

| Task | 内容 | 交付 | 验收标准 | 依赖 | 资源 |
|---|---|---|---|---|---|
| TR-008-A | 复现性来源修复（**本轮 P0 已完成**）：真实生成器 commit、干净 worktree 重跑、源码/环境/spec SHA-256、禁止标签注入 | `c001_reproducibility.py` v2 + `reproducibility-check.json` v2 + 测试 | 3 任务 × 6 文件字节一致；`label_injection_used=false`；源码哈希与 commit 一致 | 无 | CPU |
| TR-008-B | 可编辑性证据复核：单对象选择、只改 Transform/Material、保存→重载后对象身份与未编辑对象保持不变（`c001-edit/` 现有 12/12 断言；补充与 Manifest 对象 ID 一致性的报告） | 更新后的编辑验证记录与截图 | 单对象编辑 + 保存 + 重载身份保持可复现；T04 仅 `table` 变化；不写仓库 | TR-008-A | CPU/浏览器 |
| TR-008-C | 视觉质量重跑：固定相机/光照/任务规格，重跑 T01/T04/T05（生成器不降级约束；如需改生成器须升 suite 版本 v0.2 并重冻 manifest）；不扩展 T02/T03 | 新 pilot 包 + 固定视角渲染/截图 | 同 spec+seed 逐字节可复现；固定视角截图可对比；自动断言全过 | TR-008-A | CPU |
| TR-008-D | 用户重评 T01/T04/T05 视觉 Rubric（4 维度 0–4 分） | `HUMAN-ACCEPTANCE.json` 更新 | 四项均 ≥2 才算通过；用户决定 | TR-008-B/C | 用户 |
| TR-008-E | 正式实验门禁 | 门禁记录 | 仅当 TR-008-D 通过后启动 C-001 正式实验并登记 `DS-C001-PROCEDURAL-TASKS` | TR-008-D | — |

**PR-B 出口**：T01/T04/T05 的 editability / reproducibility / visual_quality 均有可核查证据并获用户重评结论；`C-001-PILOT-RUBRIC` 状态由用户决定（本轮不自行改状态）。

## 5. P2：G-001 真正三维动态主体（PR-C）

**现状**：M1/M2 COMPLETE；M3-A 已交付（2D 抠图 + 启发式状态轨 + dev 动态基线）；M3-B 首增量已交付（2D 骨架 LBS cut-out rig + 可触发 idle/walk/pet/roll + 11 个观测阴影 sprite；dev 7/9 阈值通过，fail static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；M4-A 2D canvas compositor 已交付。**M3-B 的 2D Cut-out Rig 保留为源视角保真基线与降级方案，不再扩展为最终 3D 角色。**

### 5.1 M3-T0：测试集重规划（必须先于 M3-C 验收）

**原 8 帧 held-out 已在 M2-A 消耗，不得重用。**

| Task | 内容 | 验收 |
|---|---|---|
| M3-T0-A | 审计完整 361 帧：建模/贴图/状态轨/调参实际使用了哪些帧与时间区间 | 输出帧级使用表（build/dev/已用/未用）与泄漏分析 |
| M3-T0-B | 检查剩余帧能否形成时间独立的新验证集（相邻帧不泄漏，保留保护带） | 若可以：冻结新 build/dev/held-out + 掩码 + 评价规则（预注册后才可评价）；若不可以：采用新视频或独立序列 |
| M3-T0-C | 新视频/新序列权利审查与登记（`DATASET-REGISTRY` / `LICENSE-GATES`） | 权利状态明确；未核验前不得用于最终验收 |
| M3-T0-D | 冻结新评价规则与阈值（不得降低已冻结阈值；新集阈值须在评价前预注册） | 写入 `RENDER-FIDELITY-TESTSET.json` revision |

**硬规则**：没有独立验证数据时，M3-C/M3-D 只能报告 Dev 结果，不能宣称通过最终质量验收。

### 5.2 M3-C：真正的 3D 动态角色（Blender 离线构建 + GLB/glTF 导出 + 浏览器运行时；不强制 Unity/Unreal/Godot）

| Task | 目标 | 交付 | 验收 |
|---|---|---|---|
| M3-C1 | 真实 3D 猫几何 | 多视角形态合理的 3D mesh（GLB/glTF）+ 拓扑检查报告 | 多视角渲染形态合理、非退化/无自交爆炸、拓扑可用；**明确声明**单目视频不提供背面/腹部真实几何，未观测区域标 `inferred` / `reference_sheet_derived`；不声称恢复真实扫描 |
| M3-C2 | UV 与纹理（ADR-0014） | UV 展开 + 纹理图集 + 纹理保真审计 | 观测区域（正面/侧面/背部等 build 帧可见区域）纹理必须来自真实视频像素；未观测区域标 `inferred`；审计报告逐区域记录来源与 max abs diff/ΔE；禁止程序化/生成式木纹/毛纹替换 |
| M3-C3 | 3D Armature / Skinning | 骨骼 + 蒙皮权重 + 变形测试 | idle/walk/pet/roll 极限姿态无明显穿插/撕裂；顶点权重归一化；关节数量与面数记录 |
| M3-C4 | 真实动画 | idle / walk / pet / roll 动画 clip（GLB animation 或等价） | 可触发、可循环/一次性（roll→crouch）、与 M3-A 状态轨区间对齐；roll 姿态标推断 |
| M3-C5 | 独立动态阴影 | 3D 空间阴影（非 2D sprite 贴片）或明确标注的混合方案 | 阴影随角色空间位置与姿态变化；与真实视频阴影方向/软硬一致性检查；审计记录方法 |
| M3-C6 | 资产构建可复现 | Blender 脚本/配置 + 输入 SHA-256 + 版本记录 + 导出脚本 | 同输入可重建同哈希或记录非确定性来源；工具版本/许可登记 |

### 5.3 M3-D：从标注驱动转向自动动态理解

目标链路：`Video Frame → Detect → Track → State → 3D Animation → Render`，消除 M3-B 的 dev bbox/状态轨 Oracle 依赖。

| Task | 内容 | 验收 |
|---|---|---|
| M3-D1 | 自动猫/手检测与定位（逐帧框/掩码，标注“检测”而非手工 Oracle） | 在 dev 上报告检测召回/框误差；记录失败帧 |
| M3-D2 | 跨帧跟踪（含遮挡/重新出现） | 跟踪漂移曲线、ID 保持率、遮挡恢复案例 |
| M3-D3 | 自动状态识别（idle/walk/pet/roll）与置信度 | 与 M3-A 启发式状态轨/人工核对对比；混淆矩阵与失败案例 |
| M3-D4 | 状态 → 3D 动画驱动 + 定位 | 自动链路渲染结果（不再输入 dev bbox/状态轨）；记录与 oracle 版的差距 |
| M3-D5 | 失败案例与漂移日志 | 失败帧清单、原因分类、已知限制 |

**PR-C 出口**：M3-C 五步 + M3-D 链路交付；在**新独立验证集**（若已冻结）或仅 Dev 上报告；M5 验收材料具备；`TR-007` 状态如实更新（不把 Dev 当最终验收）。

## 6. P3：G-001 M4-B 可编辑可运行 Runtime（PR-D）

**现状**：M4-A 是 2D canvas compositor（源视角图像平面），**不是 Three.js/WebGL2 3D runtime**；无真 3D 漫游、无角色资产替换、无加载时间/内存记录。M4-B 在现有 Viewer 技术路线（TypeScript + Three.js WebGL2，不引入大型引擎为强制依赖）上完成单场景 3D 产品纵切片。

| 模块 | 必须支持 | 验收 |
|---|---|---|
| Scene Graph | 场景对象、层级、ID（与 Manifest `object_id` 一致） | 加载 G-001 场景包（M2-B 静态对象 + M3-C 角色 GLB）后对象树与 ID 完整 |
| Camera | Orbit / Pan / Zoom + 固定视角预设（源视角/总览） | 3D 视角可自由移动；固定视角可一键回到源视角 |
| Object Editor | 选择、移动、旋转、缩放（仅改选中对象） | 未编辑对象不变；保存/重载后保持 |
| Material Editor | 材质/颜色替换，保留原始纹理；按 ADR-0014 显式标 `NON_REAL` 并可一键恢复真实纹理 | 原始纹理可恢复；审计标记存在 |
| Character | 选择角色、触发 idle/walk/pet/roll、隐藏/替换 | 3D 角色动画可触发；替换为 GLB 资产可用 |
| Runtime | 基础交互、空间关系与碰撞约束（地面/墙边界） | 交互不穿墙/不悬空（按定义约束） |
| Persistence | 保存 / 重载 / 验证对象身份与数据一致性（JSON 导出导入 + 本地存储） | 重载后 object_id、transform、material 状态一致 |
| 性能记录 | 加载时间、FPS、内存/显存（可得时）、分辨率、硬件、浏览器版本 | 固定设备测量并写入报告 |

**约束**：沿用 ADR-0012 Manifest 契约；场景不是内存对象集合；资产有来源/版本/哈希；GLB/PLY 等表示各自保留正确质量报告。**出口不是页面能打开，而是用户确实能编辑场景、保存、重新载入并继续交互。**

## 7. P4：G-001 M5 综合验收（PR-E）

| 验收维度 | 重点 | 证据 |
|---|---|---|
| 源视角保真 | 视频原视角下构图、轮廓、颜色、真实纹理 | 与视频帧对比（PSNR/SSIM/LPIPS + 视觉并排） |
| 三维合理性 | 移动相机后的对象形状、空间关系、遮挡 | 多新视角渲染 + 人工检查；明确 inferred 区域 |
| 动态真实性 | 猫动作、姿态、位置、手部交互、阴影 | 自动链路动画序列 + 与视频对比 |
| 纹理一致性（ADR-0014） | 观测表面真实纹路一致；未观测标 inferred | 纹理保真审计 + 人工检查（`G-001-TEXTURE-REALISM`） |
| 可编辑性 / 可复现性 | 对象独立操作、修改后保存与重载 | 浏览器断言 + 保存/重载证据 |
| Runtime 性能 | 加载时间、FPS、内存/显存、交互响应 | 固定设备、分辨率、浏览器环境、场景复杂度 |

分别报告点云/Mesh/视觉/可交互性（保留 R-001 教训）；用户最终给出 **PASS / PARTIAL / FAIL**。

## 8. P5：Benchmark 扩展与路线决策

| 方向 | 当前策略 | 启动条件 | 决策 |
|---|---|---|---|
| R-002 VGGT-Omega | 保留候选 | 权重许可审查 + 4–6 图 Smoke | ADOPT / DEFER / REJECT |
| R-003 3DGS | 保持 PARTIAL | validation 优化、技术与许可证据充分（held-out 不重评） | ADOPT / DEFER / REJECT |
| Long Sequence | 暂不全面扩展 | G-001 M5 有效、时序处理稳定 | — |
| Large Scale | 暂不全面扩展 | Medium 多场景验证可靠 | — |
| AIST++ | 许可阻塞 | 数据/标注/SMPL 相关权利明确 | — |
| KITTI-360 | 许可阻塞 | 注册、隐私与使用条件核验 | — |
| Studio | DEFERRED | Runtime 已证明真正使用价值 | — |
| C++ Core | DEFERRED | Python/TS 有已测量的性能瓶颈 | — |
| 独立专业仓库 | DEFERRED | P3 边界和复用需求明确 | — |

不因某个模型演示效果好就升级为项目核心技术路线；每条路线需统一数据、统一评价协议、独立运行证据、许可审查。

## 9. PR 组织

| 顺序 | PR | 主要交付 | 目标 | 依赖 | 出口 |
|---|---|---|---|---|---|
| 0 | PR #16 | v0.3 Execution Batch（49 commits） | 工程基线集成 | — | 用户确认分支保护后转 Ready → 合并 |
| 1 | PR-A | TR-005 Multi-Camera（TR-005-A..E） | 多场景独立重建 | PR #16 合并（或基于其分支） | 三场景统一工具链 + 独立评价 + 预览 |
| 2 | PR-B | C-001 Pilot Recovery（TR-008-B..E） | 稳定的程序化生成 | PR #16 | 用户重评结论；正式实验门禁 |
| 3 | PR-C | G-001 M3-C / M3-D + M3-T0 | 真正 3D 动态角色与自动驱动 | PR #16；M3-T0 完成 | M3 真实 3D 资产 + 自动链路 + 新验证集 |
| 4 | PR-D | G-001 M4-B Runtime | 场景可编辑可运行 | PR-C（稳定 3D 资产与接口） | 用户可编辑/保存/重载/继续交互 |
| 5 | PR-E | G-001 M5 | 完整验收与性能报告 | PR-D | 用户 PASS / PARTIAL / FAIL |

- PR-A 与 PR-B 可并行；PR-C 可同步设计与做资产实验，但 GPU 任务排队；PR-D 必须依赖稳定三维资产与角色接口。
- **不建立涵盖所有后续任务的超大 PR**；每个 PR 明确目标、输入、代码、实验、证据、失败项、验收条件。

## 10. 依赖关系与资源冲突

```
PR #16 (P0 收口)
 ├─ PR-A  TR-005-A (CPU) ─┬─ TR-005-B office 诊断 (GPU 小) ──┐
 │                         └─ TR-005-C courtyard 独立 SfM (GPU 大) ── TR-005-D (CPU) ── TR-005-E facade held-out (GPU, 仅一次)
 ├─ PR-B  TR-008-A (done) ─ TR-008-B (浏览器/CPU) ─ TR-008-C (CPU) ─ TR-008-D (用户重评) ─ TR-008-E (门禁)
 └─ PR-C  M3-T0 审计 (CPU) ─┬─ M3-C1/C2 (Blender 离线构建, CPU/GPU 渲染)
                            ├─ M3-C3/C4 (Blender/CPU)
                            ├─ M3-C5 阴影 (GPU/CPU)
                            └─ M3-D1..D3 检测/跟踪/状态 (GPU 推理，SAM/torch)
                                 └─ M3-D4 驱动渲染 (CPU/GPU 小)
                                      └─ PR-D M4-B Runtime (前端/CPU，可与 GPU 作业并行)
                                           └─ PR-E M5 验收 (GPU 渲染评价 + 用户)
```

**GPU 串行队列建议**（RTX 4060 Laptop 8 GB，一次一个）：

1. TR-005-B office 诊断（小）
2. TR-005-C courtyard 独立 SfM-Dense（大，峰值显存/磁盘记录）
3. M3-T0 审计（CPU）后：M3-D1..D3 检测/跟踪/状态（GPU 推理，短时）
4. M3-C 离线构建与渲染（Blender；如用 GPU 渲染则与上项互斥）
5. R-003 validation-only 优化（低优先，不碰 held-out）
6. TR-005-E facade held-out（配置冻结后，仅一次）
7. M5 渲染评价

CPU/前端/文档/测试工作（TR-005-A 代码与合成测试、TR-008-B/C、M3-T0、M4-B 前端）可并行；任何 GPU 作业运行前记录显存/磁盘预期，运行后记录峰值与耗时到 `GPU-JOB-STATUS.json`。

## 11. 风险审计

| ID | 风险 | 严重度 | 触发信号 | 缓解 / 控制 |
|---|---|---|---|---|
| R-01 | 证据/来源失真（如 C-001 旧 commit 标签注入） | 高 | 报告中的 commit/哈希与实际执行代码不一致 | 复现必须来自真实 commit 的干净 checkout，禁止标签注入；记录源码 SHA-256/环境/spec 哈希；审查时抽查证据链（PR-16-A 已示范） |
| R-02 | held-out 泄漏/重用（8 帧已在 M2-A 消耗） | 高 | M3 直接复用旧 held-out 或相邻帧 | M3-T0 先做 361 帧使用审计；无独立划分则用新视频/序列并权利审查；否则只报告 Dev |
| R-03 | 违反 ADR-0014 纹路真实性 | 高 | 观测区域使用程序化/生成式/设定图纹理 | 纹理保真审计脚本 + provenance 标注（`inferred` / `reference_sheet_derived`）+ M5 人工检查 |
| R-04 | 把推断几何当实测 3D（单目视频无法恢复背面/腹部） | 高 | 文档/汇报出现“真实扫描/完整重建”措辞 | 明确声明：目标是有合理三维结构、可编辑、可运行并保持观测区域真实外观；未观测部位一律标 inferred；不作扫描级声明 |
| R-05 | Oracle 依赖（dev bbox / 状态轨）冒充自动理解 | 高 | 演示仍手动输入角色位置/状态 | M3-D 明确去除 Oracle；对比自动 vs Oracle 差距并记录失败帧/漂移 |
| R-06 | 为过阈值擅自改冻结标准 | 高 | 阈值/测试集在评价后被修改 | 阈值冻结；新测试集评价前预注册；held-out 只评一次；任何改动走 DEC/ADR |
| R-07 | 2D 代理资产被描述为 3D / 2D compositor 被描述为 3D runtime | 中 | 文档或 PR 描述越界 | 状态与限制如实标注（M4-A 已标注）；M4-B 以 3D 视角/Scene Graph 验收 |
| R-08 | 新工具/权重许可不清（Blender、SAM、新模型） | 中 | 引入未登记依赖/权重 | 按 AGENTS.md 记录体量/来源/用途/许可；更新 `LICENSE-GATES.json`；Blender 仅作离线工具，不打包分发 |
| R-09 | GPU 资源争抢 / 8 GB 显存不足 | 中 | 并发 GPU 作业、OOM、超时 | 串行调度；小任务优先；记录峰值显存；必要时降分辨率并在报告声明 |
| R-10 | 仓库体积膨胀（39 MB G-001 artifacts + 证据 PNG） | 中 | 新增大二进制/视频入库 | `.gitignore` 规则；M3-C GLB/纹理控制体量或放仓库外登记 SHA-256；合并前检查 diff |
| R-11 | 范围蔓延（Studio、C++ Core、新框架） | 中 | 提前重构/引入大引擎 | 保持 DEFERRED 门禁；需要时先写 ADR；不因演示效果升级技术路线 |
| R-12 | 分支保护/rulesets 未核实即合并 | 中 | master 缺必需检查 | P0 出口前用户确认；PR #16 合并前再次核实 CI 结果 |
| R-13 | C-001 重评仍不过（visual_quality=2） | 中 | 仅修 editability/reproducibility 后视觉仍不达标 | TR-008-C 固定相机/光照/规格重跑；必要时升 suite 版本并如实说明；不自行改状态 |
| R-14 | 文档/状态再次漂移（如本轮 5 处过时表述） | 低 | 多处 “未开始/已交付” 矛盾 | 每轮收口检查 START_HERE/README/ROADMAP/README/ACCEPTANCE/TRACKER/JSON 一致性；生成器重跑 + `validate_program.py` |

## 12. 每项重大工作的交付标准（9 项）

1. 可运行代码；2. 可复现运行命令；3. 输入与配置 SHA-256；4. 输出资产和报告；5. 自动化测试结果；6. 失败案例与已知限制；7. 视觉证据；8. 用户需要决定的事项；9. 明确的下一阶段依赖。

同时遵守 AGENTS.md 结果真实性要求：区分静态检查通过 / 运行成功 / GPU 渲染成功 / 视觉验收通过 / 几何准确 / 许可允许商用；不伪造 `last_verified_at`、Commit SHA、测试结果或校验值。

## 13. 待用户决定（见 `09-dashboard/OPEN-DECISIONS.md`）

| ID | 决定 | 建议 |
|---|---|---|
| DEC-021 | PR #16 处置：确认 master 分支保护/rulesets；是否转 Ready for review；合并方式（建议 merge commit 保留历史提交）；是否授权合并 | 先由用户在 GitHub 确认分支保护；确认后转 Ready 并合并 |
| DEC-022 | G-001 M3-C 路线确认：Blender 离线构建 + GLB/glTF 导出 + 浏览器运行时；2D cut-out 保留为基线/降级；不强制 Unity/Unreal/Godot | 同意即按 P2 启动 M3-T0 审计与 M3-C1 |
| DEC-023 | G-001 新独立验证数据：原 8 帧 held-out 已消耗；是否提供新视频/独立序列（及权利审查），否则 M3 仅报告 Dev | 先做 M3-T0 审计再定；若无可用的独立序列，接受 Dev-only 报告并如实标注 |
| DEC-024 | C-001 重评：用 `c001-edit/index.html` + `reproducibility-check.json` v2 重评 T01/T04/T05 四项 0–4 分 | 在 TR-008-B/C 完成后统一重评 |

## 14. 本轮不做的事

- 不合并 PR #16、不修改 master、不转 Ready（等待 DEC-021）。
- 不启动 TR-005、M3-C/M3-D、M4-B、M5 的实际开发或 GPU 作业（本轮只交付计划、P0 审查与证据修正）。
- 不修改任何冻结阈值、验收状态、`WAITING_USER / PARTIAL / REJECTED / BLOCKED_LICENSE` 状态。
- 不下载新数据、不扩大任何许可用途、不重构架构、不引入新依赖或模型权重。
- 不修改 `REFERENCE-BASELINE-v1.2.md`。
