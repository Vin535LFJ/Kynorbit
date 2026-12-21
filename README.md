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
- [ADR-0012（**ACCEPTED 2026-12-18**）最小 Manifest 契约与 Schema 版本化策略](07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)
- [ADR-0013（PROPOSED）统一本地控制台——阶段一只读显示台与阶段二写操作边界](07-decisions/ADR/ADR-0013-LOCAL-CONSOLE-READ-ONLY-PHASE1.md)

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

## 当前状态（2026-12-18）

- P0 总控初始化：DONE。
- P1 实验基础设施：DONE。
- P2 能力验证：IN_PROGRESS。
- **2026-12-18 人工验收记录**（`09-dashboard/HUMAN-ACCEPTANCE.json`）：R-001-VISUAL = PARTIAL（Known-Pose / Independent 点云均 PARTIAL）；R-001-MESH-GATE = PARTIAL（Mesh 仅展示资产带保留地接受）；ADR-0012 = ACCEPTED；G-001-RUBRIC = ACCEPTED（5 项 M1 收口确认全部同意）；C-001-PILOT-RUBRIC = REJECTED（三任务 editability=0、reproducibility=1 低于 ≥2 门槛，需返工重评）。
- R-001：CPU Sparse（Actions）、本机独立 Sparse SfM、Known-Pose Dense 与 Independent SfM-Dense（1200/2400 px）、官方 fused 点云评价、固定视角与同机位对照预览均已有真实证据（见 G0 收口报告）；B1.1 courtyard 独立多相机 SfM-Dense 1200（2026-12-19，38/38 注册，F1@5cm 0.736094）已单独记录（`04-experiments/R-001-ETH3D/artifacts/courtyard-independent-dense-1200/`），与 Known-Pose 运行不混用，TR-005 A–D 已完成 → DONE（2026-12-20 TR-005-D：office/courtyard 预览 + Mesh 诊断 + 统一报告 `04-experiments/R-001-ETH3D/TR-005-MULTI-SCENE-REPORT.md`；TR-006 facade held-out 仍 BLOCKED）；用户视觉验收已记录为 PARTIAL（不是完整 PASS）。
- G-001：M1 COMPLETE（2026-12-18 用户确认 5 项收口条件）；**M2 IN_PROGRESS**：M2-A 静态背景层（仅 build 帧构造的规范静态纹理 + 最近单应）已按冻结协议评价——dev 6/6 阈值通过，held-out 单次评价（已消耗）静态背景 3/3 通过（PSNR 31.194 / SSIM 0.9689 / LPIPS 0.0555），full_frame PSNR 22.963 dB 低于 23 dB 阈值 0.037 dB（未含动态主体与阴影）；M2-B 静态分件对象 manifest 已交付（10 个独立对象：墙/踢脚线/地板/地毯/木柜/花篮/绿植/沙发/抱枕/针织毯，代理几何 + view-dependent 纹理 + provenance；dev 无损复现 M2-A，held-out 未重评）；**M2 COMPLETE / M3 IN_PROGRESS**：DEC-018 已决——M2-A 以静态背景阈值 + 视觉检查验收，full_frame PSNR 判定移至 M3；DEC-019 已决——dynamic_subject 阈值冻结为 PSNR≥13.0 / SSIM≥0.399 / LPIPS≤0.305；M3-A 动态主体资产与 dev 动态基线已交付（三视图猫角色 2D 抠图、17 个 build 帧猫/手抠图、启发式 idle/walk/pet/roll 状态轨、dev 动态基线 dynamic PSNR 13.499 / SSIM 0.4000 / LPIPS 0.3042）；M3-B 首增量已交付（2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 11 个观测阴影 sprite；dev 绑定渲染 7/9 阈值通过、2 项未过：static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；**ADR-0014 纹路真实性硬性要求生效**（观测表面必须使用真实参考像素；纹理审计：M2-B 10/10 对象、M3-A 17/17 抠图逐像素精确，猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26，观测视角以视频像素为准）；M2 规划焦距 `ESTIMATED/ASSUMED`（FOV_x 55°，候选 35–75°，±20°，非标定）；仍无绝对尺度锚点（Arbitrary Scene Units）；**M4 IN_PROGRESS**：M4-A 代码原生运行时首增量已交付（`runtime/scene.json` + 零构建浏览器运行时 + 18/18 浏览器断言；2D compositor，非 Three.js/WebGL2 3D runtime）；M4 后续/M5 未开始。见 `04-experiments/G-001-VIDEO-GAME-SCENE/README.md`、`artifacts/m2/m2a_scene_summary.json`、`artifacts/m3/m3a_scene_summary.json`、`artifacts/m3b/m3b_scene_summary.json`、`07-decisions/ADR/ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE.md` 与两份 `texture_fidelity_audit.json`。
- R-002：待权重许可核验，未启动。R-003：PARTIAL — delivery_area 3DGS 受控基线已完成（固定高斯、无 densification，held-out 一次：PSNR 18.363 / SSIM 0.6968；LPIPS train 0.7114 / val 0.7272），许可审计完成（ALLOWED_RESEARCH_ONLY），Dev 场景运行未开始，视觉验收 PENDING。
- C-001：PILOT REJECTED — Procedural Task Suite v0.1（T01–T05）与首轮 Pilot T01/T04/T05 已生成（自动断言全通过、Viewer 加载验证通过），但用户视觉 rubric 记录为 REJECTED（editability=0、reproducibility=1 低于门槛），需返工后重评，正式实验未开始。H-001 / D-001：许可阻塞，仍为计划状态。
- 统一执行进度见 [EXECUTION-TRACKER-v0.3.md](00-program/EXECUTION-TRACKER-v0.3.md)；人工验收材料见 [HUMAN-ACCEPTANCE-PACKET.md](HUMAN-ACCEPTANCE-PACKET.md)；统一本地控制台见 [console/README.md](console/README.md)；**下一阶段执行战略 v0.4（PROPOSED）** 见 [00-program/EXECUTION-STRATEGY-v0.4.md](00-program/EXECUTION-STRATEGY-v0.4.md)，PR #16 收口审查见 [00-program/PR-16-REVIEW.md](00-program/PR-16-REVIEW.md)。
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
