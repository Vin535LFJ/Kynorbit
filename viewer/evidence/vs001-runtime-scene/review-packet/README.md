# VS2-04 人工视觉审查包（VS001 · ETH3D delivery_area）

- **统一交互审查入口（推荐）：** [REVIEW-ENTRY.html](REVIEW-ENTRY.html) —— 浏览器中按「融合点云 / Poisson Mesh 与 GLB / Runtime Scene 与 Viewer」三组集中展示证据，判定项 1–7 与 [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md) 完全一致；所有结论默认留空，只生成可复制的决定摘要，不写任何状态文件。**推荐通过 `python scripts/serve_review.py --open` 打开固定地址 `http://127.0.0.1:4174/`（见第 0 节）。**
- 本机交互式真实 Viewer（审查期间如已在本地后台启动）：`http://127.0.0.1:4173/?package=/package/`（重启方法见第 2 节）。
- 状态更新（2026-12-27）：项目负责人已完成 VS2-04 人工视觉审查并记录结论 **PARTIAL**（第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL；R-001 维持既有 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27 保持 OPEN）。权威记录见 [HUMAN-ACCEPTANCE.json](../../../../09-dashboard/HUMAN-ACCEPTANCE.json)。本目录证据、空白表单与截图作为审查时快照保留，**不表示结论仍待定，也不以本目录替代人工验收记录**。
- 更新日期：2026-12-27（按 VS001 端到端验收准备检查重跑审查包采集、补齐原始 Mesh 目视证据、修复入口一致性并重建 `SHA256SUMS.txt`；详见第 7 节缺陷修复记录）。
- 仓库基线说明：初版截图与审查包证据采集于 `master` `5316680f6b5d5d126f08bfff3469d0398eade57b`（PR #32 合入，merge commit `95a45037`）。**当前目录 20 张截图与 `review-captures.json` 于 2026-12-27 在 `master` `4eba351d4f8f3e8c0783f16dbd804573a8ebfc18` 基础上（含本轮 Viewer 可见性显示同步最小修复，位于待审分支 `fix/vs001-acceptance-readiness`）重新采集**；Scene Package 本身未重跑或修改（包内文件字节与哈希与 2026-12-25 完全一致）。
- 许可与位置：ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅限非商业研究用途（`RESEARCH_ONLY`，未授权商业使用）。真实 Scene Package 位于仓库外 `D:/KynorbitScenes/vs001-delivery-area-runtime`（约 306 MiB）；本目录不复制真实数据或 306 MiB package 到 Git。
- Viewer 代码说明：PR #32 的只读审查辅助改动（**已合并入当前 master**）——`window.__KYNORBIT_VIEW__.setView(name)` 视图预设、Runtime Scene 面板 `Scale source` 显示、**Reference Grid（默认关闭，顶部 `Reference grid` 开关，非 Scene Asset）**、质量报告表格列宽修复（不再截断 Family 列）、以及 `window.__KYNORBIT_VIEW__.setGrid(enabled)`；不改变数据、坐标转换或编辑能力。

## 0. 打开审查页（推荐方式）

在仓库根目录执行：

```bash
python scripts/serve_review.py --open
```

Windows 也可直接双击 `scripts\open_review.cmd`。浏览器会打开固定地址 `http://127.0.0.1:4174/`（别名 `http://127.0.0.1:4174/REVIEW-ENTRY.html`）；页面顶部有固定导航，点击右侧「去填写判定 ↓」可直接跳到最底部表单。

- 该脚本是只读本地服务（仅 Python 标准库，不写仓库文件）：`/` 返回本目录 `REVIEW-ENTRY.html`，`/<packet 文件名>` 提供本目录截图与文档，`/04-experiments/R-001-ETH3D/artifacts/previews-2400/`、`/previews-indep-2400/` 等白名单路径提供仓库内既有 R-001 离线预览图；不暴露 `.git` 或整仓文件。
- **不要**用 `python -m http.server --directory viewer/evidence/vs001-runtime-scene/review-packet` 或受限侧边预览打开本页：页面引用的 `../../../../04-experiments/...` 图片会跳出服务根目录而 404（显示破图）；这属于服务边界问题，不是图片缺失。
- 交互式 3D Viewer 是独立进程（端口 4173，见第 2 节）。`python scripts/serve_review.py --check` 可自检页面全部本地链接在 HTTP 下均为 200。

## 1. A1 本地前置核对（只读）

Package 路径存在，包含 `scene.json`、`runtime-scene.json`、3 个资产文件和 2 份质量报告。

重新执行只读校验：

```bash
python kynorbit-lab/scripts/validate_scene_package.py D:/KynorbitScenes/vs001-delivery-area-runtime \
  > viewer/evidence/vs001-runtime-scene/review-packet/package-validation.json
```

结果：`ok = true`，`errors = []`，`warnings = []`；`runtime_scene = { scene_version: v0001, object_count: 3, scale_status: METRIC_VERIFIED }`。原始输出见 [package-validation.json](package-validation.json)。未重跑 COLMAP / Dense MVS；未修改 package。

