# Kynorbit AI / 开发者交接协议 v0.1

- **状态：PROPOSED**
- **日期：2026-12-21**
- **目的：** 让新 AI Agent、开发者或研究人员能在不误读历史状态、不重复实验、不破坏许可与基线的情况下继续工作。

## 1. 接手顺序（建议 60 分钟）

1. 阅读根目录 README，确认当前分支、PR 和项目状态日期。
2. 阅读 `00-program/REFERENCE-BASELINE-v1.2.md`，理解权威目标和硬约束。
3. 阅读 `00-program/REQUIREMENT-TRACEABILITY-v0.1.md`，理解需求与既有任务映射（PROPOSED，需核实）。
4. 阅读 `00-program/IMPLEMENTATION-BACKLOG`、最新 EXECUTION PLAN/TRACKER 和 Dashboard；以最新分支文件为准。
5. 阅读相关 ADR，尤其是数据、许可、评估、Manifest、坐标、真实像素等硬约束。
6. 阅读实验 README、Run Manifest、Quality Report 和最新证据，不从 README 的历史快照推断当前状态。
7. 查看 Dataset Registry 与 split manifest；不得在许可未确认前下载或运行。
8. 运行快速静态验证和对应单元测试；先确认环境，不自动启动 GPU 重型实验。

## 2. 任何任务开始前必须回答

- 任务属于 A/B/C/D/E 哪个能力？是否跨域？
- 对应现有 Requirement ID、Task ID、Experiment ID 是什么？
- 目标结果是新功能、修复、实验、文档还是验收？
- 当前 HEAD/branch/PR 是什么？工作树是否干净？
- 现有实现、测试、证据和 known limitations 在哪里？
- 是否触及用户待决定事项、许可 Gate、held-out 数据或已消耗测试集？
- 需要多少磁盘、RAM、VRAM、时间？GPU 队列是否空闲？
- 成功/失败/部分成功如何定义？退出条件是什么？

若问题已有 Task/Experiment，不得创建重复 ID；先扩展现有任务或提出变更。

## 3. 执行规则

- 先读后改：读取相关文件和代码上下文，不凭摘要猜测当前实现。
- 小步修改：先做最小垂直切片，保留现有接口与历史结果。
- 证据先行：修改后执行相关测试，保存命令、commit、日志和报告。
- 失败透明：记录失败、限制和环境差异，不伪造通过。
- 资源纪律：GPU 重型任务串行；显存不足先做 smoke/降分辨率/缩小子集，不默认升级硬件。
- 数据纪律：不得擅自下载新数据、消耗 held-out 或扩大用户素材授权范围。
- 许可纪律：代码、权重、数据、输出和依赖分开审查。
- 变更纪律：不直接改写 v1.2/ADR/人工验收记录；必要时提出 ADR/变更提案。
- 不合并未经用户批准的 PR，不将 Draft 自动转 Ready。

## 4. 完成任务必须交付

1. 目标与需求 ID。
2. 修改文件清单与关键设计说明。
3. 代码 commit / 分支 / PR。
4. 测试命令和结果（包括未运行的测试）。
5. 真实运行环境与资源使用。
6. 输出资产、Manifest、Quality Report、hash 和证据路径。
7. 已知限制、风险和后续工作。
8. 对应需求/任务状态建议；人工验收仍由用户决定。

## 5. 交接摘要模板

```markdown
## Handoff
- Date:
- Repository / Branch / HEAD:
- PR:
- Capability / Requirement / Task / Experiment:
- Goal:
- Current verified state:
- Changes:
- Tests run:
- Tests not run:
- Evidence:
- Dataset / License / Split:
- Resource use:
- Known limitations:
- Decisions required from user:
- Recommended next action:
```

## 6. 状态真实性

- DONE 只代表该 Task 自身 Exit Criteria 通过。
- PARTIAL 必须列出未满足项。
- BLOCKED 与 BLOCKED_LICENSE 必须写明解除条件。
- WAITING_USER 不得由 Agent 自动决定。
- Human Acceptance 只能来自明确的人类决定。
- 不能用 CI PASS 代替 GPU 真实运行；不能用自动视觉指标代替人工视觉验收。
