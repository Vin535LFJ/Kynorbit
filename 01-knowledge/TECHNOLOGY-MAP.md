# Kynorbit 技术地图

Kynorbit 的长期能力为 A–E。实验 ID、项目目录名称与能力域分开管理。

## A. Create — 程序化与 AI 三维创造

- 几何：Mesh、曲线/曲面、B-rep/CAD、隐式面/SDF、体素。
- 规则：参数化、语法/规则系统、图/拓扑约束、空间布局、随机种子。
- 外观：程序纹理、UV、PBR、材质层、微表面、污渍和老化。
- 场景：道路、建筑、室内、地形、植被、道具、角色、动画、灯光和相机。
- AI 闭环：自然语言理解 → 建模计划 → 代码/节点生成 → 运行 → 截图 → 视觉评价 → 修改。
- 候选工具：Sculta（需审查 GPL-3.0）、Blender Python/bpy、Three.js、第三方 AI 3D Generation。

## B. Reconstruct — 静态实景重建

- 输入：多视角图片/视频帧、相机标定、LiDAR、深度图和点云。
- 相机/位姿：标定、SfM、SLAM、Bundle Adjustment、位姿图优化。
- 几何：MVS、点云融合、去噪、配准、表面重建、纹理映射。
- 神经表示：NeRF、3D Gaussian Splatting。
- AI 几何：VGGT / VGGT-Omega 等候选模型。
- 评价：相机轨迹、点云距离、Accuracy、Completeness、F1、表面误差和新视角质量。

## C. Dynamic Human — 人物与人体动态恢复

- 人体检测/分割/跟踪、2D/3D Pose、SMPL 类人体参数。
- 时序跟踪、关节旋转、Skeleton、Rig、Skinning。
- 动作迁移、接触、脚滑、时序平滑和角色驱动。
- 输出：Rigged Character、Motion Clip、动态人体表示。

## D. AI Visual Generation — AI 图像与视频生成

- 图像生成、编辑、视频生成、视频到视频、超分和修复。
- 扩散模型、Flow Matching、自回归/Transformer 是模型路线，不是三维表示。
- 用途：概念图、背景、材质、纹理、风格参考和生成式视频输入。
- 生成像素/视频不自动等于可编辑 Mesh 或几何真值。

## E. Experience — 渲染、浏览与交互

- 实时：Rasterization、GPU Pipeline、Shader、LOD、可见性和资源加载。
- 浏览器：Three.js + WebGL 2 起步，WebGPU 专项验证。
- 神经渲染：NeRF / 3DGS 各自使用适配 Renderer。
- 离线：Blender Eevee / Cycles、色彩管理和视频输出。
- 体验：相机、对象选择、编辑、漫游、动态角色和交互。

## 跨领域实验

G-001：单视频/参考图 → 场景解析 → 可编辑资产 → 代码原生可玩场景。映射 A、B、D、E；严格检查源视角的渲染一致性，并单独验证可编辑和可玩性。

D-001 是 KITTI-360 动态道路重建实验；D-001 中的 D 不代表 D 能力域。

## 技术选择规则

- 需要准确、可编辑表面：优先评估 Mesh/CAD。
- 需要照片场景新视角：评估 SfM/MVS、NeRF、3DGS。
- 需要测量级几何：保留 LiDAR/深度/扫描真值，不只看视觉。
- 需要角色替换和动画：保留 Rig、人体参数和 Motion。
- 需要漂亮短片但不要求可编辑空间：AI 视频生成可以直接作为路径。
- 需要从单目生成内容恢复可玩场景：使用深度/分割/资产重建混合路线，明确未知几何和视角依赖部分。
- 混合项目允许多种表示并存，通过明确的坐标、时间和资产关联互通。
