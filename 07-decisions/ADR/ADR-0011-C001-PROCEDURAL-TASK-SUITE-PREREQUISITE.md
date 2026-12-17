# ADR-0011：C-001 Procedural Task Suite 前置条件与首轮 Pilot

- 状态：ACCEPTED
- 日期：2026-12-17

## 决策

C-001 正式实验启动前必须先建立版本化的 **C-001 Procedural Task Suite**，保留五个任务：

- T01：室内房间。
- T02：小型街区。
- T03：地形与自然。
- T04：参数化道具编辑。
- T05：组合场景与相机交付。

第一轮 Pilot 确认为 **T01 + T04 + T05**，形成"创建 → 编辑 → 组合与交付"的完整工作链；T02/T03 留到后续扩展。

正式启动前必须具备：

- 明确任务规格（输入 brief、可判定约束、输出格式、超时/资源预算）；
- 自动检查规则与通过条件；
- 视觉验收 rubric；
- 固定输入与随机种子；
- 版本号、文件哈希与输出格式；
- 必要的外部资产许可记录（默认无外部场景资产）。

本轮仍**不创建** `DS-C001-PROCEDURAL-TASKS` 的 Dataset Registry 条目；待任务集规格正式确定并进入实验准备阶段后再登记。

## 原因

没有版本化任务规格、自动检查和 rubric，C-001 会退化为"AI 随便生成一个场景再凭感觉判断"，不同 Commit / AI 结果无法比较。

## 后果

- 本轮不运行 C-001、不创建任务集文件、不登记数据集条目。
- 任务集规格与 rubric 的详细设计保留在 [BENCHMARK-SUITE-PLAN-v0.1.md](../../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md) §2.5 与 [C-001 README](../../04-experiments/C-001-PROCEDURAL-ENVIRONMENT/README.md)。
