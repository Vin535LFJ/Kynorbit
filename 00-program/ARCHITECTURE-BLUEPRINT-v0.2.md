> **权威性说明（2026-12-23）：** 本文仍是 PROPOSED 架构蓝图，不是已批准的当前执行计划或当前状态来源。长期战略以 [PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md) 为准；当前阶段/Gate 以 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md) 为准；当前任务以 [ACTIVE-BACKLOG.md](ACTIVE-BACKLOG.md) 为准；已接受的架构约束以 ADR 和 REFERENCE-BASELINE 为准。本文中的阶段排序、PR 状态和日期性执行快照均为提案/历史上下文，不得覆盖上述权威来源。

> **v0.2 修订说明（2026-12-21）**：本文以 v0.1 为基础保留完整架构、需求、Benchmark、风险与治理内容，并新增第 18 节作为本版本的优先级与架构补充。第 18 节明确覆盖 v0.1 第 10 节中“先完成专业算法基线、再启动 Runtime”的排序；Runtime v0.1 与专业实验改为双线并行。本文仍为 PROPOSED，不修改 REFERENCE-BASELINE-v1.2 或已接受 ADR。

# Kynorbit 总体架构与研发治理蓝图 v0.2（提案）

-   项目：Kynorbit
-   文档状态：PROPOSED / 待项目负责人审阅
-   版本：0.2
-   基准日期：2026-12-21
-   适用范围：产品目标、混合技术策略、总体架构、需求分解、实验与基准测试、统一质量展示、研发阶段、交接治理
-   权威关系：本文件是对 `REFERENCE-BASELINE-v1.2`
    的增量提案，不自动取代或修改 v1.2、现有 ADR、A--E 能力定义、原有
    P0--P5 产品阶段或既有实验状态。

------------------------------------------------------------------------

## 0. 决策摘要

### 0.1 总体定位

**Kynorbit 是 AI
原生、数据驱动、模型无关的混合式三维世界创造、真实世界重建、场景组织与交互体验平台。**

英文建议：**AI-native Hybrid 3D World Creation, Reconstruction,
Organization & Experience Platform**。

Kynorbit 将 RGB
图片、视频、文本、深度、点云和其他空间观测转化为可组织、可追溯、可编辑、可运动、可交互、可评价的三维资产与场景。

### 0.2 采用的总体技术路线

**数据驱动感知 + 参数化/程序化建模 + 专业三维重建 + 显式可编辑场景表示 +
实时渲染与交互。**

这五部分是协同层，不是五个互相替代的技术阵营：

1.  数据驱动感知：检测、分割、关键点、深度、相机、语义、跟踪、姿态和参数估计。
2.  参数化/程序化建模：结构明确的对象用参数和规则构建；人体、面部等复杂对象采用统计参数模型、专业
    Rig 和数据驱动先验。
3.  专业三维重建：COLMAP/SfM/MVS、学习型几何、点云融合、Mesh、NeRF/3DGS
    等按任务选择。
4.  显式可编辑场景表示：统一 Scene/Asset/Manifest/Provenance/Quality
    契约，保留 Mesh、CAD、PLY、Gaussian、NeRF、SDF、Rig、Motion
    等原生表示。
5.  实时渲染与交互：专业 Renderer 与 Runtime
    实现浏览、选择、编辑、动画、保存、加载和质量展示。

研发原则：**AI-First ≠ Neural-Network-Only。** AI
原生系统应该能按问题选择神经网络、经典
CV、几何算法、程序化规则、数值优化和专业 DCC
工具，而不是要求所有问题都由神经网络解决。

### 0.3 不变与可变

长期稳定： - 产品目标与 A--E 能力版图。 -
资产、场景、坐标、溯源、许可、评价和运行接口契约。 -
数据隔离、质量门禁、可复现和人工验收制度。 - 现有实验的历史记录和证据。

允许变化： - 模型、权重、算法、DCC 工具、渲染后端和具体参数。 -
在通过对照实验、许可审查和迁移验证后替换局部 Adapter。

**目标稳定、契约稳定、评价稳定、边界稳定；算法可替换。**

### 0.4 近期决策建议

采用"保留并收敛现有实验，局部引入新技术"的演进路线。当前没有充分证据支持推翻实验体系、创建全新通用引擎、拆分微服务或启动大型自研基础模型。

------------------------------------------------------------------------

## 1. 产品目标与范围

### 1.1 北极星目标

用户提出目标并提供数据后，Kynorbit 能够： 1.
理解对象、场景、动作、风格和约束。 2. 选择专业模型、算法和工具。 3.
创建或重建三维资产。 4. 保留资产的原生表示和来源。 5.
将资产组织成显式场景。 6. 以合适的 Renderer/Runtime 浏览、编辑和交互。
7. 用自动指标和人工检查验证质量。 8.
根据失败证据迭代并交付完整资产包和质量报告。

闭环：**理解 → 计划 → 感知 → 构建/重建 → 组织 → 渲染/交互 → 评价 → 修复
→ 交付**。

### 1.2 A--E 长期能力版图（保持原定义）

  -----------------------------------------------------------------------------------------------------------------------------
  能力              目标                                    代表性输入                  主要输出
  ----------------- --------------------------------------- --------------------------- ---------------------------------------
  A · Create        从无到有创建三维对象和场景              文本、图片、草图、参数      CAD、参数化模型、Mesh、材质、场景

  B · Reconstruct   从真实世界恢复三维结构与外观            多视角照片、RGB             相机、点云、Mesh、Gaussian、NeRF
                                                            视频、RGB-D、LiDAR          

  C · Dynamic Human 恢复和驱动人物形态、姿态和动作          人体图片/视频、多视角采集   Body/Face 参数、Rig、Skinning、Motion

  D · AI Visual     生成/编辑视觉内容，作为创造和重建条件   文本、图片、视频            视觉参考、纹理、视频、生成资产候选
  Generation                                                                            

  E · Experience    运行、浏览、编辑和交互三维世界          Scene/Asset Package         Viewer、Runtime、交互、动画、质量展示
  -----------------------------------------------------------------------------------------------------------------------------

D 的生成结果不自动构成真实几何事实。遵守
ADR-0014：观测到的表面应保留真实参考像素；未观测区域的推断/生成必须标注来源，不得伪装成观测真值。

### 1.3 当前明确不做

-   不推翻 `REFERENCE-BASELINE-v1.2`。
-   不以新 H-002 替代或打断现有 H-001；GNM/MHR 先做独立 Spike/Adapter
    评估。
-   不创建通用 World State 数据库或完整 World Orchestrator。
-   不提前建设微服务集群、模型市场、分布式 GPU 调度或大型 Studio。
-   不自研通用 Mesh/CAD 内核、渲染内核或物理引擎。
-   不强制将 Gaussian/NeRF/点云/参数化模型全部转成 Mesh/GLB。
-   不因新论文或热门模型出现而直接替换现有生产路线。
-   不把生成式视频/单张图片当作真实多视角几何的等价替代。

------------------------------------------------------------------------

## 2. 现状基线与证据纪律

以下是 2026-12-21
可见仓库快照与已有研究报告中的状态摘要。仓库状态必须持续以实际分支、HEAD、运行产物和
CI 更新；报告中未运行的内容不得写成已验证。

### 2.1 仓库与治理状态

-   权威长期基线：`00-program/REFERENCE-BASELINE-v1.2.md`（2026-12-16）。
-   执行分支：`execution/unified-kf-bm-tr-pd-v0.3`。
-   执行看板快照：2026-12-20 20:47 +08:00，37 项任务，23
    DONE（62.2%）、5 PARTIAL、3 BLOCKED、4 BLOCKED_LICENSE、2
    NOT_STARTED。
