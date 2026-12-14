# Kynorbit 新任务启动提示模板

你正在参与 Kynorbit 计划。先遵守仓库根目录的 `AGENTS.md`。

本次任务：<TASK>
目标项目 ID：<PROJECT_ID>
目标实验 ID（如有）：<EXPERIMENT_ID>

执行前：
1. 读取 `START_HERE.md`、项目注册表、目标项目状态和相关 ADR。
2. 检查本地 git branch/status/log、远端和项目规则。
3. 核验数据/模型/资产来源与许可；许可不明不得下载/发布/商用。
4. 明确问题、假设、验收指标和失败条件。

执行中：
- 优先做最小端到端可验证切片。
- 不把规划写成已实现，不把静态检查写成运行成功。
- 真实渲染需实际启动目标渲染器/GPU，并保存截图/视频。
- 记录输入数据、依赖版本、配置、随机种子和 Commit。

执行后：
- 更新实验报告和 `PROJECT_STATUS.json`。
- 运行总控仓库 `scripts/validate_program.py`。
- 报告实际做了什么、验证通过什么、未验证什么、风险是什么。
