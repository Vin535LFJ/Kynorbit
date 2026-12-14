# Kynorbit Program

**AI-native 3D World Creation & Reconstruction**  
一个面向自主三维世界创造、真实世界重建与动态场景数字化的研究和工程计划。

> 版本：`0.1.0` · 状态：`INITIALIZATION BASELINE` · 文档语言：中文为主，技术名词保留英文

Kynorbit 不是单一建模软件、渲染器或生成模型。它是一个由多个专业项目组成的长期计划：让 AI 能够理解目标、选择合适的表示与算法、生成或重建三维内容、运行渲染、检查结果、迭代修正，并把经过验证的方法沉淀为可复用的系统能力。

## 从哪里开始

1. 阅读 [`START_HERE.md`](START_HERE.md)。
2. 阅读 [`00-program/CHARTER.md`](00-program/CHARTER.md) 和 [`00-program/SCOPE.md`](00-program/SCOPE.md)。
3. 查看 [`03-projects/PROJECT-REGISTRY.json`](03-projects/PROJECT-REGISTRY.json) 了解全新的仓库与子项目布局。
4. 查看 [`04-experiments/EXPERIMENT-REGISTRY.json`](04-experiments/EXPERIMENT-REGISTRY.json) 了解首批验证实验。
5. 完整初始化完成后运行 `python scripts/validate_program.py` 验证仓库。

## 仓库拓扑

本仓库 `Vin535LFJ/Kynorbit`（项目工作区名称：Kynorbit Program）是**总控仓库**。它保存计划、知识地图、架构决策、项目/实验/数据集注册表、AI 工作规范和状态摘要。它不承载所有专业项目代码，也不复制大型数据集。

计划中的专业仓库：

| 仓库 | 责任 | 初始化状态 |
|---|---|---|
| `kynorbit-lab` | 实验编排、基准、可复现实验脚手架 | PLANNED |
| `kynorbit-recon` | 静态实景重建：照片、LiDAR、点云、Mesh、3DGS | PLANNED |
| `kynorbit-motion` | 动态重建：人体、动作、视频到 4D 表示 | PLANNED |
| `kynorbit-forge` | 从零创造：程序化几何、材质、场景与 AI 编程工作流 | PLANNED |
| `kynorbit-core` | 稳定后形成的通用场景、对象、数据和运行时契约 | DEFERRED |
| `kynorbit-studio` | 预览、编辑、比较、标注和质量验收工作台 | DEFERRED |

这些仓库名是本计划的新命名提案。它们尚未被创建；创建前应再次检查仓库名称与许可。

## 核心原则

- **问题驱动，不追逐名词。** 每条技术路线都必须对应可验证的问题和基准数据。
- **多表示并存。** Mesh、Point Cloud、Gaussian、SDF、Rigged Character、Video 不应被强行塞进同一种表示。
- **先实验，后抽象。** `kynorbit-core` 与 `kynorbit-studio` 在真实需求出现前不提前建设。
- **真实验收优先。** 代码可运行、静态检查通过、GPU 渲染通过、视觉验收通过是不同状态。
- **资产与算法边界透明。** 记录数据集、模型、贴图、代码和依赖的来源与许可。
- **不伪造进度。** 计划、实现、运行验证、视觉验收、最终接受必须分开记录。
- **AI 是协作者，不是事实来源。** Agent 必须读取仓库和验证结果，不得凭聊天记忆补全项目状态。

## 当前状态

本仓库目前处于**部分初始化**：已提交总控章程、知识地图、架构说明、项目注册表、实验注册表和 AI 工作规范。完整初始化包还包含数据集注册、实验说明、质量门槛、ADR、运营规范、仪表盘、校验脚本、Schema 和模板；这些文件尚未全部同步到 GitHub。当前远端文件树不能视为完整初始化基线。

截至 `08308b39ac2ad94ece5f85fd4fe7dde4fc42bbbb`，已提交 27 个初始化文件，另有首个 `.gitignore` 提交。完整性和 CI 均尚未验收。请查看 GitHub Issue 跟踪剩余上传。

## 本地验证

只有当 `scripts/validate_program.py` 已存在并且其依赖文件全部上传后，才能运行：

```bash
python scripts/validate_program.py
python scripts/generate_dashboard.py
```

## 重要入口

- 项目章程：[`00-program/CHARTER.md`](00-program/CHARTER.md)
- 总体路线：[`00-program/MASTER-PLAN.md`](00-program/MASTER-PLAN.md)
- 技术地图：[`01-knowledge/TECHNOLOGY-MAP.md`](01-knowledge/TECHNOLOGY-MAP.md)
- 系统架构：[`02-architecture/REFERENCE-ARCHITECTURE.md`](02-architecture/REFERENCE-ARCHITECTURE.md)
- 项目注册表：[`03-projects/PROJECT-REGISTRY.json`](03-projects/PROJECT-REGISTRY.json)
- 实验注册表：[`04-experiments/EXPERIMENT-REGISTRY.json`](04-experiments/EXPERIMENT-REGISTRY.json)
