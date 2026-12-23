# 待决事项

| ID | 决策 | 当前状态 | 建议完成时机 |
|---|---|---|---|
| DEC-001 | Kynorbit 名称、GitHub owner 和总控仓库 | RESOLVED：`Vin535LFJ/Kynorbit`，默认分支 `master` | 已完成 |
| DEC-002 | 总控仓库公开还是 Private | RESOLVED：当前远端为 Public | 已完成 |
| DEC-003 | 代码与文档许可证 | OPEN：保留 `LICENSE-DECISION.md`，不默认授予许可 | 发布专业代码前 |
| DEC-004 | 首个实验是否选 ETH3D `delivery_area` | RESOLVED：选定为 R-001，限符合 CC BY-NC-SA 4.0 的非商业研究；下载前须确认用途 | 下载前 |
| DEC-005 | 本机 GPU/驱动/CUDA 环境 | RESOLVED：WSL2 Ubuntu 24.04 + RTX 4060 Laptop 8GB，8 逻辑 CPU / 约 24GB RAM，COLMAP 3.13.0 CUDA（2026-12-16 G0 实测） | 已完成 |
| DEC-006 | 实验数据存储位置与备份策略 | PARTIAL：位置已定在仓库外（`D:/KynorbitData` / `D:/KynorbitRuns` / `D:/KynorbitHandoff`），仅 Git 跟踪 manifest；正式备份策略仍 OPEN | 后续补充 |
| DEC-007 | 专业仓库状态同步采用 PR 还是 dispatch | DEFERRED：先手动更新 + PR 审核 | 专业仓库创建后 |
| DEC-008 | 是否创建 `kynorbit-recon` | PENDING_USER_DECISION：R-001 证据已具备，P3 专业拆分仍 DEFERRED，等待用户决定 | P3 评估时 |
| DEC-009 | `kynorbit-lab` 独立仓库创建时间 | RESOLVED：当前先放在总控仓库 `kynorbit-lab/`；用户准备好后自行推送独立仓库 | 用户准备拆分时 |
| DEC-010 | 是否将 v0.1 Proposal 升级为基线 v1.3 / 决策固化方式 | RESOLVED：本轮不升级 v1.3；稳定原则由 ADR-0005～ADR-0011 固化；旧 Proposal 于 2026-12-23 信息架构收敛时确认已被权威战略/架构文档覆盖并归档删除 | 已完成 |
| DEC-011 | ETH3D B1 首批场景、角色与最小数据包 | RESOLVED：`office`+`courtyard`=Dev（B1.1 先行）、`facade`=Held-out（B1.2，冻结后只评一次）、`delivery_area`=历史开发基准；最小包仅 `*_dslr_undistorted.7z` + `*_dslr_scan_eval.7z`（ADR-0008） | 已完成；B1.1 执行待准备 |
| DEC-012 | C-001 首轮 Pilot 任务 | RESOLVED：`T01 室内房间` + `T04 参数化道具编辑` + `T05 组合场景与相机交付`（ADR-0011）；任务集已创建并冻结（v0.1）。**2026-12-18 用户视觉 rubric 记录 REJECTED**（三任务均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1；后两项低于 ≥2 门槛），需返工 editability/reproducibility 后重评；正式实验未启动 | 已记录；TR-008 返工 |
| DEC-013 | 商业可用数据路线与预算 | RESOLVED：Research / Commercial-ready 双轨制；第一阶段预算 0 美元；优先自采/程序化/明确可商用数据；付费需先提交审批（ADR-0010） | 已完成；采购另行审批 |
| DEC-014 | G-001 尺度与焦距处理 | RESOLVED：接受 Arbitrary Scene Units（不作米制精度声明）；焦距只在 build/dev 帧校准并标 ESTIMATED/ASSUMED、报告候选范围与不确定性，不得用 held-out 反复拟合；测试集与阈值已冻结。**2026-12-18 用户确认全部 5 项 M1 收口条件，M1 COMPLETE；M2 后续于 2026-12-18 完成**（详见 G-001 README 和 M2 证据） | 已记录；M2 待执行 |
| DEC-015 | ADR-0012 最小 Manifest 契约是否转为 ACCEPTED | RESOLVED：**2026-12-18 用户 ACCEPTED**（含 KF-002 附录五类 Dataset/Benchmark v1 契约、fixtures、golden、校验器）；`HUMAN-ACCEPTANCE.json#ADR-0012 = ACCEPTED`；可进入 DP1–DP3 | 已完成 |
| DEC-016 | 统一本地控制台（`console/`）与后台管理写操作边界 | PROPOSED（ADR-0013）：阶段一只读显示台已实现并验证（`node console/server.mjs`）；阶段二写操作（验收决定录入 / 白名单脚本 / 都不做）等待用户批准 | 下次验收决定前 |
| DEC-017 | 2026-12-18 人工验收决定记录 | RESOLVED：R-001-VISUAL = PARTIAL（known_pose PARTIAL / independent_sfm PARTIAL）；R-001-MESH-GATE = PARTIAL；ADR-0012 = ACCEPTED；G-001-RUBRIC = ACCEPTED（5 项 M1 收口确认）；C-001-PILOT-RUBRIC = REJECTED（三任务 editability=0、reproducibility=1 低于门槛；用户摘要总体单选为 ACCEPTED，经澄清按 REJECTED 记录）。全部写入 `09-dashboard/HUMAN-ACCEPTANCE.json` 并重新生成看板 | 已完成 |
| DEC-018 | G-001 M2-A held-out 单次评价结果处置（full_frame PSNR 22.963 dB < 23 dB，差 0.037 dB；静态背景 3/3 阈值通过） | RESOLVED（2026-12-18 用户采纳建议）：M2-A 以静态背景阈值 + 视觉检查验收（`G-001-M2A-GATE` = ACCEPTED）；full_frame PSNR 阈值判定移到 M3（加入猫/手动态主体与阴影后）；held-out 已消耗、不降低阈值、不重评 | 已完成 |
| DEC-019 | M3-A dev 动态基线提出的 dynamic_subject 阈值是否冻结（PSNR ≥13.0 dB、SSIM ≥0.399、LPIPS ≤0.305） | RESOLVED（2026-12-18 用户采纳建议）：**FROZEN**，写入 `RENDER-FIDELITY-TESTSET.json#metrics.thresholds.dynamic_subject`（`G-001-DYNAMIC-THRESHOLDS` = ACCEPTED）；M3-A dev 基线三项均通过；held-out 不重评 | 已完成 |
| DEC-020 | 模型纹路与真实参考一致性（用户 2026-12-18 硬性要求：“模型的纹路一定要跟真实一致”） | RESOLVED：固化为 **ADR-0014（ACCEPTED）** 硬性质量要求；观测表面必须使用真实参考像素，禁止程序化/风格化/生成式替换；未观测区域只能标 inferred；必须提供纹理保真审计；M5 验收含纹路一致性人工检查项（`G-001-TEXTURE-REALISM` = HARD_REQUIREMENT）。首轮审计：M2-B 10/10 对象、M3-A 17/17 抠图逐像素精确；猫三视图设定图与视频真猫平均色差 ΔE76 15.76 / 7.19 / 7.26（front/side/back），故观测视角猫纹路以 build 帧真实视频像素为准、设定图仅用于未见视角/形状并标 reference_sheet_derived | 已记录；M3-B/M4/M5 执行 |
| DEC-021 | PR #16 收口与合并处置：用户明确授权合并；三个原始 review threads 已全部 resolved；R-003 split leakage、Dataset Integrity fail-open、C-001 Z-face normals 已修复；最终 HEAD `684be29` 的 CI run `50781391064` = SUCCESS（254 Python tests OK/1 skipped，Viewer 8/8，build PASS）；PR #16 已于 2026-12-21 以 merge commit `2a153167789d29bdba093de57bc31d9fb471399d` 合并至 master | **RESOLVED**：采用 merge commit 保留执行批次历史；GitHub merge API 接受合并。当前连接器未提供独立读取 branch protection/rulesets 的能力，因此未对规则配置本身作声明；未绕过 GitHub merge API 检查 | 2026-12-21 |
| DEC-022 | G-001 M3-C 3D 角色路线（v0.4 P2）：Blender 离线资产构建 + GLB/glTF 导出 + 浏览器运行时；2D cut-out rig 保留为源视角基线/降级方案；不引入 Unity/Unreal/Godot 为强制依赖；M3-T0 测试集重规划先于 M3-C 验收 | **PENDING_USER_DECISION**（建议同意）：确认路线与工具边界；Blender/新权重按 AGENTS.md 登记来源/版本/许可 | 启动 P2 前 |
| DEC-023 | G-001 新独立验证数据（v0.4 P2）：原 8 帧 held-out 已于 M2-A 消耗，不得重用；361 帧划分审计（M3-T0）后才能确定是否有时间独立的剩余帧 | **PENDING_USER_DECISION**：是否提供新视频/独立序列（并完成权利审查登记）；若无法提供，M3-C/M3-D 只报告 Dev 结果、不宣称最终质量验收通过 | M3-T0 审计后、M3-C 验收前 |
| DEC-024 | C-001 Pilot 重评（v0.4 P1-B）：历史 v0.1.0 pilot provenance 仍指向生成器 commit `b5c1038`；2026-12-21 generator 0.1.1 修复 Z-face normals，`c001_reproducibility.py` 升级 v3，按历史 source hash 验证旧 pilot，不把旧输出重标为新生成 | **PENDING_USER_DECISION**：待 TR-008-B/C 完成后用 `c001-edit/index.html` + 新生成器 0.1.1 的独立输出 + `reproducibility-check.json` v3 重评 T01/T04/T05 四项 0–4 分；旧 pilot 仍为 REJECTED，不能把旧 GLB 当作已修复 | P1-B 执行中 |


