# 参考架构（逻辑职责边界，非强制一次性实现）

> 语言选型、C++ 核心模块边界、跨语言接口与运行形态的 v0.1 提案见 [ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)（Proposal，未生效；不覆盖本文件）。

## 架构目标

允许 A–E 多个专业能力独立演进，同时让 Kynorbit 能记录每条管线使用什么输入、输出何种原生表示、如何运行、怎样验收，并将不同资产组织到可浏览、可编辑、可交互的场景中。

六层是逻辑职责，不代表六个独立程序、六个软件包或六个仓库。

## L0 · User Interface / AI Agent

- 接收自然语言、图片、视频和传感器数据。
- 理解目标、参考与约束。
- 生成任务配置、建模脚本或工具参数。
- 根据运行结果、预览和 QA 反馈提出修改。
- 第一版采用人类主导、AI 辅助；不要求自主长期规划。

## L1 · Task / Pipeline Runner v0

当前名称为 Task / Pipeline Runner v0，不提前称为完整 World Orchestrator。

第一版只负责：
1. 读取任务配置。
2. 输入数据预检。
3. 调用已经选定的专业工具。
4. 记录运行状态、命令、环境、版本、参数和日志。
5. 检查输出文件和基础结构。
6. 保存 Run Manifest 并汇总 Quality Report。

暂不开发分布式 GPU 调度、复杂动态任务图和自主算法选择。多条管线稳定后，再按真实需求升级。

## L2 · Professional Pipelines

- A：程序化创造（Sculta 候选、Blender、Three.js、AI 3D Generation）。
- B：静态重建（COLMAP、MVS、VGGT、3DGS、NeRF）。
- C：动态人物（Pose、SMPL 类、Rig、Motion）。
- D：AI 视觉生成（图像、视频、纹理和修复）。
- E：实时 Viewer 和交互运行时。
- D-001：KITTI-360 动态道路场景实验。
- G-001：单视频/参考图到可编辑可玩场景的跨领域实验。

不同管线保留自己的输入、输出、依赖和质量指标。

## L3 · Scene & Asset Management

当前先建设 Scene Manifest 和 Asset Registry：
- Scene / Asset ID。
- 原生表示类型与 URI。
- 坐标、相机和变换契约。
- 来源数据、来源资产、生产工具、版本和 Commit。
- 配置哈希、时间和许可状态。
- 质量报告和人工验收状态。

不建设完整 Runtime World State / Simulation State 数据库。

## L4 · Adapters / Renderers / Simulation

按需求建立实际适配器：
- COLMAP / MVS / VGGT。
- Splatfacto / Gaussian。
- Blender / Sculta。
- Three.js。
- Mesh / Point Cloud / Gaussian / NeRF / Rig-Motion Renderers。
- 后期 Physics Adapter。

Adapter 需要声明输入、输出、坐标、资源要求、版本、许可证和质量证据。不能强迫所有工具输出 Mesh。

## L5 · Viewer / Experience / Delivery

先做最小 Viewer：
- 加载 Mesh、Point Cloud、Gaussian 等原生资产。
- 场景浏览、相机控制和对象选择。
- 表示切换和元数据查看。
- 显示 Quality Report、来源和许可。
- 保存场景/视图配置。

最小 Viewer 不等于完整 Studio。编辑器、协作和复杂运行时属于后续阶段。

## Scene Manifest 与动态状态分层

| 对象 | 职责 | 时机 |
|---|---|---|
| Scene Manifest | 场景相机、资产、坐标、来源、质量 | 当前 |
| Asset Registry | 资产 ID、原生格式、版本、许可和关联 | 当前 |
| Entity Registry | 对象 ID、类别、静态关系 | 有需求时 |
| Runtime World State | 当前对象状态、动态变换和事件 | 交互阶段 |
| Simulation State | 速度、碰撞、物理参数和模拟历史 | 更后期 |

## 坐标交换契约

Kynorbit 内部建议采用 Right-handed、+Y Up、meter、column vector、column-major、Quaternion XYZW。每个 Scene 必须明确 origin 和 frame_id。

相机必须记录模型、图像尺寸、内参、畸变、像素坐标约定、姿态方向和 frame_id。T_cw 明确表示 World-to-Camera，T_wc 表示 Camera-to-World，二者互为逆变换；不使用含糊 pose 字段。COLMAP 与 OpenCV 的主点像素中心有半像素约定差异，Adapter 必须显式处理。

这些是 Kynorbit 的交换约定；各工具原生坐标不同，Adapter 必须执行显式变换并用测试验证左右手、Up Axis、尺度、旋转、平移和像素中心约定。

## 渲染分层

- 第一版浏览器基线：Three.js + WebGL 2。
- WebGPU：专项验证，逐步采用；保留 WebGL 2 路径。
- Gaussian：专用 Renderer，不作为普通 Mesh。
- Point Cloud：点渲染和 LOD。
- Mesh：标准 Mesh Renderer。
- NeRF：专用推理/新视角渲染。
- Rig/Motion：骨骼动画 Renderer。
- 离线高质量渲染：Blender Eevee / Cycles。
- 原生桌面后端：有明确需要后再评估 wgpu；Vulkan/DX12/Metal 是候选底层，不提前开发通用 Engine。

Three.js WebGPURenderer 与旧 ShaderMaterial / EffectComposer 体系存在兼容差异；迁移前必须做实际 shader、材质和后处理测试。

## 仓库原则

- 保持 monorepo；不预建 kynorbit-core / kynorbit-studio。
- 至少两个专业实验真实复用某接口后，才提取公共底座。
- 专业管线边界、依赖和独立测试稳定且拆分有维护收益后，才推进 P3。
- UI 首先服务实验展示和验收，不做完整编辑器。
