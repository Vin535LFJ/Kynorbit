# 项目状态更新协议

## 单一事实来源

- 总控层：`03-projects/PROJECT-REGISTRY.json` 管项目映射；`03-projects/PROJECT-STATUS.json` 管总控仓库自身状态。
- 子项目：各自仓库根目录的 `PROJECT_STATUS.json` 是该项目状态的权威记录。
- 实验：实验目录中的 README/REPORT/ACCEPTANCE 与注册表共同构成状态证据。
- 数据：`05-datasets/DATASET-REGISTRY.json` 管数据来源、版本、许可、校验值和下载状态。

## 何时更新

- 新仓库创建/改名/归档。
- 分支、主要 Commit、当前阶段变化。
- 验证成功或失败。
- 新数据集/模型/依赖引入。
- 验收通过、拒绝或阻塞。
- 实验启动、停止、复现和路线决策。

## 自动同步设计

第一阶段先使用显式手动更新和 PR 审核；状态字段稳定后，再为专业仓库增加 GitHub Actions，向总控仓库发送 `repository_dispatch` 事件或提交状态更新 PR。不要直接让机器人无审查地覆盖总控注册表。

GitHub 远端同步不能感知未提交的本地文件。因此每次 Agent 在本地工作时仍必须执行 git 状态检查。
