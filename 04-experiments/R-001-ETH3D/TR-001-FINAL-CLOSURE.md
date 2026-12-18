# R-001 Final Closure（TR-001，2026-12-17）

- **任务：** TR-001 — R-001 传统 SfM / MVS 基线最终收口
- **数据集：** `DS-ETH3D / delivery_area`（44 图，`archive-pair-acquired-2026-12-16`，CC BY-NC-SA 4.0，研究用途）
- **角色：** `HISTORICAL_DEV_BASELINE`（非 held-out）
- **收口状态：** 数值实验、点云/Mesh 分离报告、预览、资源报告、Scene Package 与复现命令全部就绪；用户视觉验收已于 2026-12-18 记录为 **PARTIAL**（`R-001-VISUAL` known_pose/independent_sfm 均 PARTIAL；`R-001-MESH-GATE` PARTIAL），记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`；AI 不得把人工结论改写为 PASS。

## 1. 交付物索引

| 交付物 | 位置 |
|---|---|
| 官方 fused 点云评价（4 次运行，分开记账） | `artifacts/evaluation-1200/results.json`、`artifacts/evaluation-2400/results.json`、`artifacts/independent-dense-1200/evaluation/results.json`、`artifacts/independent-dense-2400/evaluation/results.json` |
| 完整收口报告（环境、命令、日志、失败记录、限制） | [G0-CLOSEOUT-REPORT.md](G0-CLOSEOUT-REPORT.md) |
| 验收清单（含未完成项） | [ACCEPTANCE.md](ACCEPTANCE.md) |
| 本机稠密结果与资源 | [LOCAL-DENSE-RESULTS.md](LOCAL-DENSE-RESULTS.md) |
| 预览图（Known-Pose 1200/2400、Independent 1200/2400） | `artifacts/previews-1200/`、`artifacts/previews-2400/`、`artifacts/previews-indep-1200/`、`artifacts/previews-indep-2400/` |
| Scene Package（点云 + Mesh + 分离质量报告） | `D:/KynorbitScenes/r001-delivery-area-independent-2400-v2/`（本地，不入 Git） |
| Scene Package 规格与构建证据 | [independent-2400.spec.json](scene-packages/independent-2400.spec.json)、[independent-2400.build-evidence.json](scene-packages/independent-2400.build-evidence.json) |
| 数据完整性 / 预检 | `05-datasets/reports/DS-ETH3D/delivery_area.integrity.json`、`05-datasets/reports/DS-ETH3D/delivery_area.preflight.json` |
| 冻结 Dev split | `05-datasets/splits/eth3d-delivery-area-dev-v1.json` |

## 2. 点云评价（官方 ETH3D evaluator，仅 `fused.ply`）

固定 evaluator：ETH3D/multi-view-evaluation commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`，镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`；真值 `scan1.ply` + `scan2.ply` + 原始 `scan_alignment.mlp`；容差 1 / 2 / 5 / 10 / 20 / 50 cm。

| 路线（独立运行） | F1 @ 1 / 2 / 5 / 10 / 20 / 50 cm |
|---|---|
| Known-Pose Dense 1200 px | 0.238976 / 0.503990 / 0.751091 / 0.847509 / 0.915640 / 0.972993 |
| Known-Pose Dense 2400 px | 0.459391 / 0.669326 / 0.820659 / 0.889868 / 0.936371 / 0.981741 |
| Independent SfM → Dense 1200 px | 0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127 |
| Independent SfM → Dense 2400 px | 0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631 |

四行是四次独立运行，只引用各自运行数值，不合并、不 pooled。

## 3. Mesh 报告（与点云严格分离）

- 官方 ETH3D evaluator **不评价 Poisson Mesh**；fused F1 不得用于 Mesh 质量结论。
- Mesh 质量报告：`D:/KynorbitScenes/r001-delivery-area-independent-2400-v2/reports/quality-mesh.json`（`evaluated_representation = mesh`，17 项诊断指标：顶点/三角面、水密性、流形性、边界环、连通分量、面积、零面积比例、来源点云 SOR 诊断等）。
- 点云质量报告：`.../reports/quality-pointcloud.json`（`evaluated_representation = point_cloud`，18 项官方 Accuracy / Completeness / F1）。
- 诊断结论（详见 [G0-CLOSEOUT-REPORT.md](G0-CLOSEOUT-REPORT.md) §9.3）：Poisson Mesh 非水密，存在孔洞与边缘外扩；2400 px 主表面更连通但 AABB 与总面积显著增大。Mesh 的独立质量门槛仍待用户/项目定义。

## 4. 资源与运行报告

| 运行 | 总耗时（重建+评价） | 峰值显存 | 备注 |
|---|---|---:|---|
| Independent Sparse（CPU） | 约 4 分 04 秒 | — | 44/44 注册，15,773 点 |
| Known-Pose 1200 | 约 6 分 | 535 MiB | 919,083 点 |
| Known-Pose 2400 | 约 19 分 | 1979 MiB | 3,327,898 点 |
| Independent 1200 | 约 9 分 15 秒 | 511 MiB | 930,779 点；内嵌 evaluator build 因离线网络失败，评价单独执行（原 manifest 保留 FAILED） |
| Independent 2400 | 约 17 分 50 秒 | 1979 MiB | 3,368,012 点 |

逐运行 `run_manifest.json`、日志、`resource-monitor.csv` 见 `artifacts/*/` 与 [G0-CLOSEOUT-REPORT.md](G0-CLOSEOUT-REPORT.md) §10–§11。

## 5. 可复现命令

```bash
# 1) 数据解析（复用本机已有数据，不重新下载）
KYNORBIT_DATA_ROOT=D:/KynorbitData python kynorbit-lab/scripts/dataset_manager.py resolve \
  --dataset-id DS-ETH3D --subset delivery_area

# 2) 校验 Scene Package（点云与 Mesh 质量报告分离）
python kynorbit-lab/scripts/validate_scene_package.py \
  D:/KynorbitScenes/r001-delivery-area-independent-2400-v2

# 3) 通过 Runner v0 从 Run Spec 重建 Scene Package（示例见 schemas/fixtures/valid/run-spec.valid.json）
python kynorbit-lab/scripts/kynorbit_runner.py \
  --run-spec <run-spec.json> --runs-root D:/KynorbitRuns --data-root D:/KynorbitData

# 4) 浏览器 Viewer 打开包（需先在 viewer/ 执行 npm ci && npm run build）
node viewer/server/serve.mjs --package-root D:/KynorbitScenes/r001-delivery-area-independent-2400-v2 \
  --dist-dir viewer/dist --port 4173
# 打开 http://127.0.0.1:4173/?package=/package/
```

原始重建命令（Sparse / Dense / 官方评价）见 [G0-CLOSEOUT-REPORT.md](G0-CLOSEOUT-REPORT.md) 附录 A；原始归档与运行目录位于 `D:/KynorbitData/ETH3D/` 与 `D:/KynorbitRuns/R001/`，不入 Git。

## 6. 状态与未决事项

- **TR-001 技术侧：完成。** 官方 fused 点云评价、点云/Mesh 分离报告、预览图、资源与运行报告、Scene Package、可复现命令均已具备。
- **用户视觉验收：`PARTIAL`（2026-12-18）。** 用户通过人工验收包给出：`R-001-VISUAL` known_pose = PARTIAL，independent_sfm = PARTIAL（Known-Pose 1200 / Independent 1200 覆盖不全、2400 更好；不是完整 PASS）。记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`；AI 侧观察不替代人工结论。
- **Mesh 质量门槛：`PARTIAL`（2026-12-18）。** `R-001-MESH-GATE` = PARTIAL：Mesh 仅作为展示资产带保留地接受（非水密、有孔洞、边缘外扩），未定义定量 Mesh 门槛，不用于几何测量或打印；官方 fused F1 不适用于 Poisson Mesh。
- **已知限制：** 见 [G0-CLOSEOUT-REPORT.md](G0-CLOSEOUT-REPORT.md) §11；ETH3D 数据仅限非商业研究用途。
