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
| DEC-010 | 是否将 v0.1 Proposal 升级为基线 v1.3 / 决策固化方式 | RESOLVED：本轮不升级 v1.3；已确认稳定原则固化 ADR-0005～ADR-0011，两份 Proposal 保留细节与实施计划（2026-12-17） | 已完成 |
| DEC-011 | ETH3D B1 首批场景、角色与最小数据包 | RESOLVED：`office`+`courtyard`=Dev（B1.1 先行）、`facade`=Held-out（B1.2，冻结后只评一次）、`delivery_area`=历史开发基准；最小包仅 `*_dslr_undistorted.7z` + `*_dslr_scan_eval.7z`（ADR-0008） | 已完成；B1.1 执行待准备 |
| DEC-012 | C-001 首轮 Pilot 任务 | RESOLVED：`T01 室内房间` + `T04 参数化道具编辑` + `T05 组合场景与相机交付`（ADR-0011）；任务集已创建并冻结（v0.1）。**2026-12-18 用户视觉 rubric 记录 REJECTED**（三任务均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1；后两项低于 ≥2 门槛），需返工 editability/reproducibility 后重评；正式实验未启动 | 已记录；TR-008 返工 |
| DEC-013 | 商业可用数据路线与预算 | RESOLVED：Research / Commercial-ready 双轨制；第一阶段预算 0 美元；优先自采/程序化/明确可商用数据；付费需先提交审批（ADR-0010） | 已完成；采购另行审批 |
| DEC-014 | G-001 尺度与焦距处理 | RESOLVED：接受 Arbitrary Scene Units（不作米制精度声明）；焦距只在 build/dev 帧校准并标 ESTIMATED/ASSUMED、报告候选范围与不确定性，不得用 held-out 反复拟合；测试集与阈值已冻结。**2026-12-18 用户确认全部 5 项 M1 收口条件**；M2 规划焦距假设记录为 FOV_x 55°（候选 35°–75°，±20°，非标定）→ **M1 COMPLETE，M2 READY**（M2–M5 未开始） | 已记录；M2 待执行 |
| DEC-015 | ADR-0012 最小 Manifest 契约是否转为 ACCEPTED | RESOLVED：**2026-12-18 用户 ACCEPTED**（含 KF-002 附录五类 Dataset/Benchmark v1 契约、fixtures、golden、校验器）；`HUMAN-ACCEPTANCE.json#ADR-0012 = ACCEPTED`；可进入 DP1–DP3 | 已完成 |
| DEC-016 | 统一本地控制台（`console/`）与后台管理写操作边界 | PROPOSED（ADR-0013）：阶段一只读显示台已实现并验证（`node console/server.mjs`）；阶段二写操作（验收决定录入 / 白名单脚本 / 都不做）等待用户批准 | 下次验收决定前 |
| DEC-017 | 2026-12-18 人工验收决定记录 | RESOLVED：R-001-VISUAL = PARTIAL（known_pose PARTIAL / independent_sfm PARTIAL）；R-001-MESH-GATE = PARTIAL；ADR-0012 = ACCEPTED；G-001-RUBRIC = ACCEPTED（5 项 M1 收口确认）；C-001-PILOT-RUBRIC = REJECTED（三任务 editability=0、reproducibility=1 低于门槛；用户摘要总体单选为 ACCEPTED，经澄清按 REJECTED 记录）。全部写入 `09-dashboard/HUMAN-ACCEPTANCE.json` 并重新生成看板 | 已完成 |
| DEC-018 | G-001 M2-A held-out 单次评价结果处置（full_frame PSNR 22.963 dB < 23 dB，差 0.037 dB；静态背景 3/3 阈值通过） | OPEN：held-out 单次评价已消耗、阈值不得降低。建议把 full_frame PSNR 阈值判定移到 M3（加入猫/手动态主体与阴影后），M2-A 以静态背景阈值 + 视觉检查验收；或由用户给出其他处置。**2026-12-18：M2-B 静态分件对象 manifest 已交付**（10 个对象、代理几何/材质/provenance，dev 无损复现 M2-A，held-out 未重评）；DEC-018 本身仍 OPEN，M3 可继续准备 | 进入 M3 前 |
| DEC-019 | M3-A dev 动态基线提出的 dynamic_subject 阈值是否冻结（PSNR ≥13.0 dB、SSIM ≥0.399、LPIPS ≤0.305；来自 8 个 dev 帧 silhouette-clipped 主变体基线，状态 PROPOSED） | OPEN：建议在 M3-B/M5 评价前确认冻结或调整；冻结前 `RENDER-FIDELITY-TESTSET.json` 的 dynamic_subject 阈值保持 null；held-out 已消耗、不重评 | M3-B 评价前 |

搜索结果、仓库创建成功或规划文件都不能代替商标、域名或法律许可审查。
