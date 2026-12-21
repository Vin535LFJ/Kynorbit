# Kynorbit 风险登记册

- **版本：** 1.0
- **日期：** 2026-12-21
- **维护方式：** 每次架构/阶段评审更新状态、责任人、缓解动作和证据；未验证风险不能标为关闭。

| ID | 风险 | 影响 | 预警/证据 | 缓解策略 | 当前状态 |
|---|---|---|---|---|---|
| RK-01 | 项目文档多入口、状态过时 | 新成员误判方向/进度，重复劳动 | README/START_HERE 与历史快照不一致 | 统一入口；状态文件标时间和 HEAD；每次 PR 同步索引 | OPEN |
| RK-02 | 设计批准未同步到 ADR | 实现与批准方案漂移 | DEC-025/026 口头/会话批准但仓库仍 PROPOSED | 已通过 ADR-0015 ACCEPTED、Open Decisions RESOLVED、Traceability/Backlog 同步关闭该风险；RT-002 设计同步风险单独跟踪 | CLOSED（2026-12-21） |
| RK-03 | 把只读 Viewer 当作完整 Runtime | 错误估算产品成熟度 | 无 Object ID、Selection、Transform、Save/Load | 对外明确 Viewer/Runtime 边界；逐个 RT Gate 验收 | OPEN |
| RK-04 | Asset ID 与 Object ID 混用 | 多实例、层级、编辑和持久化出错 | 一个 Asset 对应多个场景实例 | 独立身份模型、唯一性和 round-trip tests | MITIGATING |
| RK-05 | 坐标/矩阵/四元数约定跨库不一致 | 物体错位、旋转错误、重载漂移 | Three.js/glTF/Runtime 序列化边界 | 显式适配、Transform golden tests、坐标 fixtures | MITIGATING |
| RK-06 | Manifest v1 被新 Runtime 字段污染 | 破坏旧数据与兼容性 | 在封闭 Schema v1 增加字段 | 独立 Runtime Scene Document 版本化；旧 v1 回归 | MITIGATING |
| RK-07 | 多表示被强制 Mesh 化 | 丢失原生特征/性能/质量 | Gaussian/NeRF 被错误转换 | Renderer Adapter + capability matrix；unsupported 明确报错 | OPEN |
| RK-08 | CI 成功被误读为真实质量/人工接受 | 交付质量虚高 | 无真实 GPU/视觉验收证据却标 ACCEPTED | 分层状态与证据纪律 | OPEN |
| RK-09 | 数据/权重/输出许可混淆 | 法律与商业风险 | 只检查源码许可证 | code/weights/dataset/annotation/output/use/redistribution 分开审核 | OPEN |
| RK-10 | held-out 泄漏或重复使用 | Benchmark 失真 | 调参使用 held-out、旧结果重复计入 | split hash、冻结配置、消耗记录和审计 | OPEN |
| RK-11 | GPU 资源争用/显存不足 | 实验失败、环境不稳定 | 多个重任务并发或超过 8GB | 单机 GPU 队列串行；先 Smoke/Small；记录峰值显存 | OPEN |
| RK-12 | 过早抽取 C++ Core/拆仓库/建设 Studio | 复杂度和维护成本上升 | 缺少真实复用与 profiling | 遵守 ADR-0005 和 P0–P5 Gate | CONTROLLED |
| RK-13 | 生成内容冒充真实观测 | 纹理/几何真实性受损 | 无 provenance 的补全/生成表面 | 遵守 ADR-0014；observed/inferred/generated 分层 | OPEN |
| RK-14 | Agent 并发修改冲突或未经批准改变权威状态 | 数据损坏、决策漂移 | 多 Agent 同改状态文件/直接写 master | 文件所有权、分支隔离、PR review、用户批准门 | OPEN |

## 风险评审最低要求

- 每个高风险变更必须列出受影响的契约、数据、许可和回滚方案。
- 风险状态变化必须引用测试、PR、运行或人工验收证据。
- `CONTROLLED` 不代表风险消失，只表示有明确的准入限制。
- 风险登记册不是缺陷追踪系统；可执行任务仍进入现有 Backlog/Tracker。
