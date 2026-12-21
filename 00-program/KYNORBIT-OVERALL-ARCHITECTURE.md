# Kynorbit 总体架构说明

- **文档类型：** 项目级架构总览 / 新成员必读
- **版本：** 1.0
- **日期：** 2026-12-21
- **状态：** 项目架构说明（解释既有基线与已批准决策；不替代 ADR）
- **权威关系：** 遵循 `REFERENCE-BASELINE-v1.2.md`、已接受 ADR、A–E、P0–P5、G0–G6 和实验注册表。具体技术约束以对应 ADR/Schema 为准。

> 第一次接触 Kynorbit：先读本文件，再读 [START_HERE](../START_HERE.md) 和 [项目状态](KYNORBIT-PROJECT-STATUS.md)。本文解释系统全貌，不把规划中的能力写成已实现功能。

## 1. 一句话理解 Kynorbit

**Kynorbit 是 AI-native Hybrid 3D World Creation, Reconstruction, Organization & Experience Platform：将图片、视频、文本、深度、点云和现有 3D 资产转化为可组织、可追溯、可编辑、可评价、可交互的数字世界。**

核心不是训练一个包办一切的模型，也不是重写 Blender、COLMAP 或游戏引擎，而是把专业 AI/CV/几何/DCC 工具的能力组合成可靠、可复现、可交付的工作流。

## 2. 产品闭环

```mermaid
flowchart LR
  I[用户目标与输入<br/>文本 / 图片 / 视频 / 深度 / 点云 / 资产]
  P[理解与规划<br/>约束 / 数据 / 许可 / 资源]
  W[专业工作流<br/>AI / CV / 几何 / DCC / 程序化]
  A[原生资产<br/>Mesh / PLY / 3DGS / NeRF / Rig / Motion]
  S[Scene & Asset Layer<br/>身份 / 层级 / 坐标 / Provenance]
  R[Renderer & Runtime<br/>浏览 / 选择 / 编辑 / 动画 / 交互]
  Q[验证与交付<br/>测试 / 指标 / 质量 / 人工验收]
  I --> P --> W --> A --> S --> R --> Q
  Q -->|失败证据驱动修复| P
  Q -->|版本化交付| O[可复现的 Scene Package]
```

闭环中的每一步都必须能回答：输入是什么、使用了什么工具/版本、输出在哪里、来源与许可是什么、质量如何验证、是否需要人工验收。

## 3. 总体逻辑架构

```mermaid
flowchart TB
  L0["L0 用户 / AI Agent / Task Specification"]
  L1["L1 Task & Pipeline Runner<br/>RunSpec / Config / Logs / Resource State"]
  L2["L2 Professional Pipelines / Adapters<br/>A Create · B Reconstruct · C Dynamic Human · D Visual Generation"]
  L3["L3 Asset Registry + Scene Manifest<br/>Provenance / License / Quality"]
  L4["L4 Native Representation Renderers<br/>Conversion / Validation · Mesh / PLY / 3DGS / NeRF"]
  L5["L5 Viewer / Runtime<br/>Edit / Animate / Interact / Report"]
  L0 --> L1 --> L2 --> L3 --> L4 --> L5
  L5 -->|反馈 / 质量证据| L1
  G["横切治理：Schema / Fixtures / Golden Tests / Dataset & Split / CI & E2E / Human Acceptance / GPU Budget"]
  G -.约束与验证.-> L1
  G -.约束与验证.-> L2
  G -.约束与验证.-> L3
  G -.约束与验证.-> L4
  G -.约束与验证.-> L5
```
### 六层职责（与权威架构蓝图一致）

| 层 | 责任 | 边界 |
|---|---|---|
| L0 用户 / AI Agent | 目标、约束、Task Specification、人工控制 | 不将自然语言意图直接视为可执行成功 |
| L1 Task & Pipeline Runner | 预检、执行、日志、状态、资源和失败处理 | 当前轻量 Runner；不提前建设分布式 Orchestrator |
| L2 Professional Pipelines / Adapters | A–D 专业能力与工具适配；E 的领域入口 | 不要求不同领域共享同一算法/表示 |
| L3 Asset & Scene Management | Asset Registry、Scene Manifest、来源、许可、质量 | Manifest v1 保持兼容；Runtime Scene 独立版本化 |
| L4 Native Representation Layer | Mesh/Point Cloud/3DGS/NeRF 原生渲染、转换与验证 | 不强制所有表示转 Mesh；能力通过 Adapter 显式声明 |
| L5 Viewer / Runtime | 浏览、选择、编辑、动画、交互和报告 | 现有只读 Viewer 不等于已完成对象编辑 Runtime |

