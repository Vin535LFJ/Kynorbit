# Kynorbit — 最终定位与研发执行基线

**版本：v1.2**  
**基线日期：2026-12-16**  
**适用范围：长期产品方向、目标能力、总体架构、专业技术路线、实验计划、工程阶段与研发治理。**  
**文档性质：指导开发的项目基线；不代表文中所有能力已经实现。**

---

## 0. 执行摘要

### 0.1 最终定位

**Kynorbit 是一个 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。**

英文：**AI-native 3D World Creation, Reconstruction, Organization & Experience Platform**

核心口号：**Create · Reconstruct · Organize · Experience**

Kynorbit 通过 AI Agent、专业三维算法、AI 建模工具、重建工具、场景资产管理和实时渲染技术，将自然语言、图片、视频和传感器数据转化为可以浏览、组织、评价、迭代和交互的数字世界。

Kynorbit 的价值不是重新发明所有算法，也不是成为 COLMAP、Blender、游戏引擎或基础模型的替代品，而是把分散的专业技术组织成可靠、可组合、可验证、可持续演进的工作系统。

### 0.2 最终目标

用户提出目标、提供参考资料或真实世界数据后，Kynorbit 能够：

1. 理解需要创造或重建的对象、场景和约束。
2. 选择适当的专业模型、算法和生产工具。
3. 自动执行三维建模、静态重建、动态恢复或视觉生成工作流。
4. 保留和关联 Mesh、Point Cloud、Gaussian、NeRF、Camera、Rig、Motion、Video 等原生表示。
5. 对结果进行几何、视觉、时间一致性、编辑能力、性能和复现性检查。
6. 将结果组织成可浏览、可编辑、可交互的数字场景。
7. 根据自动检查和人工反馈迭代，并交付资产、场景、运行配置和质量证据。

最终闭环：

**理解目标 → 选择路线 → 创造/重建 → 组织场景 → 渲染/体验 → 评价 → 迭代 → 交付**

### 0.3 核心开发原则

> 长期能力版图决定 Kynorbit 要成为什么；实验结果决定采用什么技术；实际交付决定何时抽象成平台模块。

- AI-First，Human-Directed：AI 负责建模、工具执行和迭代；人负责目标、约束、视觉判断和最终验收。
- 原生表示优先：不强制将所有资产转成 Mesh。
- 先实验，后抽象：真实复用出现后再提取公共模块。
- 工具优先：优先接入成熟算法和生产工具，不重复实现。
- 证据驱动：计划、代码、真实运行、质量合格和用户接受是不同状态。
- 不因热门模型发布而改变长期愿景。

---

## 1. 长期能力版图：A–E

长期目标继续保留 A–E。工程关卡、实验编号和当前进度不能重新定义这些能力。

### A · Create：从无到有创造三维世界

**目标：**从自然语言、参考图片、草图、参数和风格约束出发，创造可编辑、可复现的三维资产与场景。

主要任务：
- 机械零件、家具、日常物体和模块化构件。
- 建筑、室内、城市、地形、植被和自然环境。
- 角色、道具、材质、灯光、相机和场景组织。
- 程序化几何、参数化结构、AI 3D Generation。
- AI 生成代码/节点，执行、预览、检查、修改和再次预览。

目标输出：可编辑 Mesh / CAD / Scene / Material / Rig / Animation 等资产，而不是只有一张生成图片。

### B · Reconstruct：从真实世界恢复三维场景

**目标：**从多视角照片、视频、LiDAR、深度图、点云和传感器数据恢复真实空间。

主要任务：
- 相机标定、SfM、SLAM、Bundle Adjustment。
- MVS、深度图、点云融合、去噪和配准。
- Mesh、Poisson、纹理和表面重建。
- NeRF、3D Gaussian Splatting 和 AI 几何恢复。
- 真实尺度、坐标、几何准确度、完整度和新视角质量评价。

目标输出：相机、位姿、点云、Mesh、Gaussian、NeRF 等场景表示。

### C · Dynamic Human：人物和人体动态恢复

**目标：**从人物单视角或多视角视频恢复人物形态、骨骼、姿态和动作。

主要任务：
- 人物检测、分割、跟踪。
- 2D/3D Pose、SMPL 类人体参数。
- 时序优化、Skeleton、Rig、Skinning。
- Motion Retargeting、接触和脚滑检查。
- 可驱动、可替换角色与可复用 Motion Clip。

第一阶段优先恢复动作并驱动现有角色，不直接要求完成任意人物的电影级数字演员重建。