-   PR #16：Draft，尚未合并；不能把 PR 分支状态等同于 master
    已发布状态。
-   P0/P1 执行治理和数据契约已有大量完成项；Smoke/Small
    数据包和产品纵切片已建立。
-   PR #16 曾出现未解决自动审查项：R-003 held-out
    相机信息参与训练归一化（数据泄漏风险）、缺失 integrity report
    时解析器仍放行、C-001 盒体 Z 面法线方向错误。必须确认当前 HEAD
    是否已修复并有测试，不能只凭评论推断仍存在或已修复。

### 2.2 实验状态摘要

  -----------------------------------------------------------------------------------------------------------------------
  实验                    当前证据/状态                        尚不能宣称
  ----------------------- ------------------------------------ ----------------------------------------------------------
  R-001                   ETH3D delivery_area 44               不能宣称多场景普遍达到高精度；必须保留每场景指标和可视化
                          图像；Known-Pose dense 与            
                          Independent SfM-Dense                
                          已跑；courtyard                      
                          多相机工具链完成，F1@5cm 约          
                          0.736；office 结果较弱；facade       
                          held-out 仍受阻                      

  R-003                   约 27,440 Gaussians、800×533、3000   不能据此认定 3DGS 不适用，也不能仅凭增加 Gaussian
                          steps 的早期基线；PSNR 约            数量认定质量会改善
                          18.36、SSIM 约 0.697；早期未启用合理 
                          densification                        

  C-001                   Provenance、18/18 字节复现、12/12    不能宣称照片级资产生成已完成
                          浏览器编辑断言等工程证据；Pilot      
                          视觉验收                             
                          REJECTED，输出仍偏简单几何/基础 PBR  

  G-001                   视频分割/跟踪、2D 角色状态、M4-A     不能把 2D Canvas 结果称为真实 3D 动态重建
                          Canvas 编辑和断言有成果；尚非完整 3D 
                          WebGL Runtime                        

  TR-005                  多场景/多相机报告工具链 DONE         DONE
                                                               只代表任务交付，不等于所有重建场景通过视觉/几何最终验收

  H-001 / D-001           保持原有实验身份和许可门禁；依当前   不应因本蓝图创建新实验替换它们
                          tracker 更新                         
  -----------------------------------------------------------------------------------------------------------------------

G-001 的 361 帧原始视频中，已有 30
帧被不同阶段使用；剩余帧交错，不能形成独立长片段。需要新采集的真实相机运动视频，并按连续片段隔离训练/开发/测试及
guard band。

### 2.3 证据标签标准

每项结论必须标注以下一种状态： - `PLAN`：计划，未执行。 -
`IMPLEMENTED`：代码已存在，未必运行。 -
`EXECUTED`：已运行，有原始日志。 -
`MEASURED`：指标由固定脚本计算，有配置和数据哈希。 -
`VISUALLY_REVIEWED`：有固定视角/条件的人工检查。 -
`ACCEPTED`：通过定义好的验收门禁。 - `REJECTED`：未通过，并记录原因。 -
`BLOCKED` / `BLOCKED_LICENSE`：有明确阻塞和解除条件。

严禁把计划、代码存在、一次运行、指标达标、人工验收和用户接受混为同一个"完成"。

------------------------------------------------------------------------

## 3. 总体架构

### 3.1 逻辑架构（职责层，不是独立微服务）

``` text
L0  User / AI Agent / Task Specification
    |
L1  Task & Pipeline Runner
    |
L2  Professional Pipelines / Adapters
    |-- Perception: detection / segmentation / depth / camera / tracking
    |-- Create: procedural / parametric / generative / Blender
    |-- Reconstruct: COLMAP / MVS / VGGT / DA3 / fusion
    |-- Neural Appearance: 3DGS / 2DGS / NeRF
    |-- Dynamic: body / face / pose / rig / motion
    |
L3  Asset Registry + Scene Manifest + Provenance + License + Quality
    |
L4  Native Representation Renderers / Conversion / Validation
    |
L5  Viewer / Runtime / Edit / Animate / Interact / Report
    |
Evaluation Feedback -> Repair Task -> Re-run
```

### 3.2 技术栈建议

  ------------------------------------------------------------------------------------------------------------------------------------
  层                主选                               备选/研究项                       约束
  ----------------- ---------------------------------- --------------------------------- ---------------------------------------------
  AI/流程           Python、CLI、JSON Schema、Task     Agent framework                   先确定性执行，再增加 Agent 自主性
                    Runner                                                               

  传统重建          COLMAP 作为 baseline               OpenMVS、其他 SfM/MVS             不移除已有 baseline

  学习几何          DA3、VGGT 等候选                   其他 multi-view/depth models      每个 checkpoint 独立核验商业许可、显存和指标

  外观表示          原生 3DGS baseline                 2DGS、Mip-Splatting、NeRF、4DGS   根据 NVS/geometry/latency 选择

  程序化/DCC        Blender + Python/bpy               CAD/节点工具                      GPL/插件/资产许可逐项审查

  资产交换          glTF/GLB                           USD、PLY、原生模型格式            GLB
                                                                                         是交付/运行格式之一，不是所有表示的唯一格式

  Web Runtime       Three.js + WebGL2                  WebGPU 专项评估                   不将 WebGPU 兼容性作为当前阻塞条件

  原生几何          未来 C++20 core                    Open3D 等成熟库                   只有达到后述三项准入条件才启动

  数据/治理         当前 Dataset                       扩展 Schema                       复用现有体系，不另建第二套
                    Resolver、Manifest、License Gate                                     

  CI/E2E            pytest、Playwright、固定渲染截图   GPU runners                       记录硬件、浏览器、driver、seed、模型和参数
  ------------------------------------------------------------------------------------------------------------------------------------

长期接受的方向是 C++20 原生三维核心 + Python AI/工作流 + TypeScript
Viewer；但 C++ Core 延后，只有在以下条件同时满足后才启动： 1.
至少两个独立、稳定的实际工作流重复需要相同的高性能原生几何能力； 2.
Python/外部工具路径的性能瓶颈已经通过 profiling 证实，而不是猜测； 3.
数据结构、API、坐标约定和验收测试已稳定，并能用 golden tests 锁定行为。

### 3.3 统一契约与原生表示

统一的是： - Scene / Asset / Run / Dataset / Split / Benchmark / Quality
Report 的 Schema。 - 稳定 ID、版本、URI、坐标系、单位、变换、关系。 -
来源、模型、代码、数据、权重哈希和许可状态。 -
运行参数、环境、日志、指标和人工评价。 - Viewer/Renderer
能力声明与错误处理。

不统一的是底层几何/外观表示。每个 Asset 必须声明： -
`representation_type`：mesh / cad / point_cloud / gaussian / nerf / sdf
/ parametric / rigged_character / motion / image / video 等。 -
`native_format` 和 URI。 - `coordinate_frame`、单位、变换。 -
`capabilities`：view / select / transform / edit_geometry /
edit_material / animate / simulate / export。 -
`provenance_class`：observed / inferred / generated / manual /
derived。 - `source_refs`、模型/工具版本、代码 commit、配置 hash。 -
`license_status` 和派生/分发限制。 - `quality_report_refs` 和验收状态。

### 3.4 坐标与交换约定

