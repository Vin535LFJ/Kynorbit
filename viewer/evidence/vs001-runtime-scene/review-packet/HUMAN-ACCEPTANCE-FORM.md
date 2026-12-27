# VS2-04 人工视觉验收表（结论留空，待项目负责人填写）

> **推荐交互入口：** [REVIEW-ENTRY.html](REVIEW-ENTRY.html) —— 在浏览器中分组查看对应证据、填写相同的 1–7 判定项与 R-001 处置，一键生成可复制的决定摘要（不写入文件）。本 Markdown 表保留供打印或直接文本填写，编号与判定内容完全一致。

> 本表由本地 AI 作为审查包的一部分准备，**所有结论栏均未填写**。只有项目负责人本人的独立目视判断才构成 VS2-04 人工验收结论；自动化截图、CI 合成 E2E、VS2-03 自动检查与本地 AI 查看截图均不能替代人工验收。

## 基本信息

- 审查人（项目负责人）：____________________
- 审查日期：____________________
- 审查对象：`D:/KynorbitScenes/vs001-delivery-area-runtime`（ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅非商业研究）
- Package 版本：Runtime Scene `v0001`，`METRIC_VERIFIED`，3 个对象（`scene.json` SHA-256 `799a0d6f…`；`runtime-scene.json` SHA-256 `5cb77efa…`）
- 审查入口：交互式 Viewer `http://127.0.0.1:4173/?package=/package/`（启动命令见 [README.md](README.md) 第 2 节；本目录截图为同一 package 的自动采集证据）
- 证据来源基线：初版截图原始采集于 `master` `5316680`（PR #32 合入，merge commit `95a45037`）；**当前目录 20 张截图与 `review-captures.json` 已于 2026-12-27 基于 `master` `4eba351` + 本轮 Viewer 可见性显示同步修复重新采集**（含 Runtime Scene 列表 `visible` / `hidden` / `not rendered` 同步与换行哈希清单修复）；Scene Package 本身未重跑或修改。详见 [README.md](README.md) 第 1、3、7 节。

## 判定项（每项只选一个：PASS / PARTIAL / FAIL，并在“理由 / 缺陷 / 限制”中说明）

| 编号 | 验收项 | 判定（留空） | 理由 / 缺陷 / 限制（留空） |
|---|---|---|---|
| 1 | Viewer 是否成功完成只读审查任务（浏览点云与 GLB 预览、查看来源/坐标尺度/质量报告、图层开关与交互） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 2 | 坐标转换方向是否正确（源 `+Z-up` → Runtime `+Y-up`，右手系，单位 `m`；场景是否正立/方向合理） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 3 | Metric scale 证据是否充分（`METRIC_VERIFIED` 及 `scan_alignment.mlp` / 官方米制扫描参考 / R-001 G0 对齐证据） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 4 | 点云是否可用于本阶段研究审查（fused PLY；请列出观察到的孔洞、漂浮点、边界缺失、噪声、覆盖率等问题） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 5 | 原始 Poisson Mesh 与派生 GLB 预览是否满足本阶段审查（孔洞、鼓包、边界/非水密、连通分量，以及简化预览与原始 Mesh 的差异） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 6 | 点云与 GLB 是否正确对齐（平移、旋转、尺度） | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |
| 7 | 对 VS001 Stage 2 的整体决定（PASS / PARTIAL / FAIL）及理由和已知限制 | `[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL` | |

> 第 5 项原始 Mesh 目视证据：优先查看 [REVIEW-ENTRY.html](REVIEW-ENTRY.html)「审查材料 B」中已核实的原始未简化 Poisson Mesh 渲染图与四栏同机位对照（来自仓库内 `04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/`，源坐标 `+Z-up`），并对照 Viewer 中的派生 GLB（79,999 三角形简化预览）。原始 PLY 路径为 `D:/KynorbitScenes/vs001-delivery-area-runtime/assets/independent-2400-poisson.ply`。

## 补充记录（留空）

- 缺陷 / 问题清单（位置、视角、截图引用、复现方式）：
  -
- 可接受的使用范围与不可接受的限制：
  -
- 对 R-001 既有 `PARTIAL` 人工结论的处置（默认保持不变；选“另行记录”时以下结构化项与理由全部必填，否则 `REVIEW-ENTRY.html` 不生成摘要）：
  - `[ ] 维持既有 PARTIAL（不调整）`　`[ ] 另行记录新决定（勾选下方各项并写明依据）`
  - Known-Pose 点云视觉（`known_pose`，选“另行记录”时必填）：`[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL`
  - Independent 点云视觉（`independent_sfm`，选“另行记录”时必填）：`[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL`
  - Poisson Mesh Gate（`R-001-MESH-GATE`，选“另行记录”时必填）：`[ ] PASS`　`[ ] PARTIAL`　`[ ] FAIL`
  - R-001 是否可作为声明的研究基线视觉验收（Issue #4 第 3 问，选“另行记录”时必填）：`[ ] 是`　`[ ] 否`
  - 新决定依据（选“另行记录”时必填）：
- 后续最小修复任务建议（仅限阻塞 VS001 审查任务的缺陷；不自动扩展为通用编辑器/语义编辑/Save-Load/原生 Poisson Renderer）：
  -
- 其他说明：
  -

## 签署（留空）

- 项目负责人签名 / 确认：____________________
- 日期：____________________

---

**边界提醒：**

- 本表未填写或未获项目负责人明确结论前，VS2-04 仍为 `WAITING_USER`，Issue #27 保持 OPEN，Stage 2 Gate 仍未通过。
- R-001 点云 / Mesh 的既有 `PARTIAL` 结论不因本表或 VS2-03 自动检查而改变；C-001 的 `REJECTED` 历史结论同样不变。
- ETH3D `delivery_area` 仅限 CC BY-NC-SA 4.0 非商业研究用途，不得用于商业演示、客户交付或超出许可的再分发。