### D · AI Visual Generation：AI 图像与视频生成

**目标：**把图像和视频生成作为 Kynorbit 的视觉内容能力和三维创造/重建的辅助来源。

用途：
- 概念设计、风格探索和参考图。
- 材质、纹理、背景和环境素材。
- 图像编辑、修复、补全、超分。
- 视频生成、视频到视频、动态参考。
- 生成式资产和可选的生成式场景输入。

边界：AI 生成的像素或视频不自动等于有几何真值、可编辑的三维场景。需要经过几何恢复、场景解析、对象拆分和验证，才能成为对应的三维资产。

### E · Experience：场景体验、渲染和交互

**目标：**让 A–D 产生的资产成为可以浏览、编辑、体验和交互的数字世界。

主要任务：
- 场景加载、相机控制、漫游和对象选择。
- 多种表示的渲染与切换。
- 材质、对象变换和场景编辑。
- 人物、道具和环境交互。
- 实时渲染、后期、性能和交付。
- 后期接入物理模拟、World Model 和智能体控制。

E 是长期产品体验能力，不表示现在就建设完整游戏引擎或物理引擎。

### A–E 的交叉关系

专业实验可以同时验证多个能力。例如新增的 G-001“单视频/参考图到可编辑可玩场景”是跨领域实验，涉及：
- A：从生成内容和参考资料构造可编辑场景；
- B：从单目视觉输入恢复空间和对象结构；
- D：使用生成视频/参考图作为视觉条件；
- E：构建可运行、可漫游、可编辑的场景。

不得因一个实验的字母 ID 而改变 A–E 能力定义。

---

## 2. 产品边界与不做的事情

Kynorbit 不定义为：
1. 单纯的 COLMAP / 摄影测量工具。
2. 单纯的 Blender 自动化插件。
3. 单纯的 Gaussian Splatting Viewer。
4. 单纯的 AI 视频生成器。
5. 从零训练大型通用 World Model 的研究项目。
6. 自己实现所有 GPU API、几何算法和物理算法的通用引擎。
7. 只管理外部模型、却不产出可用三维世界的模型市场或工作流目录。

当前不建设：
- 通用 World State 数据库。
- 完整 World Orchestrator / 自主长期 Agent 系统。
- 通用模型市场。
- 分布式 GPU 调度。
- 自研通用 Mesh / CAD 内核。
- 自研通用物理引擎。
- 完整大型游戏引擎。
- 过早拆分的多个专业仓库。
- 强制统一所有三维资产的万能格式。

---

## 3. 核心自研职责与外部技术

### 3.1 Kynorbit 自己逐步积累的能力

1. **Task / Pipeline Runner**：读取任务配置、预检、调用专业工具、记录运行、校验输出和汇总报告。
2. **Scene & Asset Registry**：Scene Manifest、资产 ID、坐标契约、来源、版本、许可、关系和质量报告。
3. **Model & Tool Adapters**：为实际采用的专业工具提供输入/输出转换和能力声明。
4. **Viewer & Quality**：场景浏览、对象选择、表示切换、结果对照和质量展示。
5. **AI 建模与反馈工作流**：让 Agent 生成脚本/参数，调用工具执行，观察预览，检查并迭代。

这些职责是长期边界，不是要求现在同时建成五个独立软件包。

### 3.2 优先使用成熟技术

| 领域 | 优先技术/工具 | 说明 |
|---|---|---|
| 参数化几何 | Sculta（候选） | 先核对版本与 GPL-3.0 许可；确认集成/分发边界后再进入产品依赖 |
| 通用三维生产 | Blender + Python/bpy | Headless 批处理、场景组装、修复、材质、Rig、动画、离线渲染 |
| 浏览器运行时 | Three.js | 程序化环境、Viewer、相机、交互 |
| 浏览器 GPU | WebGL 2 起步；WebGPU 专项验证 | 不把 WebGPU 兼容性作为 v1 阻塞条件 |
| 静态重建 | COLMAP + MVS / Poisson | 当前几何基线 |
| 神经场景表示 | Nerfstudio Splatfacto + gsplat | 高保真新视角表示，不强制转换 Mesh |
| AI 几何恢复 | VGGT / VGGT-Omega | 研究对照，许可证和显存评估先行 |
| 动态人物 | Pose / SMPL 类 / Rig / Motion 工具 | 先做动作恢复和 Retargeting |
| 物理模拟 | Rapier 等成熟引擎 | 后期按明确交互任务接入 |
| AI 视觉与生成式世界 | 外部图像、视频、3D 生成模型 | 按任务和许可证选择，不一次性全部集成 |
| World Model / VLA | 现成模型和研究项目 | 长期探索，不训练大型基础模型作为当前目标 |

