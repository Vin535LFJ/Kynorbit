# Kynorbit 总体架构与技术栈提案 v0.1（Proposal）

- **状态：** PROPOSAL v0.1 — 设计提案，保留细节与实施计划；已确认的稳定原则已逐项固化为 ADR-0005～ADR-0011；未确认的实施细节仍属 Proposal；不升级 [REFERENCE-BASELINE-v1.2.md](REFERENCE-BASELINE-v1.2.md) 至 v1.3。
- **日期：** 2026-12-16（v0.1 初稿 2026-12-16；同日按用户复核意见修订：`kynorbit-core` 启动条件增加“统一跨管线坐标/相机/变换语义的正确性收益”，补充 Rig/Motion 与 `.blend` 资产登记细节；详见 §13）。2026-12-17 再次逐条对齐 §9.2 准入条件与用户决定表述，并同步 §2.1/§3 的引用与触发条件表述。2026-12-17 决策确认：长期技术分工、C++ 核心暂不创建、第一阶段运行形态、资产策略等稳定原则固化 ADR-0005～ADR-0007；基线本轮不升级 v1.3；§10/§11/§12 同步。
- **关系：** 保留 [REFERENCE-BASELINE-v1.2.md](REFERENCE-BASELINE-v1.2.md) 的 A–E 长期能力、P0–P5 阶段、G0–G6 工程关卡与六层逻辑架构（L0–L5）；保留 `P2 IN_PROGRESS`、`P3/P4/P5 DEFERRED`；不覆盖或重写 v1.2 基线，不立即创建任何新仓库或新模块目录。
- **相关文档：** [REFERENCE-ARCHITECTURE.md](../02-architecture/REFERENCE-ARCHITECTURE.md)、[TECHNOLOGY-MAP.md](../01-knowledge/TECHNOLOGY-MAP.md)、[ROADMAP.md](ROADMAP.md)、[BENCHMARK-SUITE-PLAN-v0.1.md](../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)、[PROJECT-REGISTRY.json](../03-projects/PROJECT-REGISTRY.json)、[AI-WORKFLOW.md](../08-operations/AI-WORKFLOW.md)。

---

## 0. 现状盘点：已实现 / 外部工具 / 规划中

在讨论目标架构前，先严格区分仓库当前真实存在的内容与仅存在于设计层面的内容。

| 类别 | 内容 | 位置/证据 | 状态 |
|---|---|---|---|
| **已实现（仓库内）** | 实验治理脚本：注册表校验、Dashboard 生成 | `scripts/validate_program.py`、`scripts/generate_dashboard.py` | 已存在（Python） |
| **已实现（仓库内）** | R-001 专用实验脚本：数据集预检、ETH3D 下载、环境盘点、CPU Sparse SfM Runner、Dense MVS Runner、真值 MLP 准备 | `kynorbit-lab/scripts/validate_r001_dataset.py`、`download_eth3d.py`、`check_environment.py`、`run_colmap_sparse.py`、`run_r001_mvs.py`、`prepare_r001_ground_truth_mlp.py` | 已存在（Python，R-001 专用，非通用任务编排器） |
| **已实现（仓库内）** | 单元测试 5 个模块（36 项）与 `pyproject.toml`（Python ≥3.11） | `kynorbit-lab/tests/` | 已存在（Python） |
| **已实现（仓库内）** | 固定版本 ETH3D evaluator 的 Docker 构建文件 | `kynorbit-lab/experiments/R-001-ETH3D/evaluator/Dockerfile` | 已存在；evaluator 本身是上游 C++ 工具，不在仓库内 |
| **已实现（仓库内）** | JSON 注册表、项目状态、实验/数据集台账、少量模板与 `project-registry.schema.json` | `03-projects/`、`04-experiments/`、`05-datasets/`、`schemas/`、`templates/` | 已存在；**尚无 Scene/Asset/Run Manifest 的 JSON Schema 实现** |
| **已实现（仓库内）** | 实验产物与公开证据（R-001 点云/网格/评价/预览；G-001 视频/参考图/M1 预览） | `04-experiments/*/artifacts/` | 已存在（数据/文档，不是运行时代码） |
| **外部工具（非 Kynorbit 代码）** | COLMAP 3.13.0、ETH3D evaluator、Open3D 0.20.0、Docker、Depth Anything V2 Small（Hugging Face 权重）、Blender / Unity（本机已装未接入） | 本机/WSL 环境；运行日志与 manifest | 外部工具，按版本/许可登记 |
| **仅设计/原型（不在仓库）** | 交互式复核查看器 `review-interactive.html`（单文件 WebGL 原型） | `D:\KynorbitHandoff\R001\`（Git 外 handoff） | 验收辅助原型，不是产品 Viewer，不在仓库 |
| **规划中（本提案）** | C++20 原生核心（core/geometry/io/adapters/runtime）、通用 Task/Pipeline Runner、Scene/Asset Manifest 与 Registry 实现、TypeScript Web UI 与 Three.js Viewer、pybind11/gRPC 边界、Asset 内容寻址 | 本文件 | **未实现，未创建目录/仓库** |

**明确声明：** 仓库当前没有任何 C++、TypeScript、JavaScript 或 HTML 产品代码；没有通用任务调度器、没有数据库、没有消息队列、没有独立微服务、没有自研渲染引擎。本提案中的所有模块名（`kynorbit-core`、`kynorbit-geometry`、`kynorbit-io`、`kynorbit-adapters`、`kynorbit-runtime`）都是**规划名称**，不是已存在模块，也不是已创建仓库。

---

## 1. 六层总体架构（保留 v1.2 定义）

六层是**逻辑职责边界**，不是六个独立程序、六个软件包或六个仓库。

| 层 | 名称 | 职责 | 当前真实状态 |
|---|---|---|---|
| **L0** | User Interface / AI Agent | 接收自然语言、图片、视频、传感器数据；理解目标与约束；生成任务配置、建模脚本或工具参数；根据运行结果、预览与 QA 反馈迭代 | Web UI 与 AI Agent 均未实现；当前由人工 + Agent 直接操作 CLI/文档 |
| **L1** | Task / Pipeline Runner | 读取任务配置、输入预检、调用已选定的专业工具、记录状态/命令/环境/参数/日志、校验输出、保存 Run Manifest 与 Quality Report | 已有 R-001 专用脚本（Python CLI）；通用 Runner v0 规划中 |
| **L2** | Professional Pipelines | A 程序化创造、B 静态重建、C 动态人物、D AI 视觉生成、E 体验管线，以及 D-001、G-001 跨领域实验；各管线保留自己的输入输出与指标 | R-001 重建管线已执行；G-001 M1 探针已执行；其余 PLANNED |
| **L3** | Scene & Asset Management | Scene Manifest、Asset Registry、资产 ID/原生表示/URI、坐标与变换契约、来源/版本/配置哈希/许可、质量报告与验收状态 | 仅设计（v1.2 定义了字段草案）；尚无 schema 实现与注册表运行时 |
| **L4** | Adapters / Renderers / Simulation | 为已验证的工具和表示建立适配器：COLMAP/MVS/VGGT、Blender、Gaussian、Three.js、Mesh/Point Cloud/Gaussian/NeRF/Rig Renderers、后期 Physics Adapter | 仅以 CLI/Docker/脚本方式调用外部工具；尚无统一 Adapter 接口层 |
| **L5** | Viewer / Experience / Delivery | 最小 Viewer：加载原生资产、场景浏览、相机控制、对象选择、表示切换、元数据与质量报告；后续 Studio | 仅 handoff 中有单文件复核查看器原型；产品 Viewer 未实现 |

### 1.1 依赖方向与数据流

**依赖方向（只允许向下调用，不允许反向依赖）：**

- L0 → L1：提交任务/对话/配置，接收状态与结果摘要。
- L1 → L2：按任务选择并调用管线；L1 不实现算法。
- L2 → L4：通过 Adapter 调用外部工具/原生核心/渲染器；L2 不直接依赖 L5。
- L2 → L3：产出原生资产文件 + Run Manifest + Quality Report，由 L3 登记为 Scene/Asset。
- L3 → L5：Viewer 读取 Scene Manifest 与 Asset 引用，不直接解析工具内部状态。
- L4 → L5：Renderer 为 Viewer 提供对应表示的可视化能力。
- 横切：`Manifest / Contract（JSON + JSON Schema）` 与 `Dataset/Registry 治理` 被各层引用；数据与运行产物存放在 Git 工作树之外。

**核心数据流：**

```
输入（数据集/参考图/视频/任务 brief）
  → L0 生成任务配置（task.yaml / prompt / constraints）
  → L1 预检 + 启动运行目录 + 记录环境/命令
  → L2 调用 L4 外部工具/原生核心执行算法
  → 产出：原生资产（PLY/GLB/COLMAP/3DGS/…）+ Run Manifest + Quality Report + 日志
  → L3 登记 Asset/Scene（ID、原生格式、坐标系、来源、版本、哈希、许可、质量）
  → L5 Viewer 加载并呈现，人工/AI 评审
  → 反馈回 L0 形成下一轮任务配置（可追溯的迭代记录）
