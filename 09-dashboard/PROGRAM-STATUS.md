# Kynorbit Program Status — 当前状态快照

> 本页只提供当前摘要，不再复制历史实验流水账。当前阶段与任务的权威定义分别见 [Delivery Roadmap](../00-program/DELIVERY-ROADMAP-v1.0.md) 和 [Active Backlog](../00-program/ACTIVE-BACKLOG.md)；历史实验数据、CI 和人工验收证据仍保留在各自 Registry / Report / HUMAN-ACCEPTANCE 中。

- **最后同步：** 2026-12-31
- **当前工作基线：** `master`（PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41) 合并为 `eab52bb`、PR [#42](https://github.com/Vin535LFJ/Kynorbit/pull/42) 合并为 `a16f0d9`、PR [#43](https://github.com/Vin535LFJ/Kynorbit/pull/43) 经负责人明确授权（原话：“全权授权，采纳你的建议，你说合并就合并”）已合并为 [`4ed3c80`](https://github.com/Vin535LFJ/Kynorbit/commit/4ed3c80ee67668ac78076f58ad51e1811008590f)）
- **本次状态快照验证基准：** master [`4ed3c80`](https://github.com/Vin535LFJ/Kynorbit/commit/4ed3c80ee67668ac78076f58ad51e1811008590f)（PR #43 合并后的 master；GitHub Program Validation CI [Run 52972241783](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241783) SUCCESS，Pages 部署 [Run 52972241678](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241678) SUCCESS 且线上已实测为 Stage 2 Gate PASSED）；VS2-03 真实 package 运行代码基线为 [`3d39443`](https://github.com/Vin535LFJ/Kynorbit/commit/3d39443fde828dc7419c7849dfa60f326ea0aff1)（两个 SHA 用途不同，不混用）
- **当前阶段：** Stage 0 / Stage 1 / **Stage 2** 均为 **DONE**；Stage 3 / Stage 4 为 **PLANNED**（未获开工授权）
- **Stage 1 Gate：** PASS
- **Stage 2 Gate：** **PASS**（机器字段 `PASSED`，2026-12-31 记录；仅覆盖 VS001 非商业研究型只读场景审查切片，R-001 与第 4、5 项质量限制仍为 PARTIAL，Issue #27/#4 保持 OPEN）

## 当前交付状态

| 项目 | 状态 | 证据 / 下一步 |
|---|---|---|
| Runtime Scene builder | DONE | [PR #26](https://github.com/Vin535LFJ/Kynorbit/pull/26) 已合并 |
| Viewer Runtime Scene adapter | DONE | PR #26；含旧 Scene Manifest fallback |
| 合成浏览器 E2E | PASS | [CI Run 51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) |
| 真实 delivery_area package rebuild + browser E2E（VS2-03） | DONE | 2026-12-25 本机重建 + Chrome browser E2E 通过（代码基线 `3d39443`，0 console errors，5 个负向用例通过）；证据 [`viewer/evidence/vs001-runtime-scene/`](../viewer/evidence/vs001-runtime-scene/README.md) |
| VS2-04 审查包与 PLY/GLB 几何审计 | DONE（自动证据，非人工验收） | 20 张多视角/面板截图（Reference Grid 默认关闭，含 grid 关/开对照）、质量报告 Family 列截断修复、只读几何审计 JSON 与结论；见 [`review-packet/`](../viewer/evidence/vs001-runtime-scene/review-packet/README.md) 与 [`GEOMETRY-AUDIT.md`](../viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md)（作为历史快照原样保留） |
| Viewer 轴与图层显示（PR #41） | MERGED；自动验证 PASS；负责人合并后复验已完成（2026-12-31） | PR #41 已合并为 `eab52bb`（含相机联动 XYZ 三态轴 toward/in-plane/away、逐层透明度/颜色与独立 Reset），master CI 与真实包/合成/负向 E2E 均通过；合并前[复验快照](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md)保留原貌。负责人已于 2026-12-31 基于合并后的 Viewer 完成目视复验并确认效果符合要求 |
| 人工视觉审查（VS2-04） | **ACCEPTED**（任务 **DONE**，2026-12-31） | 2026-12-27 曾记录 PARTIAL（原决定完整保留在 `HUMAN-ACCEPTANCE.json` 的 `previous_decision_2026_12_27`）。2026-12-31 项目负责人合并后复验后确认：第 1、2、3、6、7 项 **PASS**；第 4、5 项点云/Mesh 已知质量限制正式接受并保留 **PARTIAL**（接受限制不等于质量 PASS）；整体决定 **PASS**，Stage 2 Gate = **PASSED**。R-001 维持 PARTIAL，VS2-05 保持 DEFERRED，Issue #27/#4 保持 OPEN。权威记录：[`HUMAN-ACCEPTANCE.json`](HUMAN-ACCEPTANCE.json) |
| GitHub Pages 指挥台发布 | DEPLOYED（已核验为最新状态） | https://vin535lfj.github.io/Kynorbit/ 已上线并已刷新为 VS001 闭环后口径：PR #43 合并提交 `4ed3c80` 的 deploy [Run 52972241678](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241678)（attempt 1）SUCCESS，线上 `site-build.json` 返回 `commit: 4ed3c80…`、`run_id: "52972241678"`、HTTP 200，真实 Chrome 访问首页与项目页已核验显示 `Stage 2 / DONE`、`Stage 2 Gate = PASSED`、`VS2-04 ACCEPTED / R-001 PARTIAL`（0 console errors，截图见本地 `.scratch/vs204-closure-logs/live-index-after-pr43.png`）。本文件随后随最小发布同步 PR 进入 master 时会产生新的部署 run，`site-build.json` 中的构建 run_id 由 Pages 工作流每次自动注入 |

## 当前用户任务

以非商业研究用途打开 ETH3D `delivery_area` Scene Package，在 Viewer 中检查点云与派生 GLB 预览、对象层级、坐标/尺度、来源、资产哈希和 Quality Report。该只读审查任务已完成闭环（VS2-01 至 VS2-04 全部 DONE）。当前不包含语义对象编辑、通用编辑器或 Save/Load。

## 关键约束

- ETH3D：CC BY-NC-SA 4.0；当前授权仅限非商业研究，不含商业用途。
- GitHub CI 的 Chromium E2E 使用 synthetic fixture；不能替代真实 package E2E 或人工视觉验收。真实 package E2E 已于 2026-12-25 在本机执行并通过（VS2-03 DONE），人工验收由负责人于 2026-12-31 独立给出。
- 真实数据和 package 位于用户工作站路径（`D:\KynorbitScenes\vs001-delivery-area-runtime`），本轮未修改；本机真实运行代码基线为 `3d39443`，合并后 Viewer 功能代码与 `eab52bb` 一致。
- 融合点云含 0.749% 离群点（fused AABB 74.27 × 51.95 × 7.21 m 源坐标 vs 网格 41.60 × 39.70 × 5.67 m），Viewer 取景按并集 AABB 使总览主体偏小；已与局部孔洞/噪声、原始 Poisson 非水密与 GLB 简化预览一起作为第 4、5 项已知限制由负责人正式接受，**质量结论保留 PARTIAL**，不修改 transform/scale。
- 官方 F1@5cm `0.824972` 仅属于 fused point cloud，**不是** Mesh 质量指标；原始 Poisson Mesh 无官方 F1。
- R-001-VISUAL（`known_pose` / `independent_sfm`）与 `R-001-MESH-GATE` 仍为 **PARTIAL**；Stage 2 Gate PASS 只覆盖 VS001 只读审查切片，不改变 R-001 结论。
- VS2-05（原始 Poisson PLY 原生渲染）保持 **DEFERRED**；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**（关闭须负责人单独明确授权）。
- 下一阶段 **Stage 3（重建能力验证）为 `PLANNED`**：先制定最小启动方案（统一协议 COLMAP / DA3 / VGGT 对照、权重许可与 VRAM 预检、R-003 新 Dev run 且不复用已消耗 held-out），经负责人明确授权开工后才启动重型实验。

## 继续阅读

- [可视化项目指挥台](../docs/index.html)
- [分阶段路线图](../00-program/DELIVERY-ROADMAP-v1.0.md)
- [当前任务 Backlog](../00-program/ACTIVE-BACKLOG.md)
- [VS001 场景与验收定义](../00-program/VERTICAL-SLICE-001.md)
- [VS1-04 能力盘点](../00-program/VS1-04-CAPABILITY-INVENTORY.md)
- [人工验收状态](HUMAN-ACCEPTANCE.json)


## GitHub Pages 发布状态

用户已将 Settings → Pages → Source 设为 GitHub Actions。首次部署 run 51322862736 失败有两个原因：首次尝试时 Pages 尚未启用，返回 404；启用后对同一 run 重试时，又因默认 artifact 名 `github-pages` 与首次上传的产物同名冲突（`Multiple artifacts named "github-pages"`）。PR #30（`10e0d33`）把 upload action 的 `name` 与 deploy action 的 `artifact_name` 统一设为 `github-pages-<run_id>-<run_attempt>`，重试不再冲突。历史首次成功部署 run 51498832731 已由 `10e0d33` 完成。早期 PR #42 合并时的部署 run `52964381467`（`a16f0d9`，当时 VS2-04 尚标为 PARTIAL）属于历史部署记录。最新已核验且包含 2026-12-31 复验决定的部署 run 为 [52972241678](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241678)（attempt 1，对应 PR #43 合并提交 `4ed3c80ee67668ac78076f58ad51e1811008590f`），全部步骤（含 `Verify deployed portal routes and build identity`）均为 SUCCESS；`https://vin535lfj.github.io/Kynorbit/`、`/data/site-build.json` 与 `/data/command-center.json` 均返回 HTTP 200，线上 `site-build.json` 的 commit 为 `4ed3c80ee67668ac78076f58ad51e1811008590f`、run_id 为 `"52972241678"`。后续每次 master 部署的 `site-build.json` commit/run_id 由 `pages.yml` 实时注入。
