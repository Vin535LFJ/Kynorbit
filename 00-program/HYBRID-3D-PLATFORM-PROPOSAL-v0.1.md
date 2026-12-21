# Kynorbit 混合式三维世界平台总体设计提案 v0.1

- **状态：PROPOSED；未批准，不构成现行项目基线。**
- **日期：2026-12-21**
- **适用范围：** 将既有产品愿景、A–E 能力、六层架构、专业实验、资产契约、Benchmark 和执行治理组织为一套可追踪的项目级设计。
- **权威基线：** [REFERENCE-BASELINE-v1.2.md](REFERENCE-BASELINE-v1.2.md)。
- **现有相关提案：** [ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)、[BENCHMARK-SUITE-PLAN-v0.1.md](../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)、[ADR-0005～ADR-0014](../07-decisions/ADR/)。
- **原则：** 本提案整合和补足，不覆盖、废止或静默修改上述文件。

---

## 1. 执行摘要

Kynorbit 的长期产品目标保持不变：

**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

用户提出目标并提供自然语言、图片、视频、深度、点云或传感器数据；Kynorbit 选择适合的专业方法，创造或重建对象与场景，保留其原生表示和来源，组织为可追溯资产，提供浏览、编辑、运动、交互和质量证据。

### 1.1 总体技术判断

Kynorbit 不应押注单一模型、单一几何表示或单一算法。推荐路线是：

1. **数据驱动感知：** 检测、分割、跟踪、深度、相机、姿态、语义和不确定性。
2. **参数化/程序化建模：** 对有结构先验的对象和场景建立可编辑参数模型。
3. **专业三维重建：** SfM/MVS、SLAM、点云融合、Mesh、3DGS、NeRF 等按任务选择。
4. **显式场景与资产组织：** 用版本化 Manifest 连接对象、几何、材质、相机、Rig、Motion、来源、许可和质量。
5. **实时渲染与交互：** 按资产原生表示选择 Renderer，支持浏览、编辑、动画和交互。

这是**混合技术体系**，不是“所有问题都用神经网络”，也不是“所有资产最终都转 Mesh”。

### 1.2 保持不变的项目边界

- A–E 长期能力定义不变。
- Program Roadmap P0–P5 不变；Engineering Gates G0–G6 不变。
- G-001 内部 M1–M5、当前执行分支 P0–P6 等编号不能取代项目原有阶段。
- R-001、R-002、R-003、C-001、G-001、H-001、D-001 保持原实验身份。
- 继续 Modular Monolith + 独立计算进程 + JSON/Manifest；不提前引入微服务、数据库集群或分布式 GPU 调度。
- C++20 Native Core 继续 DEFERRED，必须满足既有 ADR 的准入条件。
- Mesh/GLB、PLY Point Cloud、COLMAP、Gaussian、NeRF、Rig/Motion、Video 保留各自原生表示。
- 研究许可数据和商业可用数据双轨治理；任何代码、权重、数据、输出和第三方素材分开审查。

## 2. 目标架构

### 2.1 逻辑架构

```
用户目标 / 多模态输入
        |
        v
L0 交互与 AI Agent
目标理解、约束提取、任务计划、人工确认
        |
        v
L1 Task / Pipeline Runner
预检、调用、日志、Run Manifest、错误与恢复
        |
        v
L2 专业能力管线
A 创建 | B 重建 | C 动态人物 | D 视觉生成 | E 体验
        |
        +------------------------------+
        |                              |
        v                              v
L4 专业工具与表示适配器          L3 Scene / Asset Registry
COLMAP / MVS / Blender             Manifest / Provenance
3DGS / NeRF / Pose / Rig           URI / Hash / License
Model Inference / Evaluator        Quality / Version / Relation
        |                              |
        +---------------+--------------+
                        |
                        v
L5 Representation-aware Viewer / Runtime
Mesh Renderer | Point Renderer | Gaussian Renderer
NeRF Renderer | Rig/Motion | Video/Compositor
                        |
                        v
质量评价、可编辑性、时间一致性、性能、人工验收
                        |
                        +----> 下一轮任务
```

六层沿用现有逻辑架构 L0–L5。图中 L3/L4 是职责边界，不要求拆成独立服务或软件包。

### 2.2 数据与控制面分离

**控制面**只传任务参数、文件 URI、版本、状态、日志位置和报告引用；**数据面**保存大型原始数据与中间/最终资产。大文件不通过 JSON、RPC 或消息队列传输。

推荐第一阶段：
- 单一 monorepo。
- Python Runner/实验管线。
- 外部工具以 CLI/子进程执行。
- JSON + JSON Schema 作为跨语言契约。
- TypeScript + Three.js/WebGL2 作为 Viewer 既有路线。
- 运行产物存放在约定的工作区/资产目录，不把大规模原始数据无差别提交 Git。

### 2.3 资产与场景模型