Sculta 的 GPL 许可必须单独进行法律/工程评估。独立 CLI 调用不应被假设为自动消除 GPL 义务。代码许可、模型权重许可、数据许可、API 条款和输出使用限制分别记录。

### 3.3 AI 建模工作流

AI-First、Human-Directed 的标准闭环：

**用户目标 → AI 建模/处理计划 → 选择工具/模型 → 生成代码或参数 → 自动执行 → 结构检查 → 预览 → 视觉/质量反馈 → 修改 → 再预览 → 人工验收 → 资产归档**

用户不需要手工完成所有 Blender 建模；AI 可通过 Blender Python、Sculta CLI/MCP、Three.js 代码或外部生成模型完成具体任务。

---

## 4. 六层逻辑架构

六层是职责边界，不是六个独立程序或仓库。

### L0 · User Interface / AI Agent
自然语言、图片、视频和数据输入；目标理解、约束提取、任务配置生成、代码生成和反馈迭代。第一版不要求自主长期规划。

### L1 · Task / Pipeline Runner v0
第一版只做：
1. 读取任务配置。
2. 输入数据预检。
3. 调用已指定的专业工具。
4. 记录运行状态、命令、环境、参数和日志。
5. 校验输出文件及基本结构。
6. 保存 Run Manifest 并汇总 Quality Report。

暂不做分布式调度、复杂动态任务图和自主智能算法选择。多条管线稳定后，再按真实需求升级为 World Orchestrator。

### L2 · Professional Pipelines
- A：程序化创造。
- B：静态实景重建。
- C：动态人物恢复。
- D：AI 视觉生成。
- E：Viewer / 交互运行时。
- D-001：KITTI-360 动态道路场景重建实验。
- G-001：单视频/参考图到可编辑可玩场景的跨领域实验。

各管线保留自己的输入、输出、依赖和评价标准。

### L3 · Scene & Asset Management
当前只建设 Scene Manifest 和 Asset Registry：
- Scene / Asset ID。
- 原生表示类型与 URI。
- 坐标、相机和变换契约。
- 来源数据、来源资产、生产工具、版本和 Commit。
- 配置哈希、时间和许可状态。
- 质量报告和人工验收状态。

不建设完整 Runtime World State / Simulation State 数据库。

### L4 · Adapters / Renderers / Simulation
只为已验证的工具和表示建立适配器：
- COLMAP / MVS / VGGT。
- Blender / Sculta。
- Splatfacto / Gaussian。
- Three.js。
- Mesh、Point Cloud、Gaussian、NeRF、Rig / Motion Renderers。
- 后期 Physics Adapter。

Adapter 必须声明真实输入、输出、坐标约定、资源要求、版本、许可和质量证据，不强制统一输出 Mesh。

### L5 · Viewer / Experience / Delivery
先做最小 Viewer：资产加载、场景浏览、相机控制、对象选择、表示切换、元数据与质量报告。
完整编辑器、工作台和多用户功能属于后续 P5 Studio。

---

## 5. Scene Manifest 与状态数据分层

必须区分：

| 数据对象 | 职责 | 时间 |
|---|---|---|
| Scene Manifest | 场景有哪些相机、资产、坐标、来源和质量信息 | 现在 |
| Asset Registry | 资产 ID、格式、版本、来源、许可、关联 | 现在 |
| Entity Registry | 场景对象 ID、类别和静态关系 | 有真实需求时 |
| Runtime World State | 对象当前变换、状态、事件和动态变化 | 交互阶段 |
| Simulation State | 速度、碰撞、物理参数、模拟历史 | 更后期 |

R-001 静态场景只需要 Scene Manifest 和 Asset Registry。

### 5.1 Kynorbit 坐标交换约定

Kynorbit 内部交换契约建议：
- Handedness：Right-handed。
- Up Axis：+Y。
- Unit：meter。
- Vector Convention：column vector。
- Matrix Layout：column-major。
- Quaternion Order：XYZW。
- Origin：每个场景明确记录，不默认同一个原点。
- 相机：明确 Camera Model、内参、畸变和姿态方向；T_cw 表示 World-to-Camera，T_wc 表示 Camera-to-World，二者互为逆变换。
- 变换：明确 Local-to-World、World-to-Camera、Camera-to-World，不使用含义不明的 pose。