```

**部署形态（第一阶段）：** Modular Monolith（单仓库、逻辑模块化）+ 独立计算进程（COLMAP/Blender/推理/评测以 CLI 或 Worker 子进程运行）+ 浏览器 Viewer。**不是微服务架构。**

---

## 2. 推荐语言方向与技术栈

| 模块 | 首选技术 | 选择理由 | 当前状态 |
|---|---|---|---|
| Web UI | **TypeScript** | 类型安全、与浏览器/Three.js 生态一致、适合复杂状态与 Manifest 校验展示 | 规划中 |
| AI Agent | **Python** | LLM/Agent 生态、与实验脚本/数据工具同语言、迭代快 | 规划中（当前由外部 Agent 直接驱动） |
| Task / Pipeline Runner | **Python** | 编排逻辑复杂但计算不密集；复用现有脚本、日志、manifest 经验；与数据/推理生态一致 | R-001 专用脚本已存在；通用 Runner 规划中 |
| AI / CV / Model Inference | **Python + PyTorch** | 上游模型（VGGT、深度、分割、3DGS、人体姿态）几乎均为 Python/PyTorch 生态 | 外部模型；R-002/H-001 等规划中 |
| Geometry / Native Core | **C++20** | 性能、几何算法、内存控制、与原生库/GPU 数据布局对接；长期核心资产 | 规划中，未创建 |
| Native IO / Geometry Adapter | **C++20** | 大文件解析/写出（PLY/GLB/COLMAP/LAS）性能敏感、格式细节多，适合统一在原生层 | 规划中，未创建 |
| Blender Automation | **Python (bpy)** | Blender 官方自动化接口；资产制作/离线渲染/批处理 | 外部工具；本机已装，未接入 |
| Viewer | **TypeScript + Three.js** | 浏览器交付、现有 WebGL 2 基线、与 Web UI 同语言 | 规划中；仅 handoff 原型 |
| Browser Rendering | **WebGL 2 起步，WebGPU 专项验证** | 兼容性优先；WebGPU 需按 v1.2 的 TSL/材质兼容性专项测试后逐步采用，保留 WebGL 2 回退 | 规划中 |
| Shader | **GLSL；未来按需 WGSL** | 与 WebGL 2/Three.js 现状一致；WebGPU 路线确定后再引入 WGSL | 规划中 |
| Manifest / Contract | **JSON + JSON Schema** | 语言中立、可校验、可版本化、可审计；与现有注册表风格一致 | 现有注册表为 JSON；Scene/Asset/Run Schema 规划中 |
| 构建（原生） | **C++20 + CMake** | 跨平台、与 COLMAP/Open3D/PCL/Eigen 等生态一致 | 规划中 |
| 构建（Python） | `pyproject.toml`（setuptools） | 现有 Lab 已使用 | 已存在 |
| 构建（TypeScript） | 待定（提案：Vite/tsc 等轻量工具链） | 不提前绑定框架；按 Viewer 实际需要选择 | 规划中 |

### 2.1 为什么不是“全部 C++”

- **AI/CV/模型推理**依赖 Python + PyTorch 生态，重写为 C++ 成本高、收益低，且模型版本迭代快。
- **实验编排/数据治理**需要快速迭代、脚本化与大量文本/JSON 处理，Python 更适合；现有 Lab 已验证可用。
- **UI 与浏览器体验**必须运行在浏览器，TypeScript + Three.js 是自然选择；WebGL/WebGPU 只存在于 JS/TS 侧。
- **C++ 只承担真正需要它的部分**：性能敏感的几何/点云/网格计算、原生 IO、需要与 C++ 库共享内存/数据结构的核心；且必须由真实复用与可证明收益触发（见 §9.2）。

### 2.2 Rust 与 Go 的引入条件

不预先排斥，也不为它们制造需求；暂不作为强制依赖。

| 语言 | 值得引入的条件 | 当前判断 |
|---|---|---|
| **Rust** | ① 出现明确需要内存安全 + 高并发的原生组件（如 WASM 运行时核心、并行几何/流处理内核）；② 目标库生态以 Rust 为主且无等价 C++ 方案；③ 团队维护能力与构建链已具备；④ 有可测量的性能/安全收益 | 目前无具体需求，不引入 |
| **Go** | ① 出现真实的多用户控制面/远程执行服务（任务调度 API、认证、对象存储网关、长时服务）；② 需要简单并发与快速部署的网络服务；③ 服务边界已经稳定且 Python 难以胜任运维/并发要求 | 当前不建服务化架构，不引入 |

---

## 3. C++ 核心模块规划（未来，不现在创建）

推荐 **C++20 + CMake**。以下均为规划模块名与职责边界，**当前不得创建目录/仓库，不得重写现有 Python Lab**。

| 规划模块 | 主要职责 | 候选内容 | 何时开始（触发条件） | 依赖方向 |
|---|---|---|---|---|
| `kynorbit-core` | 基础数学、坐标、相机、变换、单位与约定 | 向量/矩阵/四元数、SE(3)/Sim(3)、相机模型（PINHOLE、鱼眼/THIN_PRISM_FISHEYE 等按需）、像素中心约定转换（COLMAP/OpenCV/glTF）、T_cw/T_wc 显式类型、单位与坐标系标识 | **第一个 C++ 模块候选**：仅当同时满足 §9.2.1 三条准入条件（至少两个真实管线存在相同需求；数据类型与 API 契约稳定并有 golden tests；至少一项可证明的收益）时启动；首模块仅含最小数学、坐标、单位、相机与变换类型 | 无内部依赖（仅标准库 + 数学库如 Eigen，按需） |
| `kynorbit-geometry` | 点云、网格与几何处理 | 点云/网格数据结构、空间索引（KD-tree/体素）、法线估计、ICP/配准、下采样/去噪、网格拓扑诊断（流形性、边界环、连通分量）、简化/平滑（按需） | 当点云/网格规模或交互延迟使 Python/Open3D 成为实测瓶颈，或两个管线重复实现同一几何算子时 | 依赖 `kynorbit-core` |
| `kynorbit-io` | 原生格式读取/写出与转换 | PLY、glTF/GLB、COLMAP `cameras/images/points3D`（bin/txt）、OBJ（可选）、LAS/LAZ（按需，地理空间）；统一错误与流式/内存映射读取 | 当大文件 IO 成为耗时瓶颈或需要统一的格式校验/转换层时；可先以独立 CLI 验证 | 依赖 `kynorbit-core` |
| `kynorbit-adapters` | 外部算法/原生库的进程内适配 | 对需要进程内集成的原生库提供薄封装与数据转换（不重写 COLMAP/MVS/3DGS/Blender）；每适配器声明输入/输出/坐标/资源/版本/许可/质量证据 | 出现明确的进程内集成需求且 CLI 进程方案无法满足性能/内存要求时 | 依赖 `kynorbit-core` / `kynorbit-io` |
| `kynorbit-runtime` | 未来原生场景运行时 | 场景图、资产流式加载、LOD、原生渲染后端（优先评估 wgpu；Vulkan/DX12/Metal 为候选底层）、交互运行时 | 仅在浏览器 Viewer 已无法满足明确的桌面/大规模资产需求，且用户批准后评估；**当前不实施** | 依赖 `core/geometry/io` |

### 3.1 工程约束（提案）

- 语言标准：C++20；构建：CMake（+ Ninja/Presets，具体按环境确认）；编译器：MSVC / Clang / GCC 中按目标平台选择并记录。
- 目录与仓库：未获批准前不创建 `native/`、`kynorbit-core/` 等目录或仓库；未来若批准，先以 monorepo 内 `native/`（或类似单一目录）承载，不立即拆分为多个专业仓库（符合 P3 DEFERRED）。
- 测试：每个 C++ 模块需有单元测试（框架待 ADR 选定，如 GoogleTest/Catch2）、坐标/相机/格式往返 golden tests、sanitizer（ASan/UBSan）运行；与 Python 现有测试互不替代。
- ABI/边界：跨语言只暴露稳定的 C ABI 或 pybind11 绑定层；避免跨编译器暴露 C++ STL 类型；版本号遵循语义化版本。
- 禁止事项：不重写 COLMAP/MVS/3DGS/Blender/Three.js；不因“性能优化”提前重写已验证的 Python 代码；不把规划模块写入“已实现”状态。

---

## 4. 跨语言接口策略

优先级从高到低：

1. **默认：CLI + 版本化 JSON Manifest + 文件产物。**
   - 进程隔离、语言无关、可审计、可重跑；大文件只传路径与哈希，不通过管道/网络传输。
   - 每个 CLI 的输入/输出契约由 JSON Schema 描述，退出码与错误格式统一；Run Manifest 记录命令、版本、环境、输入哈希、输出哈希。
   - 适用于：Python Runner ↔ COLMAP / Open3D / Blender / 深度模型 / ETH3D evaluator / C++ 工具（初期）。
2. **Python ↔ C++ 高频调用：按需使用 pybind11。**
   - 仅当性能分析证明进程启动/序列化/拷贝开销显著影响任务（如交互式几何处理、逐帧大量小调用）时采用。
   - C++ 核心不依赖 Python 头文件；绑定层作为薄包装单独构建；提供预编译轮子或明确构建步骤；保留 CLI 作为回退与调试入口。
3. **跨进程、跨机器服务化：未来按需采用 gRPC + Protocol Buffers。**
   - 仅当出现真实的多用户、远程 GPU 执行、跨机器任务分发需求时引入；届时再设计认证、任务队列、对象存储与数据库。
   - 现在不引入 RPC、消息队列、微服务或分布式调度。

**禁止/避免：**

- 不为每个几何函数设计 RPC；不通过 RPC/消息队列传输大型 PLY/GLB/点云文件。
- 不引入共享内存黑盒协议；如未来需要，必须有版本化布局与测试。
- 不以“未来可能服务化”为理由提前引入 gRPC/Protobuf 依赖。

---

## 5. 资产与场景数据

### 5.1 Manifest 与真实资产格式的区分

**Manifest 是描述与契约（JSON + JSON Schema），资产是原生表示文件（各自格式）。** 不强制所有资产转为 Mesh。

| 对象 | 格式（提案） | 说明 |
|---|---|---|
| Scene / Asset / Run Manifest、Quality Report、Dataset Card | **JSON + JSON Schema** | 语言中立、可校验、可版本化；Schema 文件放 `schemas/`（现有仅 `project-registry.schema.json`） |
| Mesh | **glTF 2.0 / GLB**（主，交换与运行时交付）；OBJ/PLY 作为中间格式；**`.blend` 保留为 Blender 源资产** | 不要求所有表示转 Mesh；转换产生新资产并记录来源 |
| Point Cloud | **PLY**（基础格式）；超大规模或地理空间点云必要时评估 **LAS/LAZ** | PLY 不是所有点云的唯一格式；原始点云、融合点云、真值扫描均保留原生格式与哈希 |
| Gaussian / NeRF | 各自原生表示格式（如 Gaussian splat 原生文件、NeRF 配置与模型权重） | 专用 Renderer，不作为普通 Mesh；权重与输出许可分别登记 |
| COLMAP 模型 | **COLMAP 原生** `cameras/images/points3D`（bin/txt） | 保留原生相机与重建模型；不强制转换丢失信息 |
| Rig / Motion / 人体 | 原生骨架、动作与关节约定数据（如 SMPL/骨架/动画原生文件） | 必须显式登记：**关节名称、骨架层级/结构、父子关系、帧率、时间戳、单位、坐标约定、Retargeting 映射**；转换需记录映射关系 |
| 视频 / 图像 | 原始格式（MP4/PNG/JPG 等） | 记录来源、帧率、分辨率、哈希与许可 |
| OpenUSD | **未来候选**（复杂场景组合、非破坏性编辑） | 当前不设为强制依赖；仅当组合场景/编辑需求被真实项目证明后再做 ADR 评估 |

### 5.2 Manifest 最小字段（提案）

所有 Manifest 至少包含：

- `schema_version`（语义化版本）、`id`、`kind`（scene / asset / run / quality / dataset）。
- 资产/场景：`asset_id` / `scene_id`、`representation_type`（mesh / point_cloud / gaussian / nerf / colmap / rig_motion / video / procedural / other）、`native_format`、`uri` 或相对路径 + `sha256` + `bytes`。
- 坐标系与单位：`frame_id`、`handedness`、`up_axis`、`unit`、`origin`；相机/变换字段显式区分 `T_cw`（World-to-Camera）与 `T_wc`（Camera-to-World），记录相机模型、图像尺寸、内参、畸变、像素坐标约定。
- Rig / Motion 专用：关节名称与顺序、骨架层级/父子关系、静止姿态、帧率、时间戳/时间基准、单位与坐标约定、Retargeting 源-目标关节映射。
- 来源与复现：`dataset_id`、`source_assets`、`pipeline`、`tool` + `tool_version`、`code_commit`、`config_hash`、`seed`、`created_at`、`environment`（硬件/驱动/依赖）。
- 许可记录：数据许可、代码许可、模型权重许可、输出使用限制、商业/再分发状态（分别字段，不合并为单一 `license`）。
- 质量：`quality_report` 引用（指标、容差、阈值、是否达到、Automated Visual Review、Human Acceptance 状态）、已知限制。
- 关系：`parent_assets` / `derived_from`、`dependencies`。

### 5.3 资产原则

- 原生表示优先：Point Cloud、Mesh、Gaussian、NeRF、COLMAP、Rig/Motion、Video 并存，各有 Renderer；不把“统一 Mesh”作为前提。
- 内容寻址：资产以 `sha256` 标识内容；Manifest 记录路径 + 哈希；同一内容不重复存储（未来可按需对象存储）。
- 转换可追溯：任何跨表示转换（如点云 → Mesh、COLMAP → 其他格式）都创建新资产并记录工具、版本、参数与来源。
- 许可随资产走：每个资产继承/声明许可状态；未核验权利的资产不得进入发布/商业链路。

---

## 6. 运行形态：Modular Monolith + 独立计算进程

### 6.1 第一阶段运行形态

- **单仓库 Modular Monolith**：总控文档/注册表 + `kynorbit-lab`（Python 实验编排）+ 未来 `schemas/`（JSON Schema）+ 未来经批准的原生模块目录/Web 目录；逻辑边界清晰但不拆服务。
- **独立计算进程**：COLMAP、Blender、Open3D/几何处理、PyTorch 推理、ETH3D evaluator 等以独立 CLI/Worker 进程运行；Runner 负责启动、传参、收集日志、退出码、资源监控与产物登记。
- **文件系统即接口**：输入/输出/日志/manifest 都在运行目录中；大文件只传路径与哈希；数据、缓存、运行产物放 Git 工作树之外（如 `D:\KynorbitData`、`D:\KynorbitRuns`、`D:\KynorbitHandoff`）。
- **状态存储**：第一阶段以 JSON 注册表 + 文件系统（Run 目录/Manifest）为准；不引入 PostgreSQL、Redis、Kafka/RabbitMQ、分布式调度器、Kubernetes。
- **并发纪律**：单机单用户，同一时间只运行一个高负载 GPU 任务；Runner 未来可用运行锁文件/队列文件避免并发冲突。
- **安全与权限**：数据许可、模型许可与路径白名单在 Runner 预检中校验；不把凭证/API Key 写入仓库。

### 6.2 何时需要服务化（触发条件）

只有出现以下真实需求时才设计服务化架构（届时另立 ADR）：

- 多用户并发提交与权限隔离；
- 远程 GPU/多机执行与任务队列；
- 大规模数据集/资产的集中对象存储与访问控制；
- 长时在线服务（API/Web 后端）与持久化任务状态。

---

## 7. 架构与语言矩阵

| 模块 | 主要职责 | 语言 / 框架 | 接口 / 契约 | 输入 → 输出 | 依赖方向 | 进程边界 | 测试方式 | 当前状态 |
|---|---|---|---|---|---|---|---|---|
| Web UI | 任务提交、状态展示、Manifest/质量报告查看、验收标注 | TypeScript（框架待定） | 任务请求 JSON + Manifest 读取；未来本地 HTTP/文件协议（待 ADR） | 用户操作/任务配置 → 任务请求/评审结果 | L0 → L1 | 浏览器（独立进程） | 组件/端到端测试（工具待定） | 规划中 |
| AI Agent | 理解目标与约束、生成任务配置/脚本/参数、依据反馈迭代 | Python + LLM/工具调用 | 任务配置 YAML/JSON + CLI 工具调用；未来 Runner API | 自然语言/参考素材 + 运行反馈 → 任务配置/修改建议 | L0 → L1 | 独立进程/CLI | 任务回放测试、配置 Schema 校验 | 规划中（当前由外部 Agent 人工驱动） |
| Task / Pipeline Runner（通用 v0） | 任务读取、预检、调用管线、日志/资源/manifest、质量汇总 | Python | **CLI + 版本化 JSON Run Manifest + 运行目录**（默认契约） | 任务配置 + 数据路径 → Run 目录 + Run Manifest + Quality Report | L1 → L2/L4 | CLI 进程 | 单元测试 + 干跑/真实小样本测试 | **部分已存在**（R-001 专用 `run_r001_mvs.py`、`run_colmap_sparse.py`）；通用 Runner 规划中 |
| 数据集校验/下载 | 预检、归档校验、SHA-256、许可确认 | Python（现有脚本） | CLI + JSON preflight/manifest | 数据目录/归档 → preflight JSON、manifest | L1/L2 支撑 | CLI 进程 | unittest（现有） | 已存在（R-001 专用） |
| R-001 重建管线（Sparse/Dense/评测） | COLMAP Sparse、对齐、Dense、Poisson、官方 evaluator 调用 | Python + 外部 COLMAP 3.13 / Docker evaluator | CLI + Run Manifest + 文件产物（PLY/JSON/日志） | 图像 + 标定/位姿 → 点云/网格/评价 JSON | L2 → L4 | CLI 进程 + 容器 | unittest + 真实运行证据 | 已存在并已执行 |
| R-002 VGGT-Omega 推理 | 前馈相机/深度/点图推理、窗口对齐、几何评价 | Python + PyTorch（外部模型） | CLI + Run Manifest + 原生点图/相机文件 | 4–6 图/序列 → 相机/深度/点云 + 评价 | L2 → L4 | 独立 GPU 进程 | 许可检查、smoke、几何对照 | 规划中（PLANNED，NOT_RUN） |
| R-003 3DGS / Splatfacto | 冻结划分、训练、held-out 渲染、性能记录 | Python + Nerfstudio/gsplat（外部） | CLI + Run Manifest + Gaussian 原生资产 + 渲染图 | COLMAP 模型 + 图像 → Gaussian 资产 + 渲染指标 | L2 → L4 | 独立 GPU 进程 | 冻结 split 检查、渲染对照 | 规划中（PLANNED，NOT_RUN） |
| H-001 动态人体 | 姿态/动作恢复、SMPL、Rig Retargeting、单/多视角对照 | Python + PyTorch（外部） | CLI + 标注/动作/骨架文件 + 指标 JSON | AIST++ 视频/标注 → 骨架/动作/角色驱动结果 | L2 → L4 | 独立 GPU 进程 | 标注一致性、MPJPE/接触检查 | 规划中（PLANNED，NOT_RUN） |
| D-001 道路场景 | 鱼眼/LiDAR/位姿融合、静动态分离 | Python（外部工具） | CLI + 点云/场景/预览 + 指标 JSON | KITTI-360 短序列 → 点云/场景/预览 | L2 → L4 | 独立进程 | 标定投影检查、短序列验证 | 规划中（PLANNED，NOT_RUN） |
| C-001 程序化环境 | Brief → 代码/场景 → 渲染 → 评审迭代 | Python + Blender bpy + TypeScript/Three.js（未来） | 任务规格 JSON + 程序化源码/GLB/截图 + Manifest | 任务 brief/约束 → 程序化场景 + 截图 + Manifest | L2 → L4 | 独立进程 + 浏览器 | 任务规格自动检查 + 人工 rubric | 规划中（PLANNED，NOT_RUN） |
| G-001 视频→场景管线 | 深度/分割/平面/相机/资产/运行时/渲染一致性 | Python（M1 深度探针与场景解析脚本在 handoff）+ 未来 TS 运行时 | 视频/参考图 → Scene Manifest/GLB/JSON + 渲染对照 | 视频 + 参考图 → Scene Manifest/资产/可玩场景 | L2 → L4 | 独立进程 | M1–M5 验收 + 渲染一致性 | 进行中（M1 第二步完成；焦距/尺度待定，M1 仍 IN_PROGRESS，未进入 M2） |
| Scene/Asset Registry & Manifest 校验 | Scene/Asset/Run/Quality Manifest 的 Schema 校验、索引、来源/许可登记 | JSON Schema + Python 校验器（规划） | **JSON + JSON Schema**；校验 CLI/库 | 资产/运行产物 + 元数据 → 校验后的 Manifest/Registry | L3（被 L1/L2 写入，被 L5 读取） | 库/CLI | Schema 正反例测试、往返测试 | 规划中（仅有注册表 JSON，无 Scene/Asset schema） |
| 原生核心 `kynorbit-core` | 数学、坐标、相机、变换、单位 | C++20 + CMake（规划） | C++ 库 API + 稳定 C ABI；按需 pybind11 | 变换/相机参数 → 规范化数值/矩阵 | 被 geometry/io/adapters 依赖 | 库（未来可选 pybind11 进程内绑定） | 单元/golden tests | 规划中（未创建） |
| `kynorbit-geometry` | 点云/网格/空间索引/拓扑诊断/配准 | C++20 + CMake（规划） | C++ 库 API + CLI | 点云/网格 → 处理结果/统计 | → core | 库/CLI | 单元/属性/性能测试 | 规划中（未创建） |
| `kynorbit-io` | PLY/GLB/COLMAP/LAS 等读写转换 | C++20 + CMake（规划） | C++ 库 API + CLI | 原生文件 ↔ 内存结构 | → core | 库/CLI | 往返测试、坏文件测试 | 规划中（未创建） |
| `kynorbit-adapters` | 外部原生库薄封装 | C++20 + CMake（规划） | C++ 库 API + CLI | 外部库输入/输出契约 | → core/io | 库/CLI | 契约测试 | 规划中（未创建） |
| `kynorbit-runtime` | 未来原生场景运行时/渲染 | C++20（规划，不实施） | 原生库/应用接口（未定） | 场景/资产 → 原生渲染/交互 | → core/geometry/io | 独立应用/库 | 性能/渲染测试 | 规划中（未创建，不实施） |
| 外部工具适配器（当前形态） | COLMAP、ETH3D evaluator、Open3D、Blender、深度模型 | 外部工具原生语言（C++/Python）+ 调用脚本 | **CLI + 文件产物 + 版本固定**（当前默认） | 命令/配置 → 文件产物/日志 | L4 | 独立进程/容器 | 版本固定 + 运行 manifest | 已使用（外部工具） |
| Renderers | Mesh / Point Cloud / Gaussian / NeRF / Rig 各自渲染 | Three.js（TS）浏览器 + 外部离线渲染（Blender） | 资产 URL/Manifest + 相机 → 图像/帧 | 资产 + 相机 → 图像/帧 | L4 → L5 | 浏览器/独立进程 | 同机位渲染对照 | 规划中（仅离线 Open3D 预览脚本在 handoff） |
| Viewer | 资产加载、浏览、选择、表示切换、元数据/质量展示 | TypeScript + Three.js，WebGL 2 起步，WebGPU 专项验证 | 读取 Scene Manifest + 资产文件；输出视图/选择状态 | Scene Manifest + 资产 → 交互式画面 | L5（读 L3/L4） | 浏览器 | 交互/性能/渲染回归测试 | 规划中（handoff 有 `review-interactive.html` 原型） |
| Program 治理 | 注册表/链接校验、Dashboard、状态同步 | Python（现有脚本） | CLI + JSON 注册表 | 注册表/文档 → 校验结果/Dashboard | 横切 | CLI | `validate_program.py` | 已存在 |

**接口策略小结：** 默认契约是 **CLI + 版本化 JSON Manifest + 文件产物**；Python ↔ C++ 仅在 profiling 证明需要时用 **pybind11**；跨进程/跨机器服务化仅在真实多用户/远程执行需求出现后用 **gRPC + Protocol Buffers**。大文件只传路径 + SHA-256，不通过 RPC/消息队列传输。

---

## 8. Mermaid 总体架构图

```mermaid
flowchart TB
  subgraph L0["L0 · User Interface / AI Agent"]
    UI["Web UI<br/>TypeScript · planned"]
    AG["AI Agent<br/>Python · planned"]
  end

  subgraph L1["L1 · Task / Pipeline Runner"]
    RUN["Task / Pipeline Runner<br/>Python · R-001 scripts exist; generic runner planned"]
  end

  subgraph L2["L2 · Professional Pipelines"]
    PA["A · Create<br/>C-001 · planned"]
    PB["B · Reconstruct<br/>R-001 executed; R-002/R-003 planned"]
    PC["C · Dynamic Human<br/>H-001 · planned"]
    PD["D · AI Visual Generation"]
    PE["E · Experience pipelines"]
    PG["G-001 cross-domain<br/>M1 in progress"]
    PDK["D-001 KITTI-360<br/>planned"]
  end

  subgraph L3["L3 · Scene & Asset Management"]
    MAN["Scene / Asset / Run Manifest<br/>JSON + JSON Schema · planned"]
    REG["Asset Registry & Quality Reports<br/>planned"]
  end

  subgraph L4["L4 · Adapters / Renderers / Simulation"]
    EXT["External tools & adapters<br/>COLMAP · ETH3D evaluator · Open3D · Blender · PyTorch models"]
    NAT["Native core · planned<br/>C++20: core / geometry / io / adapters"]
    RND["Renderers · planned<br/>Mesh / Point / Gaussian / NeRF / Rig"]
    SIM["Physics / Simulation adapters<br/>future"]
  end

  subgraph L5["L5 · Viewer / Experience / Delivery"]
    VIEW["Browser Viewer<br/>TypeScript + Three.js · WebGL2 first · planned"]
    DEL["Delivery / Review outputs<br/>screenshots · reports · scene packages"]
  end

  subgraph STORE["Storage & Governance (data/runs outside Git)"]
    DATA["Datasets & inputs<br/>local data root"]
    RUNS["Run dirs · logs · artifacts<br/>local runs / handoff"]
    GOV["Registries · schemas · validate_program.py<br/>existing · Python"]
  end

  UI --> RUN
  AG --> RUN
  RUN --> PA
  RUN --> PB
  RUN --> PC
  RUN --> PD
  RUN --> PE
  RUN --> PG
  RUN --> PDK
  PA --> EXT
  PB --> EXT
  PC --> EXT
  PD --> EXT
  PG --> EXT
  PDK --> EXT
  PA --> NAT
  PB --> NAT
  PG --> NAT
  PB --> MAN
  PA --> MAN
  PG --> MAN
  PDK --> MAN
  MAN --> REG
  REG --> VIEW
  EXT --> RND
  NAT --> RND
  RND --> VIEW
  VIEW --> DEL
  RUN --> RUNS
  DATA --> RUN
  GOV -.-> RUN
  GOV -.-> MAN
  SIM -.-> RND
