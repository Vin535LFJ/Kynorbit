# ADR-0013：统一本地控制台——阶段一只读显示台与阶段二写操作边界（PROPOSED）

- 状态：PROPOSED（阶段一已实现，等待追认；阶段二未实现，等待批准）
- 日期：2026-12-18
- 相关：ADR-0006（运行形态与接口边界）、ADR-0012（Manifest 契约）、[HUMAN-ACCEPTANCE-PACKET.html](../../HUMAN-ACCEPTANCE-PACKET.html)、[review3d/README.md](../../review3d/README.md)、[console/README.md](../../console/README.md)

## 背景

验收与状态信息目前分散在多个入口：`HUMAN-ACCEPTANCE-PACKET.html`（验收材料与打分）、`review3d/`（3D 交互评审）、`viewer/`（Scene Package Viewer）、`00-program/EXECUTION-TRACKER-v0.3.md` 与 `09-dashboard/PROJECT-OVERVIEW.md`（自动生成看板）、以及多份 JSON 注册表。用户提出把这些合成一个“前端控制与显示台”，并配统一后台管理。

风险在于：如果“后台管理”直接写状态、触发脚本或跑 GPU 作业，会绕开仓库现有的证据门槛、人工验收纪律（AI 不得自动 PASS）和可追溯性（Git 提交即审计）。

## 决策

### 1. 阶段一：统一只读控制台（已实现，请求追认）

- 新增 `console/`：`server.mjs`（Node 标准库，仅监听 `127.0.0.1`，静态文件只读 + `GET /api/state` 聚合）+ `index.html` / `app.js` / `style.css`（hash 路由单页）。
- 页面：总览、人工验收（内嵌既有验收包）、3D 评审（内嵌 `review3d/index.html`）、任务进度、基准覆盖、实验、数据集、后台管理（只读）。
- **状态真源不变**：控制台只读 `EXECUTION-PROGRESS.json`、`HUMAN-ACCEPTANCE.json`、`BENCHMARK-COVERAGE.json`、`EXPERIMENT-REGISTRY.json`、`DATASET-REGISTRY.json`、`GPU-JOB-STATUS.json` 等既有文件，不新增状态库、不复制页面内容。
- 安全边界：拒绝 `.` 开头目录（`.git` 等）与路径穿越；非 `GET/HEAD` 一律 `405`；不提供任何写接口。
- 既有页面入口保留，控制台作为统一入口；`viewer/` 职责与安全模型不变，不强行内嵌。

### 2. 阶段二：后台管理写操作（未实现，待批准）

只有用户明确批准并补充测试后才实施，且满足：

- **验收决定录入**：仅从验收包“决定摘要”的结构化结果写入 `09-dashboard/HUMAN-ACCEPTANCE.json`，记录操作者/时间/原文审计；写前展示 git diff，写后运行 `validate_program.py`；不自动 `git commit/push`；`human_acceptance` 仍只能由用户给出。
- **白名单脚本执行**：只允许 `validate_program.py`、`generate_dashboard.py`、`update_progress.py`、`review3d/check.mjs`、`console/check.mjs` 等只读/生成类脚本；无 shell 拼接、超时、日志落盘。
- **不提供**：GPU/重型作业启动、任意命令执行、绕过 Git 的状态修改；实验/任务状态仍优先走 PR 与证据更新。
- 新增外部服务、数据库、鉴权体系或远程部署不在本 ADR 范围，需另立 ADR。

### 3. 平台职责

控制台属于本地研发/验收工具，不是 `kynorbit-studio`（仍 DEFERRED），不改变 A–E 能力边界、不触发 C++ Core、不拆分仓库。

## 后果

- 正面：一个入口看到进度、验收、3D 证据与注册表；只读设计零风险；数据刷新即反映仓库 JSON；不引入构建链与新依赖。
- 负面/限制：验收包与 3D 评审暂以 iframe 内嵌（后续可再迁移为原生视图）；无写操作时验收结论仍需人工发回并更新 JSON；`viewer/` 未内嵌。
- 验证：`console/check.mjs` 真实浏览器 + API 断言 16/16（含 `#/c001edit` 编辑验证页），截图在 `console/evidence/`；`validate_program.py` 与既有测试保持通过。

## 待确认

1. 是否追认阶段一只读控制台（`console/`）。
2. 阶段二是否要做：A) 验收决定录入；B) 白名单脚本执行；C) 都暂不做（保持只读）。
