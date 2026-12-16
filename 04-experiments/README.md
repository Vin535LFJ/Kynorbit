# 实验管理

每个实验必须在启动前明确：研究问题、假设、最小数据子集、许可状态、环境、基线、指标、输出、失败条件和停止条件。

实验代码初期可留在 `kynorbit-lab` 对应目录；当它形成独立算法包或服务，再迁移/拆分到专业仓库。迁移应保留 Git 历史或记录源 Commit 和迁移映射。

实验状态：`PLANNED`、`DATA_REVIEW`、`READY`、`RUNNING`、`BLOCKED`、`COMPLETED`、`REJECTED`、`ARCHIVED`。

“完成”不意味着达到目标；实验报告必须给出结论、负结果与局限。

## 基准与规划

- Benchmark Suite 规划 v0.1（Proposal，未生效）：[BENCHMARK-SUITE-PLAN-v0.1.md](BENCHMARK-SUITE-PLAN-v0.1.md)