```

> 图例：实线为当前/规划的数据或调用方向；虚线为治理/未来扩展。带 `planned` / `future` 的节点尚未实现。

---

## 9. 与 v1.2 基线的关系与演进路径

### 9.1 关系

- 本文件是 **Proposal v0.1**，不覆盖、不重写 `REFERENCE-BASELINE-v1.2.md`；`REFERENCE-ARCHITECTURE.md` 仍是当前正式参考架构。
- 保留 A–E 长期能力、P0–P5 阶段、G0–G6 关卡与六层 L0–L5；保留 `P2 IN_PROGRESS`、`P3/P4/P5 DEFERRED`。
- 本提案若获用户确认，可按 ADR 流程逐项固化；未获确认前，任何模块/仓库/依赖不得据此提前创建。

### 9.2 推荐 C++ 核心何时开始实施（已按用户复核修订）

**本轮不创建任何 C++ 模块。** 只有同时满足下列「准入条件」后，才启动首个模块 `kynorbit-core`。

#### 9.2.1 准入条件（三条必须全部满足）

1. **真实复用**：至少 **两个真实管线**存在相同需求（例如 R-001 后处理与 R-003 / G-001 几何处理需要同一套坐标、相机、变换或基础数学能力）。仅一个管线有需求时不启动。
2. **契约稳定**：数据类型与 API 契约已稳定，并配有 **golden tests**（固定输入 → 固定输出，含坐标/单位/相机约定的正反例）。
3. **至少一项可证明的收益**（三者满足其一即可，必须有证据而非直觉）：
   - **性能/内存**：Profiling 证实 Python/Open3D 原型在真实任务上已成为性能或内存瓶颈（例如大点云/网格处理耗时或内存不可接受，或交互式操作需要原生性能）；
   - **原生数据共享**：需要与原生 C++ 库直接共享数据，或必须避免高成本的数据复制（例如大规模数组跨进程/跨语言拷贝成为实际开销）；
   - **语义统一（正确性收益）**：必须统一跨管线的 **坐标、相机与变换语义**，以避免各管线各自实现造成的 **可重复的正确性问题**（同一变换在不同脚本中结果不一致、像素中心/轴向/单位约定漂移等）。

> 第 3 条的第三项是本次复核确认的启动理由：即使 profiling 尚未显示性能瓶颈，只要必须统一跨管线坐标、相机与变换语义以避免各自实现造成可重复的正确性问题（例如不同脚本结果不一致、像素中心/轴向/单位约定漂移或反复修正），统一的正确性收益本身即构成启动依据。

#### 9.2.2 首个模块范围（严格限定）

首个模块仍为 **`kynorbit-core`**，且**仅包含最小基础能力**：

- 基础数学（向量/矩阵/四元数等最小集合）；
- 坐标约定（坐标系定义、轴向、变换顺序）；
- 单位（长度/角度/时间单位与换算）；
- 相机类型（内参/外参/投影约定、像素中心约定）；
- 变换类型（刚体/相似变换及其复合）。

**不提前建立** `kynorbit-geometry`、`kynorbit-io`、`kynorbit-runtime`（`kynorbit-adapters` 同样不提前建立）；这些模块只有在第二个真实用例出现、并有独立证据支持时，才按 ADR 逐个引入。

#### 9.2.3 启动与接入方式（提案）

- 先以 CLI / 独立测试验证 `kynorbit-core`，不改变现有 Python Lab 的行为；
- 仅在 profiling 或原生数据共享证据成立时，才用 pybind11 向 Python 暴露；
- 预计不会早于 G3 最小 Vertical Slice 或第二个专业管线形成真实复用之后；
- 启动前须先落 ADR（见 §10 的 ADR-0005），明确触发证据、模块边界与回退方式。

### 9.3 暂时继续使用 Python 的部分

- 实验编排、数据集校验/下载、COLMAP/Blender/evaluator 调用、报告与 Dashboard 生成；
- AI/CV/模型推理（R-002、H-001、深度/分割、未来生成模型）；
- Blender 自动化（bpy）；
- G-001 M1 场景解析与当前所有实验脚本；
- 在 C++ 核心被真实需要前，现有 `kynorbit-lab` 不重写。

---

## 10. ADR 决策记录与后续待决问题

### 10.1 已固化 ADR（2026-12-17）

| 编号 | 决策 | 状态 | 说明 |
|---|---|---|---|
| **ADR-0005** | [长期技术分工与 C++ 原生核心启动条件](../07-decisions/ADR/ADR-0005-LANGUAGE-DIVISION-AND-NATIVE-CORE-GATE.md) | ACCEPTED | C++20/Python/TypeScript 分工；Rust/Go 暂不引入；C++ 核心不立即创建；`kynorbit-core` 三条准入条件与最小范围 |
| **ADR-0006** | [第一阶段运行形态与跨语言接口边界](../07-decisions/ADR/ADR-0006-RUNTIME-FORM-AND-INTERFACE-BOUNDARY.md) | ACCEPTED | Modular Monolith + 独立计算进程 + 文件/JSON Manifest；不引入数据库/消息队列/gRPC/微服务/分布式调度；CLI+Manifest 默认、pybind11 条件、gRPC 后置 |
| **ADR-0007** | [资产与场景表示格式策略](../07-decisions/ADR/ADR-0007-ASSET-AND-REPRESENTATION-FORMATS.md) | ACCEPTED | Manifest JSON+Schema；Mesh glTF/GLB + 源资产；Point Cloud PLY + 必要时 LAS/LAZ；Gaussian/NeRF/COLMAP/Rig-Motion 原生；OpenUSD 未来候选 |
| **ADR-0008** | [Benchmark Suite 分层、ETH3D B1 场景角色与最小数据包](../07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md) | ACCEPTED | `office`+`courtyard` Dev、`facade` Held-out、`delivery_area` 历史开发基准；B1.1/B1.2 分阶段；最小数据包范围 |
| **ADR-0009** | [Benchmark 评估纪律与多场景统计](../07-decisions/ADR/ADR-0009-BENCHMARK-EVALUATION-DISCIPLINE.md) | ACCEPTED | 采集模式分开计分、官方 Test 不调参、逐场景全指标 + Macro/Median、禁止 pooled F1、点云与 Mesh 独立评价 |
| **ADR-0010** | [研究/商业可用数据双轨制与商业数据预算](../07-decisions/ADR/ADR-0010-RESEARCH-AND-COMMERCIAL-READY-DATA-TRACKS.md) | ACCEPTED | Research Benchmark 与 Commercial-ready Benchmark 并行；第一阶段预算 0 美元；采购需审批 |
| **ADR-0011** | [C-001 Procedural Task Suite 前置条件与首轮 Pilot](../07-decisions/ADR/ADR-0011-C001-PROCEDURAL-TASK-SUITE-PREREQUISITE.md) | ACCEPTED | C-001 正式启动前必须建立版本化任务集；5 个任务；首轮 Pilot T01+T04+T05；暂不登记数据集条目 |

### 10.2 仍待决策（建议后续 ADR-0012+）

| 编号（建议） | 问题 | 选项 | 建议/触发时机 |
|---|---|---|---|
| **ADR-0012** | Manifest 与 JSON Schema 治理 | Schema 版本策略、Scene/Asset/Run/Quality/Dataset 五类 Schema、向后兼容与校验入口 | G3 前必须定；先起草 Schema + 正反例测试 |
| **ADR-0013** | 浏览器渲染与 WebGPU 采用标准 | WebGL 2 长期基线；WebGPU 专项验证后渐进采用；保留回退 | 需在 Viewer 实施前用同一资产/视角/分辨率做对照测试后定标准 |
| **ADR-0014** | 原生渲染/运行时后端 | 不建原生引擎；未来评估 wgpu；Vulkan/DX12/Metal 候选 | 保持不建；仅当浏览器无法满足明确桌面/大规模需求时评估 |
| **ADR-0015** | OpenUSD 采用条件 | 不采用；仅作导入/导出；作为场景组合核心 | 仅当复杂场景组合/非破坏性编辑出现真实项目需求时再评估，不设为强制依赖 |
| **ADR-0016** | 资产存储与内容寻址 | 本地路径+sha256 manifest；对象存储；缓存/去重策略 | 先文件+哈希；大规模/多用户时再评估对象存储 |
| **ADR-0017** | 仓库拆分与原生模块归属 | 保持 monorepo（native/ 目录）；拆专业仓库；拆独立 native 仓库 | 保持 P3 DEFERRED；C++ 模块先在 monorepo 内验证 |
| **ADR-0018** | `kynorbit-core` 启动触发证据认定 | 由谁认定、以哪份 profiling / 复用记录为准 | 触发条件满足前不启动；启动时按 ADR-0005 记录证据 |

---

## 11. 决策状态：用户已确认的方向与仍待确认事项

> 说明：下列「已确认」表示 **用户已认可该设计方向并固化 ADR**，**不代表相关软件模块已实现**。本文档仍是 **Proposal v0.1**，保留实施细节与未确认事项；仓库中不存在任何 C++ / TypeScript 产品代码。

### 11.1 用户已确认并固化 ADR 的原则（2026-12-17）

| # | 决策 | 状态 | 备注 |
|---|---|---|---|
| 1 | 长期技术方向：**C++20 做原生三维计算核心，Python 做 AI/CV/模型推理/Agent/工作流，TypeScript 做 Web UI/Three.js/Viewer/交互体验**；Rust/Go 保持开放但当前不引入 | ✅ 已确认，ADR-0005 | 不因确认而提前创建模块 |
| 2 | **C++ 核心当前不创建**；首个模块为 `kynorbit-core`（仅最小数学/坐标/单位/相机/变换），三条启动条件按 §9.2；满足后只建最小核心 | ✅ 已确认，ADR-0005 | 不提前建立 geometry / io / adapters / runtime；当前继续 Python/NumPy/Open3D |
| 3 | 第一阶段运行形态：**Modular Monolith + 独立计算进程 + 文件/JSON Manifest**；暂不引入数据库、消息队列、gRPC、微服务、分布式调度 | ✅ 已确认，ADR-0006 | 服务化触发条件见 §6.2，本轮不启动 |
| 4 | 资产策略：Manifest 用 JSON + JSON Schema；Mesh 以 glTF/GLB 为主并保留必要源资产（含 `.blend`）；点云以 PLY 为基础、必要时评估 LAS/LAZ；Gaussian/NeRF/COLMAP/Rig/Motion 保留原生表示与必要元数据；OpenUSD 仅作未来候选、不设为强制依赖 | ✅ 已确认，ADR-0007 | 见 §5.1 / §5.2；Schema 尚未实现 |
| 5 | Benchmark Suite v0.1 作为统一基准测试体系设计基础；首批 ETH3D 场景角色、B1.1/B1.2 分阶段与最小数据包范围确认 | ✅ 已确认，ADR-0008 | 见 [BENCHMARK-SUITE-PLAN-v0.1.md](../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md)；本轮未下载 |
| 6 | 测试纪律：不同采集模式分开计分；官方 Test 不用于调参；静态场景按 scene/view、视频按 sequence/subject/连续时间块划分；逐场景报告全部指标；可附 Macro Average/Median，禁止 pooled F1；Research 与 Commercial-ready 双轨制（第一阶段预算 0 美元） | ✅ 已确认，ADR-0009 / ADR-0010 | 落地细则见 Benchmark Suite §4.4、§5 |
| 7 | C-001 Procedural Task Suite 必须在正式 C-001 实验前建立（5 个任务，首轮 Pilot T01+T04+T05；规格、自动检查、视觉 rubric、版本/哈希齐备） | ✅ 已确认，ADR-0011 | 本轮**不**新增 `DS-C001-PROCEDURAL-TASKS` 登记 |
| 8 | 基线治理：本轮不升级 `REFERENCE-BASELINE-v1.2.md` 至 v1.3；已确认原则逐项固化 ADR；两份 Proposal 继续保留细节与实施计划 | ✅ 已确认 | 不把“方向已认可”写成“代码已实现” |

### 11.2 仍待用户确认 / 后续执行事项

1. `kynorbit-core` 启动的**具体触发证据**由谁认定、以哪份 profiling / 复用记录为准（§9.2 第 3 条；建议 ADR-0018）。
2. 后续架构细节（建议 ADR-0012+）：Manifest/JSON Schema 治理、浏览器渲染与 WebGPU 标准、原生运行时后端、OpenUSD 采用条件、资产存储与内容寻址、仓库拆分与原生模块归属。
3. Benchmark Suite 执行：B1.1 office+courtyard 已完成（1200 px 运行 + 官方评价；2026-12-17）；B1.2 facade held-out 待流程/配置冻结后获取并仅评一次；R-001 人工视觉验收 2026-12-18 记录为 `PARTIAL`（点云 PARTIAL、Mesh 门槛 PARTIAL）。
4. Commercial-ready 数据路线在 0 预算内的首批候选来源（自采 / 程序化 / 明确可商用合成数据）；如出现付费采购需求，单独提交审批。
5. G-001 M1 剩余项（焦距规划假设、任意场景单位限制、三帧侧躺猫掩码、冻结 `RENDER-FIDELITY-TESTSET.json` 后方可进入 M2）；C-001 任务集规格创建与版本冻结时机。

---

## 12. 本轮明确未做（截至 2026-12-17）

- 未修改 `REFERENCE-BASELINE-v1.2.md`、`REFERENCE-ARCHITECTURE.md`、`TECHNOLOGY-MAP.md` 的正式内容；**未将基线升级为 v1.3**；仅将已确认稳定原则固化 ADR-0005～ADR-0011。
- 未创建任何 C++/TypeScript 目录、模块、仓库、构建脚本或依赖；**未把已确认的设计方向写成已实现的软件模块**。
- 未重写或改动现有 Python Lab Runner/测试；未引入 pybind11、gRPC、Protobuf、数据库、消息队列、OpenUSD 或新框架依赖。
- 未启动任何新实验、未做任何新数据下载或采购、未执行 R-002 / R-003 / G-001 M2 / C-001；B1 仅完成决策固化与准备清单（§6.1），未下载归档。
- 未修改 R-001 的历史指标、实验定义或既有结果；人工视觉验收状态保持 `PENDING`。
- 未在数据集中新增条目，未把任何候选数据标记为 VERIFIED / APPROVED。

---

## 13. 修订记录

| 版本 | 日期 | 变更 | 依据 |
|---|---|---|---|
| v0.1 初稿 | 2026-12-16 | 首次提出六层保留、语言方向、C++ 模块规划、跨语言接口、资产格式、运行形态、模块/语言/接口/进程矩阵、Mermaid 图与 ADR 问题清单 | 用户「Benchmark Suite 与 Architecture / Tech Stack 设计任务」 |
| v0.1 修订（同日） | 2026-12-16 | §9.2 重写为三条准入条件（两个真实管线复用 / 契约稳定 + golden tests / 至少一项可证明收益：profiling 瓶颈、原生数据共享或避免高成本复制、统一跨管线坐标-相机-变换语义的正确性收益），并严格限定首模块 `kynorbit-core` 仅含最小基础数学、坐标、单位、相机、变换类型，**不提前建立 geometry / io / adapters / runtime** | 用户 v0.1 Proposal Review：C++ 启动条件修订 |
| v0.1 修订（同日） | 2026-12-16 | §5.1 资产表：Mesh 明确 glTF/GLB 为主并**保留 `.blend` 为 Blender 源资产**；点云以 PLY 为基础、**必要时评估 LAS/LAZ**；Rig/Motion 必须显式登记关节名称、骨架层级/父子关系、帧率、时间戳、单位、坐标约定与 Retargeting 映射。§5.2 Manifest 字段补充 Rig/Motion 对应条目 | 用户 v0.1 Proposal Review：资产策略确认 |
| v0.1 修订（同日） | 2026-12-16 | §10 ADR-0005 表述与 §9.2 对齐（触发证据须记录）；§11 改为「用户已确认方向 / 仍待确认事项」两张表，并显式声明「已确认 ≠ 已实现」，本文档保持 Proposal v0.1 状态 | 用户 v0.1 Proposal Review：确认决策与工程约束 |
| v0.1 修订（同日） | 2026-12-16 | 配套 [BENCHMARK-SUITE-PLAN-v0.1.md](../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md) 同步修订：ETH3D 首批固定为 `courtyard` + `facade` + `office`、`electro` 更正为 outdoor 并移至第二批、层级定义去冲突、`delivery_area` 标注为已调参开发基准、多场景统计规则、点云与 Mesh 评测分离、Research / Commercial-ready 双路线、C-001 任务规格版本化 | 用户 v0.1 Proposal Review：Benchmark Suite 修订项 1–8 |
| v0.1 修订（补充） | 2026-12-17 | §9.2.1 第 1、2 条严格按用户决定表述（移除额外加严的“重复维护成本”与“两个调用点验证”条件）；§3 `kynorbit-core` 触发条件与 §2.1 引用同步为 §9.2.1 三条准入条件；§9.2.2 明确不提前建立 geometry / io / runtime / adapters；配套 Benchmark Suite 增补首批三场景最小必要数据包规划与官方归档大小核对 | 用户 v0.1 Proposal Review 决定逐条对齐与官方 ETH3D 页面复核（2026-12-17） |
| v0.1 决策确认 | 2026-12-17 | 已确认稳定原则固化 ADR-0005～ADR-0011（语言分工与 C++ 启动条件、第一阶段运行形态与接口边界、资产格式、Benchmark B1 场景/最小包、评估纪律、商业数据双轨制、C-001 任务集前置）；§10 改为“已固化 ADR / 后续待决 ADR-0012+”；§11 标注已确认并固化；§12 更新；明确本轮不升级基线 v1.3、两份 Proposal 保留细节与实施计划 | 用户 2026-12-17 决策确认与下一步执行指令 |
