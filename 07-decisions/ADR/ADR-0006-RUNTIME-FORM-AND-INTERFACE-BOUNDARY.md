# ADR-0006：第一阶段运行形态与跨语言接口边界

- 状态：ACCEPTED
- 日期：2026-12-17

## 决策

第一阶段采用 **Modular Monolith + 独立计算进程 + 文件 / JSON Manifest**：

- 单仓库逻辑模块化，不拆微服务；
- COLMAP、Blender、Open3D、PyTorch 推理、ETH3D evaluator 等以独立 CLI / Worker 进程运行；
- 运行状态以 JSON 注册表 + 文件系统（Run 目录 / Manifest）为准；
- 暂不引入数据库、消息队列、gRPC、微服务、分布式调度。

跨语言接口优先级：

1. 默认：CLI + 版本化 JSON Manifest + 文件产物；大文件只传路径与 SHA-256，不通过管道/网络传输。
2. Python ↔ C++ 高频调用：仅在 profiling 证明进程启动/序列化/拷贝开销显著时使用 pybind11。
3. 跨进程/跨机器服务化：仅在出现真实多用户、远程 GPU 执行或跨机器分发需求时另行 ADR 引入 gRPC/Protobuf。

## 原因

单机单用户阶段优先可审计、可重跑、语言无关的文件契约，避免为"未来可能服务化"提前引入运维和分布式复杂度。

## 后果

- 同一时间只运行一个高负载 GPU 任务；未来 Runner 可用运行锁/队列文件避免并发冲突。
- 数据、缓存和运行产物放在 Git 工作树之外；凭证/API Key 不写入仓库。
- 服务化触发条件见架构提案 §6.2；触发前不引入相关依赖。
- 详细接口与模块矩阵保留在 [ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)，未确认细节仍属 Proposal。