| DEC-025 | Scene Graph / Object Instance / Runtime Persistence 契约（ADR-0015）：Asset ID 与 Object ID 分离；Scene Manifest v1 保持封闭，新增独立版本化 Runtime Scene Document；持久化 Scene Graph 与临时 Runtime State 分离；Scene Store 独立、原子写入并执行 Scene Version 检查；Save 创建新 Scene Version | **RESOLVED / ACCEPTED（2026-12-21）**：项目负责人批准；正式记录见 `07-decisions/ADR/ADR-0015-SCENE-GRAPH-AND-RUNTIME-PERSISTENCE.md`。RT-004 生产 Schema/Validator/Fixtures 已于 2026-12-23 合并（2da814a8），CI 通过；Viewer Runtime/编辑/持久化仍未由此自动完成 | 已完成决策与生产契约；后续按 Vertical Slice 需求推进 |
| DEC-026 | Runtime v0.1 产品范围、Transform 契约与实施顺序：复用现有 Viewer/Scene Package；GLB/Mesh 完整对象编辑，PLY 首期只读，Gaussian/NeRF 保留原生表示；右手系、Y-up、米、Column Vector、`L=T×R×S`、`W_child=W_parent×L_child`、JSON Row-major、Quaternion wxyz；资产坐标显式适配；删除父节点时子节点重挂并保持世界变换；专业实验并行 | **RESOLVED / ACCEPTED（2026-12-21）**：项目负责人批准；正式记录见 ADR-0015。RT-004 已合并；后续 Runtime 模块不机械按 RT-005→RT-009 全量推进，按 Vertical Slice 001 最小需求裁剪 | 已完成决策；RT-005 仅在切片证明需要时启动 Lite |