> **修订记录（2026-12-21，ADR-0015 ACCEPTED）：** 原文曾写“列向量、column-major、四元数 XYZW”，与 ADR-0012 golden/fixtures 及已接受 ADR-0015 冲突。自本日起有效规范修订为：**右手系、Y-up、米制目标、列向量数学（Column Vector）、JSON 矩阵序列化 Row-major、四元数 JSON 顺序 wxyz**；原文“column-major / XYZW”仅作为历史文本保留于此修订记录中，不再作为有效规范。Matrix storage order 与 vector multiplication convention 是不同概念，各库适配必须显式实现并通过 golden tests。

有效约定：右手系、Y-up、米制目标、Column Vector、`L = T × R × S`、`W_child = W_parent × L_child`、JSON 矩阵 Row-major、四元数 wxyz；相机姿态必须明确区分 `T_cw` 与 `T_wc`。Adapter 负责把工具/资产原生约定显式转换为 Kynorbit 约定并通过测试，不得根据文件扩展名进行未经验证的隐式转换。glTF 本身采用右手系、米制、+Y up、四元数 XYZW、矩阵 column-major 存储；导入/导出时由适配层显式处理四元数分量顺序与矩阵存储布局。不得仅靠“把模型转 90 度”掩盖坐标契约错误。未验证的尺度必须保留 `UNKNOWN` / `ARBITRARY` 状态，不得伪装成米制。

### 3.5 Scene Manifest 与 Runtime World State 分离

现在建设： - Dataset / Split / Benchmark Manifest。 - Asset Registry。 -
Scene Manifest。 - Run Manifest。 - Quality Report。

暂不建设： - 完整 Runtime World State 数据库。 - Simulation State
历史数据库。 - 通用 World Orchestrator。

Scene Manifest 描述场景静态组成、资产、坐标、关系、来源和质量；Runtime
State 描述运行时的动态变换、事件、物理状态。不要混为一体。

------------------------------------------------------------------------

## 4. 实验组合与责任边界

  ------------------------------------------------------------------------------------------------------------------------
  现有实验          核心责任                                     主要输出                     对其他实验的接口
  ----------------- -------------------------------------------- ---------------------------- ----------------------------
  R-001             真实场景几何/相机恢复                        camera、sparse/dense         可向 R-003/Scene Runtime
                                                                 cloud、mesh、geometry report 提供相机和几何

  R-003             高质量新视角外观表示                         Gaussian/NeRF native         提供外观
                                                                 asset、NVS report            Renderer，不声称替代可编辑
                                                                                              Mesh

  C-001             从任务/规则/生成器创建独立资产               Mesh/GLB/CAD/PBR、editable   Asset Registry / Scene
                                                                 asset report                 Manifest

  G-001             视频解析、动态对象分离、场景与动作整合       static scene + dynamic       组合 R-001/R-003/C-001 输出
                                                                 assets + track/motion +      
                                                                 runtime scene                

  H-001             人体姿态/形态/动作恢复                       pose/body/rig/motion         Character Adapter

  D-001             动态场景/道路等专门重建                      domain-specific scene        Scene Manifest

  KF/BM/TR/PD       数据、基准、任务关系、溯源、报告与执行治理   schemas / resolver / runner  全实验共用
                                                                 / dashboard data             
  ------------------------------------------------------------------------------------------------------------------------

实验保持独立的专业评价标准；公共层只共享契约、执行、溯源和报告接口。禁止为了"统一"而强行把
R-003 Gaussian 转 Mesh，或把 G-001 的视频对象处理逻辑塞进 R-001。

------------------------------------------------------------------------

## 5. 需求分解（System Requirements）

### SYS-01 多模态输入与数据准入

-   接收图片、视频、相机参数、点云、深度和文本任务。
-   Dataset/Subset/Split 具有固定 ID、内容哈希、来源、许可和数据说明。
-   数据进入运行前执行 integrity、preflight、license gate。
-   Split 记录
    train/dev/validation/test/held-out、时间连续性、相机轨迹、guard band
    和泄漏规则。

### SYS-02 感知与参数估计

-   能选择 detection/segmentation/depth/camera/landmark/tracking/pose
    等专业 Adapter。
-   输出带置信度/不确定性和模型版本的结构化结果。
-   对关键估计保留原始输出，不把模型推断写成测量真值。

### SYS-03 三维创建与重建

-   支持参数化、程序化、DCC、学习型生成和经典几何算法。
-   支持 Mesh/CAD/PointCloud/Gaussian/NeRF/SDF/Rig/Motion 等原生表示。
-   工具适配器必须报告运行时间、硬件、内存、参数、错误和输出质量。

### SYS-04 场景与资产管理

-   每个资产有稳定
    ID、版本、来源、许可、坐标、表示类型、能力和质量报告。
-   场景中对象可独立引用和变换。
-   保存/重载后 ID、关系、变换、材质和来源不丢失。
-   支持不同原生表示并存。

### SYS-05 实时渲染与交互

-   Viewer 可加载 Scene Package。
-   能显示资产、相机、图层、坐标和质量状态。
-   支持相机控制、对象选择、变换、可用动画播放和保存重载。
-   不支持的表示应清楚显示 unsupported，而不是静默丢弃或伪装成功。

### SYS-06 质量评价与可视化

-   每次运行生成统一 Quality Report。
-   支持机器指标、固定视角截图、视频、人工评价和失败原因。
-   支持 run-to-run 对照、baseline delta、趋势和导出。
-   非专业人员能读懂指标含义、方向、单位和验收阈值。

### SYS-07 可复现与治理

-   每次运行记录 Git commit、配置 hash、模型/权重 hash、dataset/split
    hash、环境、硬件、随机种子、命令和时间。
-   具备 deterministic/semantic reproducibility 分类。
-   License Gate 分别审查 code / weights / data / annotation / outputs /
    redistribution / commercial use。
-   任何指标都必须可追溯到具体输入和运行。

### SYS-08 自动化反馈

-   先实现确定性 build-run-check-report。
-   后续 Agent 只能基于失败报告创建限定范围的 repair task。
-   修复后重新运行回归测试；不能直接覆盖基线或 held-out 结果。
-   人工验收保留最终裁决权。

------------------------------------------------------------------------

## 6. Benchmark Suite 与数据集计划

### 6.1 测试集分层原则

-   Smoke：分钟级运行，检查环境、数据、Manifest、Renderer
    和端到端连通性。
-   Small：本地可反复运行，用于开发和快速回归。
-   Medium：多个场景/多个相机/多类对象，验证泛化。
-   Long：连续视频和长序列，验证时序、动态、资源与稳定性。
-   Public Benchmark：与公开基准对照，外部可复现。
-   Private/Project Held-out：最终盲测，不能用于调参。

所有 split 由 Manifest
管理，不能仅在脚本中硬编码帧号。视频按连续时间段划分并设置 guard
band；多视角场景按相机/轨迹/空间区域分组，防止相邻帧泄漏。