Manifest 负责描述，不取代原生资产文件。

| 表示 | 原生资产/工具 | Viewer 策略 |
|---|---|---|
| Mesh | GLB/glTF、PLY、OBJ、BLEND 源文件 | Mesh Renderer |
| Point Cloud | PLY，必要时 LAS/LAZ | Point Renderer + LOD |
| Gaussian | 上游原生 Gaussian 格式 | 专用 Gaussian Renderer |
| NeRF | 配置、权重和训练产物 | NeRF 专用渲染/推理 |
| COLMAP | cameras/images/points3D 原生模型 | 相机/稀疏点云诊断视图 |
| Rig / Motion | 骨架、关节、动画原生数据 | Skeleton / Animation Renderer |
| Video / Image | 原始图像、视频、帧和掩码 | Video / Image / Compositor |
| Procedural | 参数、脚本、依赖、seed、生成资产 | 生成记录 + 实际资产 Renderer |

每个可交付资产至少关联：稳定 ID、表示类型、原生格式、URI、SHA-256、字节数、坐标/单位、来源资产、生成工具与版本、代码 commit、配置哈希、许可状态、质量报告和已知限制。

真实观测、估计、人工假设、生成补全必须可区分；遵守 ADR-0014 的真实参考像素要求。

## 3. 需求分解

完整需求追踪见 [REQUIREMENT-TRACEABILITY-v0.1.md](REQUIREMENT-TRACEABILITY-v0.1.md)。

| ID | 需求域 | 必须具备的能力 | 主要验证 |
|---|---|---|---|
| SYS-01 | 多模态输入 | 图像/视频/点云/深度/文本数据登记和校验 | 输入契约、哈希、许可 |
| SYS-02 | 任务执行 | 可配置、可追踪、可复现地调用专业工具 | Run Manifest、失败恢复 |
| SYS-03 | 感知 | 相机、深度、分割、跟踪、姿态等可插拔 | 与真值/人工标注比较 |
| SYS-04 | 创建 | 参数化/程序化/生成式资产可编辑、可复现 | 参数回放、结构检查 |
| SYS-05 | 重建 | 几何/视觉/尺度/完整度有明确评价 | 点云、Mesh、Gaussian 分表示评价 |
| SYS-06 | 动态 | 时间戳、骨架、动作、对象轨迹可表达 | 连续性、抖动、脚滑/接触 |
| SYS-07 | 场景组织 | 多表示资产可组合并保留来源 | Schema、关系、坐标测试 |
| SYS-08 | 渲染体验 | 按表示加载，支持视角浏览和交互 | 浏览器自动测试、人工评审 |
| SYS-09 | 质量报告 | 指标绑定表示、方法、数据划分和证据 | Schema + 证据完整性 |
| SYS-10 | 许可治理 | 代码/权重/数据/输出/再分发分别登记 | License Gate |
| SYS-11 | 资源治理 | GPU 串行队列、内存/时间/磁盘预算 | 资源记录与超限失败 |
| SYS-12 | 扩展性 | 新模型/工具通过 Adapter 接入 | 契约兼容与回归测试 |

### 3.1 质量不是单一分数

每份 Quality Report 必须标明被评价的表示和评价方法。至少区分：
- 几何：Accuracy、Completeness、F1、Chamfer、尺度误差。
- Mesh：流形性、法线、连通分量、孔洞、退化面、纹理完整性。
- 视觉：PSNR、SSIM、LPIPS、感知检查和人工评价。
- 动态：轨迹误差、姿态误差、时序抖动、接触和脚滑。
- 交互：对象独立选择/编辑/保存/重载、状态机正确性。
- 性能：加载时间、帧率、延迟、峰值显存/内存、资产大小。
- 复现：代码/配置/数据/模型版本与输出哈希。

不同表示不可互相冒领指标；点云 F1 不等于 Mesh F1，也不等于 Gaussian 视觉质量。

## 4. 现有实验在总体架构中的位置

| 实验 | 主要验证问题 | 在平台中的职责 | 状态治理 |
|---|---|---|---|
| R-001 | 传统多视图静态重建是否可复现、几何是否可靠 | B：SfM/MVS/点云/Mesh 质量基线 | 保留已有分场景、Known-Pose 与 Independent SfM 结果；人工验收状态按最新证据 |
| R-002 | 学习式多视图几何方法的收益与边界 | B：模型 Adapter 对照 | 先许可和权重核验，再 Smoke |
| R-003 | Gaussian 原生表示的训练/渲染质量与资源成本 | B/E：Gaussian 管线与 Renderer | 不因早期固定高斯基线低分而否定整个方法 |
| C-001 | 自然语言到可运行、可编辑程序化环境 | A/E：生成工作流和编辑性 | 保留 Pilot REJECTED/返工证据，不用新任务覆盖旧结果 |
| G-001 | 单视频/参考图到可编辑、可交互场景 | A/B/D/E 跨域纵切片 | 明确 2D compositor 与真正 3D runtime 的边界 |
| H-001 | 人体姿态/形态/动作恢复与驱动 | C：人体和动态 | 保留许可门禁及单视角/多视角比较 |
| D-001 | 多传感器道路动态场景 | B/C/E：静态环境、动态对象和轨迹 | 保留原 ID，先短序列预检 |

