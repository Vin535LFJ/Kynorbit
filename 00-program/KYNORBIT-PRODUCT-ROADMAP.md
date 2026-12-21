# Kynorbit 产品路线图与阶段目标

- **版本：** 1.0
- **日期：** 2026-12-21
- **状态：** 面向新成员的产品路线解释；P0–P5 定义以仓库既有路线图为准。

## 1. 产品北极星

让用户能够从多模态输入创建或重建三维资产，将不同原生表示组织成显式场景，浏览、编辑、保存、验证并最终交付。

## 2. 长期能力 A–E

| 能力 | 产品结果 | 当前重点 |
|---|---|---|
| A Create | 创建参数化/程序化/生成式对象与场景 | C-001 任务与 Pilot 恢复；G-001 跨领域场景创建；接入对象编辑 Runtime |
| B Reconstruct | 从真实观测恢复几何、外观与空间 | R-001 基线收口，R-002/R-003 有条件验证；G-001 涉及单目场景恢复 |
| C Dynamic Human | 真实人体/角色/姿态/Rig/Motion | H-001 人体动作恢复与 Retargeting；先通过 annotation/video/SMPL 许可门禁 |
| D AI Visual Generation | 生成/编辑图像、视频、材质与视觉内容 | G-001 将生成式视觉输入作为跨领域来源之一；保持来源可追溯、能力可插拔 |
| E Experience | 浏览、编辑、动画、交互和交付 | 当前产品主线：Explicit Scene & Runtime；G-001 目标包含可编辑、可玩场景 |

## 3. 产品阶段 P0–P5（保留原编号）

> 以下为当前入口中的阶段状态摘要。详细定义和退出条件请以 [ROADMAP.md](ROADMAP.md) 为准；不要将 WP 编号当作 P 阶段替代品。

| 阶段 | 目标 | 当前基线状态 |
|---|---|---|
| P0 | 总控初始化 | DONE |
| P1 | 实验基础设施 | DONE |
| P2 | 验证 R/H/D/C 原始四个最小实验，并纳入 G-001 跨领域补充实验 | IN_PROGRESS |
| P3 | 专业项目拆分 | DEFERRED |
| P4 | 公共底座提取 | DEFERRED |
| P5 | Studio | DEFERRED |

P 阶段是产品/项目阶段；G0–G6 是工程 Gate；WP-0–WP-5 是当前交付组织方式；RT-001–RT-009 是 Runtime 任务切片；G-001 M1–M5 是单独实验里程碑。G-001 是 A/B/D/E 跨领域实验，不是 C · Dynamic Human 的人体专项；C 的人体实验对应 H-001。不同编号体系不能互相替代。

## 4. 当前产品主线：Explicit Scene & Runtime

当前 Viewer 已能查看 Scene Package 与 GLB/PLY 资产，但它还不是完整对象级 Runtime。产品演进目标：

1. Scene Graph：对象实例、父子关系、稳定 Object ID。
2. GLB 映射：同一 Asset 可有多个独立 Object Instance。
3. Scene Tree：选择、聚焦、高亮和层级浏览。
4. Transform：Move / Rotate / Scale，local/world 语义一致。
5. Persistence：Save/Load、新 Scene Version、原子写入与版本检查。
6. E2E：load → select → transform → save → reload。
7. 多表示：按 Renderer capability 逐步接入 PLY/Gaussian/NeRF。
8. Dynamic World：Rig、Motion、时间轴和动态状态。

## 5. 用户可见的里程碑

| 里程碑 | 用户可以做什么 | 退出证据 |
|---|---|---|
| Runtime v0.1 Alpha | 打开 GLB Scene、看到对象树并独立选择对象 | 稳定 Object ID、Scene Tree、Playwright |
| Runtime v0.1 Editing | 对对象 Move/Rotate/Scale | Transform golden tests、浏览器交互 |
| Runtime v0.1 Persistence | 保存并重新加载场景 | round-trip、原始资产 hash 不变 |
| Multi-Representation | 在同一场景查看不同原生表示 | capability matrix、真实 fixture、性能报告 |
| Dynamic World | 浏览与驱动动态角色/对象 | Rig/Motion/时间一致性和人工验收 |
| Agentic Workflow | 通过受限 Agent 工作流构建、检查和修复 | 可复现执行、失败分类、回滚与审计 |

## 6. 产品验收指标

先建立基线，再冻结阈值。核心指标包括：
- Scene/Asset Load Success 与失败分类。
- Object Identity Stability。
- Edit Task Success。
- Transform Correctness。
- Save/Load Round-trip Correctness。
- Provenance / License Completeness。
- Representation Support Coverage。
- Interaction Latency、FPS、frame time、冷加载时间。
- RAM/VRAM、Scene Package 大小。
- 视觉/几何/动态质量与人工验收状态。

## 7. 不做的产品承诺

- 不把现有只读 Viewer 宣称为已完成 Runtime。
- 不把 2D Canvas Compositor 宣称为真实 3D Runtime。
- 不承诺 Gaussian/NeRF 具备 Mesh 同等编辑能力。
- 不承诺研究数据、权重或输出可商业使用。
- 不在 P3/P4/P5 的准入条件满足前提前拆分仓库、抽取公共 Core 或建设完整 Studio。
