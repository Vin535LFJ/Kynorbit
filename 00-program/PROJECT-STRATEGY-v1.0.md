# Kynorbit 项目战略 v1.0

- 状态：PROPOSED / 待项目负责人批准
- 日期：2026-12-21
- 权威关系：补充 REFERENCE-BASELINE-v1.2、CHARTER、SCOPE 和 ADR；不修改权威基线、已接受 ADR、A–E、P0–P5、G0–G6 或既有实验身份。

## 1. 战略定位

长期定位保持 **AI-native Hybrid 3D World Creation, Reconstruction, Organization & Experience Platform**。

当前产品核心聚焦 **Explicit Scene & Runtime**：把来自不同创建/重建管线的原生资产组织成显式场景，使其可浏览、可选择、可编辑、可保存、可重新加载、可验证和可交互。

战略选择：**Runtime 产品主线优先 + 专业 AI 能力并行演进**。Runtime v0.1 先使用现有可信 GLB/PLY 和 Scene Package 建立静态编辑闭环；R-001/R-002/R-003/C-001/G-001/H-001/D-001 按原实验身份、证据、数据、许可和验收门槛并行推进。不等待 G-001 真 3D 角色完成，也不要求所有算法先统一。

## 2. 用户价值与产品闭环

用户提供图片、视频、多视角、深度、点云、文本或现有资产后，系统应能：
1. 理解目标与约束；
2. 选择专业管线创建或重建资产；
3. 保留原生表示、来源、许可和质量；
4. 将资产实例化到场景，建立层级、空间关系和相机；
5. 使用合适 Renderer 浏览和交互；
6. 对支持的对象执行选择、Transform、属性编辑或动画；
7. 保存并重新加载，保持身份、层级、变换和 Provenance；
8. 通过自动测试、指标和人工检查验收。

| 价值 | 产品表现 | 证据 |
|---|---|---|
| 统一组织 | 不同来源资产进入同一 Scene | Scene Graph / Scene Package |
| 原生表示 | Mesh/PLY/Gaussian/NeRF/Rig 共存 | Renderer capability matrix |
| 可编辑 | 实例身份稳定，编辑范围受控 | Object-level tests |
| 可持续 | 保存/加载不丢状态 | Round-trip tests |
| 可追溯 | 来源、许可、版本、哈希、质量绑定 | Provenance/License/Quality audit |
| 可信 | 自动验证与人工验收分离 | CI、Run Manifest、Human Acceptance |

## 3. A–E 能力战略

- A Create：程序化、参数化、生成式资产和场景；C-001 Pilot Recovery。
- B Reconstruct：多视角/视频/深度/点云几何；R-001、R-002、R-003。
- C Dynamic Human：人体、角色、Rig、Pose、Motion；人体专项实验为 H-001。G-001 是 A/B/D/E 跨领域的单视频/参考图到可编辑可玩场景实验，不归入 C。
- D AI Visual Generation：可插拔视觉生成/编辑；不能冒充真实观测。
- E Experience：Renderer、Runtime、编辑、动画、交互和交付；当前产品主线。

## 4. 战略边界

保持稳定：A–E、P0–P5、G0–G6、Scene/Asset/Run/Quality/Dataset/Split/Provenance 契约、许可治理、数据隔离、人工验收和历史实验身份。

允许变化：模型、权重、算法、DCC、渲染后端、Adapter、Benchmark 扩展和内部 Sprint 切分。

明确不做：
- 不重写 REFERENCE-BASELINE-v1.2。
- 不把 PROPOSED 文档当 ACCEPTED 规范。
- 不把 2D Canvas 宣称为 3D Runtime。
- 不把 CI PASS 等同 GPU 运行、真实实验或视觉验收。
- 不把点云 F1 用作 Mesh 分数。
- 不默认商业使用研究数据、权重或输出。
- 不在满足 ADR-0005 准入条件前建设 C++ Native Core。
- 不因新实验编号替代 R-001/R-002/R-003/C-001/G-001/H-001/D-001。

## 5. 双研发主线

### A：产品 Runtime
复用现有 Viewer、Scene Package、Manifest、Resolver、Runner 和 Quality Report。先 GLB/Mesh 编辑闭环；PLY 首期只读；Gaussian/NeRF 后续通过原生 Renderer 接入。Runtime v0.1 不以 GPU 为前置条件。

### B：专业 AI 能力
每个实验独立使用数据、split、指标和验收；只将达到证据 Gate 的能力发布为可复用 Adapter。C-001 继续技术证据和人工复评；R-001 保留 TR-005 结果；R-003 建立新 Dev run；R-002 先审权重许可；G-001 推进真 3D 角色和独立数据；H-001/D-001 受 License Gate 控制。

资源：CPU/前端/文档/Schema/测试可并行；RTX 4060 Laptop 8GB 的 GPU 重型任务串行；云算力/付费服务须另行批准。

## 6. 产品阶段目标

| 阶段 | 目标 | 出口证据 |
|---|---|---|
| Runtime Foundation | Scene Graph、Object ID、GLB 加载、选择、Transform | 稳定身份和编辑测试 |
| Runtime Persistence | Save/Load、Scene Version、Round-trip | 重开后 ID/Transform/关系一致 |
| Multi-Representation | PLY/Gaussian/NeRF Adapter | 真实 fixture、能力矩阵、性能报告 |
| Dynamic World | Rig/Motion、时间轴、动态对象 | 时间一致性与动态测试 |
| Agentic Creation | 受控 Build-Run-Check-Repair | 可复现、受限、可回滚证据 |

## 7. 成功指标

Scene Load Success、Asset Load Failure、Edit Task Success、Round-trip Correctness、Object Identity Stability、Provenance Completeness、License Completeness、Representation Coverage、Interaction Latency、Frame Time/FPS、Peak RAM/VRAM、冷加载时间和包大小。先建立基线，再冻结目标阈值。

## 8. 战略治理

变更须有 Problem Statement、用户价值、现状证据、备选方案、影响分析、ADR/决策、需求和测试追踪。用户批准后才能更新权威状态。

**核心结论：先让现有资产真正进入可编辑、可保存、可验证的 3D Runtime，再逐步把专业 AI 能力接入这个世界。**
