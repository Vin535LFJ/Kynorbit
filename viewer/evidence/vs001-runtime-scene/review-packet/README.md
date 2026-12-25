# VS2-04 人工视觉审查包（VS001 · ETH3D delivery_area）

- 状态：**待项目负责人人工审查（PENDING_PROJECT_OWNER_REVIEW）**。本目录只是自动准备的证据包，**不是人工验收结论**；不改变 R-001 既有 `PARTIAL`、Issue #27、Stage 2 Gate 或任何人工验收状态。
- 生成日期：2026-12-25
- 仓库基线：`master` @ `9254c4a488c0b98ab487136d4faed1c3b881a7e5`；工作分支 `docs/vs2-04-review-packet`（未合并，待 PR 审核）。
- 许可与位置：ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅限非商业研究用途（`RESEARCH_ONLY`，未授权商业使用）。真实 Scene Package 位于仓库外 `D:/KynorbitScenes/vs001-delivery-area-runtime`（约 306 MiB）；本目录不复制真实数据或 306 MiB package 到 Git。
- Viewer 代码说明：相对 `master` 仅有只读审查辅助改动——`window.__KYNORBIT_VIEW__.setView(name)` 视图预设（供本审查脚本可复现取景）与 Runtime Scene 面板新增 `Scale source` 显示；不改变数据、坐标转换或编辑能力。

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

在交互式浏览器窗口打开 `http://127.0.0.1:4173/?package=/package/`（不是 headless 截图）。操作：左键拖动旋转，滚轮缩放，右键拖动平移；Layers 复选框可切换 fused 点云与 GLB 预览；原生 Poisson PLY 显示 `not rendered`（Viewer v1 不支持）；顶部有 `Fit view` / `Reset camera`。

## 3. A3 多视角证据

自动采集命令（headless Chrome 仅用于生成证据，不替代项目负责人在交互式 Viewer 中的独立目视审查）：

```bash
cd viewer
node scripts/review-packet.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime \
  --out-dir evidence/vs001-runtime-scene/review-packet
```

- 环境：Windows win32；Node v22.23.4；Chrome 159.0.8154.58（headless）；WebGL 2.0，ANGLE Intel UHD Graphics（D3D11）。
- 自动断言：每次采集 `status = ready`、`runtimeScene.status = loaded`、0 console errors、`errors = []`；唯一 warning 是原生 Poisson PLY `UNSUPPORTED_REPRESENTATION`（已知限制）。完整相机/图层状态见 [review-captures.json](review-captures.json)。
- 视角定义（Runtime +Y-up 坐标下相机相对目标的偏移方向）：`iso [1, 0.75, 1]`、`front [0, 0, 1]`、`right [1, 0, 0]`、`top [0, 1, 0.05]`（近垂直俯视）。取景基于全部已加载对象的包围盒，切换图层不改变相机，便于同一视角直接对照。场景中 20×20 网格是 Viewer 自带的 `GridHelper` 参考线（位于 y=0），不属于数据。

