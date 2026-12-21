# Kynorbit 能力矩阵（A–E）

- **版本：** 1.0
- **日期：** 2026-12-21
- **说明：** 本表用于新成员理解领域边界和现有证据；UNKNOWN/NEEDS VERIFICATION 表示不能从当前已知证据下结论。

## 1. 能力与输入输出

| 能力 | 核心问题 | 输入 | 典型输出 | 主要技术路线 | 代表实验/项目 |
|---|---|---|---|---|---|
| A · Create | 如何创建结构明确、可编辑的对象/场景？ | 文本、参数、草图、参考图 | 参数化模型、Mesh、材质、Scene | 程序化建模、参数模型、生成式工具、DCC | C-001 / G-001 |
| B · Reconstruct | 如何从真实观测恢复空间与外观？ | 多视角图像、视频、RGB-D、LiDAR | 相机、点云、Mesh、Gaussian、NeRF | SfM/MVS、学习型几何、融合、神经场景表示 | R-001/R-002/R-003 / G-001（跨领域） |
| C · Dynamic Human | 如何恢复和驱动人物？ | 人体图像/视频、多视角采集 | Body/Face 参数、Rig、Pose、Motion | 参数人体模型、关键点/跟踪、拟合、Rig/Retarget | H-001 |
| D · AI Visual Generation | 如何生成或编辑视觉内容？ | 文本、图像、视频、材质参考 | 图像、视频、纹理、修复结果 | 生成模型、条件编辑、超分/修复 | G-001 涉及视觉生成输入；D 能力专属实验仍需按需注册 |
| E · Experience | 如何把资产组织成可用、可交互的世界？ | Scene/Asset Package、Runtime Scene | Viewer、Runtime、编辑、动画、交付 | Three.js/WebGL2、Renderer Adapter、Scene Graph | Viewer、PD-009/RT-001–009 |

## 2. 证据状态（截至已知 2026-12-21 快照）

| 能力 | 已有证据 | 当前判断 | 主要缺口 |
|---|---|---|---|
| A Create | C-001 v0.1.1 技术重生成/审计相关 PR CI 通过；历史 v0.1.0 Pilot 人工结论 REJECTED | PARTIAL；技术 CI 不等于视觉验收 | 新输出需独立人工复评，任务集与生成器继续收口 |
| B Reconstruct | R-001 多场景传统 SfM/MVS 结果；R-003 受控 3DGS baseline | PARTIAL | R-001 Mesh/视觉门槛未全过；R-003 新 Dev run；R-002 权重许可审查 |
| C Dynamic Human | H-001 有规划；尚无已验收的人体恢复/驱动实验结果 | PLANNED / BLOCKED_LICENSE 前置待核验 | H-001 的 annotation/video/SMPL 权利分别审核后，才可开展受控实验 |
| D AI Visual Generation | 作为长期能力已定义 | NEEDS VERIFICATION | 需要具体注册实验、数据/许可和质量指标，不能仅凭愿景标记实现 |
| E Experience | Three.js Viewer、Scene Package、Manifest、Runner、RT-001 盘点 | IMPLEMENTED（只读 Viewer）/ Runtime IN PROGRESS | 对象级 Scene Graph、Transform、Save/Load、E2E 尚未完成 |

## 3. 跨能力平台能力

| 横切能力 | 目的 | 当前判断 |
|---|---|---|
| Dataset / Split / Benchmark | 数据来源、许可、划分与评价可追溯 | 已有 Registry/Resolver/Integrity 基础；完整性按数据包分别核验 |
| Run / Pipeline | 可复现执行、日志、失败状态和资源记录 | Runner v0 已建立，具体 workflow 覆盖逐项核验 |
| Asset / Scene | 原生资产和显式场景组织 | Scene Package 已有；Runtime Scene 扩展正在推进 |
| Provenance / License | 追溯资产来源、权利与用途 | 治理框架已建立，具体资产必须单独审查 |
| Quality / Acceptance | 自动指标与人工验收分离 | Quality Report / Human Acceptance 已建立；各实验状态不等同 |
| CI / E2E | 自动验证契约、代码与浏览器行为 | 已有 CI；本地浏览器/真实 GPU 项需单独运行 |

## 4. 能力成熟度的使用规则

- `PLANNED`：仅有计划。
- `PROPOSED`：有设计但未正式批准。
- `IMPLEMENTED`：代码存在，不代表验证通过。
- `CI_VERIFIED`：指定 CI 检查通过，不代表真实数据或视觉质量。
- `RUNTIME_VALIDATED`：指定环境/数据真实运行成功。
- `PARTIAL`：部分出口条件满足，仍有明确缺口。
- `ACCEPTED`：授权验收者明确接受。
- `UNKNOWN / NEEDS VERIFICATION`：证据不足，不推测。

同一能力可以在不同子能力上有不同成熟度；禁止用一个总体标签掩盖差异。
