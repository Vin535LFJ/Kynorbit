# console — Kynorbit 统一本地控制台（只读显示台 · 阶段一）

把原先分散的多个页面（人工验收包 `HUMAN-ACCEPTANCE-PACKET.html`、3D 交互评审 `review3d/`、Markdown 看板、各 JSON 注册表）收进**一个单页控制台**：左侧导航切页，右侧显示内容；数据由本地只读后端 `GET /api/state` 实时聚合仓库 JSON。

> 定位：**本地、只读、零依赖构建**（纯 Node stdlib + 原生 ES module）。不是产品 Studio，不替代 `viewer/`，不写任何仓库状态，不启动 GPU/重型作业。

## 启动

```bash
# 仓库根目录；需要 Node 22+（仓库已有 v22.23.4）
node console/server.mjs            # 默认 http://127.0.0.1:8140/console/index.html
node console/server.mjs --port 9000
```

- 依赖：仅 Node 标准库；`3D 评审` 页面内嵌 `review3d/index.html`，需要 `viewer/node_modules/three`（`cd viewer && npm ci`）与本地生成的 `review3d/assets/`（见 `review3d/README.md`）。
- 只监听 `127.0.0.1`；静态服务拒绝 `.` 开头的目录（`.git`、`.workbuddy-ai` 等）与路径穿越；非 `GET/HEAD` 一律返回 `405`。

## 页面（hash 路由）

| 路由 | 页面 | 内容 | 数据来源 |
|---|---|---|---|
| `#/overview` | 总览 | 任务完成 21/37、待你决定 5 项、分阶段进度、实验状态、五档覆盖、GPU 作业 | `EXECUTION-PROGRESS.json`、`HUMAN-ACCEPTANCE.json`、`BENCHMARK-COVERAGE.json`、`EXPERIMENT-REGISTRY.json`、`GPU-JOB-STATUS.json` |
| `#/acceptance` | 人工验收 | 内嵌 `HUMAN-ACCEPTANCE-PACKET.html`（R-001 / C-001 / ADR-0012 / G-001 验收材料与打分） | 静态页面 |
| `#/review3d` | 3D 评审 | 内嵌 `review3d/index.html`（旋转查看激光真值 / 重建点云 / Poisson Mesh / C-001 场景包） | `review3d/assets/`（本地生成） |
| `#/c001edit` | C-001 编辑验证 | 内嵌 `c001-edit/index.html`（点选单个对象 → 只改它 → 导出编辑状态 → 重新加载并校验 object_id 与修改保持；可编辑性返工证据） | `04-experiments/C-001-.../pilot-runs/C001-T0*/assets/*.glb` |
| `#/tasks` | 任务进度 | 37 项任务表，支持关键词 / 阶段 / 状态筛选 | `EXECUTION-PROGRESS.json` |
| `#/benchmark` | 基准覆盖 | 五档状态汇总与逐条 entry | `BENCHMARK-COVERAGE.json` |
| `#/experiments` | 实验 | 7 个实验的状态、下一步门槛、验收文件 | `EXPERIMENT-REGISTRY.json` |
| `#/datasets` | 数据集 | 4 个数据集的许可、获取状态、说明 | `DATASET-REGISTRY.json` |
| `#/admin` | 后台管理 | 运行环境 / Git 状态 / 数据源与修改时间 / 资产就绪 / 写操作边界（阶段二） | `GET /api/state` 元数据 |

## API（只读）

- `GET /api/health` → `{ ok: true, mode: "READ_ONLY" }`
- `GET /api/state` → 聚合 JSON：`repo`（branch / commit / dirty）、`assets`、`sources`（每个源文件路径 / 大小 / mtime / 解析状态）、`data`（progress / acceptance / coverage / experiments / datasets / project_status / gpu_jobs / environment）。
- 其它方法（POST/PUT/PATCH/DELETE）→ `405 METHOD_NOT_ALLOWED`。

## 验证（真实浏览器 + API）

```bash
node console/check.mjs            # 需要 review3d/assets 已生成
```

`check.mjs` 用本机 Chrome/Edge（`viewer/node_modules/playwright-core`，headless）实际打开 9 个路由并断言 16 项（API 聚合、POST 405、总览 22/37、任务筛选、基准/实验/数据集行数、后台只读提示、验收包 / 3D 评审 / C-001 编辑验证 iframe 加载），截图写入 `console/evidence/`（`01-overview.png` … `09-c001-edit.png`）与 `check-result.json`。

最近一次结果：16/16 通过，0 console error / 0 page error / 0 failed request。

## 架构与边界（阶段一 vs 阶段二）

- **阶段一（已实现）**：统一外壳 + 只读聚合 API + 内嵌现有验收包与 3D 评审页。人工验收包里的打分/决定摘要仍然只生成文本，不会写仓库。
- **阶段二（未实现，待用户确认，见 ADR-0013 PROPOSED）**：真正的“后台管理”写操作，候选能力与保护：
  1. **验收决定录入**：把验收包“决定摘要”写入 `09-dashboard/HUMAN-ACCEPTANCE.json` 并重新生成看板；写前展示 git diff，写后跑 `validate_program.py`；记录操作者/时间/原文审计；不自动 commit/push。
  2. **白名单脚本执行**：`validate_program.py`、`generate_dashboard.py`、`update_progress.py`、`review3d/check.mjs` 等；无 shell 拼接、超时、日志落盘。
  3. **实验/任务状态编辑**：只通过带证据路径的结构化表单，状态机校验，禁止伪造时间戳；更推荐仍走 PR。
  4. **不放进控制台**：GPU/重型作业启动（保持命令行 Runner 串行执行，控制台只展示状态）。
- 任何写操作落地前都需要一条 ADR 从 PROPOSED 转 ACCEPTED，并配套后端测试。

## 与现有页面的关系

- `HUMAN-ACCEPTANCE-PACKET.html` 与 `review3d/index.html` **保留原入口**（可直接打开，也可被控制台内嵌）；控制台是统一入口，不复制它们的内容。
- `c001-edit/index.html`（C-001 编辑验证页）同样保留独立入口并可被控制台内嵌；浏览器校验见 `c001-edit/check.mjs` 与 `c001-edit/evidence/`。
- `viewer/` 是产品纵切片的 Scene Package Viewer（TypeScript + Vite 构建，有自己的 `server/serve.mjs` 与 package root 安全模型），暂未内嵌进控制台；后台管理页给出路径说明。
- 看板 Markdown（`00-program/EXECUTION-TRACKER-v0.3.md`、`09-dashboard/PROJECT-OVERVIEW.md`）仍由脚本生成并随仓库提交；控制台读取的是它们背后的同一份 JSON，不另造状态。