关键文件 SHA-256（核对时与既有 VS2-03 证据一致）：

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `scene.json` | 1,789 | `799a0d6fe9bc0a866345398b969b6f01b107157b9e60a43da3b03cb024f9e10e` |
| `runtime-scene.json` | 3,547 | `5cb77efa71e0a93b56f969c69273e27dcd2fd74dc3d495e361f5963551d8d6e8` |
| `assets/independent-2400-fused.ply` | 90,936,559 | `cce2fc0d09c0ae51a2c9c5e47541e5cf4e40d9c7dcd0969d8c5d6e07cdca63b2` |
| `assets/independent-2400-poisson.ply` | 215,790,582 | `a18f09315c0c4e7712dcdfa560bc433ef0cea9727cc90877ba91619ff872f1ac` |
| `assets/independent-2400-poisson-preview.glb` | 2,540,492 | `5b40a394e72ffafbd2a347f06e972ac0fae29b2bcf9f299e9efac3e2279342cb` |

## 2. A2 交互式 Viewer 启动

```bash
cd viewer
npm run build
node server/serve.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime --dist-dir dist --port 4173
```

在交互式浏览器窗口打开 `http://127.0.0.1:4173/?package=/package/`（不是 headless 截图）。操作：左键拖动旋转，滚轮缩放，右键拖动平移；Layers 复选框可切换 fused 点云与 GLB 预览；原生 Poisson PLY 显示 `not rendered`（Viewer v1 不支持）；顶部有 `Reference grid` 开关（**默认关闭**）、`Fit view` / `Reset camera`。

**Layers 与 Runtime Scene 可见性面板说明（2026-12-27 修复）：**

- 切换 Layers 中 fused 点云或派生 GLB 的复选框时，右侧 Runtime Scene 对象列表对应对象会同步显示 `hidden` / `visible`；Layers 复选框状态也与 Runtime Scene 对象初始 `visible` 保持一致（多实例部分可见时显示半选）。
- Viewer v1 不渲染的资产（本包中的原始 Poisson `mesh/ply`）在 Layers 中复选框禁用且下方明确注明不渲染原因，在 Runtime Scene 列表中显示 `not rendered`（不再误标为 `visible`）。
- 面板中的 `Visible rendered nodes` 表示“当前 `visible=true` **且 Viewer 可渲染**的运行时节点数”（本包双层开启为 2，单层为 1，全关为 0），与列表中显示 `visible` 的行数一致。状态 JSON 中的 `visibleObjectCount` 保留 RT-004 / VS2-03 既有契约含义（`loadedObjects` 中 `visible=true` 的节点数，包含 `visible=true` 的 unsupported 空节点，因此本包初始值为 3），两者定义不同、均不参与 Scene Asset 总数判定。
- 原始 PLY 若本地有 MeshLab / CloudCompare 等工具可只读打开检查；当前工作站未安装这两款工具，因此审查入口已内嵌仓库内已核实的原始 2400 Poisson Mesh 渲染图（见第 10 节与 `REVIEW-ENTRY.html` B1/B2）。

**Reference Grid 说明：** 顶部 `Reference grid` 复选框默认不勾选，避免网格线遮挡重建资产。开启后显示 1 m 单元格的参考网格（放在全部已加载对象包围盒的最低面，按 XZ 足迹居中；当前 package 因融合点云离群点，足迹 74.27 m → 75×75 格、75 m 见方，位置 `[-20.802, -5.742, -15.209]` Runtime 坐标）。网格是纯显示辅助：**不属于 Scene Asset**，不出现在 Layers 面板，不计入 `visibleObjectCount` / `Visible rendered nodes`、Runtime Scene 对象数（3）或质量报告统计（2）。

## 3. A3 多视角证据（20 张截图 + JSON）

自动采集命令（headless Chrome 仅用于生成证据，不替代项目负责人在交互式 Viewer 中的独立目视审查）：

```bash
cd viewer
node scripts/review-packet.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime \
  --out-dir evidence/vs001-runtime-scene/review-packet
```

- 环境：Windows win32；本轮采集 Node v20.19.5；Chrome 159.0.8154.58（headless）；WebGL 2.0，ANGLE Intel UHD Graphics（D3D11）；采集时间 `2026-12-27T06:33:31.357Z`。
- 自动断言：每次采集 `status = ready`、`runtimeScene.status = loaded`、0 console errors、`errors = []`；唯一 warning 是原生 Poisson PLY `UNSUPPORTED_REPRESENTATION`（已知限制）。切换图层时断言 Layers 复选框状态与 Runtime Scene 对象列表 `visible` / `hidden` 同步。完整相机/图层/网格状态见 [review-captures.json](review-captures.json)。
- 视角定义（Runtime +Y-up 坐标下相机相对目标的偏移方向）：`iso [1, 0.75, 1]`、`front [0, 0, 1]`、`right [1, 0, 0]`、`top [0, 1, 0.05]`（近垂直俯视）。取景基于全部已加载对象的包围盒，切换图层不改变相机，便于同一视角直接对照。
- **默认关闭参考网格**：`01`–`06` 全部截图在网格关闭（默认）状态下采集；`07-grid-off-*` / `07-grid-on-*` 为同一相机、同一图层下的网格关/开对照。
- **入口内嵌完整性**：本目录 20 张截图现已全部作为 `<img>` 内嵌在 [REVIEW-ENTRY.html](REVIEW-ENTRY.html) 中（此前 B3 只放了 `04-both-front/iso`，材料 C 只放了 `07-grid-*-iso`，漏嵌 4 张 `right/top` 同框与网格对照图，见 D-06），`verify_review_packet.py` 会强制检查 `review-captures.json` 中的每一张截图都出现在 HTML `<img>` 中。
- **读图注意**：Viewer 点径为 `0.12 m`，远距离总览下 3,368,012 点密集点云会遮挡下方 GLB，因此 `01-overview-both-iso` 与 `02-pointcloud-iso` 画面接近（3D 画布像素差约 0.6%），而 `03-glb-*`（单显 GLB）画面明显不同。请勿只看缩略总览判定“GLB 没加载”，应在交互式 Viewer 放大或在 Layers 中切换单层对照。