### 6.2 建议的公开数据集登记表

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------
  数据集            适用实验/任务     可用于什么                                                    获取/许可注意
  ----------------- ----------------- ------------------------------------------------------------- ----------------------------------------------------------------
  ETH3D             R-001 / R-003     高精度激光扫描真值、多视角、室内外、multi-camera 视频         官方数据 CC BY-NC-SA 4.0；适合研究验证，不默认商业使用

  Tanks and Temples R-001             真实室内外视频重建，Intermediate/Advanced；在线隐藏真值测试   官方下载与在线评测；数据条款需单独登记，代码许可不等于数据许可

  TUM RGB-D         R-001 / SLAM      RGB-D、相机轨迹、SLAM 轨迹评价                                官方资料标明 CC BY 4.0；核对具体子集和引用要求

  ScanNet           R-001 / 场景语义  RGB-D、相机位姿、表面重建、实例语义                           需签 Terms of Use；下载前走 License Gate

  CO3D v2           C-001 / 对象重建  多类别真实对象视频、相机、点云、单序列子集                    CO3D 原版 CC BY-NC 4.0；不要误用为商业许可

  uCO3D             C-001 / 对象重建  CO3D 扩展、视频、Gaussian、相机、分割、深度和点云             官方维护者说明其许可允许商业使用；仍需逐项核验当前 LICENSE
                                                                                                    和下载条款

  DAVIS 2017        G-001             视频实例分割/跟踪，J&F 评价                                   数据集独立条款；挑战页面处于维护模式，作为离线基准

  Human3.6M         H-001             人体姿态/动作估计                                             Academic-only EULA；不用于商业数据训练或产品验证

  AMASS             H-001             动作参数/运动先验                                             非商业科学研究许可；禁止商业产品/服务用途

  项目自采 G-001    G-001             真正移动相机、动态对象和空间交互的端到端测试                  由项目自行授权、签署采集许可并建立原始素材清单
  video                                                                                             
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------

官方入口： - ETH3D: https://eth3d.ethz.ch/
（数据与许可说明见官方页面） - Tanks and Temples:
https://tanksandtemples.org/download/ - TUM RGB-D:
https://vision.in.tum.de/data/datasets/rgbd-dataset - ScanNet:
https://www.scan-net.org/ScanNet/ - CO3D:
https://ai.meta.com/datasets/CO3D-dataset/ ; 工具
https://github.com/facebookresearch/co3d - uCO3D:
https://github.com/facebookresearch/uco3d - DAVIS:
https://davischallenge.org/ - Human3.6M:
https://vision.imar.ro/human3.6m/ - AMASS: https://amass.is.tue.mpg.de/

注意：数据集"可下载"不等于"可商业使用、可再分发、可放进公开
CI"。所有外部数据/模型必须先登记许可证、来源、版本、文件 hash
和派生限制。

### 6.3 Kynorbit 本地数据分层

基于现有 Dataset Resolver 和项目数据根目录，不复制已有数据： -
`delivery_area`：已有 ETH3D 44 张图像；继续作为 R-001 本地 Small/Dev
主集。 - `delivery_area-smoke`：已有固定 5 张图像；Smoke。 -
`office`：Medium Dev / 失败场景诊断，不用于最终盲测。 -
`courtyard`：Medium Dev / 多相机验证；TR-005 已完成的结果继续保存为
baseline。 - `facade`：保持
held-out；只有数据/许可/评测流程明确时才开放最终评分。 - G-001：原 361
帧视频只保留历史开发证据；新采集至少一段静态背景移动相机视频和一段动态主体视频，按连续片段划分
train/dev/held-out，设置 guard
band，记录拍摄轨迹、帧率、内参、镜头、时间戳和许可。

建议新增但需许可审批后启用： - Tanks and Temples Intermediate 的 1
个场景作为外部真实视频验证。 - TUM RGB-D 的 `freiburg1_xyz` 或
`freiburg3_long_office_household` 作为 RGB-D/SLAM 回归。 - CO3D v2
single-sequence subset 或 uCO3D 小类别样本作为对象重建/资产生成验证。 -
DAVIS 2017 的 1--2 个序列作为分割/跟踪算法回归。

### 6.4 数据集下载/登记的标准流程

1.  建立 `dataset_id`
    和数据卡片：名称、版本、官网、用途、许可、引用、原始下载 URL。
2.  只下载被任务引用的最小 subset；禁止无目的全量下载。
3.  记录文件数、字节数、SHA-256、压缩包测试、目录树 hash。
4.  执行 preflight：图片解码、相机参数、帧数、标注/真值存在性。
5.  创建 immutable split manifest，包含 sample IDs、时间段/相机组、guard
    band 和 hash。
6.  生成 Benchmark Coverage 报告。
7.  License Gate 未通过时标记 BLOCKED_LICENSE，禁止进入训练、公开 CI
    和交付。

------------------------------------------------------------------------

## 7. 指标体系：定义、解释与使用边界

不设单一总分。每个实验按任务输出指标组，并显示阈值、方向、单位、数据
split 和置信区间/样本数。任何阈值必须由用户需求、公开 benchmark 或 pilot
数据预注册，不可看完测试结果后再调阈值。

### 7.1 几何重建（R-001）

  -----------------------------------------------------------------------------------------------------
  指标              解释                                 方向              适用边界
  ----------------- ------------------------------------ ----------------- ----------------------------
  Accuracy / Mean   重建点到真值表面的距离，越小越好     ↓                 反映表面精度
  distance                                                                 

  Completeness      真值表面被重建覆盖的程度，越高越好   ↑                 反映缺失程度

  Precision /       在指定距离阈值内的重建/真值比例      ↑                 必须声明阈值
  Recall                                                                   

  F-score@1/2/5cm   Precision 与 Recall 的调和平均       ↑                 按场景尺度选择阈值

  Chamfer Distance  双向点集距离                         ↓                 对采样密度敏感，需固定采样

  Normal            重建与真值法线一致性                 ↑                 对法线方向/拓扑敏感
  Consistency                                                              

  Registration Rate 成功注册图像/总图像                  ↑                 不等同于几何精度

  ATE / RPE         相机轨迹绝对/相对误差                ↓                 SLAM/视频相机评价

  Reprojection      3D 点投影到图像后的像素误差          ↓                 需固定相机模型和内参
  Error                                                                    
  -----------------------------------------------------------------------------------------------------

### 7.2 神经场景表示/新视角渲染（R-003）

  ----------------------------------------------------------------------------------------
  指标              解释                       方向              边界
  ----------------- -------------------------- ----------------- -------------------------
  PSNR              像素级重建误差的对数度量   ↑                 受曝光/色彩/对齐影响

  SSIM              结构相似度                 ↑                 不完全代表感知质量

  LPIPS             深层特征感知距离           ↓                 需固定网络版本

  DISTS             结构/纹理感知相似性        ↓                 作为补充，不单独裁决

  FPS / frame time  渲染吞吐和尾延迟           FPS ↑ / ms ↓      固定分辨率、GPU、浏览器
  p50,p95                                                        

  VRAM / RAM        资源占用峰值               ↓                 必须记录硬件和场景规模

  Model size / load 资产体积与加载耗时         ↓                 影响部署体验
  time                                                           
  ----------------------------------------------------------------------------------------

必须固定 held-out camera poses；训练归一化、点筛选、曝光和初始化不得读取
held-out 图像或其统计信息。

### 7.3 感知、分割与跟踪（G-001/H-001）

  指标                           解释                             方向
  ------------------------------ -------------------------------- ------
  IoU / Dice                     预测掩码与标注掩码重叠程度       ↑
  Boundary F-score               轮廓边界精度                     ↑
  J&F                            视频目标分割区域与边界综合表现   ↑
  IDF1 / HOTA                    跟踪身份一致性与检测关联表现     ↑
  ID Switches                    目标身份切换次数                 ↓
  Temporal Flicker               连续帧掩码/外观不稳定程度        ↓
  2D/3D Landmark Error           关键点误差                       ↓
  Pose MPJPE / PA-MPJPE          3D 关节位置误差及对齐后误差      ↓
  Foot Sliding / Contact Error   动作中脚滑和接触偏差             ↓

### 7.4 参数化模型与可编辑性

