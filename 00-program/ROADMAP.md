# Kynorbit 路线图

本文件保留 Kynorbit 的 Program Roadmap（P0–P5）。当前具体工程任务另用 Engineering Gates（G0–G6）管理，二者不可互相替代。

## Program Roadmap：P0–P5

| 阶段 | 状态 | 目标 | 出口条件 | 当前证据 / 说明 |
|---|---|---|---|---|
| P0 总控初始化 | DONE | 总控仓库、注册表、规范和验证流程 | 仓库结构、注册表、Agent 规范可用 | P0 validation PASS，基线 commit 7911b1c |
| P1 实验基础设施 | DONE | 建立自包含实验工作区、脚手架和环境记录 | 至少一项实验可被完整复现 | kynorbit-lab/ACCEPTANCE.md；CI 49483027867 / 49484872709 |
| P2 能力验证 | IN_PROGRESS | 验证 R/H/D/C 原始四个最小实验，并纳入 G-001 跨领域补充实验 | 形成量化结果、视觉验收、适用边界和 ADOPT/DEFER/REJECT 决策 | R-001 已完成 Sparse、Known-Pose Dense、Independent SfM→Dense（1200/2400px）与官方 fused 点云评价，用户视觉验收 PENDING（见 G0-CLOSEOUT-REPORT.md）；G-001 M1 第二步完成（配准/语义分割/30 帧掩码/相机证据/不确定性代理/时序一致性），M1 仍 IN_PROGRESS（焦距未确定、无绝对尺度锚点、未进入 M2）；H-001、D-001、C-001 仍待实验 |
| P3 专业项目拆分 | DEFERRED | 根据实验结果决定是否拆分 Recon / Motion / Forge 等专业项目 | 专业边界、输入输出、依赖、版本和测试稳定，且拆分有维护收益 | 不由某一实验自动触发 |
| P4 公共底座 | DEFERRED | 从真实复用中提取稳定共享契约 | 至少两个不同实验真实复用同一接口 | 不预先创建 kynorbit-core |
| P5 Studio | DEFERRED | 建立统一预览、编辑、对照、标注和验收工作台 | 表示与编辑契约成熟且有真实工作流需要 | 不等于 G3 最小 Viewer |

## Engineering Gates：G0–G6

以下是执行关卡，不修改 P0–P5 的宏观路线。

| 关卡 | 内容 | 出口条件 |
|---|---|---|
| G0 | R-001 传统重建收口 | Known-Pose Dense 与 Independent SfM-Dense 分开验收；Mesh 独立检查；视觉验收；Runner 和状态同步 |
| G1 | R-003 3DGS | 坐标一致、训练/测试视角分离、Gaussian 导出、新视角评价和性能记录 |
| G2 | R-002 VGGT-Omega | 权重/许可核验、Smoke Test、完整或窗口推理、Sim(3) 对齐、官方几何和原生尺度报告 |
| G3 | 最小 Vertical Slice | 对 R-001 或 R-003 的真实资产，打通 Runner、Manifest、Asset Registry、Viewer、Quality Report |
| G4 | C-001 程序化创造 | 至少一个 AI 可生成、运行、修改和复现的互动环境 |
| G5 | H-001 人物动态 | 动作恢复、Rig Retargeting 和角色驱动得到验证 |
| G6 | 物理和智能交互 | 对一个明确任务完成状态、动作、模拟/预测、反馈和评价闭环 |

G1 与 G2 是独立实验，不要求严格串行。G3 不需要等待 R-002 完成。G-001 是 P2 中的跨领域实验，使用自身 M1–M5 子阶段推进，不因 G0–G6 编号而遗漏。

## P2 实验矩阵

| 实验 ID | 领域 | 能力映射 | 目标 | 当前状态 |
|---|---|---|---|---|
| R-001 | ETH3D 静态重建 | B | 传统 SfM/MVS 基线 | Known-Pose Dense 与 Independent SfM→Dense（1200/2400px）已运行并完成官方 fused 点云评价；用户视觉验收 PENDING |
| R-002 | VGGT-Omega | B | AI 几何恢复对照 | 待权重/许可/硬件 Smoke Test |
| R-003 | 3DGS / Splatfacto | B、E | 高保真神经场景表示 | 计划独立实验 |
| G-001 | 单视频/参考图到可编辑可玩场景 | A、B、D、E | 源视角渲染一致、对象可编辑、场景可玩 | 已获取视频和参考图；M1 第二步完成（配准/语义分割/30 帧掩码/相机证据/不确定性代理/时序一致性）；M1 仍 IN_PROGRESS，焦距未确定、无绝对尺度锚点、未进入 M2 |
| C-001 | Language-to-Procedural Environment | A、E | AI 生成代码化环境 | PLANNED |
| H-001 | AIST++ Dance to Editable Motion | C、E | 动作恢复和 Retargeting | PLANNED |
| D-001 | KITTI-360 Road Scene Reconstruction | B（动态场景） | 相机/LiDAR/位姿与静动态分离 | PLANNED |

D-001 的 D 是实验编号，不代表 D · AI Visual Generation 能力。AI 图片/视频生成能力 D 继续保留在技术地图中，根据实际任务接入模型，不强制另设一个大型实验。

## 当前执行优先级

1. G0：R-001 实验执行与数值评价完成（Known-Pose 与 Independent SfM→Dense 1200/2400px），等待用户视觉验收；Runner 修复与状态同步已完成，见 `04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md`。
2. G1：使用已知相机和同坐标系 COLMAP Sparse 点云开展 R-003；不等待 R-002。
3. G2：独立进行 VGGT-Omega 许可核验和小规模 Smoke Test；资源有限时不与 G1 同时占用 GPU。
4. G-001：M1 保持 IN_PROGRESS（第二步完成配准、语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转证据、不确定性代理、30 帧静态背景时序一致性）；剩余项：记录 Arbitrary Scene Units 限制、焦距规划假设（开发帧拟合须标 ESTIMATED/ASSUMED，不得用最终 held-out 测试帧反复拟合）、三帧侧躺猫掩码改进、冻结 `RENDER-FIDELITY-TESTSET.json` 后再进入 M2。
5. G3：R-001 或 R-003 形成稳定真实资产后，开发最小 Viewer 和数据工作流；不等待 R-002。
6. G4：C-001 程序化创造。
7. G5：H-001 动态人物，默认排在 C-001 后。
8. D-001：保留在 P2，选择 KITTI-360 短序列，按资源安排；不能从计划中删除。
9. G6：物理、World Model、VLA 长期按具体任务接入，不提前建设。

更新时间：2026-12-17。具体状态以实验注册表和每次 Run Manifest 为准。