**禁止**新架构提案把上述实验合并成一个新实验编号，或把实验计划状态自动提升为通过。

## 5. 实施路线（提案，不替代 P0–P5）

该路线是架构改造的增量执行顺序，不重新定义项目阶段。

### Phase A — Baseline & Governance Alignment
- 读取权威基线、ADR、实验注册表、数据集注册表、执行看板。
- 建立需求追踪映射，标记现有实现/证据/缺口。
- 核对 PR #16 的最新变更和 review findings。
- 统一文档状态词和报告引用。
- Exit：不存在重复任务；所有状态均能追溯到证据。

### Phase B — Contract & Evidence Hardening
- 复用现有 Scene/Asset/Run/Quality Schema v1，不破坏兼容性。
- 为新需求提出 Schema v2 草案前，先写迁移与兼容测试。
- 完善 Quality Report 与 Evidence Index 的关联；不擅自改写已验收历史报告。
- 强化 split manifest、数据完整性报告、失败关闭（fail-closed）许可/完整性门禁。
- Exit：valid/invalid fixtures、回归测试和端到端样例通过。

### Phase C — Vertical Slice Validation
- 选择已有成熟实验资产，打通 Runner → Manifest → Asset Registry → Viewer → Quality Report。
- 不以新增架构代码代替真实工作流。
- 同时保留至少一个静态重建表示和一个不同原生表示的接入验证。
- Exit：可从 manifest 载入真实资产，浏览/定位/查看报告，并能追溯输入和产物。

### Phase D — Capability Expansion
- 按现有实验优先级推进 R-001/R-003/G-001/C-001 等具体缺口。
- 每次只启动资源可控的工作项；GPU 任务串行。
- 新数据集先过许可、完整性、划分和预算 Gate。
- Exit：每项能力给出 ADOPT / DEFER / REJECT 决策和证据。

### Phase E — Reuse & Productization
- 只有两个以上真实管线重复需要且契约稳定时，提取公共模块。
- C++ Core 仍需满足 ADR 规定的多管线需求、稳定 API/golden tests、可测量收益等条件。
- Viewer/Studio 按真实工作流逐步增强，不提前建设完整编辑器或 World Orchestrator。

## 6. 验收原则

1. **计划不等于实现；实现不等于运行；运行不等于质量通过；自动通过不等于人工接受。**
2. 所有验收绑定具体 commit、数据 split、工具版本、配置和输出哈希。
3. Held-out 仅在配置冻结后使用；使用后标记 consumed，不反复调参。
4. 失败和部分通过必须保留，不能用新结果覆盖历史结果。
5. 视觉一致性必须固定相机、分辨率、裁切、色彩管理、时间戳和 mask。
6. 交互验收必须验证对象级可编辑性、保存/重载和真实 Runtime 行为。
7. 许可不清楚即 BLOCKED_LICENSE；不得以技术可行性替代权利确认。

## 7. 资源与风险控制

- GPU：按现有 RTX 4060 Laptop 8GB 约束做预算；重型任务串行，不把 A100/更大显存性能写成用户硬件实测。
- 数据：原始数据默认不进 Git；登记来源、版本、许可、哈希、获取方式和存储位置。
- 模型：代码许可证与 checkpoint/weights 许可证分别审查。
- 生成内容：生成区域和推断区域标记 provenance/uncertainty。
- 坐标：显式记录坐标系、单位、相机方向和像素中心约定，golden tests 为硬门槛。
- 浏览器：WebGL2 为当前基线；WebGPU 专项验证，不阻塞主路线。
- 架构：禁止为尚未出现的多用户/分布式需求提前建设微服务、数据库集群或复杂调度。

## 8. 决策清单

本提案在审阅前全部保持 PROPOSED。建议按以下顺序审议：

1. 是否接受五类技术协同路线作为项目级架构解释（不改变 v1.2）。
2. 是否接受需求追踪表作为新增治理视图（不替代既有 Tracker）。
3. 是否接受测试矩阵作为 Benchmark Suite 的增量补充（不冻结新阈值）。
4. 是否接受现有 Quality Report Schema v1 继续作为兼容基线，后续 v2 另行 ADR。
5. 是否批准在 Phase A/B 做文档和契约审计；任何代码/Schema 破坏性变更另行审批。

**未获得明确批准前，不升级基线、不改 ADR 状态、不改变实验验收、不删除文件、不合并本提案 PR。**