| DEC-027 | Kynorbit 长期平台方向与阶段交付策略：保持长期混合 3D 世界创建/重建/组织/体验平台远景；近期采用垂直切片优先，每阶段同时交付技术能力、模块和真实端到端场景；RT-004 合并后，RT-005 仅按 Vertical Slice 001 需求启动 Lite 范围；选择性采纳 Qoder 外部复核建议并纳入 DELIVERY-ROADMAP-v1.0.md | **RESOLVED / ACCEPTED（2026-12-23）**：项目负责人明确选择 Hybrid + Vertical Slice First；RT-004 PR #24 已获授权并合并（`2da814a8`）；不自动全量推进 RT-006～RT-009；阶段执行入口为 `00-program/DELIVERY-ROADMAP-v1.0.md` | 已完成战略决策；Stage 1 定义 Vertical Slice 001 |

搜索结果、仓库创建成功或规划文件都不能代替商标、域名或法律许可审查。


| DEC-028 | 仓库信息架构与过程文档收敛：只保留一套战略/架构/阶段路线/活动 Backlog/研发流程；经验集中到知识索引；路线调整写入 Changelog；删除重复规划、旧执行 Tracker、一次性交接/审查过程文件及无独有内容的死分支 | **PARTIAL（2026-12-23）**：文档、看板和工作流收敛已提交 PR #25；`docs/external-review-2026-12-23`、`proposal/hybrid-world-platform-v0.1` 已完成内容级核验并确认无独有交付，`chore/project-information-architecture-cleanup` 与当时 master 完全同提交。以上 Git refs 尚未删除（当前连接未提供 delete-ref 操作）；待仓库管理员完成分支删除后再关闭此项。有效 ADR、Registry、实验/数据/质量证据、源码、Schema、Fixtures、测试和人工验收均保留 | PR #25 CI 与分支 ref 删除完成后关闭 |
