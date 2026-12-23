# Kynorbit Program Status — 当前状态快照

> 本页只提供当前摘要，不再复制历史实验流水账。当前阶段与任务的权威定义分别见 [Delivery Roadmap](../00-program/DELIVERY-ROADMAP-v1.0.md) 和 [Active Backlog](../00-program/ACTIVE-BACKLOG.md)；历史实验数据、CI 和人工验收证据仍保留在各自 Registry / Report / HUMAN-ACCEPTANCE 中。

- **最后同步：** 2026-12-23
- **当前分支：** `master`
- **本次状态快照验证基准：** [`d1e734b`](https://github.com/Vin535LFJ/Kynorbit/commit/d1e734bbfd9c8d9dd53d12bfc70e590c33698976)（PR #29 合并后的 master；后续提交以 GitHub 实时分支为准）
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
| GitHub Pages 指挥台发布 | FIX_PENDING_DEPLOYMENT | PR [#30](https://github.com/Vin535LFJ/Kynorbit/pull/30) 修复 artifact 重试冲突；成功部署与 HTTP 检查前不标记上线 |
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

用户已将 Settings → Pages → Source 设为 GitHub Actions。上一轮重试失败是因为 upload action 的输入名应为 `name`，而 deploy action 使用 `artifact_name`；二者不能混用。PR #30 已按各自 action 的正式输入修正，并用 `run_id` + `run_attempt` 生成唯一 artifact 名。待合并后由 master push 触发实际部署，再检查公开 URL。