| 审查项（计划 A3） | 文件 | 说明 |
|---|---|---|
| 1. 总览视角（点云 + GLB 同时显示） | [01-overview-both-iso.png](01-overview-both-iso.png) | 默认等轴视角，网格关闭，含侧栏 Scene / Runtime Scene / Layers |
| 2. 点云单独显示（隐藏 GLB） | [02-pointcloud-front.png](02-pointcloud-front.png)、[02-pointcloud-right.png](02-pointcloud-right.png)、[02-pointcloud-top.png](02-pointcloud-top.png)、[02-pointcloud-iso.png](02-pointcloud-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于观察孔洞、漂浮点、边界缺失和噪声 |
| 3. GLB 预览单独显示（隐藏点云） | [03-glb-front.png](03-glb-front.png)、[03-glb-right.png](03-glb-right.png)、[03-glb-top.png](03-glb-top.png)、[03-glb-iso.png](03-glb-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于检查表面连续性、孔洞、膨胀、异常网格和裁剪边界 |
| 4. 双层对照（重新同时显示） | [04-both-front.png](04-both-front.png)、[04-both-right.png](04-both-right.png)、[04-both-top.png](04-both-top.png)、[04-both-iso.png](04-both-iso.png) | 与单层视图同一相机，用于观察点云与 GLB 的平移、旋转、尺度是否对齐 |
| 5. 坐标与尺度 | [05-coordinate-scale-panels.png](05-coordinate-scale-panels.png) | Scene 面板：源 `right_handed / +Z / m`；Runtime Scene 面板：`v0001`、`METRIC_VERIFIED`、`Scale source`（含 `scan_alignment.mlp` 依据）、`+Y up · m`、3 objects |
| 6. 质量证据 | [06-quality-pointcloud.png](06-quality-pointcloud.png)、[06-quality-mesh.png](06-quality-mesh.png) | 两份独立报告卡片；点云报告只属于 fused point cloud，Mesh 报告只有网格诊断，两份均为 `Human acceptance: PENDING`；Family 列完整可见（见第 5 节） |
| 7. Reference Grid 关/开对照（双层，同相机） | [07-grid-off-both-iso.png](07-grid-off-both-iso.png)、[07-grid-on-both-iso.png](07-grid-on-both-iso.png)、[07-grid-off-both-top.png](07-grid-off-both-top.png)、[07-grid-on-both-top.png](07-grid-on-both-top.png) | 等轴与俯视两组同相机对照：关闭（默认，相机/图层状态与 `04-both-*` 对应视角一致）vs 开启 1 m 参考网格；开启时 `visibleObjectCount` 仍为 3、`Visible rendered nodes` 仍为 2、Runtime Scene 对象 3、质量报告 2、Layers 卡片 3，证明网格不是 Scene Asset 且不参与统计 |

## 4. 坐标与尺度证据（来自包内文件、Viewer 面板与只读审计）

- 源 Scene Manifest：`scene_id = g3-r001-delivery-area-independent-2400`；坐标系 `eth3d_delivery_area_reference`，`right_handed`，`+Z up`，单位 `m`。
- Runtime Scene：`v0001`；坐标系 `kynorbit_runtime_y_up`，`right_handed`，`+Y up`，单位 `m`；`scale_status = METRIC_VERIFIED`。
- `scale_source`（`runtime-scene.json` 原文）：`ETH3D delivery_area scan_alignment.mlp and official metric scan reference; independent SfM camera-center alignment evidence recorded in R-001 G0 closeout.`
- 3 个对象 `local_transform`：`translation = [0, 0, 0]`，`scale = [1, 1, 1]`，四元数（wxyz）`[0.7071067811865476, -0.7071067811865476, 0, 0]`（绕 X 轴 -90°，把源 +Z 映射为 Runtime +Y）。
- 哈希绑定：`runtime-scene.json.source.scene_manifest_sha256 = 799a0d6f…`，与 `scene.json` 实际 SHA-256 一致。
- 只读几何审计确认：四元数范数 = 1、旋转矩阵行列式 = 1、正交误差 ≈ 0；源 `+Z` 映射为 Runtime `+Y`；GLB 节点没有额外变换。详见第 6 节。

以上仅为记录的事实；坐标方向是否正确、Metric scale 证据是否充分，由项目负责人在人工验收表中判定。

## 5. 质量证据（包内两份独立报告）

两份报告的 `human_acceptance` 均为 `PENDING`、`automated_visual_review` 均为 `NOT_RUN`；完整数值见 [review-captures.json](review-captures.json) 的 `quality_reports` 字段（或 package 内 `reports/`）。

**Point cloud — `r001-delivery-area-independent-2400-fused-official-eval`**

- 对象：`r001-delivery-area-independent-2400-fused`（fused point cloud，3,368,012 点）。
- 方法：`ETH3DMultiViewEvaluation`（commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`），`official_benchmark_reference`；18 个指标。
- F1（按容差）：0.01 m = 0.451177；0.02 m = 0.669676；0.05 m = 0.824972；0.1 m = 0.891357；0.2 m = 0.937993；0.5 m = 0.982631。
- 报告限制原文要点：仅适用于 fused point cloud（`fused.ply`），不评价 Poisson mesh；不得与 Known-Pose 或 1200 px 结果混用；人工视觉验收仍 PENDING。

**Mesh — `r001-delivery-area-independent-2400-poisson-diagnostics`**

- 对象：`r001-delivery-area-independent-2400-poisson`（源 `meshed-poisson.ply`，不是简化预览 GLB）。
- 方法：`kynorbit-mesh-geometry-integrity`（`indep_2400_integrity.py (2026-12-16)`），`diagnostic_only`；17 个指标。
- 关键值：vertices 4,820,312；triangles 9,554,102；`is_watertight = false`；`is_edge_manifold = true`；`is_vertex_manifold = true`；boundary_edges 86,200；nonmanifold_edges_gt2_faces 0；boundary_loops_count 87；largest_boundary_loop_edges 46,857；connected_components_count 171；largest_component_triangle_share 0.973691；total_area 1189.3148 m²；zero_area_fraction 0.00004176；source_point_cloud_sor_outlier_fraction 0.0309；source_point_cloud_points 3,368,012。
- 报告限制原文要点：仅网格诊断；ETH3D fused-point-cloud F1 / Accuracy / Completeness 不是 Mesh 指标，报告中刻意不包含；Poisson mesh 非 watertight 与 44 张图像有限覆盖有关。

**归属说明：** ETH3D F1 / Accuracy / Completeness 只属于 fused point cloud，**不得标给 Mesh**；Viewer 的 Quality Reports 卡片也分别显示 `Point-cloud geometry metrics — applies to the fused point cloud asset only.` 与 `Mesh diagnostics only — official fused-point-cloud F1 does not apply to Mesh.`。

**Family 列截断修复：** 原 `06-quality-mesh.png` 中表格最右列（Family）被卡片右缘截断；已将质量报告表格改为固定列宽布局（Metric 30% / Value 19% / Unit 11% / Tolerance 16% / Family 24%，单元格自动换行），并在采集脚本中断言：卡片 `scrollWidth <= clientWidth`、所有表头/单元格右边界不超出卡片内容区、每个 Family 单元格 `scrollWidth <= clientWidth`。本次实测两张质量卡片 `overflowPx = 0`，`06-quality-mesh.png` 与 `06-quality-pointcloud.png` 的 Family 列完整可见（指标名、数值、单位、容差与完整字段仍以 `review-captures.json` 为准）。

## 6. PLY / GLB 几何一致性只读审计

独立审计文件：[ply-glb-consistency-audit.json](ply-glb-consistency-audit.json)（文件字节 SHA-256 以 [SHA256SUMS.txt](SHA256SUMS.txt) 和 `review-captures.json.geometry_audit_file.sha256` 为准，已交叉校验一致）；简明结论见 [GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md)。审计只读（`read_only = true`、`transforms_modified = false`），未修改任何 transform 或 scale。

**结论（自动审计事实，非人工验收结论）：**

1. **Runtime Transform 一致**：3 个对象共享同一刚体旋转（绕 X 轴 −90°，源 `+Z` → Runtime `+Y`），`scale = [1,1,1]`、`translation = [0,0,0]`，四元数范数与行列式均为 1；GLB 节点无额外变换。不存在旋转/尺度/平移错位。
2. **GLB 预览未丢失主体区域**：GLB 与源 Poisson PLY 的 Runtime 包围盒各轴差 ≤ 2.25 cm（抽稀导致，`max_abs_min_delta = 0.022478 m`、`max_abs_max_delta = 0.019351 m`，AABB IoU 0.9944）；99.251% 融合点位于 GLB 包围盒内；0.5 m 体素下 97.10% 融合点落在 GLB 顶点占据的体素内、97.93% GLB 体素与融合点云重合。
3. **包围盒差异是真实重建数据限制**：融合点云有 25,217 点（0.749%）落在 GLB 包围盒外（最远源坐标 x = −57.939 m、y = 41.184 m），把 fused AABB 撑大到 74.27 × 51.95 × 7.21 m（源坐标），而 Poisson/GLB 为 41.60 × 39.70 × 5.67 m。这不是预览生成丢失主体，也不是变换错误。
4. **影响与限制**：Viewer 的 Fit view / 审查视角按可见对象并集 AABB 取景，融合点云离群点会使总览中主体偏小；已列入人工验收限制（第 10 节），本次未修改相机取景算法。

## 7. 自动检查结果（非人工验收）

- Viewer：`status = ready`，`webgl2 = true`，`runtimeScene = { status: loaded, sceneVersion: v0001, objectCount: 3, scaleStatus: METRIC_VERIFIED, upAxis: +Y }`，`qualityReportCount = 2`，`errors = []`，`console_errors = []`。
- 资产：fused 点云 loaded（3,368,012 点，SHA-256 匹配）；派生 GLB 预览 loaded（43,873 顶点 / 79,999 三角形，SHA-256 匹配）；原生 Poisson PLY unsupported（`mesh/ply is not rendered by Viewer v1`）。
- 可见性同步（2026-12-27 修复并实测）：双层开启时 Runtime Scene 列表为 fused `visible` / Poisson `not rendered` / GLB `visible`、`Visible rendered nodes = 2`；隐藏 GLB 后 fused `visible` / Poisson `not rendered` / GLB `hidden`、`Visible rendered nodes = 1`（`visibleObjectCount = 2`）；仅 GLB 时 fused `hidden` / Poisson `not rendered` / GLB `visible`。浏览器 E2E 对合成包与真实包均断言图层取消勾选后对应列表项变为 `hidden`、恢复后变回 `visible`。
- Reference Grid：默认 `enabled = false`（复选框未勾选）；开启后 `enabled = true`、`sizeMeters = 75`、`divisions = 75`、`cellSizeMeters = 1`、`position = [-20.802, -5.742, -15.209]`；开启时 `visibleObjectCount = 3`、Runtime Scene `objectCount = 3`、`qualityReportCount = 2`、Layers 卡片数 3（与关闭时相同）；网格开/关截图 SHA-256 不同（本轮 `07-grid-off-both-iso.png` = `5053f41e…` vs `07-grid-on-both-iso.png` = `55d9b521…`；top 组 `4a1381dd…` vs `f200d062…`）；采集结束已恢复关闭。
- 同相机说明：`07-grid-off-both-iso.png` 与 `04-both-iso.png` 字节完全相同（SHA-256 均为 `5053f41e…`）；`07-grid-off-both-top.png` 与 `04-both-top.png` 的相机位置、目标点、图层和网格状态完全一致，仅点精灵边缘存在极少量 GPU 逐帧光栅化像素差异（SHA-256 `4a1381dd…` vs `1c7c5939…`），属正常渲染非确定性，不影响对照。
- 质量表格布局：两张卡片 `clientWidth = 371`、`scrollWidth = 371`、`overflowPx = 0`。
- 本轮采集记录的 headless 性能参考：`coldLoadMs = 1116.6`，`fps = 30.99`（frameTime `32.27 ms`，ANGLE Intel UHD，headless；不代表 RTX 4060 或交互窗口帧率，仅记录；与 VS2-03 历史记录的 951 ms / 21.64 不是同一批次运行）。另于本轮用最终代码的 `browser-check.mjs` 在真实 package 上独立单跑了一次浏览器 E2E，PASS（cold load 922.7 ms、FPS 27.62、frameTime 36.20 ms、JS heap 约 177.1 MiB；为无并发采集负载下的 headless Intel UHD 数据，浏览器内 JS bundle 与采集审查包截图时相同，均为 `index-DLatsMIo.js`）。

### 7.1 本轮验收准备发现的缺陷与最小修复记录（Phase 3 缺陷矩阵）

以下均为自动验证/代码审查与实测发现的问题，**不涉及修改任何人工验收结论**。所有修复均在同一逻辑分支 `fix/vs001-acceptance-readiness` 的最小范围内完成，PR 留待负责人授权合并。

| 缺陷 | 影响 | 证据 | 优先级 | 修复方案 | 验证 |
|---|---|---|---|---|---|
| D-01 Runtime Scene 列表可见性不随图层开关更新；不支持渲染的资产显示为 `visible`；复选框未按 Runtime 初始 `visible` 初始化 | 负责人审查 C 组“层级与可见性”时被 UI 误导（例如 GLB 单显截图中 fused 仍显示 `visible`） | 修复前 `03-glb-front.png`（Git 历史）与 `viewer/src/main.ts` 原 `createLayerCard` / `renderRuntimeSceneMeta` | 阻塞审查判断（已修复） | 新增纯函数 `viewer/src/layer-visibility.ts` 计算对象显示状态（`visible`/`hidden`/`not rendered`，含父节点隐藏传播）与复选框聚合状态；图层切换、Runtime Scene 实例化后统一刷新面板与复选框；不支持渲染资产复选框禁用并在列表显示 `not rendered`；新增 `Visible rendered nodes` 与 `visibleObjectCount` 区分说明 | Vitest 新增 5 项单测（总计 38/38 PASS）；`browser-check.mjs` 新增同步断言并在合成包 + 真实包实测通过；20 张审查截图重采 |
| D-02 `SHA256SUMS.txt` 多处失配、遗漏 `REVIEW-ENTRY.html`，且 CRLF 换行转换导致跨平台字节哈希不一致 | 无法验证审查证据完整性；在 Windows `autocrlf=true` 或 Linux 下哈希校验结果不同 | 原清单 26 条缺 `REVIEW-ENTRY.html`；`README.md`/`HUMAN-ACCEPTANCE-FORM.md` 哈希仍为旧值；`package-validation.json` 记录了 CRLF 哈希而 `ply-glb-consistency-audit.json` 记录了 LF 哈希 | 阻塞证据可追溯（已修复） | `.gitattributes` 对 `review-packet/**` 设 `-text`；目录内受控文本统一 LF；重跑 `review-packet.mjs` 使 `review-captures.json` 内嵌哈希与文件实际字节一致；重建 `SHA256SUMS.txt` 覆盖除自身外全部 27 个文件；README 对审计 JSON 的哈希改为引用清单与 `review-captures.json` 交叉校验值 | `python kynorbit-lab/scripts/verify_review_packet.py` 校验 0 失配、0 遗漏、JSON 内嵌引用一致；单测覆盖篡改/漏文件负向场景 |
| D-03 `REVIEW-ENTRY.html` 与 `HUMAN-ACCEPTANCE-FORM.md` 声称“1–7 完全一致”，但顺序（4,6/5/1,2,3/7）、多项措辞、摘要标题、理由必填说明不一致；关联文档无 `<a>` 链接；硬编码“本机已在后台启动 Viewer”；第 5 项只问 GLB 未覆盖原始 Poisson Mesh | 不满足 Phase 1 第 9 项一致性检查；第 8 项链接不可点；离线打开时可能打不开 4173 误导负责人；无法单独记录原始 Mesh 结论 | 原 HTML DOM 顺序与表单文本、`file://` 页面结构检查 | 阻塞入口验收（已修复） | HTML 判定项改为 1→7 顺序且 `.item-title` 与 Markdown 表格“验收项”单元格逐字一致（去 Markdown 反引号），摘要标题直接从 DOM 读取；理由选填说明与 JS 行为对齐；补齐 `other` 字段对应 Markdown“其他说明”；关联文档改为相对 `<a href>`；4173 状态改为条件说明 + 主动“检测 4173 Viewer 是否在线”按钮（只发图片探测请求，不改变 Viewer CORS 只读边界）；第 5 项在 Markdown 与 HTML 同步扩展为原始 Poisson Mesh + 派生 GLB | 新增 `kynorbit-lab/tests/test_review_packet_integrity.py` 解析 HTML 与 Markdown 逐项比对；Playwright `file://` 实测 9 项检查全部通过（0 console error、0 失效本地链接） |
| D-04 审查入口只引导用本机未安装的 MeshLab/CloudCompare 查看 215.8 MB 原始 PLY；Viewer 只渲染 79,999 面简化 GLB，看不出原始 Mesh 孔洞/翼状外扩 | 负责人只能看到简化后较“干净”的 GLB，可能高估原始 Poisson Mesh 质量 | 本机注册表/PATH 检查无 MeshLab/CloudCompare；`04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/` 原始 Mesh 渲染与 GLB 对比 | 阻塞 B 组独立判断证据完整性（已补齐，结论仍留空） | 在 `REVIEW-ENTRY.html` B1/B2 直接引用仓库内已跟踪的 4 张原始未简化 Mesh 单视角 PNG（`indep_hi_mesh_*.png`）和 4 张同机位对照 JPG（标明各自栏序差异、`+Z-up` 源坐标系、点云栏 SOR 仅预览而 Mesh 栏未 SOR），不复制大二进制 | 4 张 Mesh 单图与 4 张对照图均通过 `04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt` 字节核验；`render.log` 记录 4,820,312 顶点 / 9,554,102 三角形；源 `meshed-poisson.ply` 与 package PLY SHA-256 同为 `a18f0931…f1ac`；Playwright `file://` 下图片全部 `naturalWidth > 0` |
| D-05 `03-projects/PROJECT-STATUS.json` 仓库验证字段滞后（停在 `5316680` / CI `51766295275` / 写着 PR #32 在审） | 门户“最后验证基准”显示过时 master 与已合并分支 | `origin/master` = `4eba351`，远端 CI run `52065581528` = success | 非阻塞元数据一致性（已修正） | 仅更新 `last_verified_master_commit`、`latest_verified_master_commit`、`latest_master_commit`、`last_verified_commit`、CI run/url、`working_tree`（改为 master 基线描述）、`last_verified_at`，补充 VS2-04 审查准备复核说明；**不改** `current_evidence_commit`（保留 VS2-03 首次真实运行代码基线 `3d39443`）和任何人工状态 | `python scripts/generate_dashboard.py` 与 `python scripts/validate_program.py`、`python scripts/validate_portal.py` 通过，`generate_dashboard.py --check` 无漂移 |
| D-06 `REVIEW-ENTRY.html` 漏嵌本目录 20 张截图中的 4 张（`04-both-right.png`、`04-both-top.png`、`07-grid-off-both-top.png`、`07-grid-on-both-top.png`），且 R-001 处置选“另行记录新决定”时仅靠一个选填文本框，留空也能生成“补充说明：无”的摘要，缺少 Issue #4 要求的 `known_pose` / `independent_sfm` / Mesh / 研究基线是否验收的分项取值；旧解析器也未处理 `<input ... checked/>` 自闭合标签 | 第 6 项对齐判断缺少右侧/俯视同框图；材料 C 缺少网格俯视对照；R-001 若负责人想改判，生成的摘要无法直接映射到 `HUMAN-ACCEPTANCE.json` 的 `known_pose` / `independent_sfm` / `R-001-MESH-GATE` 字段，且 Issue #4 第 3 问（是否可作为研究基线视觉验收）无结构化记录 | HTML `<img>` 引用审计（本目录 20 张 PNG 仅 16 张在 HTML 中）；Playwright 选 `r001-mode=new` 不填文本直接生成摘要 | 阻塞表单结论可落库与证据完整性（已修复，结论仍留空） | 补齐 4 张漏嵌截图 `<img>`；补充 A1（Known-Pose 原始/SOR 点云与 Independent SOR 点云对照）与 B2b（Known-Pose 原始 Poisson Mesh 单视角）共 8 张仓库既有离线预览的相对路径 `<img>`（均通过上游 `artifacts/SHA256SUMS.txt` 字节核验，不复制大二进制，并注明 SOR 与坐标系差异）；R-001 “另行记录”增加 `r001-kp` / `r001-ind` / `r001-mesh`（PASS/PARTIAL/FAIL）与 `r001-baseline`（YES/NO）单选，全部勾选且 `r001-note` 非空才允许生成摘要，摘要直接输出 `HUMAN-ACCEPTANCE.json` 对应字段路径；`HUMAN-ACCEPTANCE-FORM.md` 同步列出这些条件必填项（1–7 项文字与顺序不变）；`verify_review_packet.py` 新增 `handle_startendtag`、20 张截图全嵌入检查、R-001 结构化单选与必填校验存在性检查、外链预览图上游 SHA-256 核验 | `verify_review_packet.py` 0 错误；`test_review_packet_integrity.py` 新增 6 个负向测试（自闭合预选 radio、漏嵌截图、缺 R-001 分组、去掉 R-001 radio 必填保护、去掉 `r001-note` 必填保护、外链预览图哈希篡改）；Playwright `file://` 实测空表拦截、`r001-mode=new` 缺项拦截、选齐后输出结构化字段、清空恢复全空 |
| D-07 复现文档 `00-program/VERTICAL-SLICE-001.md` §11 的 `--package-root` 直接指向正在审查的生产目录且写 `--code-commit (git rev-parse HEAD)`，§10 还写 `g3-r001-independent-2400.spec.json` / `independent-2400.spec.json` 二选一均可；`build_scene_package.py` 无覆盖保护 | 负责人照文档复现时若直接覆盖生产包，用当前 HEAD 会导致 23 个文件中 4 个 JSON（3 个 `.asset.json` + `.run.json` 的 `code_commit`）哈希改变；若改用 `independent-2400.spec.json`，`scene_id` 变为 `r001-delivery-area-independent-2400`、缺少 `inputs/official_calibration/cameras.txt`（22 个文件而非 23 个），`scene.json`（`6aab6369…`）与 `runtime-scene.json`（`1d59e0d5…`）哈希均改变，与 `review-captures.json` 绑定的 `799a0d6f…` / `5cb77efa…` 失配 | 2026-12-27 在 `.scratch/` 隔离目录分别按 3 组参数实测构建并与生产包逐字节比对 | 阻塞文档指引安全性（已修复文档，未触碰生产包） | 修正 `VERTICAL-SLICE-001.md` §10/§11：明确只能用 `g3-r001-independent-2400.spec.json`；复现输出改为独立新目录 `D:\KynorbitScenes\vs001-repro-check`；复现生产包字节时固定 `--code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1`；`viewer/evidence/vs001-runtime-scene/README.md` §2 增加同样的防覆盖提示；`ENGINEERING-LESSONS.md` §7 记录长期规则 | 隔离目录 3 次真实 `build_scene_package.py`（exit 均 0，`validate_scene_package.py` 均 `ok=true`）：历史 commit + G3 spec 23/23 文件与生产包逐字节一致；HEAD + G3 spec 19/23 一致（4 个 JSON 因 `code_commit` 不同而不同）；`independent-2400.spec.json` 16/22 一致且少 1 个文件。对复现包跑 `browser-check.mjs --scale-status METRIC_VERIFIED` PASS（`sceneId` / `runtimeScene` 正确加载、0 console errors） |
| D-08 审查页按 `review-packet/` 为根目录提供服务或受限预览时，A1/B1/B2/B2b 引用 `../../../../04-experiments/...` 的 12 张预览图与 6 个仓库文档链接全部 404（破图）；页面表单在长材料最底部，负责人找不到填写入口 | 负责人无法看到原始 Poisson Mesh 与 Known-Pose 对照证据，也无法顺利完成人工验收 | 4174 以 `review-packet` 为根目录时 54 个本地引用中 23 个 404；改用仓库根服务后 0 失效；审查页缺少顶部导航 | 阻塞人工验收（已修复） | 新增只读本地审查站服务 `scripts/serve_review.py`（`/` 与 `/REVIEW-ENTRY.html` 均返回入口页，flat packet 文件与 R-001 预览白名单挂载，不暴露 `.git`/整仓；`--check` 自检全部本地引用；端口占用时识别已运行实例）与 Windows 启动器 `scripts/open_review.cmd`；`REVIEW-ENTRY.html` 增加顶部固定导航与「去填写判定 ↓」直达按钮，不改任何判定项/单选项/默认留空逻辑 | `python scripts/serve_review.py --check` 全部本地引用 200（36 张图片非空）；`kynorbit-lab/tests/test_review_site.py` 覆盖根路径、别名、白名单、路径穿越拒绝与全部本地引用；`verify_review_packet.py` 0 错误（SHA256SUMS 已重建） |

**已知且本轮有意不改的非阻塞限制（留交人工判断或后续阶段）：**

- 原生 Poisson PLY 原生渲染在 Viewer 中仍为 `DEFERRED`（VS2-05），遵循 Backlog 不擅自扩范围；本轮通过仓库既有原始 Mesh 渲染图解决审查可见性。
- 融合点云 25,217 个（0.749%）离群点拉大 AABB 导致总览主体偏小、点径 `0.12 m` 在远距总览遮挡 GLB：属于真实数据/显示参数特征，不修改 transform、资产或取景算法。

## 8. A4 空白人工验收表

人工验收表见 [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md)，**表单文件作为审查工具快照保留空白**（结论栏未写入本目录）；AI 建议草案见 [HUMAN-ACCEPTANCE-DRAFT.md](HUMAN-ACCEPTANCE-DRAFT.md)（审查时草案快照）。2026-12-27 项目负责人确认接受七项人工确认建议并授权写入验收记录：权威结果记录在 [HUMAN-ACCEPTANCE.json](../../../../09-dashboard/HUMAN-ACCEPTANCE.json) 的 `VS2-04` 条目（PARTIAL；1、3 PASS；2、4、5、6、7 PARTIAL；R-001 维持既有 PARTIAL）；Issue #27 与 #4 保持 OPEN，Stage 2 Gate 保持 NOT_PASSED，PR #40 未合并。

## 9. 复现与文件清单

- [package-validation.json](package-validation.json)：只读 package validation 原始输出。
- [ply-glb-consistency-audit.json](ply-glb-consistency-audit.json)：PLY/GLB 几何一致性只读审计 JSON（[GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md) 为简明结论）。
- [review-captures.json](review-captures.json)：采集环境、视角定义、坐标/尺度绑定、Reference Grid 开关对照与计数、质量表格布局断言、质量报告摘要、每张截图的相机/图层/网格状态、截图 SHA-256。
- `01-*.png` … `07-*.png`：本 README 第 3 节列出的 20 张截图（`01`–`06` 网格关闭；`07-grid-off-*` / `07-grid-on-*` 为网格关/开对照）。
- [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md)：空白人工验收表（审查工具快照，结论留空）。
- [HUMAN-ACCEPTANCE-DRAFT.md](HUMAN-ACCEPTANCE-DRAFT.md)：AI 提议的人工验收建议草案快照（2026-12-27 项目负责人已确认接受并落库；正式结论见 `HUMAN-ACCEPTANCE.json`）。
- [REVIEW-ENTRY.html](REVIEW-ENTRY.html)：统一交互人工审查入口（结论留空，不写入文件）。
- [SHA256SUMS.txt](SHA256SUMS.txt)：本目录除 `SHA256SUMS.txt` 自身外全部 28 个文件的 SHA-256 清单（标准 `sha256sum -c` 格式，UTF-8 LF，不含 BOM）。`.gitattributes` 已对本目录设置 `-text`，在 Windows `core.autocrlf=true` 与 Linux/macOS 下 checkout 后的字节一致，可直接运行 `sha256sum -c SHA256SUMS.txt` 或 `python kynorbit-lab/scripts/verify_review_packet.py` 校验。

## 10. 已知限制

- 截图为 headless Chrome + ANGLE Intel UHD 自动采集，仅作人工审查辅助；不能替代项目负责人在交互式 Viewer 中的目视判断，也不能替代 GPU/交互窗口性能评估。
- 原生 Poisson PLY 不被 Viewer v1 渲染；GLB 预览是 Poisson mesh 的简化派生文件（79,999 三角形）；Mesh 诊断数值对应原始 `meshed-poisson.ply`，不是简化预览 GLB。
- **融合点云离群点**：25,217 点（0.749%）位于 GLB 包围盒外，fused AABB（Runtime 74.27 × 7.21 × 51.95 m）远大于重建网格 AABB（41.58 × 5.65 × 39.68 m）；Viewer 取景按可见对象并集 AABB，导致总览中主体偏小。详见 [GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md)。
- 本次未重跑 COLMAP / Dense MVS / 官方评估；点云指标来自既有 R-001 Independent SfM-Dense 2400 px 证据。
- 截图仅展示静态视角；点云与 GLB 的覆盖范围、对齐观感与可审查性由项目负责人结合交互式 Viewer 判断。若发现可疑错位或缺陷，请直接记入验收表；本审查包未修改任何 transform 或数据。
- **原始 Poisson Mesh 与 Known-Pose 对照渲染证据补充（交叉引用）：** `REVIEW-ENTRY.html` 材料 A/B 引用的 `previews-indep-2400/indep_hi_mesh_*.png`、`previews-indep-2400/indep_hi_fused_clean_*.png`、`compare_indep_2400_*.jpg` 以及 `previews-2400/hi_mesh_*.png`、`hi_fused_raw_*.png`、`hi_fused_clean_*.png` 来自仓库 `04-experiments/R-001-ETH3D/artifacts/`（Open3D 0.20.0 离屏渲染，源坐标 `+Z-up`，视角参数同源 `mesh_preview_meta.json`）。这些是 R-001 历史离线渲染（其中 `*_clean_*` 与 `compare_*` 中的点云栏仅预览做了 SOR，`hi_fused_raw_*` 为未 SOR 原始点云），用于补足 Known-Pose / Independent 与原始 Mesh 对照，不是本轮新 GPU 重建输出；哈希受 `04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt` 保护（`verify_review_packet.py` 已逐张核验），不在本目录 `SHA256SUMS.txt` 重复收录（本目录清单只覆盖本目录内文件）。
