# Kynorbit 系统上下文与数据流

- **版本：** 1.0
- **日期：** 2026-12-21
- **状态：** 项目说明；实现状态见 [当前阶段与任务](DELIVERY-ROADMAP-v1.0.md)。

## 1. 系统边界

Kynorbit 接收用户目标和多模态输入，调用外部/内部专业工具，生成或重建原生 3D 资产，将其登记并组织为 Scene Package，再通过适配的 Renderer/Runtime 浏览、编辑、验证和交付。

```mermaid
flowchart LR
  User[用户 / 项目负责人]
  Inputs[图片 / 视频 / 文本 / 深度 / 点云 / 3D资产]
  K[Kynorbit]
  Tools[外部专业工具与模型<br/>COLMAP / Blender / PyTorch / Open3D / 专用模型]
  Store[项目数据与资产存储]
  Output[Scene Package / Runtime Scene / Quality Report]
  Reviewer[人工验收者]
  User --> K
  Inputs --> K
  K <--> Tools
  K <--> Store
  K --> Output
  Output --> Reviewer
  Reviewer -->|接受 / 部分接受 / 拒绝 / 反馈| K
```

## 2. 主要外部参与者

| 参与者 | 输入/输出 | 边界 |
|---|---|---|
| 用户/项目负责人 | 目标、约束、资源批准、决策和人工验收 | 对权威决策、许可和主观验收保留最终控制权 |
| 数据提供方 | 数据、标注、许可条款、版本 | 许可按数据/标注/用途单独审查 |
| 模型/工具提供方 | 源码、权重、API、DCC 工具 | 代码许可不自动覆盖权重或输出 |
| 本地运行环境 | CPU/GPU、磁盘、浏览器 | 设备状态必须实测，不能从云端仓库推断 |
| GitHub/CI | 代码版本、PR、自动化验证 | CI 不能证明 GPU 实验或视觉质量 |

## 3. 关键数据流

```mermaid
flowchart TD
  A[输入与目标] --> B[Identity / Rights / Purpose / Budget]
  B --> C[Dataset Resolver / Preflight]
  C --> D[RunSpec + Config + Split]
  D --> E[Task / Pipeline Runner]
  E --> F[原生输出资产]
  F --> G[Hash + Provenance + License + Quality]
  G --> H[Asset Registry / Scene Package]
  H --> I[Viewer / Runtime Adapter]
  I --> J[浏览 / 选择 / 编辑 / 保存]
  J --> K[Schema / Unit / Integration / Browser Tests]
  K --> L[真实运行 / Benchmark / 人工验收]
  L -->|通过| M[版本化交付]
  L -->|失败| N[缺陷与证据]
  N --> D
```

## 4. 契约边界

- **数据输入层：** Dataset、Subset、Split、Benchmark Definition；数据状态不得把 PLANNED 统计为 ACQUIRED/VERIFIED。
- **执行层：** RunSpec、配置、Runner、Run Manifest、日志、资源信息。
- **资产层：** Asset ID、格式、单位、坐标、哈希、来源、许可。
- **场景层：** Scene Package 描述静态包；Runtime Scene Document 描述对象实例与可编辑运行状态。
- **质量层：** Quality Report 必须绑定具体表示、评估方法、split 和参考真值。
- **交付层：** 输出资产、Manifest、质量报告、许可摘要、测试证据与人工验收状态。

## 5. 失败边界

以下情况必须明确失败或 BLOCKED，不能静默降级为 SUCCESS：
- 输入缺失、hash mismatch、归档/语义预检失败。
- 权利或用途不明确。
- held-out 被意外用于调参或已消耗数据被重复使用。
- Scene/Asset/Object 身份冲突、非法层级或无效 Transform。
- Renderer 声称支持但实际不支持某种操作。
- 质量报告缺少必要的表示/方法/split 元数据。
- 自动化通过但所需的人工验收尚未完成。

## 6. 系统数据与运行分离

- Git 跟踪代码、契约、轻量 fixture、文档和证据索引。
- 大型数据、模型权重、缓存、运行输出按仓库规则保存在 Git 外。
- Scene Manifest 不承载临时 Runtime 状态。
- 原始资产不可被对象级 Transform 破坏性覆盖；派生几何需新 Asset 与 Provenance。