-   Parameter reconstruction error：预测参数与标注/拟合参数差异。
-   Identity consistency：同一对象跨帧/视角的身份参数稳定性。
-   Expression/motion continuity：表情或动作时间连续性。
-   Mesh self-intersection / collision count：形变时自交和碰撞数量。
-   Topology integrity：非流形边、退化面、破洞、法线一致性。
-   Edit task success rate：规定编辑任务完成比例。
-   Round-trip persistence：保存/重载后 ID、变换、材质、参数保持率。
-   Human editability rating：非专业/专业评审按统一 rubric 打分。

### 7.5 Runtime / Viewer

-   Scene load time、first-frame time、asset load failures。
-   FPS 与 frame time p50/p95。
-   CPU/GPU memory peak。
-   Interaction latency：选中、变换、保存操作的延迟。
-   Save/reload correctness。
-   Console errors / WebGL context loss。
-   Representation support coverage：支持/不支持的资产类型和功能。
-   Screenshot
    reproducibility：固定相机、光照、分辨率和环境的图像哈希/差异。

### 7.6 Pipeline / 工程质量

-   Input/output integrity pass rate。
-   Schema validation pass rate。
-   License gate pass/block counts。
-   Run reproducibility：byte-identical 或 semantic-tolerance 两种类别。
-   Failure rate / retry rate / runtime / cost。
-   Provenance completeness。
-   Benchmark leakage checks。
-   CI regression count。

------------------------------------------------------------------------

## 8. 统一网页质量与实验展示接口

### 8.1 目标

建立一个**Benchmark & Experiment
Portal**，面向研发人员、测试人员、项目负责人和非专业评审者。它不是新建大型
Studio，也不取代 Viewer；它是现有 Viewer/报告系统上的质量展示层。

第一版采用静态报告站点 + JSON 数据 + 现有 Viewer
deep-link，避免引入数据库和服务端集群。

### 8.2 页面结构

1.  Project Overview：A--E 能力、阶段、实验状态、阻塞项。
2.  Experiment Catalog：R-001/R-003/C-001/G-001/H-001/D-001 等实验入口。
3.  Dataset & Split Registry：数据卡片、许可、样本数量、hash、split
    可视化。
4.  Run Comparison：选择 baseline 与 candidate，显示配置差异和指标变化。
5.  Metric Guide：指标含义、单位、方向、适用边界、阈值。
6.  3D Viewer：模型/点云/Gaussian/GLB 预览、相机位姿、固定视角对照。
7.  Timeline / Video：逐帧掩码、跟踪 ID、姿态和渲染输出。
8.  Quality Gate：自动门禁、人工审查、Accepted/Rejected 和原因。
9.  Handoff：当前状态、最近运行、已知问题、下一步任务和操作命令。

### 8.3 统一 Quality Report JSON（建议 Schema v1）

``` json
{
  "report_schema_version": "1.0",
  "project": "Kynorbit",
  "experiment_id": "R-001",
  "run_id": "R001-2026-12-21-001",
  "status": "MEASURED",
  "dataset": {
    "dataset_id": "DS-ETH3D",
    "subset_id": "delivery_area",
    "split_id": "delivery-area-dev-v1",
    "content_hash": "sha256:..."
  },
  "source": {
    "git_commit": "...",
    "config_hash": "sha256:...",
    "model_id": "COLMAP",
    "model_version": "...",
    "weights_hash": null
  },
  "environment": {
    "os": "...",
    "gpu": "...",
    "vram_mb": 0,
    "driver": "...",
    "runtime_seconds": 0
  },
  "metrics": [
    {
      "name": "fscore",
      "display_name": "F-score",
      "value": 0.0,
      "unit": "ratio",
      "direction": "higher_is_better",
      "threshold": 0.0,
      "split": "dev",
      "sample_count": 0,
      "explanation": "Precision 与 Recall 的调和平均。"
    }
  ],
  "artifacts": [
    {"kind": "mesh", "uri": "artifacts/reconstruction.ply"},
    {"kind": "screenshot", "uri": "reports/front.png"},
    {"kind": "log", "uri": "logs/run.log"}
  ],
  "reviews": [
    {"reviewer_role": "visual_reviewer", "status": "PENDING", "notes": ""}
  ],
  "gate_results": [
    {"gate_id": "GEO-01", "status": "PASS", "evidence_uri": "reports/geometry.json"}
  ]
}
```

所有数值必须有 metric
name、value、unit、direction、split、sample_count、配置和来源。禁止只输出一个无法解释的"总分"。

### 8.4 页面呈现规范

-   顶部显示实验、数据 split、run ID、代码 commit 和状态。
-   每项指标显示"当前值 / 基线值 / 变化 / 阈值 / 是否通过"。
-   用普通语言解释指标，不要求读者知道论文术语。
-   同屏提供原始输入、真值（如许可允许）、结果、误差图和固定视角截图。
-   可切换不同 run，支持 baseline vs candidate。
-   3D Viewer 支持旋转、平移、缩放、图层开关、相机位姿显示。
-   显示 observed / inferred / generated / manual 资产来源。
-   许可受限数据不上传公开网页；只展示可公开的指标或经过授权的脱敏预览。
-   支持下载 JSON、CSV、日志摘要和资产包（受许可控制）。
-   失败项显示具体原因、重现命令和责任任务，不只显示红色徽章。

### 8.5 非专业用户的评审表

每个实验至少提供： - 看起来是否接近输入/参考？ -
几何是否完整、是否有明显破洞/扭曲？ - 对象是否能独立选择和编辑？ -
旋转/移动视角时是否保持合理？ - 动画是否连续、是否穿插/漂移？ -
保存并重新打开后是否保持一致？ - 你是否接受该阶段结果？为什么？

评审必须能选择 `ACCEPTED / REJECTED / NEEDS_REVISION`
并写理由；不能只点击一个满意度数字。

------------------------------------------------------------------------

## 9. 测试计划与验收 Gate

### 9.1 通用测试流程

每次实验统一执行：

1.  Freeze：冻结 dataset/split/config/model/commit。
2.  Preflight：环境、数据、许可、哈希、依赖和输入结构检查。
3.  Run：运行工具，记录日志、硬件、耗时、资源。
4.  Validate：Schema、文件完整性、拓扑、坐标、相机、资产能力检查。
5.  Measure：运行固定指标脚本。
6.  Render：固定相机/灯光/分辨率生成截图或视频。
7.  Review：专业和非专业人员按 rubric 评审。
8.  Compare：与 baseline 和上一次 accepted run 对照。
9.  Gate：通过、拒绝或阻塞，写明证据。
10. Archive：归档输入哈希、配置、结果、日志、报告和决策。

### 9.2 核心测试矩阵

  --------------------------------------------------------------------------------------------------------------------------------------------------
  Test ID        实验                    数据               方法                     关键指标/交付
  -------------- ----------------------- ------------------ ------------------------ ---------------------------------------------------------------
  T-001          数据契约 Smoke          5 张 delivery_area Resolver + preflight +   schema、integrity、license 全通过
                                                            hash                     

  T-002          R-001 Local Small       44 张              COLMAP baseline 与       registration、F-score@1/2/5cm、accuracy/completeness、runtime
                                         delivery_area      candidate                

  T-003          R-001 Multi-scene       office/courtyard   固定配置与场景分别评价   每场景指标、失败分类、固定视角

  T-004          R-001 Held-out          facade             最后一次盲测             不调参；完整几何报告
                                         或公开测试集                                

  T-005          R-001 Learned Geometry  同一 dev subset    COLMAP vs DA3 vs VGGT vs 相机/深度/几何/显存/时间/许可
                 Spike                                      hybrid                   

  T-006          R-003 Baseline Repair   ETH3D/现有 scene   原生 densification、冻结 PSNR/SSIM/LPIPS、Gaussian 数、FPS、VRAM
                                         split              held-out                 

  T-007          C-001 Asset Creation    固定 3--5          procedural vs Blender vs 视觉 rubric、拓扑、UV/PBR、编辑成功、复现
                                         类对象任务         one generator            

  T-008          G-001                   DAVIS + project    mask/track evaluation    IoU、J&F、IDF1/HOTA、flicker
                 Segmentation/Tracking   video                                       

  T-009          G-001 Video-to-Scene    新拍移动相机视频   static/dynamic split +   camera/geometry/temporal/editability
                                                            reconstruction           

  T-010          H-001 Motion            许可通过的动作集   pose/retarget/temporal   MPJPE、foot sliding、contact、identity
                                                            test                     

  T-011          Runtime GLB             固定 GLB fixture   Playwright + GPU browser load、select、transform、animate、save/reload

  T-012          Mixed Representation    Mesh + PLY +       Scene package            renderer support、coordinate consistency、provenance
                                         Gaussian + Rig     integration              

  T-013          Regression              所有 accepted      CI                       不允许已接受能力回退
                                         fixtures                                    

  T-014          Human Acceptance        固定报告和截图     评审表                   Accepted/Rejected + 理由
  --------------------------------------------------------------------------------------------------------------------------------------------------

