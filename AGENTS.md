# Kynorbit Agent Instructions

这些规则适用于总控仓库中的所有 AI Agent、编码 Agent 和自动化任务。若子项目有更具体的 `AGENTS.md`，应同时遵守；冲突时先说明冲突，不得静默覆盖。

## 开始任务前

1. 阅读 `START_HERE.md`、`00-program/CHARTER.md`、`00-program/SCOPE.md`。
2. 读取 `03-projects/PROJECT-REGISTRY.json` 和相关项目状态 JSON。
3. 读取 `04-experiments/EXPERIMENT-REGISTRY.json`、相关实验说明和数据集登记（若涉及实验）。
4. 阅读相关 ADR、质量门槛和数据/许可策略。
5. 若进入专业仓库，检查当前分支、工作树、HEAD、远端和项目自己的 `AGENTS.md`。
6. 区分总控登记的远端状态与本机实际工作树状态。
7. 明确本次工作是研究、规划、实现、测试、视觉验收还是发布。

## 技术与架构原则

- 优先用最小实验回答具体问题；不因新术语或新模型出现就重写架构。
- 将 AI 图像/视频生成、传统图形渲染、程序化建模、摄影测量、LiDAR、NeRF、Gaussian Splatting、动态人体重建视为不同能力，不混为一个算法。
- 允许多种场景表示共存：Mesh、Point Cloud、Gaussian、SDF/Volume、Rigged Character、Motion、Video。
- 只有在两个以上独立用例证明稳定共性后，才提取共享 Core API。
- 不引入大型依赖、模型权重或数据集而不记录体量、来源、用途与许可。
- 未经用户明确授权，不进行付费购买、受限数据申请、公开发布或删除操作。

## 结果真实性

每次报告必须分别说明：
- 修改了什么；
- 实际执行了哪些命令；
- 哪些检查通过/失败/未运行；
- 是否真实启动了 GPU/渲染器；
- 是否检查了实际输出画面；
- 使用了什么数据、模型、资产和版本；
- 当前结果的限制和下一步。

禁止把以下状态混淆：静态检查通过 ≠ 运行成功；运行成功 ≠ GPU 渲染成功；GPU 渲染成功 ≠ 视觉验收通过；视觉好看 ≠ 几何准确；公开可下载 ≠ 许可允许商用。

## 修改总控信息

- 任何项目仓库新增、改名、归档或职责变更，都必须更新 `PROJECT-REGISTRY.json`、对应项目说明和关系图。
- 任何实验创建、停止、复现、验收，都必须更新 `EXPERIMENT-REGISTRY.json` 和实验报告。
- 数据集新增、版本变化或许可确认，都必须更新 `DATASET-REGISTRY.json`。
- 改变平台职责、表示边界、依赖关系或质量门槛，必须新增 ADR，不得仅修改架构图。
- 不要伪造 `last_verified_at`、Commit SHA、测试结果或下载校验值。

## 完成任务前

1. 运行 `python scripts/validate_program.py`。
2. 若改动项目或实验注册表，运行 `python scripts/generate_dashboard.py`。
3. 更新受影响的状态与文档。
4. 检查 diff，避免提交数据集、模型权重、个人数据、API Key、`.env`、缓存和大型二进制文件。
5. 最终答复明确列出真实验证、未验证部分和已知风险。
