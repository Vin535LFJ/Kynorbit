# Kynorbit 路线图

本文件保留 Kynorbit 的 Program Roadmap（P0–P5）。当前具体工程任务另用 Engineering Gates（G0–G6）管理，二者不可互相替代。

## Program Roadmap：P0–P5

| 阶段 | 状态 | 目标 | 出口条件 | 当前证据 / 说明 |
|---|---|---|---|---|
| P0 总控初始化 | DONE | 总控仓库、注册表、规范和验证流程 | 仓库结构、注册表、Agent 规范可用 | P0 validation PASS，基线 commit 7911b1c |
| P1 实验基础设施 | DONE | 建立自包含实验工作区、脚手架和环境记录 | 至少一项实验可被完整复现 | kynorbit-lab/ACCEPTANCE.md；CI 49483027867 / 49484872709 |
| P2 能力验证 | IN_PROGRESS | 验证 R/H/D/C 原始四个最小实验，并纳入 G-001 跨领域补充实验 | 形成量化结果、视觉验收、适用边界和 ADOPT/DEFER/REJECT 决策 | R-001 已完成 Sparse、Known-Pose Dense、Independent SfM→Dense（1200/2400px）与官方 fused 点云评价；2026-12-18 用户视觉验收记录 PARTIAL（点云 PARTIAL、Mesh 门槛 PARTIAL）；ADR-0012 ACCEPTED；G-001 M1/M2 COMPLETE、M3 IN_PROGRESS（5 项收口确认通过，规划焦距 FOV_x 55° ESTIMATED/ASSUMED，无绝对尺度锚点；M2-A gate ACCEPTED per DEC-018，M2-B 静态分件对象 manifest 已交付；M3-A 动态主体资产与 dev 动态基线已交付，dynamic 阈值已冻结 per DEC-019；M3-B 首增量已交付（2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 观测阴影，dev 7/9 阈值通过、2 项未过）；M4-A 代码原生 2D compositor 运行时 + scene.json 已交付（浏览器断言 18/18 PASS）；ADR-0014 纹路真实性硬性要求生效）；C-001 首轮 pilot 视觉 rubric REJECTED（editability=0、reproducibility=1 低于门槛，需返工）；H-001、D-001 仍待实验/许可 |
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
| R-001 | ETH3D 静态重建 | B | 传统 SfM/MVS 基线 | Known-Pose Dense 与 Independent SfM→Dense（1200/2400px）已运行并完成官方 fused 点云评价；2026-12-18 用户视觉验收 = PARTIAL（点云 PARTIAL、Mesh 门槛 PARTIAL）；B1.1 courtyard 独立多相机 SfM-Dense 1200（2026-12-19）38/38 注册、F1@5cm 0.736094（与 Known-Pose 分开记账）；2026-12-20 TR-005-D 完成：office/courtyard 预览 + Mesh 诊断 + 统一报告 `TR-005-MULTI-SCENE-REPORT.md`，TR-005 A–D 完成 → DONE；TR-006 facade held-out 仍 BLOCKED |
| R-002 | VGGT-Omega | B | AI 几何恢复对照 | 待权重/许可/硬件 Smoke Test |
| R-003 | 3DGS / Splatfacto | B、E | 高保真神经场景表示 | 计划独立实验 |
| G-001 | 单视频/参考图到可编辑可玩场景 | A、B、D、E | 源视角渲染一致、对象可编辑、场景可玩 | 已获取视频和参考图；M1 COMPLETE（2026-12-18 用户确认 5 项收口条件）；M2 IN_PROGRESS（M2-A 静态背景层已评价：dev 6/6 阈值通过；held-out 单次评价静态 3/3 通过、full_frame PSNR 22.963<23 差 0.037 dB，held-out 已消耗；M2-B 静态分件对象 manifest 已交付：10 个对象 + 代理几何/材质/provenance，dev 无损复现 M2-A；M2 COMPLETE（DEC-018：M2-A 以静态背景阈值 + 视觉检查验收，full_frame PSNR 判定移至 M3）；M3 IN_PROGRESS：M3-A 动态主体资产与 dev 动态基线已交付，dynamic 阈值冻结为 PSNR≥13.0 / SSIM≥0.399 / LPIPS≤0.305（DEC-019）；ADR-0014 纹路真实性要求（审计 M2-B 10/10、M3-A 17/17 精确；猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26）；M3-B 首增量：2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 11 个观测阴影 sprite，dev 绑定渲染 7/9 阈值通过（fail static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；M4 IN_PROGRESS：M4-A 代码原生运行时首增量已交付（runtime/scene.json + 零构建浏览器运行时 + 18/18 断言；2D canvas compositor，非 Three.js/WebGL2）；M4 后续/M5 未开始） |
| C-001 | Language-to-Procedural Environment | A、E | AI 生成代码化环境 | Task Suite v0.1 + pilot 已生成；2026-12-18 用户视觉 rubric REJECTED（editability=0、reproducibility=1 低于门槛），需返工重评，正式实验未开始 |
| H-001 | AIST++ Dance to Editable Motion | C、E | 动作恢复和 Retargeting | PLANNED |
| D-001 | KITTI-360 Road Scene Reconstruction | B（动态场景） | 相机/LiDAR/位姿与静动态分离 | PLANNED |

D-001 的 D 是实验编号，不代表 D · AI Visual Generation 能力。AI 图片/视频生成能力 D 继续保留在技术地图中，根据实际任务接入模型，不强制另设一个大型实验。

## 当前执行优先级（与统一实施任务清单 v0.2 对齐）

当前采用任务级并行，不要求先完成全部技术验证，再开始数据建设，最后才开始产品开发。三条主线共同推进：

1. **公共基础与数据完整性**：先完成 Dataset/Subset/Benchmark/Split Manifest、Schema、下载/校验/解压/预检契约与统一 Dataset Resolver；接入已有 R-001 数据路径，不重复下载。
2. **技术路线收口**：R-001 等待用户视觉验收；R-003 冻结视角并核验依赖/权利后运行；R-002 核验精确 checkpoint 权利后做 Smoke。GPU 高负载任务串行。
3. **五档 Benchmark 建设**：用现有 delivery_area 建正式 Smoke/Small；参数化 ETH3D 多场景下载、预检和 Runner 后做 B1.1 office/courtyard；facade 只在配置与评价流程冻结后作为 B1.2 held-out；G-001、AIST++、KITTI-360、C-001 按各自权利和测试集门槛建设 Long Sequence / Large-scale。
4. **G3 产品纵切片**：与数据主线并行，按 DP0–DP3 完成契约、R-001 Scene Package、Three.js Viewer、Runner v0 和端到端加载/Quality Report。
5. **其他 P2 能力**：G-001 先完成 M1 测试集冻结再进 M2；C-001 先建 T01–T05 Task Suite 并做 T01/T04/T05 Pilot；H-001/D-001 在许可与数据准备通过后开展。
6. **保持架构门槛**：不提前创建 C++ Core、Studio 或专业仓库；P3/P4/P5 仍按现行基线 DEFERRED。

任务 ID、逐项状态、依赖、完成标准和证据要求以 [统一实施任务清单](IMPLEMENTATION-BACKLOG-v0.2.md) 为当前操作基线；数据下载与完整性以 [Dataset 交付与完整性规范](../05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md) 为准。

更新时间：2026-12-17。具体状态以实验注册表和每次 Run Manifest 为准。