这些是 Kynorbit 的交换约定，不代表每个工具原生采用同一套约定。Adapter 必须转换并验证。

COLMAP 的图像姿态采用 World-to-Camera 投影约定；T_cw 为 World-to-Camera，T_wc 为 Camera-to-World。COLMAP 文本模型四元数顺序为 QW、QX、QY、QZ；相机局部 X 向右、Y 向下、Z 向前。COLMAP 的左上角像素中心约定为 (0.5, 0.5)，OpenCV 的整数坐标表示像素中心；从 OpenCV 转 COLMAP 时，cx、cy 各加 0.5。Adapter 必须显式转换，不能只调整相机位置来掩盖像素坐标误差。

### 5.2 Scene Manifest 初始字段

正式实现时使用 JSON Schema 或 YAML Schema 校验。初始字段至少包括：

~~~yaml
scene_id: scene-example-001
schema_version: "1.0"

coordinate_system:
  frame_id: scene-world
  handedness: right
  up_axis: Y
  unit: meter
  origin: reconstruction_origin
  vector_convention: column_vector
  matrix_layout: column_major
  quaternion_order: XYZW

cameras: []
assets: []

provenance:
  dataset_id: DS-EXAMPLE
  pipeline: COLMAP
  tool_version: pinned-version
  code_commit: commit-sha
  config_hash: sha256

quality_reports: []
license_records: []
~~~

相机对象需要记录模型、图像宽高、fx/fy/cx/cy、畸变模型和系数、像素坐标约定、T_cw/T_wc 和 frame_id。

---

## 6. 渲染技术路线

### 6.1 第一版浏览器 Viewer

- Three.js + WebGL 2 作为稳定实现基线。
- Mesh、基础 Point Cloud 和通用场景浏览优先打通。
- Gaussian 使用专门 Renderer，不当作普通 Mesh。
- 离线高质量渲染使用 Blender Eevee / Cycles。

### 6.2 WebGPU

WebGPU 是浏览器长期重点方向，但采用“专项验证、逐步迁移”：
- 比较相同测试资产、视角、分辨率和画质设置下的性能。
- 检查 Point Cloud、Gaussian、GPU Compute、Shader 和后处理。
- 注意 Three.js WebGPURenderer 的 TSL/节点材质路线与旧 ShaderMaterial、EffectComposer 不完全兼容；不能假设现有自定义 Shader 无需修改即可迁移。
- 保留 WebGL 2 回退路径，不让 WebGPU 实验阻塞 Viewer。

### 6.3 原生渲染

当前不开发原生渲染引擎。未来有明确的桌面/大规模资产需求时，优先评估 wgpu；Vulkan、Direct3D 12、Metal 作为后端候选。OpenGL 保持兼容，不作为新核心路线。

### 6.4 不同表示使用不同 Renderer

- Mesh：Mesh Renderer。
- Point Cloud：Point Renderer + LOD。
- Gaussian：Gaussian 专用 Renderer。
- NeRF：专用推理/新视角渲染。
- Rig / Motion：骨骼动画 Renderer。
- Video：Video Player / compositor。
- 离线：Blender Renderer。

---

## 7. G-001：单视频/参考图到可编辑可玩场景

这是远端新增的真实实验，应作为 P2 能力验证中的**跨领域补充实验**，不得取代原有 R-001、H-001、D-001、C-001，也不应将其误归类为普通静态摄影测量。

### 7.1 研究目标

给定：
- 单段由大模型生成的视频；或
- 一张/一组参考图片；或
- 视频加匹配参考图片；

生成可由代码直接加载、可独立编辑、可运行和可玩的三维场景，并使**原始参考视角和时间点的渲染外观与源视频/参考图保持高度一致**。

当前实际 G-001 输入：
- 15.04 秒、1280×720、24 FPS、固定机位 AIGC 视频；
- 一张 2731×1536 的客厅干净背景板；
- 一张 2944×1472 的橘白猫三视图；
- 30 张 2 FPS 抽帧及联系表；
- 已完成 Depth Anything V2 Small 的首轮相对深度探针。

当前 M1 深度只提供相对逆深度，不是米制深度。地毯与地板不能仅靠深度分开，后续需要分割、颜色/纹理线索和平面解析。

### 7.2 输入模式

在同一个 G-001 内区分实验条件，不立即创建更多仓库：
- V：Video-only，检验仅凭视频能做到什么。
- I：Reference-image-only，检验单张参考图到场景的能力；隐藏面只能推测。
- VR：Video + matched references，利用背景板、角色三视图等补充约束。

