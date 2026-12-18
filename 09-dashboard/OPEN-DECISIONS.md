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
| DEC-012 | C-001 首轮 Pilot 任务 | RESOLVED：`T01 室内房间` + `T04 参数化道具编辑` + `T05 组合场景与相机交付`（ADR-0011）；任务集尚未创建 | C-001 正式启动前 |
| DEC-013 | 商业可用数据路线与预算 | RESOLVED：Research / Commercial-ready 双轨制；第一阶段预算 0 美元；优先自采/程序化/明确可商用数据；付费需先提交审批（ADR-0010） | 已完成；采购另行审批 |
| DEC-014 | G-001 尺度与焦距处理 | ACCEPTED_LIMITATION：接受 Arbitrary Scene Units（不作米制精度声明）；焦距在开发帧上拟合并标 ESTIMATED/ASSUMED、报告候选范围与不确定性，不得用最终 held-out 测试帧反复拟合；M1 仍 IN_PROGRESS，冻结 `RENDER-FIDELITY-TESTSET.json` 后才可进入 M2 | 已记录；M1 后续执行 |
| DEC-015 | ADR-0012 最小 Manifest 契约是否转为 ACCEPTED | PROPOSED：4 类 Schema、fixtures、golden tests、校验器与真实 R-001 场景包已实现并通过验证；等待用户/评审确认后转 ACCEPTED，之后进入 DP1–DP3 | DP0 评审时 |
| DEC-016 | 统一本地控制台（`console/`）与后台管理写操作边界 | PROPOSED（ADR-0013）：阶段一只读显示台已实现并验证（`node console/server.mjs`）；阶段二写操作（验收决定录入 / 白名单脚本 / 都不做）等待用户批准 | 下次验收决定前 |

搜索结果、仓库创建成功或规划文件都不能代替商标、域名或法律许可审查。
