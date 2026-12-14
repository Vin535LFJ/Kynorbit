# 参考架构（非强制实现设计）

## 架构目标

允许多个专业管线独立演进，同时让总控系统知道它们使用什么输入、输出什么表示、怎样运行和怎样验收。

## 逻辑层

1. **Program Control Plane**：项目/实验/数据注册、决策、状态、AI 规则。
2. **AI Orchestration**：任务理解、路线选择、代码生成、工具调用、视觉反馈和报告。
3. **Specialized Pipelines**：Forge、Recon、Motion 等各自独立的算法与模型管线。
4. **Representation & Interchange**：保留各管线原生格式；共享坐标、相机、时间戳、对象身份和元数据约定。
5. **Rendering / Runtime Adapters**：按表示选择 Mesh Renderer、Point Renderer、Gaussian Renderer、Video Player 等。
6. **Studio / Review**：比较视角、标注问题、检查指标和验收。

## 重要架构决策

- `kynorbit-core` 暂缓。不要预先设计一个吞并所有数据格式的万能场景对象。
- 专业管线可以使用不同语言和依赖，避免建立一套强制统一的 Python/JS/C++ 技术栈。
- 总控仓库只保存注册表、接口说明、实验报告和小型元数据，不保存大型数据、模型权重或生成缓存。
- 跨仓库依赖必须是显式的：仓库 URL、版本/Commit、接口版本和验证用例。
- UI 先服务于实验可视化与验收，不先做完整编辑器。

## 最小互操作元数据

每个场景产物至少记录：`artifact_id`、`representation_type`、`coordinate_system`、`units`、`source_dataset_id`、`source_asset_ids`、`producer_tool`、`producer_version`、`config_hash`、`code_commit`、`created_at`、`license_status`、`quality_report`。