当前优先执行 VR（已有视频和参考资产），再做 V-only 对照；I-only 作为后续子实验，不阻塞当前交付。

### 7.3 技术路线

M1 场景解析：
- 视频抽帧、静态背景/动态主体分离。
- 单目相对深度、语义/实例分割、平面检测。
- 相机 FOV/内参估计和尺度锚点。
- 记录哪些结果是观测、估计、人工假设或生成补全。

M2 静态场景重建：
- 墙、地板、踢脚线、地毯等由平面和深度线索建立结构几何。
- 柜子、沙发、盆栽、抱枕、织物等作为独立对象，通过程序化几何、AI 3D 生成或 Blender 处理构建。
- 统一相机、尺度、材质和灯光。
- 对遮挡背面明确标注推测或生成内容。

M3 动态主体：
- 分离猫和人手等动态对象。
- 利用猫三视图或其他合法参考建立角色资产。
- 创建可触发的状态/动画（idle、walk、pet、roll 等）。
- 对比关键帧中的位置、姿态和时间。

M4 可编辑可玩运行时：
- 输出 scene.json / Manifest、对象资产和 WebGL/JavaScript Runtime。
- 不强制依赖 Unity / Unreal / Godot。
- 支持漫游、相机预设、碰撞或基础空间约束。
- 支持主要对象独立选择、移动/旋转/缩放、材质替换。
- 角色可触发动作；编辑后可保存并重新加载。

M5 视觉一致性与交互验收：
- 使用源视频相机、同一画幅、分辨率、裁切、时间戳和色彩管理进行对照渲染。
- 比较背景、主要物体和动态主体。
- 同时验证对象可编辑、场景可玩和新视角可用性。
- 人工视觉验收是最终硬门槛，自动指标只提供辅助证据。

### 7.4 渲染一致性的硬定义

“渲染一致”必须明确是**源参考视角/时间点的感知一致性**，不能含糊写成“看起来差不多”。

硬性要求：
1. 原始参考相机下，场景构图、透视、对象轮廓、位置、尺度、颜色、主要纹理、光照关系和动态主体时序必须与源视频/参考图高度一致。
2. 视频输入按固定抽样时间点渲染；保留源时间戳，至少覆盖静态背景和主要动作阶段。
3. 对照时统一分辨率、宽高比、裁切、相机、色彩空间/色调映射和曝光设置。
4. 采用逐帧并排、透明叠加/差异图、静态背景与动态主体分区评价。
5. PSNR、SSIM、LPIPS 等作为辅助指标；必须在正式优化前冻结评价帧、mask、预处理和数值门槛，不能事后降低标准。
6. 人工视觉验收是硬门槛；AI 代码运行成功、文件导出成功或单一指标达标均不等于通过。

### 7.5 视觉一致性与完整三维之间的边界

单目固定机位视频没有相机视差，单张参考图也不包含被遮挡面的真实信息。因此不能保证仅凭这些输入恢复出物理真实且全视角都与未知真实世界一致的完整几何。

采取双目标验证：
- **Reference-view fidelity：**原始视角/时间渲染必须高度匹配源图像或视频。
- **Editable/playable 3D：**主要对象是真正独立的几何/资产，能够选择、编辑、交互和从其他视角浏览。

允许用视角相关贴图、投影纹理或背景板增强参考视角保真，但必须在 Manifest 中声明为 view-dependent / image-based layer，不能伪装成真实几何。
如果只能通过 2.5D 或背景贴图达到效果，必须标记为降级结果，不得宣称完整可编辑 3D 重建。
对遮挡背面和未观测区域，允许推测或生成补全，但必须标注来源和置信度。

### 7.6 当前 G-001 实际状态

截至本基线：
- 视频、两张参考图、元数据、哈希、抽帧和联系表已入仓。
- Depth Anything V2 Small 首轮深度探针已经运行，输出相对逆深度图。
- 已观察到房间总体前后布局较合理；地毯和地面深度相近，需要分割/材质线索。
- 尚未完成实例分割、相机 FOV、绝对尺度、分件几何、动态猫、浏览器 Runtime 和同机位验收。
- 不得把 M1 深度探针描述为已经完成三维重建。

---

## 8. 专业实验技术路线

### R-001 · ETH3D 传统静态重建基线