### 9.3 预注册阈值

不得在本蓝图中凭空设定统一的 F-score、PSNR、FPS 通过线。每个实验建立
`benchmark-definition.json`，说明： - 任务目标和使用场景。 - 数据集与
split。 - 指标计算版本。 - 阈值来源（公开榜单、产品要求、用户接受的
pilot）。 - 资源预算（硬件、分辨率、时间）。 - 失败分类和人工评分
rubric。 - 阈值变更必须增加版本并解释，不得覆盖旧结果。

------------------------------------------------------------------------

## 10. 分阶段实施路线

原有 P0--P5 产品阶段和现有实验编号继续有效。下面的 Phase
是下一阶段执行建议，不重命名或取代既有阶段。

### Phase 0 --- Baseline & Governance Closeout

目标：确认项目事实和工程基线。 - 核实 master、执行分支、HEAD、PR
#16、CI、review findings。 - 检查 tracker 与 PR 描述的计数一致性。 -
核实每个实验当前 commit、数据 split、产物、指标和验收状态。 - 处理 R-003
held-out 泄漏审查项。 - 检查 integrity report 缺失时 resolver 是否 fail
closed。 - 确认 C-001 normals、资产质量和视觉拒收原因。 - 不修改
v1.2；本蓝图先保持 PROPOSED。

Exit
Gate：事实状态清单完整；高优先级安全/泄漏问题关闭；PR/分支决策有明确负责人。

### Phase 1 --- Benchmark & Data Foundation

目标：形成可复用的测试体系。 - 完成
Smoke/Small/Medium/Long/Public/Private split 注册。 -
建立数据集许可卡片、下载 hash 和数据质量报告。 - 建立 metric registry 与
Quality Report Schema。 - 让现有 R-001、R-003、C-001、G-001
的结果进入统一报告。 - 新增 G-001 独立移动相机视频和动态主体视频。

Exit Gate：任何实验能被一条命令复现并输出结构化报告；无 split
泄漏；许可门禁生效。

### Phase 2 --- 专业算法基线修复/对照

目标：在不破坏旧结果的前提下证明新方法是否有收益。 - R-001：COLMAP
baseline 冻结；DA3/VGGT 独立 Spike；在同一 dev split 对照。 -
R-003：修复训练数据隔离和 densification 基线；再评估
2DGS/Mip-Splatting。 - C-001：固定资产任务集；比较程序化、Blender
和一个候选生成器。 - G-001：新视频分割/跟踪与空间几何分开测量。 -
H-001：先用已有许可通过的模型/数据做姿态和动作恢复，不扩张为新的人体研究项目。

Exit Gate：每条路线有
baseline、candidate、失败分析、资源成本和许可证决策；只在证据达标时替换
Adapter。

### Phase 3 --- Explicit Scene & Runtime Vertical Slice

目标：让多个实验结果进入同一个真正 3D 场景。 - 复用当前 Viewer/Scene
Package Builder，不另起 Viewer。 - Three.js/WebGL2 先支持
GLB/GLTF、Mesh、PBR、Camera、Scene Graph。 -
支持对象选择、Transform、稳定 ID、保存重载。 - 接入 PLY 点云
Renderer。 - Gaussian Renderer 作为独立后端，不强迫转换 Mesh。 - 加入
Playwright E2E 和 GPU 截图证据。 - 显示 provenance、license、quality
report 和 unsupported capability。

Exit Gate：一个 Scene Manifest 可加载多种资产；GLB
可编辑、保存和重载；点云可浏览；Gaussian
明确显示其支持状态；无静默数据丢失。

### Phase 4 --- Dynamic Scene Vertical Slice

目标：从视频得到静态环境 + 动态对象 + 动画。 - 使用新采集视频。 -
背景几何、动态主体、相机和时间轴分开建模。 -
动态对象优先通过可替换角色资产/rig/animation 接口接入。 - 复用 G-001
已有状态机和分割跟踪结果。 -
增加遮挡、空间位置、动画连续性和保存重载测试。

Exit
Gate：自由相机观察时动态对象保持三维一致性；动画可驱动；来源和观测/推断边界清楚；通过独立视频
held-out。

### Phase 5 --- Agentic Build-Run-Check-Repair

目标：让 Agent 可靠地执行限定范围的场景任务。 - Agent
读取任务规范和当前质量报告。 - 选择已准入的 Adapter。 -
生成受约束的参数/脚本。 - Runner 执行并生成 run report。 - Validator
检查几何、材质、坐标、性能和来源。 - Agent 根据失败类别创建修复任务。 -
人工批准高风险变更；自动回归防止破坏已接受结果。

Exit
Gate：任务成功率、回归率、修复次数、成本和可复现性有量化数据；不是只展示
Agent 操作视频。

### Phase 6 --- Scale & Advanced Capabilities

按实际需求逐项引入： - GNM/MHR/其他人体 Adapter。 -
更完整的参数化对象和角色系统。 - 4D/动态 Gaussian。 -
物理、布料、软体和交互模拟。 - WebGPU / C++ Core。 - World Model / VLA /
长期 Agent。

每项都必须先做 Spike、license gate、资源评估、benchmark 和架构
ADR，不因路线图写入就视为已立项或已完成。

------------------------------------------------------------------------

## 11. C++ Core 与自研边界

当前采用 Modular Monolith + 独立计算进程 +
JSON/Manifest；不是微服务集群。

未来 C++20 核心只承接被 profiling
证实的高频、高性能、稳定几何能力，例如点云空间索引、几何算子、mesh
processing、坐标/变换基础库。Python 负责 AI 模型、流程编排、工具
Adapter；TypeScript 负责 Viewer 和交互。

禁止在算法和数据契约尚未稳定时提前开发大而全 C++ Core。任何 C++
模块都要有 Python bindings、golden fixtures、性能基准和跨平台测试。

------------------------------------------------------------------------

## 12. 许可、数据安全与算力治理

### 12.1 许可检查单位

每个 Adapter/数据集登记： - Code license。 - Model weights license。 -
Dataset license。 - Annotation license。 - Third-party dependency
licenses。 - Generated output restrictions。 - Commercial use /
redistribution / hosted service rights。 - Attribution / notice
obligations。

代码 Apache/MIT
不代表权重或训练数据也开放。非商业数据不能因模型权重开放而变成商业可用。

### 12.2 算力

