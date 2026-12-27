# VS2-04 人工视觉审查包（VS001 · ETH3D delivery_area）

- **统一交互审查入口（推荐）：** [REVIEW-ENTRY.html](REVIEW-ENTRY.html) —— 浏览器中按「融合点云 / Poisson Mesh 与 GLB / Runtime Scene 与 Viewer」三组集中展示证据，判定项 1–7 与 [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md) 完全一致；所有结论默认留空，只生成可复制的决定摘要，不写任何状态文件。
- 本机交互式真实 Viewer（审查期间如已在本地后台启动）：`http://127.0.0.1:4173/?package=/package/`（重启方法见第 2 节）。
- 状态：**待项目负责人人工审查（PENDING_PROJECT_OWNER_REVIEW）**。本目录只是自动准备的证据包，**不是人工验收结论**；不改变 R-001 既有 `PARTIAL`、Issue #27、Stage 2 Gate 或任何人工验收状态。
- 更新日期：2026-12-27（新增统一交互入口、更新合并后分支/提交说明；截图证据与 2026-12-25 审查包一致）。
- 仓库基线说明：20 张截图与审查包证据原始采集于 `master` `5316680f6b5d5d126f08bfff3469d0398eade57b`（其后经 `fix/vs2-04-review-corrections` 分支 **PR #32** 合入，**PR #32 已合并**，merge commit `95a45037`）。当前入口核对基线为 `master` `cc6a4764792928ac5a388732781164cce155a429`（Portal V3.3 已合并上线）；Scene Package 本身未重跑或修改。
- 许可与位置：ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅限非商业研究用途（`RESEARCH_ONLY`，未授权商业使用）。真实 Scene Package 位于仓库外 `D:/KynorbitScenes/vs001-delivery-area-runtime`（约 306 MiB）；本目录不复制真实数据或 306 MiB package 到 Git。
- Viewer 代码说明：PR #32 的只读审查辅助改动（**已合并入当前 master**）——`window.__KYNORBIT_VIEW__.setView(name)` 视图预设、Runtime Scene 面板 `Scale source` 显示、**Reference Grid（默认关闭，顶部 `Reference grid` 开关，非 Scene Asset）**、质量报告表格列宽修复（不再截断 Family 列）、以及 `window.__KYNORBIT_VIEW__.setGrid(enabled)`；不改变数据、坐标转换或编辑能力。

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

**Reference Grid 说明：** 顶部 `Reference grid` 复选框默认不勾选，避免网格线遮挡重建资产。开启后显示 1 m 单元格的参考网格（放在全部已加载对象包围盒的最低面，按 XZ 足迹居中；当前 package 因融合点云离群点，足迹 74.27 m → 75×75 格、75 m 见方，位置 `[-20.802, -5.742, -15.209]` Runtime 坐标）。网格是纯显示辅助：**不属于 Scene Asset**，不出现在 Layers 面板，不计入 `visibleObjectCount`、Runtime Scene 对象数（3）或质量报告统计（2）。

## 3. A3 多视角证据（20 张截图 + JSON）

自动采集命令（headless Chrome 仅用于生成证据，不替代项目负责人在交互式 Viewer 中的独立目视审查）：

```bash
cd viewer
node scripts/review-packet.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime \
  --out-dir evidence/vs001-runtime-scene/review-packet
```

- 环境：Windows win32；Node v22.23.4；Chrome 159.0.8154.58（headless）；WebGL 2.0，ANGLE Intel UHD Graphics（D3D11）。
- 自动断言：每次采集 `status = ready`、`runtimeScene.status = loaded`、0 console errors、`errors = []`；唯一 warning 是原生 Poisson PLY `UNSUPPORTED_REPRESENTATION`（已知限制）。完整相机/图层/网格状态见 [review-captures.json](review-captures.json)。
- 视角定义（Runtime +Y-up 坐标下相机相对目标的偏移方向）：`iso [1, 0.75, 1]`、`front [0, 0, 1]`、`right [1, 0, 0]`、`top [0, 1, 0.05]`（近垂直俯视）。取景基于全部已加载对象的包围盒，切换图层不改变相机，便于同一视角直接对照。
- **默认关闭参考网格**：`01`–`06` 全部截图在网格关闭（默认）状态下采集；`07-grid-off-*` / `07-grid-on-*` 为同一相机、同一图层下的网格关/开对照。