Known-Pose Dense 与 Independent SfM-Dense 必须分开。
- Known-Pose Dense：使用 ETH3D 官方相机/位姿，验证 Dense MVS、融合和 Poisson。
- Independent SfM-Dense：用独立 COLMAP SfM 输出位姿，再跑 Dense，验证端到端重建。
- Fused Point Cloud 的 F1 不能当作 Poisson Mesh 的评价。
- 相机中心对齐残差不能当作场景几何精度。
- CI 通过不能当作 GPU 实验重跑。

当前已知结果：44/44 图片注册、15,820 Sparse 点；已知位姿 1200/2400px Dense 均已运行并有 ETH3D 点云评价；2400px 的 F1@1cm 为 0.459391、F1@5cm 为 0.820659。用户视觉验收和独立 SfM→Dense 仍待完成。完整数据见 R-001 专属报告。

### R-003 · 3D Gaussian Splatting

优先使用 Nerfstudio Splatfacto + gsplat。
- 默认使用同一份 COLMAP 模型中的相机和稀疏点云初始化。
- 若使用 ETH3D 官方相机，必须先验证初始化点云已经映射到同一坐标系。
- 预先固定训练/测试视角；测试图像不得参与优化。
- 指标：PSNR、SSIM、LPIPS、人工视觉、FPS、显存、加载时间、资产大小。
- Gaussian 是独立原生表示，不要求导出 Mesh 或参加 Mesh 几何验收。
- RTX 4060 8GB 需控制分辨率、Gaussian 数和批次；官方约 6GB 只是默认配置参考，不保证所有场景可运行。

### R-002 · VGGT-Omega 几何恢复

优先顺序：
1. 核对权重版本、下载权限和 FAIR Noncommercial Research License。
2. 使用 4–6 张有足够重叠、视角不同的图像做 Smoke Test。
3. 先测试尽可能大的完整序列。
4. 显存不够再采用重叠窗口；不能直接拼接窗口点云。
5. 用重叠视图的相机/点图/对应关系估计窗口 Sim(3)，进行全局坐标与尺度对齐。
6. 记录模型原生尺度，再做官方评价所需对齐；不能用真值优化尺度后宣称原生尺度准确。
7. 分别报告 Accuracy、Completeness、F1、尺度因子、资源和运行时间。

416 Reproduction 用于 Benchmark 对照；512 版本作为实际场景候选。A100 显存数据不能当作 RTX 4060 实测。

R-002 和 R-003 相互独立。R-003 可先用已知相机开始，不等待 R-002。

### C-001 · Language-to-Procedural Environment

自然语言 → AI 规划 → Three.js / Blender / 参数化几何代码 → 运行 → 截图/自动视觉检查 → 修改 → 可运行环境。
- 默认先用 Three.js 构建代码原生小型互动环境。
- Blender 用于更复杂的 Mesh、材质、场景、Rig 和离线生产。
- Sculta 作为参数化硬表面建模候选，先处理 GPL 许可。
- 交付脚本、依赖、配置/随机种子、场景和 QA 证据。

### H-001 · AIST++ Dynamic Human

先做：
视频 → Pose / SMPL 类参数 → 时序优化 → Skeleton → Rig Retargeting → 可控角色动画。
先验证单视角/多视角差异、脚滑、关节连续性和动作质量；不直接以电影级数字人作为第一目标。

### D-001 · KITTI-360 Road Scene Reconstruction

保留原实验 ID，属于动态场景重建，不是 D · AI Visual Generation。
- 只选一个短序列。
- 先预检相机、LiDAR、位姿、时间戳和标定。
- 做静态背景重建、动态对象分离、跟踪和轨迹。
- 第一版输出静态环境资产 + 动态对象实例 + 轨迹；不强制 4D Gaussian。

### D · AI Visual Generation

作为 A–E 能力域保留；按具体场景用于概念图、材质、贴图、背景、视频参考、修复和生成式内容。暂不强制建立一个大型独立模型实验。

---

## 9. Program Roadmap 与 Engineering Gates

两套阶段体系必须并存，不能互相覆盖。

### 9.1 Program Roadmap：P0–P5

| 阶段 | 定义 | 状态/出口 |
|---|---|---|
| P0 | 总控初始化 | DONE |
| P1 | 实验基础设施 | DONE |
| P2 | R/H/D/C 能力验证，并纳入 G-001 跨领域补充实验 | IN_PROGRESS；有量化结果、视觉验收和技术决策 |
| P3 | 专业项目拆分 | DEFERRED；各管线边界、输入输出、版本和测试稳定，拆分确有维护收益 |
| P4 | 公共底座提取 | DEFERRED；至少两个不同实验真实复用同一稳定接口 |
| P5 | Studio 工作台 | DEFERRED；表示、预览、编辑契约成熟且有真实工作流 |

