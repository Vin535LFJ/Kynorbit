# START HERE — Kynorbit

## 项目定位

Kynorbit 是 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

权威基线：[REFERENCE-BASELINE-v1.2.md](00-program/REFERENCE-BASELINE-v1.2.md)。

规划提案（v0.1，未生效，需用户确认后才能升级为基线/ADR）：

- [Benchmark Suite 规划 v0.1](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)
- [总体架构与技术栈提案 v0.1](00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)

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
| G-001 | M1 深度探针完成 | VR 优先；相对深度、不确定性、时间一致性与相机/尺度仍待解析 |
| C-001 | PLANNED | AI 程序化环境；正式实验前必须先建立 [C-001 Procedural Task Suite](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)（5 个任务，首轮 2–3 个 Pilot；本轮不登记数据集条目） |
| H-001 | PLANNED | AIST++ 动作恢复与 Rig Retargeting |
| D-001 | PLANNED | KITTI-360 动态道路场景 |

## 当前执行顺序

1. **G0 / R-001**：Runner 回归测试已在 CI 通过；Known-Pose 与 Independent SfM-Dense（1200/2400px）及官方评价均已完成，详见 [G0 收口报告](04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md)；等待用户查看预览并给出视觉验收结论。后续新运行仍必须使用独立目录，不覆盖历史结果。
2. **G1 / R-003**：在一致 COLMAP 坐标系下开展 Splatfacto；held-out 图像不得参与训练或调参。
3. **G2 / R-002**：核验 VGGT-Omega 代码与精确 checkpoint 权利；通过许可门槛后做小规模 Smoke Test。
4. **G-001**：继续 M1 分割、平面、相机、尺度、不确定性和时序检查；M2 前必须冻结渲染一致性测试集和 pilot 阈值。
5. **G3**：R-001 或 R-003 形成稳定资产后，建设最小 Runner、Scene Manifest、Asset Registry、Viewer 和 Quality Report。
6. **G4 / C-001**：AI 程序化环境；正式实验前必须先建立 C-001 Procedural Task Suite（5 个任务，首轮 2–3 个 Pilot，任务规格/自动检查/视觉 rubric/版本与哈希齐备）。
7. **D-001**：保留 KITTI-360 短序列动态道路重建。
8. **G5 / H-001**：人体 Pose、SMPL 类恢复、Rig Retargeting。
9. **G6**：后续按具体任务接入物理模拟、World Model 或 VLA。

资源有限时，不同时让多个高负载实验占用 GPU。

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

G-001 当前先做 VR（视频 + 匹配参考图）；V-only 和 I-only 不阻塞当前交付。M1 深度为相对逆深度，当前没有校准置信度或米制尺度。未确认尺度锚点时只能使用任意场景单位。用户授权公开上传供专家讨论不等于上游内容许可或商业使用许可。

## 研发纪律

- 每项实验预先定义问题、输入、许可、工具/权重版本、配置、资源、指标、阈值和失败条件。
- 代码许可、模型权重许可、数据许可、输出和 API 条款分别核验。
- Runtime PASS 不等于 Quality PASS；人工视觉验收由用户决定。
- 只有实际复用才提取公共底座；只有稳定职责边界和维护收益才拆分仓库。
- CI 只说明该次 Workflow 实际执行的步骤通过；被 skip 的重型实验不能算作已重跑。
