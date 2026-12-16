# START HERE — Kynorbit

## 项目定位

Kynorbit 是 AI 原生的三维数字世界创造、真实世界重建、场景组织与交互体验平台。

**Create · Reconstruct · Organize · Experience**

权威研发基线：[REFERENCE-BASELINE-v1.2.md](00-program/REFERENCE-BASELINE-v1.2.md)

## 仓库与工作约定

- GitHub：<https://github.com/Vin535LFJ/Kynorbit>
- 默认分支：master。
- 本仓库负责总控、愿景、路线图、注册表、实验定义、质量门槛和 AI 工作规范。
- 保持 monorepo；除非真实实验复用和职责边界证明有拆分收益，不要创建新仓库。
- 当前环境若只能访问远端，明确报告远端状态，不得声称检查过用户电脑。

## 长期能力 A–E

- A · Create：从自然语言、参考图和参数创造可编辑三维资产/场景。
- B · Reconstruct：从多视角图像、视频、LiDAR 和点云恢复空间。
- C · Dynamic Human：恢复人体、骨骼、动作并驱动角色。
- D · AI Visual Generation：图像、视频、材质、修复和视觉内容生成。
- E · Experience：渲染、浏览、编辑和交互。

实验 ID 与能力域分开：D-001 是 KITTI-360 动态道路重建；G-001 是单视频/参考图到可编辑可玩场景。

## Program Roadmap

- P0 总控初始化：DONE。
- P1 实验基础设施：DONE。
- P2 R/H/D/C 能力验证，增加 G-001 跨领域补充实验：IN_PROGRESS。
- P3 专业项目拆分：DEFERRED。
- P4 公共底座提取：DEFERRED。
- P5 Studio：DEFERRED。

Engineering Gates G0–G6 见 [ROADMAP.md](00-program/ROADMAP.md)，不能替代 P0–P5。

## 当前执行顺序

1. G0 / R-001：用户视觉验收、Independent SfM → Dense、Mesh 单独检查、Runner 修复和证据同步。
2. G1 / R-003：使用同一 COLMAP 模型中的相机和稀疏点云训练 Splatfacto；测试视角必须与训练视角分离。
3. G2 / R-002：核验 VGGT-Omega 权重和非商业研究许可；先做 4–6 张图的本机 Smoke Test。
4. G-001：目前视频和参考图已获取，Depth Anything V2 Small 首轮相对深度探针已完成；下一步是分割、平面、相机 FOV 和尺度锚点。
5. G3：R-001 或 R-003 有稳定资产后，建设最小 Runner、Scene Manifest、Asset Registry、Viewer 和 Quality Report；不必等 R-002。
6. G4 / C-001：AI 程序化环境。
7. D-001：保留 KITTI-360 短序列动态道路重建验证。
8. G5 / H-001：人物 Pose、SMPL 类恢复、Rig Retargeting。
9. G6：针对具体任务接入物理模拟、学习型 World Model 或 VLA。

资源有限时，不同时让多个高负载实验占用 GPU。

## R-001 当前状态

- CPU COLMAP Sparse：44/44 图像注册，15,820 稀疏点。
- Known-Pose Dense 1200px / 2400px 已运行并有 ETH3D 官方点云评价。
- 2400px F1@1cm = 0.459391；F1@5cm = 0.820659。
- 官方 Dense 评价针对 fused point cloud，不是 Poisson Mesh。
- 用户视觉验收尚未完成；Independent SfM → Dense 尚未验证。
- 不重复覆盖已完成的 Known-Pose Dense 结果。

详细证据：[R-001 ACCEPTANCE](04-experiments/R-001-ETH3D/ACCEPTANCE.md) 与 [LOCAL-DENSE-RESULTS](04-experiments/R-001-ETH3D/LOCAL-DENSE-RESULTS.md)。

## G-001 当前状态

- 输入视频：15.04 秒、1280×720、24 FPS、固定机位。
- 参考资产：客厅干净背景板、猫三视图。
- 视频、参考图、抽帧、SHA-256 和 M1 深度探针已入仓。
- Depth Anything V2 Small 输出相对逆深度，不是米制深度。
- 当前待做：实例分割、平面拟合、FOV/内参和尺度锚点、静态对象分件、动态猫、代码原生 Runtime。
- **源视角渲染一致性是硬验收门槛**，必须同机位、同时间、同分辨率对照，并由用户最终验收。
- 单目固定机位没有视差；未知背面只能推测/补全，必须标注，不能冒充测量级几何。

入口：[G-001 README](04-experiments/G-001-VIDEO-GAME-SCENE/README.md)、[ACCEPTANCE](04-experiments/G-001-VIDEO-GAME-SCENE/ACCEPTANCE.md)、[RENDER-FIDELITY-PROTOCOL](04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-PROTOCOL.md)。

## 研发纪律

- 每个实验预先写出问题、基线、资源、指标、阈值、退出条件和失败条件。
- 代码许可、权重许可、数据许可、输出和 API 条款分别核验。
- Adapter 声明实际输入/输出、坐标、版本、资源、许可和已验证质量。
- Runtime PASS 不等于 Quality PASS；人工验收由用户决定。
- 不因架构图而提前创建全部软件包，不因热门模型而改变长期愿景。