P2 的原有 R/H/D/C 实验必须保留；G-001 是新增的跨领域实验，不取代原四项。D-001 的 domain 是道路动态场景重建；D 能力仍指 AI 视觉生成。

### 9.2 Engineering Gates：G0–G6

这些是当前工程执行关卡，不替代 Program P0–P5。

| 关卡 | 工作 | 退出条件 |
|---|---|---|
| G0 | R-001 收口 | Known-Pose Dense 与 Independent SfM-Dense 分开记录；Mesh 独立检查；视觉验收；Runner 修复和证据同步 |
| G1 | R-003 3DGS | 坐标一致、训练/测试分离、Gaussian 导出、新视角质量和性能记录 |
| G2 | R-002 VGGT-Omega | 权重/许可核验、Smoke Test、完整或窗口策略、Sim(3)、几何与尺度报告 |
| G3 | 最小 Vertical Slice | 对 R-001 或 R-003 真实资产实现 Runner、Manifest、Asset Registry、Viewer 和 Quality Report |
| G4 | C-001 程序化创造 | 至少一个 AI 可生成、运行、修改和复现的互动环境 |
| G5 | H-001 人物动态 | 动作恢复、Rig Retargeting 和角色驱动得到验证 |
| G6 | 物理和智能交互 | 对一个明确任务完成状态、动作、模拟/预测、反馈和评价闭环 |

G1 与 G2 相互独立，不要求严格串行。G3 不必等待 R-002 完成。G-001 是 P2 的独立跨领域实验，可在 G0/G1 期间继续推进 M1，不应因为 G0–G6 没有相同编号而被遗漏。

D-001 是 P2 的独立工作项，可在资源允许时做短序列预检和验证，不额外创建工程关卡编号。

### 9.3 G-001 子阶段

G-001 自身使用 M1–M5：
- M1：场景解析与相机/尺度；
- M2：静态场景分件重建；
- M3：动态主体资产与动作；
- M4：代码原生运行时与可编辑可玩交互；
- M5：同机位渲染一致性、时间一致性、交互和性能验收。

M 编号只在 G-001 实验内部使用。

---

## 10. 研发治理制度

### 10.1 每项实验必须预先定义退出条件

实验开始前记录：
- 研究问题、输入资料及来源。
- 数据许可与模型/权重版本。
- 基线方案。
- 工具版本、Commit、模型哈希、配置哈希。
- 硬件、软件和资源预算。
- 质量指标、测试数据划分和预先约定的阈值。
- 成功、部分成功和失败条件。
- 失败/停止条件。

结束时必须做出 ADOPT / DEFER / REJECT 决策。模型能运行不代表适合 Kynorbit。

### 10.2 技术与许可台账

分别记录：
- Source Code License。
- Model Weights License。
- Training Data Terms。
- Input Dataset License。
- Output Usage Restrictions。
- Dependency Licenses。
- API / Hosted Service Terms。
- 商业使用、再分发、衍生物和署名要求。

不能因为 GitHub 仓库的代码许可证是 Apache/MIT，就默认权重、数据和输出可以商业使用。

### 10.3 Adapter 能力声明

每个 Adapter 至少声明：
- Input Contract。
- Output Contract。
- Coordinate Contract。
- Runtime Requirements。
- Tool / Model Version。
- License。
- Quality Evidence。
- Reproducibility。
- Known Limitations。

不强制模型返回相同格式，也不强制转换成 Mesh。

### 10.4 多维状态管理

不要把所有验证状态压入一个线性状态字段。

| 维度 | 状态 |
|---|---|
| Lifecycle | PLANNED / IN_PROGRESS / BLOCKED / DEFERRED / CLOSED |
| Static Verification | PASS / FAIL / NOT_RUN |
| Runtime Verification | PASS / FAIL / NOT_RUN |
| Quality Verification | PASS / PARTIAL / FAIL / NOT_RUN |
| Performance Verification | PASS / PARTIAL / FAIL / NOT_RUN |
| Reproducibility | PASS / PARTIAL / FAIL / NOT_RUN |
| Automated Visual Review | PASS / PARTIAL / FAIL / NOT_RUN |
| Human Acceptance | ACCEPTED / REJECTED / PENDING |
| Technical Decision | ADOPT / DEFER / REJECT / NOT_DECIDED |

Runtime PASS 不等于 Quality PASS；自动视觉检查不能代替人工验收；人工验收也不能代替几何测量。AI 不得替用户将 Human Acceptance 写为 ACCEPTED。

