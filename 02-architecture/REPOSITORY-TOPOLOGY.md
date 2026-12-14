# 仓库拓扑与职责

- `Vin535LFJ/Kynorbit`：唯一总控入口，维护注册表、路线、质量门槛和决策。
- `kynorbit-lab`：实验定义、基准、复现脚本和结果汇总；原始大数据不进 Git。当前提供初始化种子，远端仓库待创建。
- `kynorbit-recon`：静态实景重建；只有 R-001 结果支持拆分时再创建。
- `kynorbit-motion`：动态人物/对象/4D 重建。
- `kynorbit-forge`：从零程序化创造。
- `kynorbit-core`：仅在公共契约成熟后创建。
- `kynorbit-studio`：仅在预览和编辑需求稳定后创建。

## 创建顺序

1. `Vin535LFJ/Kynorbit`（已创建，默认分支 `master`）。
2. `kynorbit-lab`（P1；从 `templates/lab-repository/` 初始化）。
3. `kynorbit-recon`、`kynorbit-motion`、`kynorbit-forge` 按各自实验结果创建。
4. 最后评估 `kynorbit-core` 和 `kynorbit-studio`。

## 规则

- 不把所有子项目作为 Git Submodule 自动嵌套。
- 不复制整个专业仓库到总控仓库。
- 不在注册表中伪造尚不存在的 URL 或 Commit SHA。
- 不让总控仓库承载实验数据、模型权重或构建输出。
- 不因排期而提前创建没有经验证实现的专业仓库。
