# Kynorbit Program Status — 当前状态快照

> 本页只提供当前摘要，不再复制历史实验流水账。当前阶段与任务的权威定义分别见 [Delivery Roadmap](../00-program/DELIVERY-ROADMAP-v1.0.md) 和 [Active Backlog](../00-program/ACTIVE-BACKLOG.md)；历史实验数据、CI 和人工验收证据仍保留在各自 Registry / Report / HUMAN-ACCEPTANCE 中。

- **最后同步：** 2026-12-27
- **当前工作分支：** `fix/vs001-viewer-review-controls`（PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41)，OPEN、mergeable clean；最近已完成验证的提交为 [`86b604f`](https://github.com/Vin535LFJ/Kynorbit/commit/86b604f79eddf318e4fceb36a36dbd9afbfdc144)，CI [Run 52114171012](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52114171012) SUCCESS，随后的安全复现、无脚本门户与状态同步提交由下一次 PR CI 覆盖；等待项目负责人复验，未合并）
- **本次状态快照验证基准：** [`29b633d`](https://github.com/Vin535LFJ/Kynorbit/commit/29b633d0583e6bffc4b30d332cb5f86a2ce58c22)（PR #40 合并后的 master；GitHub CI [Run 52105165072](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52105165072) SUCCESS）；VS2-03 真实 package 运行代码基线为 [`3d39443`](https://github.com/Vin535LFJ/Kynorbit/commit/3d39443fde828dc7419c7849dfa60f326ea0aff1)（两个 SHA 用途不同，不混用）
- **当前阶段：** Stage 2 — Vertical Slice 001 实现（IN_PROGRESS）
- **Stage 1 Gate：** PASS
- **Stage 2 Gate：** **NOT_PASSED**（VS2-04 人工验收已记录为 PARTIAL；Issue #27 保持 OPEN）

## 当前交付状态

| 项目 | 状态 | 证据 / 下一步 |
|---|---|---|
| Runtime Scene builder | DONE | [PR #26](https://github.com/Vin535LFJ/Kynorbit/pull/26) 已合并 |
| Viewer Runtime Scene adapter | DONE | PR #26；含旧 Scene Manifest fallback |
| 合成浏览器 E2E | PASS | [CI Run 51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) |
| 真实 delivery_area package rebuild + browser E2E（VS2-03） | DONE | 2026-12-25 本机重建 + Chrome browser E2E 通过（代码基线 `3d39443`，0 console errors，5 个负向用例通过）；证据 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md) |
| VS2-04 审查包与 PLY/GLB 几何审计 | DONE（自动证据，非人工验收） | 20 张多视角/面板截图（Reference Grid 默认关闭，含 grid 关/开对照）、质量报告 Family 列截断修复、只读几何审计 JSON 与结论；见 [`review-packet/`](../viewer/evidence/vs001-runtime-scene/review-packet/README.md) 与 [`GEOMETRY-AUDIT.md`](../viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md) |
| Viewer 轴与图层显示候选（PR #41） | 自动验证 PASS；等待负责人复验，未合并 | 最近已验证提交 `86b604f` 的 CI Run 52114171012 SUCCESS；相机联动 XYZ 三态轴（toward / in-plane / away）；逐层透明度、颜色与独立 Reset；合成包、5 个负向包、真实包 E2E 与双层同时样式/独立 Reset PASS，0 unexpected console errors；受跟踪证据见 [`candidate-review/`](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md)，含标准机位命令、第 4/5 项历史证据入口和负责人回复模板；本机 4175/4173 均为同一构建；不改变包文件、几何、transform、可见性或计数。此候选不自动升级人工验收 |
| 人工视觉验收（VS2-04） | PARTIAL（2026-12-27 记录） | 项目负责人确认：第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL（缺 XYZ 轴方向指示与图层透明度/颜色控制；fused 0.749% 离群点与局部覆盖限制；原始 Poisson 非水密且不原生渲染；GLB 为 79,999 三角简化预览；审查链路可用但不足以宣布整体通过）。R-001 维持既有 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27 保持 OPEN。权威记录：[`HUMAN-ACCEPTANCE.json`](HUMAN-ACCEPTANCE.json) |
| GitHub Pages 指挥台发布 | DEPLOYED | https://vin535lfj.github.io/Kynorbit/ 已上线（deploy [Run 52105165019](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52105165019)，attempt 2，master `29b633d`；HTTP 200 与线上 `site-build.json` 验证于 2026-12-27）；PR [#30](https://github.com/Vin535LFJ/Kynorbit/pull/30) 修复重试 artifact 冲突 |
| R-001 既有人工验收 | PARTIAL | 不因 Stage 1 Gate 或代码合并而升级 |

## 当前用户任务

以非商业研究用途打开 ETH3D `delivery_area` Scene Package，在 Viewer 中检查点云与派生 GLB 预览、对象层级、坐标/尺度、来源、资产哈希和 Quality Report。当前不包含语义对象编辑、通用编辑器或 Save/Load。

## 关键约束

- ETH3D：CC BY-NC-SA 4.0；当前授权仅限非商业研究，不含商业用途。
- GitHub CI 的 Chromium E2E 使用 synthetic fixture；不能替代真实 package E2E。真实 package E2E 已于 2026-12-25 在本机执行并通过（VS2-03 DONE），但自动运行不等于人工视觉验收。
- 真实数据和 package 位于用户工作站路径，远端代码合并不代表已在该机器验证；本机真实运行代码基线为 `3d39443`。
- 融合点云含 0.749% 离群点（fused AABB 74.27 × 51.95 × 7.21 m 源坐标 vs 网格 41.60 × 39.70 × 5.67 m），Viewer 取景按并集 AABB 使总览主体偏小；已列入人工验收限制（未修改 transform/scale）。
- R-001 点云 / Mesh 的既有人工结论仍为 PARTIAL；VS2-04 人工验收记录为 PARTIAL（2026-12-27），不改变 R-001 结论，也不自动关闭 Issue #27/#4。
- PR #41 已提供 XYZ 轴方向指示与图层透明度/颜色/Reset 候选，但尚未合并；项目负责人仍需基于候选复验决定第 2、6、7 项及第 4、5 项限制。是否启动 VS2-05 原始 Poisson 原生渲染另行决定，不自动扩展编辑器/Studio/Save-Load。

## 继续阅读

- [可视化项目指挥台](../docs/index.html)
- [分阶段路线图](../00-program/DELIVERY-ROADMAP-v1.0.md)
- [当前任务 Backlog](../00-program/ACTIVE-BACKLOG.md)
- [VS001 场景与验收定义](../00-program/VERTICAL-SLICE-001.md)
- [VS1-04 能力盘点](../00-program/VS1-04-CAPABILITY-INVENTORY.md)
- [人工验收状态](HUMAN-ACCEPTANCE.json)


## GitHub Pages 发布状态

用户已将 Settings → Pages → Source 设为 GitHub Actions。首次部署 run 51322862736 失败有两个原因：首次尝试时 Pages 尚未启用，返回 404；启用后对同一 run 重试时，又因默认 artifact 名 `github-pages` 与首次上传的产物同名冲突（`Multiple artifacts named "github-pages"`）。PR #30（`10e0d33`）把 upload action 的 `name` 与 deploy action 的 `artifact_name` 统一设为 `github-pages-<run_id>-<run_attempt>`，重试不再冲突。历史首次成功部署 run 51498832731 已由 `10e0d33` 完成。最新部署 run [52105165019](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52105165019)（attempt 2，`29b633d`）全部步骤成功；`https://vin535lfj.github.io/Kynorbit/` 与 `/data/site-build.json` 均返回 HTTP 200，且线上 `site-build.json` 的 commit、run_id 与 attempt 和该次部署一致（2026-12-27 验证）。