| 审查项（计划 A3） | 文件 | 说明 |
|---|---|---|
| 1. 总览视角（点云 + GLB 同时显示） | [01-overview-both-iso.png](01-overview-both-iso.png) | 默认等轴视角，含侧栏 Scene / Runtime Scene / Layers |
| 2. 点云单独显示（隐藏 GLB） | [02-pointcloud-front.png](02-pointcloud-front.png)、[02-pointcloud-right.png](02-pointcloud-right.png)、[02-pointcloud-top.png](02-pointcloud-top.png)、[02-pointcloud-iso.png](02-pointcloud-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于观察孔洞、漂浮点、边界缺失和噪声 |
| 3. GLB 预览单独显示（隐藏点云） | [03-glb-front.png](03-glb-front.png)、[03-glb-right.png](03-glb-right.png)、[03-glb-top.png](03-glb-top.png)、[03-glb-iso.png](03-glb-iso.png) | 前 / 侧 / 顶 / 等轴视角，用于检查表面连续性、孔洞、膨胀、异常网格和裁剪边界 |
| 4. 双层对照（重新同时显示） | [04-both-front.png](04-both-front.png)、[04-both-right.png](04-both-right.png)、[04-both-top.png](04-both-top.png)、[04-both-iso.png](04-both-iso.png) | 与单层视图同一相机，用于观察点云与 GLB 的平移、旋转、尺度是否对齐 |
| 5. 坐标与尺度 | [05-coordinate-scale-panels.png](05-coordinate-scale-panels.png) | Scene 面板：源 `right_handed / +Z / m`；Runtime Scene 面板：`v0001`、`METRIC_VERIFIED`、`Scale source`（含 `scan_alignment.mlp` 依据）、`+Y up · m`、3 objects |
| 6. 质量证据 | [06-quality-pointcloud.png](06-quality-pointcloud.png)、[06-quality-mesh.png](06-quality-mesh.png) | 两份独立报告卡片；点云报告只属于 fused point cloud，Mesh 报告只有网格诊断，两份均为 `Human acceptance: PENDING` |

## 4. 坐标与尺度证据（来自包内文件与 Viewer 面板）

- 源 Scene Manifest：`scene_id = g3-r001-delivery-area-independent-2400`；坐标系 `eth3d_delivery_area_reference`，`right_handed`，`+Z up`，单位 `m`。
- Runtime Scene：`v0001`；坐标系 `kynorbit_runtime_y_up`，`right_handed`，`+Y up`，单位 `m`；`scale_status = METRIC_VERIFIED`。
- `scale_source`（`runtime-scene.json` 原文）：`ETH3D delivery_area scan_alignment.mlp and official metric scan reference; independent SfM camera-center alignment evidence recorded in R-001 G0 closeout.`
- 3 个对象 `local_transform`：`translation = [0, 0, 0]`，`scale = [1, 1, 1]`，四元数（wxyz）`[0.7071067811865476, -0.7071067811865476, 0, 0]`（绕 X 轴 -90°，把源 +Z 映射为 Runtime +Y）。
- 哈希绑定：`runtime-scene.json.source.scene_manifest_sha256 = 799a0d6f…`，与 `scene.json` 实际 SHA-256 一致。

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

**归属说明：** ETH3D F1 / Accuracy / Completeness 只属于 fused point cloud，**不得标给 Mesh**；Viewer 的 Quality Reports 卡片也分别显示 `Point-cloud geometry metrics — applies to the fused point cloud asset only.` 与 `Mesh diagnostics only — official fused-point-cloud F1 does not apply to Mesh.`。`06-quality-mesh.png` 中表格最右列（Family）受侧栏宽度限制在卡片右缘被截断，指标名/数值/单位/容差与完整字段见 `review-captures.json`。

## 6. 自动检查结果（非人工验收）

- Viewer：`status = ready`，`webgl2 = true`，`runtimeScene = { status: loaded, sceneVersion: v0001, objectCount: 3, scaleStatus: METRIC_VERIFIED, upAxis: +Y }`，`qualityReportCount = 2`，`errors = []`，`console_errors = []`。
- 资产：fused 点云 loaded（3,368,012 点，SHA-256 匹配）；派生 GLB 预览 loaded（79,999 三角形，SHA-256 匹配）；原生 Poisson PLY unsupported（`mesh/ply is not rendered by Viewer v1`）。
- 本次采集记录的 headless 性能参考：`coldLoadMs = 2488.8`，`fps = 33.82`（ANGLE Intel UHD，headless；不代表 RTX 4060 或交互窗口帧率，仅记录）。

## 7. A4 空白人工验收表

人工验收表见 [HUMAN-ACCEPTANCE-FORM.md](HUMAN-ACCEPTANCE-FORM.md)，**所有结论栏均为空白**，由项目负责人独立填写。本地 AI 没有填写任何 PASS / PARTIAL / FAIL，没有修改 `09-dashboard/HUMAN-ACCEPTANCE.json`，没有关闭 Issue #27，也没有改变 Stage 2 Gate 或 R-001 既有 `PARTIAL` 结论。

建议审查流程：先按第 2 节在交互式 Viewer 中独立浏览（可多角度旋转、缩放、开关图层），再用本目录截图作对照，最后填写验收表。阶段 B 的状态同步将在收到项目负责人明确结论后以独立 PR 执行。

## 8. 复现与文件清单

- [package-validation.json](package-validation.json)：只读 package validation 原始输出。
- [review-captures.json](review-captures.json)：采集环境、视角定义、坐标/尺度绑定、质量报告摘要、每张截图的相机与图层状态、截图 SHA-256。
- `01-*.png` … `06-*.png`：本 README 第 3 节列出的 16 张截图。
- [SHA256SUMS.txt](SHA256SUMS.txt)：本目录证据文件的 SHA-256 清单。

## 9. 已知限制

- 截图为 headless Chrome + ANGLE Intel UHD 自动采集，仅作人工审查辅助；不能替代项目负责人在交互式 Viewer 中的目视判断，也不能替代 GPU/交互窗口性能评估。
- 原生 Poisson PLY 不被 Viewer v1 渲染；GLB 预览是 Poisson mesh 的简化派生文件（79,999 三角形）；Mesh 诊断数值对应原始 `meshed-poisson.ply`，不是简化预览 GLB。
- 本次未重跑 COLMAP / Dense MVS / 官方评估；点云指标来自既有 R-001 Independent SfM-Dense 2400 px 证据。
- 截图仅展示静态视角；点云与 GLB 的覆盖范围、对齐观感与可审查性由项目负责人结合交互式 Viewer 判断。若发现可疑错位或缺陷，请直接记入验收表；本审查包未修改任何 transform 或数据。