当前个人开发环境以 RTX 4060 Laptop 8GB 为重要约束；GPU 任务串行。每个
Adapter 在启动前声明： - minimum/recommended VRAM。 - CPU
RAM、disk、OS、CUDA、driver。 - 输入分辨率/帧数限制。 - OOM fallback。 -
本地/云端运行选项。 - 预计成本和数据传输许可。

不得把 24--32GB GPU 的模型写成"本地 8GB
可运行"，除非实际验证了低显存配置。

------------------------------------------------------------------------

## 13. 项目管理与交接制度

### 13.1 单一事实来源

项目文档职责建议： - `CHARTER.md`：项目是什么、为什么做、边界。 -
`REFERENCE-BASELINE-v1.2.md`：现行权威长期基线。 -
本蓝图：待审批的总体架构/执行提案。 -
`ADR/`：架构决策、备选方案、后果和迁移。 -
`REQUIREMENTS/`：需求、验收条件、追踪矩阵。 -
`EXPERIMENTS/`：实验目的、输入、方法、结果、失败和结论。 -
`05-datasets/`：数据卡、许可、split、hash、Benchmark。 -
`schemas/`：Manifest、Run、Quality Report JSON Schema。 -
`09-dashboard/`：自动生成进度、Coverage、Quality Gate、决策和风险。 -
`reports/`：机器报告、视觉证据和人工审查。 -
`RUNBOOKS/`：新成员从零复现、运行、调试、发布。 -
`DECISIONS/`：待用户/项目负责人决定的事项。

文档必须有状态：DRAFT / PROPOSED / ACCEPTED / SUPERSEDED /
ARCHIVED。只有 ACCEPTED 文档可作为规范性约束。

### 13.2 需求追踪

每项需求必须有： - Requirement ID。 - Why / user value。 - Owner。 -
Priority。 - Acceptance criteria。 - Related experiment / ADR /
schema。 - Test ID。 - Evidence URI。 - Status。 - Dependencies /
blockers。

要求链：`Product Goal → Capability → Requirement → ADR → Implementation Task → Test → Evidence → Acceptance`。

### 13.3 每个实验的标准交付包

``` text
experiment/
  README.md                 # 目标、范围、当前状态、如何复现
  experiment.yaml           # 机器可读实验定义
  datasets/                 # 只存 manifest/split 引用，不复制原始大数据
  configs/                  # 冻结配置
  scripts/                  # 运行与评价入口
  schemas/                  # 输入输出契约
  runs/<run_id>/
    run-manifest.json
    metrics.json
    quality-report.json
    logs/
    artifacts/
    screenshots/
    review.json
  decisions/                # 通过/拒绝/替换路线的结论
```

### 13.4 新成员 60 分钟接手路径

1.  阅读 `CHARTER.md`：理解项目是什么和不是什么。
2.  阅读 `REFERENCE-BASELINE-v1.2.md`：理解长期能力与架构边界。
3.  阅读本蓝图（若被接受）：理解混合技术策略和阶段目标。
4.  打开 Dashboard：看当前进度、阻塞和各实验最新 accepted run。
5.  阅读目标实验 `README.md` 和最近 Quality Report。
6.  运行 Smoke：确认环境和数据。
7.  阅读对应 ADR 和 open decisions。
8.  按 Runbook 执行一个已冻结的小任务，产生自己的 Run ID。

### 13.5 项目周报模板

-   本周新增的 accepted evidence。
-   各实验 baseline/candidate 指标变化。
-   新增失败与根因。
-   数据/许可/算力阻塞。
-   ADR 决策和变更。
-   下周目标与依赖。
-   需要项目负责人决定的事项。
-   不允许只报代码行数、模型数量或百分比。

------------------------------------------------------------------------

## 14. 风险登记册

  --------------------------------------------------------------------------------------------------------------
  风险                 影响              预防/缓解                        触发条件
  -------------------- ----------------- -------------------------------- --------------------------------------
  方向漂移             极高              冻结目标/接口/验收，模型可替换   新技术要求改产品目标或推翻实验

  Benchmark 泄漏       极高              immutable splits、guard          train/dev 使用 held-out 信息
                                         bands、held-out 单次评分         

  视觉质量被指标掩盖   高                固定视角截图 + 人工 rubric       PSNR 好但视觉明显失败

  好看但不可编辑       高                editability/persistence gate     只产出渲染图或单体网格

  许可污染             极高              code/weights/data/output 分开    未审查的模型/数据进入产品
                                         Gate                             

  GPU OOM/成本失控     中高              VRAM profiling、串行、云端预算   超出本地资源预算

  原生表示丢失         高                native representation first      强制转 Mesh 导致信息损失

  Runtime 过早膨胀     高                先纵切片、非完整引擎             引入物理/世界状态/多用户早于核心场景

  Agent 不可靠         高                确定性 Runner + 测试 + 人工审批  Agent 可无约束修改资产/基线

  文档与代码脱节       高                Dashboard 从机器状态生成         手写进度与实际 run 不一致
  --------------------------------------------------------------------------------------------------------------


---

## 18. v0.2 架构修订：Explicit Scene & Runtime 优先

### 18.1 产品中心与双研发主线

当前阶段的核心产品能力明确为 **Explicit Scene & Runtime**：把来自不同 AI/CV/几何/DCC 管线的原生资产组织成显式场景，支持浏览、选择、空间编辑、保存/重载、质量展示和交互。

- **主线 A（产品优先）：** 在现有 Three.js/WebGL2 Viewer 上实现静态 GLB Scene Runtime v0.1。
- **主线 B（专业能力并行）：** R-001/R-002/R-003/C-001/G-001/H-001/D-001 按原实验身份、数据、许可、指标和验收推进。

Runtime 不等待 G-001 真 3D 角色，也不要求所有实验先完成。可信 GLB/PLY fixture 和已存在 Scene Package 足以启动 Runtime。

### 18.2 现有能力复用边界

当前已存在 Scene/Asset/Run/Quality Schema v1、Dataset Resolver/Integrity/License Gate、Scene Package Builder、Task Runner v0、Three.js/WebGL2 Viewer、PLY/GLB 加载、只读 Console 和 CI。新实现必须先盘点这些能力和接口；不另建第二套 Viewer、Resolver、Manifest 或质量数据库。

Viewer 当前是技术验证版：加载、浏览、图层显隐、来源/质量展示不等于通用对象编辑器。Scene Graph、稳定 Object Instance、选择、Transform 和 Save/Load 是增量缺口。

### 18.3 关键实体和身份模型

- **Asset ID**：资产本体身份，跨 Scene 可复用。
- **Object ID**：Scene 内实例身份；同一 Asset 多次实例化时 Object ID 不同。
- **Scene ID / Scene Version**：场景及其持久化版本。
- **Run ID**：产生/修改资产的运行记录。
- **Representation Type**：mesh、point_cloud、gaussian、nerf、rig、motion、image/video 等原生类型。

Scene Graph 负责 Object Instance、parent-child、局部 Transform、可见性和组件引用；Asset Registry 负责资产本体、文件、哈希、许可、来源和质量。不得把 Asset Registry 当作 Scene Graph。

### 18.4 Manifest 与 Runtime State

- Scene Manifest：可持久化场景结构、对象实例、层级、资产引用、Transform、相机/环境配置和 Provenance 引用。
- Runtime State：临时选择、hover、播放位置、输入状态、未保存的临时交互和运行态缓存。
- Save：把用户确认要持久化的编辑转换为新的 Scene Version；不覆盖源资产。
- Load：从 Scene Package 重建场景；未知/不支持字段按兼容策略处理，不静默丢弃关键数据。

### 18.5 ADR-0012 与新契约治理

