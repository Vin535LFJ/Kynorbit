# Kynorbit Program Status — 当前状态快照

> 本页只提供当前摘要，不再复制历史实验流水账。当前阶段与任务的权威定义分别见 [Delivery Roadmap](../00-program/DELIVERY-ROADMAP-v1.0.md) 和 [Active Backlog](../00-program/ACTIVE-BACKLOG.md)；历史实验数据、CI 和人工验收证据仍保留在各自 Registry / Report / HUMAN-ACCEPTANCE 中。

- **最后同步：** 2026-12-25
- **当前分支：** `master`
- **本次状态快照验证基准：** [`5316680`](https://github.com/Vin535LFJ/Kynorbit/commit/5316680f6b5d5d126f08bfff3469d0398eade57b)（PR #31 合并后的 master；GitHub CI [Run 51766295275](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51766295275) SUCCESS）；VS2-03 真实 package 运行代码基线为 [`3d39443`](https://github.com/Vin535LFJ/Kynorbit/commit/3d39443fde828dc7419c7849dfa60f326ea0aff1)（两个 SHA 用途不同，不混用）
- **当前阶段：** Stage 2 — Vertical Slice 001 实现
- **Stage 1 Gate：** PASS
- **Stage 2 Gate：** IN PROGRESS（尚未通过，仅剩 VS2-04 人工视觉验收）

## 当前交付状态

| 项目 | 状态 | 证据 / 下一步 |
|---|---|---|
| Runtime Scene builder | DONE | [PR #26](https://github.com/Vin535LFJ/Kynorbit/pull/26) 已合并 |
| Viewer Runtime Scene adapter | DONE | PR #26；含旧 Scene Manifest fallback |
| 合成浏览器 E2E | PASS | [CI Run 51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) |
| 真实 delivery_area package rebuild + browser E2E（VS2-03） | DONE | 2026-12-25 本机重建 + Chrome browser E2E 通过（代码基线 `3d39443`，0 console errors，5 个负向用例通过）；证据 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md) |
| VS2-04 审查包与 PLY/GLB 几何审计 | DONE（自动证据，非人工验收） | 20 张多视角/面板截图（Reference Grid 默认关闭，含 grid 关/开对照）、质量报告 Family 列截断修复、只读几何审计 JSON 与结论；见 [`review-packet/`](../viewer/evidence/vs001-runtime-scene/review-packet/README.md) 与 [`GEOMETRY-AUDIT.md`](../viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md) |
| 人工视觉验收（VS2-04） | WAITING_USER | 项目负责人分别审查 fused point cloud、GLB preview、+Z→+Y 坐标转换、尺度、质量报告与几何审计限制（审查入口：`cd viewer && npm run build && node server/serve.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime --dist-dir dist --port 4173`） |
| GitHub Pages 指挥台发布 | DEPLOYED | https://vin535lfj.github.io/Kynorbit/ 已上线（deploy [Run 51498832731](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51498832731)，HTTP 200 验证于 2026-12-24）；PR [#30](https://github.com/Vin535LFJ/Kynorbit/pull/30) 修复重试 artifact 冲突 |
| R-001 既有人工验收 | PARTIAL | 不因 Stage 1 Gate 或代码合并而升级 |

## 当前用户任务

以非商业研究用途打开 ETH3D `delivery_area` Scene Package，在 Viewer 中检查点云与派生 GLB 预览、对象层级、坐标/尺度、来源、资产哈希和 Quality Report。当前不包含语义对象编辑、通用编辑器或 Save/Load。

## 关键约束

- ETH3D：CC BY-NC-SA 4.0；当前授权仅限非商业研究，不含商业用途。
- GitHub CI 的 Chromium E2E 使用 synthetic fixture；不能替代真实 package E2E。真实 package E2E 已于 2026-12-25 在本机执行并通过（VS2-03 DONE），但自动运行不等于人工视觉验收。
- 真实数据和 package 位于用户工作站路径，远端代码合并不代表已在该机器验证；本机真实运行代码基线为 `3d39443`。
- 融合点云含 0.749% 离群点（fused AABB 74.27 × 51.95 × 7.21 m 源坐标 vs 网格 41.60 × 39.70 × 5.67 m），Viewer 取景按并集 AABB 使总览主体偏小；已列入人工验收限制（未修改 transform/scale）。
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