本图严格沿用 `REFERENCE-BASELINE-v1.2` 与 `ARCHITECTURE-BLUEPRINT-v0.2` 的 L0–L5 六层职责。A–E 是领域能力版图，不是六层架构的替代编号；E 跨越 L4/L5。
## 4. A–E 能力地图

- **A · Create：** 从文本、参考图、参数和规则创建对象/场景；参数化、程序化与生成式方法协同。
- **B · Reconstruct：** 从多视角照片、视频、RGB-D、LiDAR、点云恢复空间与外观。
- **C · Dynamic Human：** 人体/面部形态、姿态、骨骼、Rig、Skinning 和 Motion。
- **D · AI Visual Generation：** 图像、视频、纹理、修复与视觉生成；生成内容必须保留来源标签，不能冒充真实观测。
- **E · Experience：** Renderer、Runtime、浏览、对象编辑、动画、交互和交付。

能力定义长期稳定；实验编号只是验证某个能力的项目，不取代 A–E。

## 5. 关键数据对象与边界

| 概念 | 作用 | 重要规则 |
|---|---|---|
| Dataset / Split | 记录输入数据、版本、许可与数据划分 | held-out 不得用于调参 |
| Run / Run Manifest | 记录一次执行的代码、配置、环境、输入输出和日志 | 成功状态必须有真实执行证据 |
| Asset | 可复用的源资产或派生资产 | Asset ID 标识资产，不标识场景中的实例 |
| Scene Manifest / Scene Package | 描述场景包及其资产引用 | 现有 Manifest v1 保持兼容 |
| Runtime Scene Document | 场景中的对象实例、层级与变换 | 与静态 Asset 身份分离、独立版本化 |
| Quality Report | 绑定表示类型、数据划分、方法和指标 | 不跨表示误用指标 |
| Provenance / License | 记录来源、派生关系、权利与用途 | code、weights、dataset、annotation、outputs 分别审查 |

**表示共存：** Mesh/GLB、PLY Point Cloud、Gaussian Splatting、NeRF、CAD/参数化模型、Rig/Motion/Video 保留各自原生表示。GLB 是重要交付格式，但不是唯一内部表示。

## 6. 当前工程形态与技术分工

- **Monorepo：** 统一治理、共享契约、实验、Viewer 和工具。
- **TypeScript + Three.js/WebGL2：** 当前 Viewer/Runtime 的前端与实时显示路线。
- **Python：** AI/CV 工作流、数据管理、实验 Runner、评估与工具适配。
- **专业工具：** 按问题使用 COLMAP/SfM/MVS、Open3D、Blender/DCC、PyTorch 与专用模型。
- **JSON Schema / Manifest / Fixtures：** 跨模块契约与可验证边界。
- **C++20 Native Core：** 长期候选；只有真实工作流重复需要、接口稳定且 profiling 证明瓶颈时才启动，遵守 ADR-0005。

## 7. 当前产品主线与并行研究

**产品主线：Explicit Scene & Runtime。** 先让可信 GLB 资产进入 Scene Graph，完成对象身份、选择、Transform、Save/Load 和 E2E。

**并行研究线：** R-001/R-002/R-003/C-001/G-001/H-001/D-001 按各自数据、许可、资源、指标和验收要求推进。只有达到证据门槛的成果才成为可复用 Adapter。

## 8. 架构原则与明确不做

1. 目标稳定、接口稳定、验收标准稳定，模型和算法可替换。
2. AI-native 不等于 Neural-Network-Only。
3. 领域先验分开：人体、建筑、普通对象和动态场景不强行套同一模型。
4. Scene Manifest 与 Runtime World State 分离。
5. 真实观测、估计、推断、生成和人工创作必须区分。
6. 自动化测试、真实运行、定量质量和人工验收分层记录。
7. 不提前建设微服务、通用 World Orchestrator、World State 数据库、大型 Studio 或自研通用引擎。
8. 不因单个新论文/模型推翻项目路线。

## 9. 继续阅读

- [系统上下文与数据流](KYNORBIT-SYSTEM-CONTEXT.md)
- [技术路线图](KYNORBIT-TECHNOLOGY-ROADMAP.md)
- [产品阶段路线图](KYNORBIT-PRODUCT-ROADMAP.md)
- [工程工作包路线图](KYNORBIT-ENGINEERING-ROADMAP.md)
- [A–E 能力矩阵](KYNORBIT-CAPABILITY-MATRIX.md)
- [当前项目状态](KYNORBIT-PROJECT-STATUS.md)
- [风险登记册](KYNORBIT-RISK-REGISTER.md)
- [权威基线与研发流程](REFERENCE-BASELINE-v1.2.md)、[研发工作流](DEVELOPMENT-WORKFLOW-v1.0.md)、[ADR 索引](../07-decisions/ADR/)
