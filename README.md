# Kynorbit

**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

Kynorbit 是一个 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

它通过 AI Agent、专业三维算法、AI 建模/重建工具、场景资产管理和实时渲染，将自然语言、图片、视频和传感器数据转化为可浏览、可组织、可评价、可迭代和可交互的数字世界。

## 项目原则

- 长期能力保持 A–E：创造、静态重建、动态人物、AI 视觉生成、渲染与交互。
- AI-First、Human-Directed：AI 执行建模和工具工作流，人负责目标、约束、反馈和最终验收。
- 使用成熟专业工具，不重复实现 COLMAP、MVS、3DGS、Blender 或渲染引擎。
- 原生表示并存：Mesh、Point Cloud、Gaussian、NeRF、Rig、Motion、Video 不强制统一成 Mesh。
- 先实验、后抽象；先有可验证交付，再提取平台模块。
- 运行成功不等于质量合格，自动视觉检查不等于人工验收。

## 当前基线

- [Kynorbit 最终定位与研发执行基线 v1.2](00-program/REFERENCE-BASELINE-v1.2.md)
- [愿景与能力目标 A–E](00-program/VISION.md)
- [Program Roadmap P0–P5 与 Engineering Gates G0–G6](00-program/ROADMAP.md)
- [技术地图](01-knowledge/TECHNOLOGY-MAP.md)
- [参考架构](02-architecture/REFERENCE-ARCHITECTURE.md)
- [实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)
- [数据集注册表](05-datasets/DATASET-REGISTRY.json)
- [统一质量门槛](06-quality/ACCEPTANCE-GATES.md)

规划提案（v0.1，保留细节与实施计划；已确认的稳定原则已固化 ADR-0005～ADR-0011，未确认细节仍属 Proposal；不升级 v1.2 基线至 v1.3）：

- [Benchmark Suite 规划 v0.1](04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)
- [总体架构与技术栈提案 v0.1](00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)
- [已固化 ADR](07-decisions/ADR/)（2026-12-17：ADR-0005～ADR-0011，覆盖语言分工与 C++ 启动条件、运行形态、资产格式、Benchmark 场景/最小包、评估纪律、商业数据双轨制、C-001 任务集前置）
- [ADR-0012（PROPOSED）最小 Manifest 契约与 Schema 版本化策略](07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)

DP0 / G3 技术准备：

- [G3 Technical Readiness Packet v0.1](02-architecture/G3-TECHNICAL-READINESS-PACKET-v0.1.md)（环境与真实 R-001 资产核对、四类 Schema/fixtures、真实 R-001 2400 包登记、Three.js/WebGL2 最小 Viewer 技术验证与浏览器证据、B1.1 缺口、DP1–DP3 拆分）
- [Schemas 与 fixtures](schemas/README.md)
- [Viewer 技术验证](viewer/README.md)（TypeScript + Three.js 最小验证，不是完整 G3 应用）
- [统一本地控制台 console/](console/README.md)（只读显示台：`node console/server.mjs` → `http://127.0.0.1:8140/console/index.html`；聚合进度 / 人工验收 / 3D 评审 / 注册表，阶段二写操作待 ADR-0013 批准）

## 项目拓扑

| 项目 | 职责 | 状态 |
|---|---|---|
| kynorbit-lab/ | 实验编排、数据、基准、复现和评估 | monorepo 内自包含目录；独立远端暂缓 |
| kynorbit-recon | 静态实景与场景重建 | PLANNED，按实验结果决定是否拆分 |
| kynorbit-motion | 动态人物与对象 | PLANNED |
| kynorbit-forge | AI 程序化创造 | PLANNED |
| kynorbit-core | 稳定公共契约 | DEFERRED |
| kynorbit-studio | 预览、编辑与验收工作台 | DEFERRED |

## 当前状态（2026-12-17）

- P0 总控初始化：DONE。
- P1 实验基础设施：DONE。
- P2 能力验证：IN_PROGRESS。
- R-001：CPU Sparse（Actions）、本机独立 Sparse SfM、Known-Pose Dense 与 Independent SfM-Dense（1200/2400 px）、官方 fused 点云评价、固定视角与同机位对照预览均已有真实证据（见 G0 收口报告）；用户视觉验收仍待用户确认（PENDING）。
- G-001：单视频/参考图到可编辑可玩场景已登记；视频、两张参考图、抽帧和元数据已入仓；M1 第二步完成（背景板配准、静态语义分割、30 帧猫/人手实例掩码、相机地平线/消失点/滚转证据、深度不确定性代理、30 帧静态背景时序一致性）。`RENDER-FIDELITY-TESTSET.json` 已冻结（361 帧枚举、30 个 2fps 采样帧划分与背景板基线阈值）。**M1 仍为 IN_PROGRESS**：焦距未确定（仅候选范围）、无绝对尺度锚点（当前接受 Arbitrary Scene Units，不作米制精度声明）、未做多帧深度融合（约 33% 尺度漂移，未对齐前禁止直接融合）、f_020/f_026 掩码仍受限、M2 资产与 Runtime 未开始；M1 收口计划见 `04-experiments/G-001-VIDEO-GAME-SCENE/G-001-M1-CLOSEOUT-PLAN.md`。
- R-002：待权重许可核验，未启动。R-003：PARTIAL — delivery_area 3DGS 受控基线已完成（固定高斯、无 densification，held-out 一次：PSNR 18.363 / SSIM 0.6968），Dev 场景待 BM-003，依赖许可审计未完成，视觉验收 PENDING。
- C-001：PARTIAL — Procedural Task Suite v0.1（T01–T05）与首轮 Pilot T01/T04/T05 已完成（自动断言全通过、Viewer 加载验证通过），视觉 rubric 待用户验收，正式实验未开始。H-001 / D-001：许可阻塞，仍为计划状态。
- 统一执行进度见 [EXECUTION-TRACKER-v0.3.md](00-program/EXECUTION-TRACKER-v0.3.md)；人工验收材料见 [HUMAN-ACCEPTANCE-PACKET.md](HUMAN-ACCEPTANCE-PACKET.md)。
- P3 专业项目拆分、P4 公共底座、P5 Studio 均 DEFERRED。

## 重要实验入口

- [R-001 ETH3D 静态重建](04-experiments/R-001-ETH3D/)
- [G-001 单视频/参考图到可编辑可玩场景](04-experiments/G-001-VIDEO-GAME-SCENE/)
- [G-001 渲染一致性协议](04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-PROTOCOL.md)
- [H-001 / D-001 / C-001 实验注册表](04-experiments/EXPERIMENT-REGISTRY.json)

## 当前明确不做

- 不训练通用大型 World Model。
- 不建设完整 World Orchestrator、World State 数据库或分布式 GPU 调度。
- 不开发通用物理引擎或大型自研游戏引擎。
- 不因热门模型发布而改变长期愿景。
- 不立即拆分多个独立仓库或建设完整 Studio。

## 本地验证

```powershell
py -3.11 scripts/validate_program.py
py -3.11 scripts/generate_dashboard.py
py -3.11 -m unittest discover -s kynorbit-lab/tests -v
```

本仓库是总控与唯一项目索引；具体实验状态以实验注册表、Run Manifest、质量报告和最新验证证据为准。
