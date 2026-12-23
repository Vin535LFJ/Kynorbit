# Kynorbit 长期阶段体系

本文件只定义长期 Program Roadmap（P0–P5）与 Engineering Gates（G0–G6）的概念边界。**当前阶段排序、执行范围和验收出口唯一以 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md) 为准；当前任务唯一以 [ACTIVE-BACKLOG.md](ACTIVE-BACKLOG.md) 为准。**

## Program Roadmap：P0–P5

| 阶段 | 定义 | 当前基线 |
|---|---|---|
| P0 | 总控初始化 | DONE |
| P1 | 实验基础设施 | DONE |
| P2 | R/H/D/C 专业能力验证，并包含 G-001 跨领域实验 | IN_PROGRESS；按当前切片价值和许可/资源门槛选择性推进 |
| P3 | 专业项目拆分 | DEFERRED；稳定边界和拆分收益得到证明后才启动 |
| P4 | 公共底座提取 | DEFERRED；至少两个真实工作流复用稳定接口后才启动 |
| P5 | Studio 工作台 | DEFERRED；存在真实工作流且表示/编辑契约成熟后再启动 |

## Engineering Gates：G0–G6

| Gate | 能力方向 | 退出证据 |
|---|---|---|
| G0 | 传统静态重建 | 独立模式报告、点云/网格分别评价、可复现运行和人工验收 |
| G1 | 3D Gaussian Splatting | 数据划分隔离、导出、新视角质量和性能证据 |
| G2 | AI 几何恢复 | 模型/权重许可、资源、相机/坐标/尺度对齐和对照评价 |
| G3 | 最小端到端产品切片 | Runner、Scene/Asset、Viewer、Quality Report 和真实场景闭环 |
| G4 | 程序化创造 | 可运行、可编辑、可复现的环境与人工验收 |
| G5 | 动态人物 | 姿态/动作恢复、Rig/Retargeting 和时间一致性证据 |
| G6 | 智能交互 | 明确任务中的状态、动作、模拟/预测、反馈和评价闭环 |

P 编号表达长期项目演进；G 编号表达能力验证关卡。G-001 自身仍用 M1–M5；实验 ID 与 A–E 能力域分开。两套体系均不能替代当前 Delivery Roadmap 的垂直切片阶段 Gate。