ADR-0012 的 Schema v1 是已接受的封闭契约。v0.2 不直接改写 v1，也不把新字段塞进旧 Schema。

**ADR-0015（ACCEPTED，2026-12-21）：Scene Graph、Object Instance 与 Runtime Persistence** 已正式记录并获项目负责人批准。以下问题已由 ADR-0015 给出架构决策；具体 Schema 字段与实现细节由 RT-004 评审和验证：
- Scene Manifest v1 与 Runtime v0.1 如何兼容。
- 新 Scene Graph Schema 的版本号、迁移和读取策略。
- Asset ID / Object ID 的作用域和稳定性。
- Parent-child 关系、Transform convention、单位和坐标状态。
- Save/Load 的原子性、版本、回滚和向前/向后兼容。
- 原始资产不可变与派生资产/场景版本策略。
- Renderer Adapter 能力声明如何绑定表示类型。

该 ADR 未获批准前，只允许在隔离分支/fixture 中验证，不得改变已接受契约。

### 18.6 Runtime v0.1 的开发范围

**必须交付：**
1. 读取现有 Scene Package 和 GLB。
2. Scene Tree 显示层级和稳定 Object ID。
3. 独立选择对象并显示 Object ID、Asset ID、Transform、来源/许可/质量摘要。
4. Move / Rotate / Scale；局部/世界坐标语义明确。
5. 编辑后保存为新 Scene Version，不覆盖原始 GLB。
6. 重新加载后对象身份、层级、Transform、资产引用和 Provenance 一致。
7. Playwright E2E 覆盖 load → select → transform → save → reload。
8. 缺失资产、hash mismatch、无效 Manifest 和 unsupported 操作有可见错误。

**明确不进入 v0.1：** Gaussian 编辑、NeRF 编辑、完整材质节点编辑、物理模拟、多人协作、通用 Agent 自主修复、完整时间轴和大型 Studio。

### 18.7 Renderer Adapter 能力声明

每种表示独立声明：
- load / unload
- render / camera control
- select / pick
- transform
- edit attributes
- animate / playback
- persist / export
- performance telemetry

GLB/Mesh 是 v0.1 的编辑目标；PLY 可先只读；Gaussian/NeRF 使用原生 Renderer。能力未实现时返回明确 unsupported，不得让 UI 产生虚假成功状态。

### 18.8 坐标、单位和 Transform

Runtime 需要统一描述但不假设所有资产都具备米制尺度。遵守 ADR-0012 现有坐标契约；新 Scene Graph 版本应能表达 coordinate frame、unit system、unit scale to meters、scale status/source、transform convention。尺度状态至少区分 METRIC_VERIFIED / ARBITRARY / UNKNOWN。未验证的尺度不得显示为真实米制。

### 18.9 性能和硬件边界

- Runtime v0.1 先以现有 Three.js/WebGL2 路线为准；WebGPU 仅做 Spike，不成为 v0.1 阻塞。
- 浏览器测试记录冷加载、帧时间、FPS、内存、资产大小和设备信息。
- RTX 4060 Laptop 8GB 的 GPU 重型实验串行；Runtime 前端开发不应与 GPU 作业强绑定。
- C++20 Native Core 按 ADR-0005 继续 DEFERRED，除非两个以上真实工作流、稳定契约和 profiling 证据满足准入条件。

### 18.10 与现有阶段体系的关系

本节的 WP-0～WP-5 是新执行组织，不替代 P0–P5、G0–G6、历史执行 P0–P6 或 G-001 M1–M5。

- WP-0：工程治理与状态收口。
- WP-1：Runtime 需求、ADR、契约与测试设计。
- WP-2：Runtime v0.1 GLB 编辑闭环。
- WP-3：PLY/Gaussian/NeRF 多表示扩展。
- WP-4：动态世界和 G-001 真 3D Runtime。
- WP-5：受控 Agentic Build-Run-Check-Repair。

WP-2 与专业实验可并行；WP-3/4 依赖 WP-2 稳定的持久化边界；WP-5 依赖确定性 Runner、质量报告和回归保护。

### 18.11 软件工程开发 Gate

所有工作按：

`Goal → Requirement → ADR → Epic/Story/Task → Implementation → Test → Evidence → Human Acceptance → Release`

任务 READY 前满足 Definition of Ready；任务 DONE 前满足 Definition of Done。代码 CI、真实运行、GPU 实验、视觉验收和用户接受必须分开记录。

详细工作流见 `DEVELOPMENT-WORKFLOW-v1.0.md`；详细依赖和阶段计划见 `DELIVERY-ROADMAP-v1.0.md`。

### 18.12 v0.2 决策状态

| 决策 | 状态 | 说明 |
|---|---|---|
| Runtime v0.1 作为当前产品主线 | APPROVED BY PROJECT OWNER | 不阻塞专业实验并行；具体范围见 ADR-0015 / PD-009 |
| Asset ID / Object ID 分离 | ACCEPTED（ADR-0015） | 同一 Asset 可被多个独立 Object Instance 引用 |
| Scene Manifest / Runtime State 分离 | ACCEPTED（ADR-0015） | Scene Manifest v1 不变；Runtime Scene Document 独立版本化 |
| 新 Scene Graph Schema，不修改 v1 | ACCEPTED（ADR-0015） | Schema 实现与兼容测试属于 RT-004，尚未完成 |
| GLB 编辑、PLY 只读、多表示 Adapter | ACCEPTED（ADR-0015） | Gaussian/NeRF 保留原生表示；各 Renderer 能力需显式声明 |
| C++ Native Core 延后 | DEFERRED | 继续遵守 ADR-0005 |

### 18.13 开发启动条件

Runtime 首个实现任务进入 READY 前必须完成：
- Viewer、Scene Package、Manifest、现有 GLB/PLY 代码盘点。
- Scene Graph/Object Instance 数据模型草案。
- ADR-0015 已于 2026-12-21 获项目负责人批准；实现前仍须将 RT-002 设计交付同步到可审查分支，并完成 RT-004 Schema/fixtures review。
- Transform 坐标约定与 golden tests。
- 固定 GLB fixture、错误 fixture 和预期输出。
- Runtime v0.1 Acceptance Criteria 与 Playwright 测试计划。
- 资源估计和回滚策略。

在这些条件满足前，不启动大规模 UI 实现；满足后优先实现 Object ID 映射和选择，再实现 Transform 与持久化。


---

## 18.14 2026-12-23 执行策略修订：长期平台 + 垂直切片优先

项目负责人确认继续保持长期混合 3D 世界平台远景，同时将近期开发切换为垂直切片优先。该修订不推翻本蓝图的逻辑分层、A–E 能力版图、表示共存、模块化和可替换 Adapter 原则；它修订的是阶段排序和交付门槛。

- 每阶段同时交付：技术能力、模块和真实端到端场景。
- 总体架构、模块边界、数据流、接口契约和 ADR 应在实现前完成；模块实现后尽早集成，不把集成推迟到阶段末尾。
- RT-004 已于 2026-12-23 合并；RT-005 不再因契约依赖而阻塞，但只允许由 Vertical Slice 001 的明确需求驱动最小实现（RT-005 Lite）。
- RT-006～RT-009 不再自动按原序列全量启动；逐项按切片需求决定裁剪、合并、延后或启动。
- 未经真实场景集成、运行证据和人工验收的模块，只能标记模块完成，不得标记阶段交付完成。
- 唯一阶段执行入口为 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)。

本节优先级修订与第 18.10 节的 WP 逻辑阶段兼容：WP 仍是长期能力分组；近期具体执行顺序以交付路线图为准。