---

## 11. 仓库与代码策略

- 保持 Kynorbit monorepo。
- kynorbit-lab 继续作为实验目录。
- 不立即创建 kynorbit-core、kynorbit-studio 或拆分 kynorbit-recon / kynorbit-motion / kynorbit-forge。
- 至少两个实验真实复用稳定接口后，再提取公共模块。
- 专业管线输入输出、依赖和测试稳定且拆分有维护收益后，再推进 P3。
- UI 先服务实验展示和验收，不做完整编辑器。
- 语言按领域选择：Python 用于重建/实验；Blender bpy 用于三维生产；TypeScript/Three.js 用于浏览器运行时；上游工具保持原生语言。
- 格式优先使用 GLB/glTF、PLY、COLMAP 原生模型、BLEND、Rig/Motion 原生格式。复杂场景组合出现真实需求后再评估 OpenUSD。

---

## 12. 当前项目状态（基线快照）

基线参考的最新远端实验提交：
- G-001 注册：5d9bd40c45d983fc10c9d919ad68b37b0aafc8b4
- G-001 参考图入仓：68fd53519119354058db3757110537e237406284
- G-001 M1 深度探针：fd587bceb77409673f62a7339ecf1a6f1ee586c4

R-001：
- CPU COLMAP Sparse：44/44 图片注册，15,820 点。
- 已知位姿 Dense 1200/2400px 已运行并有 ETH3D 点云评价。
- 2400px F1@1cm 为 0.459391，F1@5cm 为 0.820659。
- 用户视觉验收尚待完成。
- Independent SfM → Dense 尚待验证。
- Poisson Mesh 不得引用 fused point cloud 的 F1 作为自身质量分数。

G-001：
- 视频和两张参考图已入仓并登记哈希。
- Depth Anything V2 Small（Apache-2.0，约 94.6 MB）已对干净背景板和首帧运行首轮深度探针。
- 输出为相对逆深度，不是米制深度。
- 地毯与地面深度接近，下一步需要实例分割、平面拟合和尺度锚点。
- 尚未完成分件重建、动态猫、Runtime、可编辑性和同机位渲染验收。
- 不得把 M1 深度探针描述为已经完成三维重建。

H-001、D-001、C-001 仍为计划中的能力验证。R-002、R-003 应建立独立实验记录后再正式运行。

本节是 2026-12-16 的状态快照；后续状态以仓库注册表、实验 Manifest 和最新验证证据为准。

---

## 13. 当前明确不做

1. 不训练通用大型 World Model。
2. 不为追逐热门模型而集成所有开源模型。
3. 不建设完整自主 World Orchestrator。
4. 不建设完整 Runtime World State 数据库。
5. 不开发通用物理引擎或大型自研游戏引擎。
6. 不自行重写 COLMAP、MVS、3DGS、Blender 或 Three.js。
7. 不将 WebGPU 或 Vulkan 设为当前 Viewer 的强制依赖。
8. 不同时全力启动所有实验。
9. 不让研究许可模型成为未来商业产品的不可替代依赖。
10. 不把单目深度、视角贴图或生成补全伪装成真实测量级几何。
11. 不把脚本运行成功或漂亮截图当作可编辑、可玩和视觉一致性的完整验收。

---

## 14. 最终成功标准

Kynorbit 长期成功不以代码数量、模型数量或架构复杂度衡量，而以真实能力衡量：

| 维度 | 长期目标 |
|---|---|
| Creation | AI 根据目标创造可用、可编辑、可复现三维资产 |
| Reconstruction | 从真实图像/视频/传感器恢复几何与视觉场景 |
| Dynamic Recovery | 恢复人物和场景动态，能驱动角色或对象 |
| Visual Generation | 接入 AI 图像/视频生成，作为视觉创造能力 |
| Organization | 组织多种原生表示、资产、来源和版本 |
| Rendering | 按表示选择合适 Renderer |
| Experience | 浏览、编辑、交互和体验三维场景 |
| Evaluation | 验证几何、视觉、时间、性能、可复现性 |
| Reproducibility | 从记录重现关键工作流和产物 |
| Extensibility | 新模型、新算法和渲染后端可按契约接入 |

最终成功标准：

**用户提出目标，AI 能够选择专业技术创造或重建场景；Kynorbit 管理不同表示和资产，给出真实质量证据，并使用户能够浏览、修改、交互和交付数字世界。**

> 不让热门模型改变长期愿景；不让架构图变成一次性实现清单；不让成功运行代替真正的质量验收。
