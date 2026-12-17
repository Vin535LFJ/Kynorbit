# ADR-0005：长期技术分工与 C++ 原生核心启动条件

- 状态：ACCEPTED
- 日期：2026-12-17

## 决策

长期技术分工正式确认：

- **C++20**：原生三维计算核心（未来 `kynorbit-core` 等原生模块）。
- **Python**：AI / CV / 模型推理 / Agent / 工作流。
- **TypeScript**：Web UI / Three.js / Viewer / 交互体验。
- **Rust / Go**：保持开放，但当前不引入，不预设需求。

C++ 核心当前**不创建**。首个原生模块仍为 `kynorbit-core`，只有同时满足以下三条准入条件后才启动：

1. 至少两个独立真实管线需要同一套能力；
2. 数据类型、API 与坐标契约稳定，并有 golden tests；
3. 有可证明收益，包括性能/内存瓶颈、原生库集成或避免高成本复制、跨管线坐标/相机/变换语义统一。

满足条件后只先建最小 `kynorbit-core`（基础数学、坐标、单位、相机与变换类型），**不提前创建** `geometry`、`io`、`adapters`、`runtime`。当前继续使用 Python / NumPy / Open3D 完成实验。

## 原因

AI/CV 与实验编排依赖 Python 生态；浏览器体验依赖 TypeScript；C++ 只应用于真实复用且收益可证明的原生计算部分。避免因技术偏好提前引入原生代码和构建链。

## 后果

- 本轮不创建任何 C++ 目录、模块、仓库或依赖；"方向已认可"不等于"代码已实现"。
- `kynorbit-core` 启动前须按本 ADR 记录实际触发证据、模块边界与回退方式。
- 详细模块规划与实施细节保留在 [ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)，未确认细节仍属 Proposal。
- 不升级 `REFERENCE-BASELINE-v1.2.md` 至 v1.3。