| 审查项（计划 A3） | 文件 | 说明 |
|---|---|---|
| 1. 总览视角（点云 + GLB 同时显示） | [01-overview-both-iso.png](01-overview-both-iso.png) | 默认等轴视角，网格关闭，含侧栏 Scene / Runtime Scene / Layers |
| 2. 点云单独显示（隐藏 GLB） | [02-pointcloud-front.png](02-pointcloud-front.png)、[02-pointcloud-right.png](02-pointcloud-right.png)、[02-pointcloud-top.png](02-pointcloud-top.png)、[02-pointcloud-iso.png](02-pointcloud-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于观察孔洞、漂浮点、边界缺失和噪声 |
| 3. GLB 预览单独显示（隐藏点云） | [03-glb-front.png](03-glb-front.png)、[03-glb-right.png](03-glb-right.png)、[03-glb-top.png](03-glb-top.png)、[03-glb-iso.png](03-glb-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于检查表面连续性、孔洞、膨胀、异常网格和裁剪边界 |
| 4. 双层对照（重新同时显示） | [04-both-front.png](04-both-front.png)、[04-both-right.png](04-both-right.png)、[04-both-top.png](04-both-top.png)、[04-both-iso.png](04-both-iso.png) | 与单层视图同一相机，用于观察点云与 GLB 的平移、旋转、尺度是否对齐 |
| 5. 坐标与尺度 | [05-coordinate-scale-panels.png](05-coordinate-scale-panels.png) | Scene 面板：源 `right_handed / +Z / m`；Runtime Scene 面板：`v0001`、`METRIC_VERIFIED`、`Scale source`（含 `scan_alignment.mlp` 依据）、`+Y up · m`、3 objects |
| 6. 质量证据 | [06-quality-pointcloud.png](06-quality-pointcloud.png)、[06-quality-mesh.png](06-quality-mesh.png) | 两份独立报告卡片；点云报告只属于 fused point cloud，Mesh 报告只有网格诊断，两份均为 `Human acceptance: PENDING`；Family 列完整可见（见第 5 节） |
| 7. Reference Grid 关/开对照（双层，同相机） | [07-grid-off-both-iso.png](07-grid-off-both-iso.png)、[07-grid-on-both-iso.png](07-grid-on-both-iso.png)、[07-grid-off-both-top.png](07-grid-off-both-top.png)、[07-grid-on-both-top.png](07-grid-on-both-top.png) | 等轴与俯视两组同相机对照：关闭（默认，与 `04-both-*` 一致）vs 开启 1 m 参考网格；开启时 `visibleObjectCount` 仍为 3、Runtime Scene 对象 3、质量报告 2、Layers 卡片 3，证明网格不是 Scene Asset 且不参与统计 |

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

独立审计文件：[ply-glb-consistency-audit.json](ply-glb-consistency-audit.json)（SHA-256 `922b74bef1b24daace1ff666840f609360848c419073e0bcbb80219da1414d5b`）；简明结论见 [GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md)。审计只读（`read_only = true`、`transforms_modified = false`），未修改任何 transform 或 scale。

**结论（自动审计事实，非人工验收结论）：**

1. **Runtime Transform 一致**：3 个对象共享同一刚体旋转（绕 X 轴 −90°，源 `+Z` → Runtime `+Y`），`scale = [1,1,1]`、`translation = [0,0,0]`，四元数范数与行列式均为 1；GLB 节点无额外变换。不存在旋转/尺度/平移错位。
2. **GLB 预览未丢失主体区域**：GLB 与源 Poisson PLY 的 Runtime 包围盒各轴差 ≤ 2.25 cm（抽稀导致，`max_abs_min_delta = 0.022478 m`、`max_abs_max_delta = 0.019351 m`，AABB IoU 0.9944）；99.251% 融合点位于 GLB 包围盒内；0.5 m 体素下 97.10% 融合点落在 GLB 顶点占据的体素内、97.93% GLB 体素与融合点云重合。
3. **包围盒差异是真实重建数据限制**：融合点云有 25,217 点（0.749%）落在 GLB 包围盒外（最远源坐标 x = −57.939 m、y = 41.184 m），把 fused AABB 撑大到 74.27 × 51.95 × 7.21 m（源坐标），而 Poisson/GLB 为 41.60 × 39.70 × 5.67 m。这不是预览生成丢失主体，也不是变换错误。
4. **影响与限制**：Viewer 的 Fit view / 审查视角按可见对象并集 AABB 取景，融合点云离群点会使总览中主体偏小；已列入人工验收限制（第 10 节），本次未修改相机取景算法。

## 7. 自动检查结果（非人工验收）

- Viewer：`status = ready`，`webgl2 = true`，`runtimeScene = { status: loaded, sceneVersion: v0001, objectCount: 3, scaleStatus: METRIC_VERIFIED, upAxis: +Y }`，`qualityReportCount = 2`，`errors = []`，`console_errors = []`。
- 资产：fused 点云 loaded（3,368,012 点，SHA-256 匹配）；派生 GLB 预览 loaded（43,873 顶点 / 79,999 三角形，SHA-256 匹配）；原生 Poisson PLY unsupported（`mesh/ply is not rendered by Viewer v1`）。
- Reference Grid：默认 `enabled = false`（复选框未勾选）；开启后 `enabled = true`、`sizeMeters = 75`、`divisions = 75`、`cellSizeMeters = 1`、`position = [-20.802, -5.742, -15.209]`；开启时 `visibleObjectCount = 3`、Runtime Scene `objectCount = 3`、`qualityReportCount = 2`、Layers 卡片数 3（与关闭时相同）；网格开/关截图 SHA-256 不同（`07-grid-off-both-iso.png` = `b39bfb3c…` vs `07-grid-on-both-iso.png` = `ab76de63…`；top 组 `b9bb01c8…` vs `80eba92b…`）；采集结束已恢复关闭。
- 质量表格布局：两张卡片 `clientWidth = 371`、`scrollWidth = 371`、`overflowPx = 0`。
- 本次采集记录的 headless 性能参考：`coldLoadMs = 2163.3`，`fps = 26.09`（ANGLE Intel UHD，headless；不代表 RTX 4060 或交互窗口帧率，仅记录；与 VS2-03 的 951 ms / 21.64 不是同一批次运行）。

## 8. A4 空白人工验收表

人工验收表见 [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md)，**所有结论栏均为空白**，由项目负责人独立填写。本地 AI 没有填写任何 PASS / PARTIAL / FAIL，没有修改 `09-dashboard/HUMAN-ACCEPTANCE.json`，没有关闭 Issue #27，也没有改变 Stage 2 Gate 或 R-001 既有 `PARTIAL` 结论。

建议审查流程：先按第 2 节在交互式 Viewer 中独立浏览（可多角度旋转、缩放、开关图层，并按需打开 `Reference grid`），再用本目录截图作对照，最后填写验收表。阶段 B 的状态同步将在收到项目负责人明确结论后以独立 PR 执行。

## 9. 复现与文件清单

- [package-validation.json](package-validation.json)：只读 package validation 原始输出。
- [ply-glb-consistency-audit.json](ply-glb-consistency-audit.json)：PLY/GLB 几何一致性只读审计 JSON（[GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md) 为简明结论）。
- [review-captures.json](review-captures.json)：采集环境、视角定义、坐标/尺度绑定、Reference Grid 开关对照与计数、质量表格布局断言、质量报告摘要、每张截图的相机/图层/网格状态、截图 SHA-256。
- `01-*.png` … `07-*.png`：本 README 第 3 节列出的 20 张截图（`01`–`06` 网格关闭；`07-grid-off-*` / `07-grid-on-*` 为网格关/开对照）。
- [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md)：空白人工验收表（结论留空）。
- [SHA256SUMS.txt](SHA256SUMS.txt)：本目录证据文件的 SHA-256 清单。

## 10. 已知限制

- 截图为 headless Chrome + ANGLE Intel UHD 自动采集，仅作人工审查辅助；不能替代项目负责人在交互式 Viewer 中的目视判断，也不能替代 GPU/交互窗口性能评估。
- 原生 Poisson PLY 不被 Viewer v1 渲染；GLB 预览是 Poisson mesh 的简化派生文件（79,999 三角形）；Mesh 诊断数值对应原始 `meshed-poisson.ply`，不是简化预览 GLB。
- **融合点云离群点**：25,217 点（0.749%）位于 GLB 包围盒外，fused AABB（Runtime 74.27 × 7.21 × 51.95 m）远大于重建网格 AABB（41.58 × 5.65 × 39.68 m）；Viewer 取景按可见对象并集 AABB，导致总览中主体偏小。详见 [GEOMETRY-AUDIT.md](GEOMETRY-AUDIT.md)。
- 本次未重跑 COLMAP / Dense MVS / 官方评估；点云指标来自既有 R-001 Independent SfM-Dense 2400 px 证据。
- 截图仅展示静态视角；点云与 GLB 的覆盖范围、对齐观感与可审查性由项目负责人结合交互式 Viewer 判断。若发现可疑错位或缺陷，请直接记入验收表；本审查包未修改任何 transform 或数据。
