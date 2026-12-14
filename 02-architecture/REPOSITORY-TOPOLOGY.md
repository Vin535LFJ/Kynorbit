# 仓库拓扑与职责

## Hub-and-spoke

- `Vin535LFJ/Kynorbit`：唯一总控入口，维护注册表和计划。
- `kynorbit-lab`：实验定义、基准、复现脚本和结果汇总；原始大数据不进 Git。
- `kynorbit-recon`：静态实景重建专业实现。
- `kynorbit-motion`：动态人物/对象/4D 重建专业实现。
- `kynorbit-forge`：从零程序化创造专业实现。
- `kynorbit-core`：仅在公共契约成熟后创建。
- `kynorbit-studio`：仅在预览和编辑需求稳定后创建。

## 仓库创建顺序

1. `Vin535LFJ/Kynorbit`（现在）。
2. `kynorbit-lab`（当 R-001 环境和实验脚手架需要独立代码时）。
3. 根据实验开始情况创建 `kynorbit-recon`、`kynorbit-motion`、`kynorbit-forge`，不要求同时创建。
4. 最后评估 `kynorbit-core` 和 `kynorbit-studio`。

## 不采用的默认方式

- 不把所有子项目作为 Git Submodule 自动嵌套进总控仓库。
- 不复制整个专业仓库到总控仓库。
- 不在注册表中伪造尚不存在的 URL 或 Commit SHA。
- 不让总控仓库直接承载实验数据、模型权重或工程构建输出。
