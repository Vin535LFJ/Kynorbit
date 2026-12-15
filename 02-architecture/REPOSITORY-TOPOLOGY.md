# 仓库拓扑与职责

- `Vin535LFJ/Kynorbit`：唯一总控入口，维护注册表、路线、质量门槛和决策。
- `kynorbit-lab/`：当前作为总控仓库中的完整、自包含项目目录，负责实验定义、基准、复现脚本和结果汇总；用户准备好时再推送为独立 `kynorbit-lab` 仓库。
- `kynorbit-recon`：静态实景重建；只有 R-001 结果支持拆分时再创建。
- `kynorbit-motion`：动态人物/对象/4D 重建。
- `kynorbit-forge`：从零程序化创造。
- `kynorbit-core`：仅在公共契约成熟后创建。
- `kynorbit-studio`：仅在预览和编辑需求稳定后创建。

## 创建顺序

1. `Vin535LFJ/Kynorbit`（已创建，默认分支 `master`）。
2. `kynorbit-lab/`（当前目录已建立；独立远端由用户稍后创建并推送）。
3. `kynorbit-recon`、`kynorbit-motion`、`kynorbit-forge` 按各自实验结果创建。
4. 最后评估 `kynorbit-core` 和 `kynorbit-studio`。

## 规则

- 不把所有子项目作为 Git Submodule 自动嵌套。
- 只有在证据支持时才拆分专业仓库，不为排期制造空仓库。
- 不在注册表中伪造尚不存在的 URL 或 Commit SHA。
- 不让总控仓库承载实验数据、模型权重或构建输出。
- 专业仓库拆分后，必须把真实 URL、默认分支和初始 Commit 回填总控注册表。
