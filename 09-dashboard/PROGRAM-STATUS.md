# Kynorbit Program Status — 当前状态快照

> 本页只提供当前摘要，不再复制历史实验流水账。当前阶段与任务的权威定义分别见 [Delivery Roadmap](../00-program/DELIVERY-ROADMAP-v1.0.md) 和 [Active Backlog](../00-program/ACTIVE-BACKLOG.md)；历史实验数据、CI 和人工验收证据仍保留在各自 Registry / Report / HUMAN-ACCEPTANCE 中。

- **最后同步：** 2026-12-24
- **当前分支：** `master`
- **本次状态快照验证基准：** [`10e0d33`](https://github.com/Vin535LFJ/Kynorbit/commit/10e0d3347414300ea76d91943ab0e19f15b67fd8)（PR #30 合并后的 master；后续提交以 GitHub 实时分支为准）
- **当前阶段：** Stage 2 — Vertical Slice 001 实现
- **Stage 1 Gate：** PASS
- **Stage 2 Gate：** IN PROGRESS（尚未通过）

## 当前交付状态

| 项目 | 状态 | 证据 / 下一步 |
|---|---|---|
| Runtime Scene builder | DONE | [PR #26](https://github.com/Vin535LFJ/Kynorbit/pull/26) 已合并 |
| Viewer Runtime Scene adapter | DONE | PR #26；含旧 Scene Manifest fallback |
| 合成浏览器 E2E | PASS | [CI Run 51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) |
| 真实 delivery_area package rebuild + browser E2E | WAITING_USER | 在用户工作站执行 [VS001 §11](../00-program/VERTICAL-SLICE-001.md) 指令 |
| 人工视觉验收 | WAITING_USER | 分别审查 fused point cloud、GLB preview、坐标/尺度与质量报告 |
| GitHub Pages 指挥台发布 | DEPLOYED | https://vin535lfj.github.io/Kynorbit/ 已上线（deploy [Run 51498832731](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51498832731)，HTTP 200 验证于 2026-12-24）；PR [#30](https://github.com/Vin535LFJ/Kynorbit/pull/30) 修复重试 artifact 冲突 |
| R-001 既有人工验收 | PARTIAL | 不因 Stage 1 Gate 或代码合并而升级 |

## 当前用户任务

以非商业研究用途打开 ETH3D `delivery_area` Scene Package，在 Viewer 中检查点云与派生 GLB 预览、对象层级、坐标/尺度、来源、资产哈希和 Quality Report。当前不包含语义对象编辑、通用编辑器或 Save/Load。

## 关键约束

- ETH3D：CC BY-NC-SA 4.0；当前授权仅限非商业研究，不含商业用途。
- GitHub CI 的 Chromium E2E 使用 synthetic fixture；不能替代用户工作站真实 package E2E。
- 真实数据和 package 位于用户工作站路径，远端代码合并不代表已在该机器验证。
- R-001 点云 / Mesh 的既有人工结论仍为 PARTIAL。

## 继续阅读

- [可视化项目指挥台](../docs/index.html)
- [分阶段路线图](../00-program/DELIVERY-ROADMAP-v1.0.md)
- [当前任务 Backlog](../00-program/ACTIVE-BACKLOG.md)
- [VS001 场景与验收定义](../00-program/VERTICAL-SLICE-001.md)
- [VS1-04 能力盘点](../00-program/VS1-04-CAPABILITY-INVENTORY.md)
- [人工验收状态](HUMAN-ACCEPTANCE.json)


## GitHub Pages 发布状态

用户已将 Settings → Pages → Source 设为 GitHub Actions。首次部署 run 51322862736 失败有两个原因：首次尝试时 Pages 尚未启用，返回 404；启用后对同一 run 重试时，又因默认 artifact 名 `github-pages` 与首次上传的产物同名冲突（`Multiple artifacts named "github-pages"`）。PR #30（`10e0d33`）把 upload action 的 `name` 与 deploy action 的 `artifact_name` 统一设为 `github-pages-<run_id>-<run_attempt>`，重试不再冲突。部署 run [51498832731](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51498832731) 全部步骤成功；`https://vin535lfj.github.io/Kynorbit/` 与 `/data/project-dashboard.json` 均返回 HTTP 200，且内容与 `10e0d33` 提交一致。
