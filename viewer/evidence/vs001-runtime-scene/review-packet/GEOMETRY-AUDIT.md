# PLY / GLB 几何一致性只读审计（VS001 · ETH3D delivery_area）

- 审计日期：2026-12-25
- 审计对象：`D:/KynorbitScenes/vs001-delivery-area-runtime`（仓库外真实 Scene Package，ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅非商业研究）
- 审计性质：**只读自动审计**。`read_only = true`、`transforms_modified = false`；未修改任何 transform、scale、数据或质量报告。本文件不是人工验收结论；2026-12-27 项目负责人人工验收记录为 VS2-04 = PARTIAL（见 `09-dashboard/HUMAN-ACCEPTANCE.json`），Stage 2 Gate 仍为 NOT_PASSED，R-001 维持既有 PARTIAL。
- 独立审计 JSON：[ply-glb-consistency-audit.json](ply-glb-consistency-audit.json)（SHA-256 `922b74bef1b24daace1ff666840f609360848c419073e0bcbb80219da1414d5b`）
- 复现命令（stdlib only，本机约 96 秒）：

```bash
python kynorbit-lab/scripts/audit_ply_glb_consistency.py \
  --package-root D:/KynorbitScenes/vs001-delivery-area-runtime \
  --out viewer/evidence/vs001-runtime-scene/review-packet/ply-glb-consistency-audit.json
```

## 1. 结论摘要

1. **Runtime Transform 一致，无旋转/尺度/平移错位。** `runtime-scene.json` 的 3 个对象共享同一 `local_transform`：`translation = [0, 0, 0]`、`scale = [1, 1, 1]`、四元数（wxyz）`[0.7071067811865476, -0.7071067811865476, 0, 0]`（绕 X 轴 −90°，把源 `+Z-up` 映射为 Runtime `+Y-up`）。四元数范数 = 1、旋转矩阵行列式 = 1、正交误差 ≈ 0；GLB 节点没有额外 `translation/rotation/scale/matrix`（`node_transforms = []`）。
2. **GLB 预览生成没有丢失主体区域。** 预览 GLB 与它的源 Poisson PLY 在 Runtime 坐标系下包围盒各轴差 ≤ 2.25 cm（`max_abs_min_delta = 0.022478 m`，`max_abs_max_delta = 0.019351 m`），AABB IoU 0.9944；这是 9,554,102 → 79,999 三角形二次误差抽稀造成的正常收缩。3,368,012 个融合点中 **99.251%** 位于 GLB 包围盒内；0.5 m 体素下 **97.10%** 的融合点落在 GLB 顶点占据的体素内，**97.93%** 的 GLB 占据体素与融合点云重合。
3. **包围盒差异来自真实重建数据限制，而非预览或变换缺陷。** 融合点云有 **25,217 点（0.749%）** 落在 GLB 包围盒之外，最远把 AABB 撑到源坐标 `x = -57.939 m`、`y = 41.184 m`；这些稀疏离群点把融合点云 AABB 扩大到 `74.27 × 51.95 × 7.21 m`（源坐标），而 Poisson 网格 / GLB 约 `41.60 × 39.70 × 5.67 m`。Poisson 表面裁剪（SurfaceTrimmer）不覆盖这些低密度离群区域，属正常行为。
4. **对审查的实际影响（列入人工验收限制）。** Viewer 的 Fit view 与审查相机预设按全部可见对象的并集 AABB 取景，融合点云的离群点会放大取景范围，使总览截图中主体显得偏小。这是相机取景现象，不是变换或尺度错误；本次未修改相机取景、transform 或 scale。

## 2. 包围盒 / 中心点 / 轴向尺寸（米，保留 3 位小数）

源坐标系（`eth3d_delivery_area_reference`，右手，`+Z-up`，`m`）：

| 资产 | min (x, y, z) | max (x, y, z) | 中心 (x, y, z) | 轴向尺寸 (x, y, z) |
|---|---|---|---|---|
| fused PLY（3,368,012 点） | (-57.939, -10.766, -5.742) | (16.334, 41.184, 1.464) | (-20.802, 15.209, -2.139) | (74.273, 51.949, 7.206) |
| Poisson PLY（4,820,312 顶点） | (-25.785, -10.311, -5.295) | (15.820, 29.389, 0.375) | (-4.983, 9.539, -2.460) | (41.604, 39.700, 5.670) |
| preview GLB（43,873 顶点） | (-25.762, -10.295, -5.290) | (15.816, 29.384, 0.356) | (-4.973, 9.545, -2.467) | (41.578, 39.679, 5.645) |

Runtime 坐标系（`kynorbit_runtime_y_up`，右手，`+Y-up`，`m`，已应用对象 `local_transform`）：

| 资产 | min (x, y, z) | max (x, y, z) | 中心 (x, y, z) | 轴向尺寸 (x, y, z) |
|---|---|---|---|---|
| fused PLY | (-57.939, -5.742, -41.184) | (16.334, 1.464, 10.766) | (-20.802, -2.139, -15.209) | (74.273, 7.206, 51.949) |
| Poisson PLY | (-25.785, -5.295, -29.389) | (15.820, 0.375, 10.311) | (-4.983, -2.460, -9.539) | (41.604, 5.670, 39.700) |
| preview GLB | (-25.762, -5.290, -29.384) | (15.816, 0.356, 10.295) | (-4.973, -2.467, -9.545) | (41.578, 5.645, 39.679) |

轴向映射验证：源 `+Z` 经 Runtime 旋转后为 Runtime `+Y`；fused 源 Z 尺寸 7.206 m = Runtime Y 尺寸 7.206 m；源 Y 尺寸 51.949 m = Runtime Z 尺寸 51.949 m。

## 3. 差异对比（Runtime 坐标系，候选 − 参考）

| 对比 | max abs min Δ (m) | max abs max Δ (m) | max abs 中心 Δ (m) | max abs 尺寸 Δ (m) | AABB IoU |
|---|---:|---:|---:|---:|---:|
| preview GLB vs Poisson PLY（同源派生） | 0.022478 | 0.019351 | 0.009328 | 0.026301 | 0.994425 |
| preview GLB vs fused PLY（渲染对照） | 32.176132 | 1.108219 | 15.828785 | 32.694694 | 0.334965 |
| fused PLY vs Poisson PLY | 32.153654 | 1.088868 | 15.819457 | 32.668393 | 0.336843 |

## 4. 主体区域覆盖估计

- 融合点云分布（Runtime，0.05 m 直方图分位估计）：X 轴 p0.1% = -44.864、p0.5% = -28.064、p1% = -22.014、p5% = -12.814、p50% = -1.964、p95% = 7.786、p99% = 12.386、p99.9% = 15.286 m。GLB X 轴 p0.5% = -21.487、p50% = -1.337、p95% = 10.313、p99.9% = 15.613 m。两端尾部差异来自融合点云的稀疏离群点。
- 融合点位于 GLB 包围盒内：3,342,795 / 3,368,012 = **99.2513%**；盒外 25,217 点（0.7487%）。
- 体素覆盖（体素键 = `floor(coord / size)`，比较融合点与 GLB 顶点）：

| 体素尺寸 | 融合点落在 GLB 占据体素的比例 | GLB 占据体素与融合点云重合比例 |
|---:|---:|---:|
| 0.25 m | 81.47% | 95.86% |
| 0.50 m | 97.10% | 97.93% |
| 1.00 m | 98.24% | 98.79% |

## 5. 审计阈值与判定

| 判定 | 阈值 | 实测 | 结果 |
|---|---|---|---|
| GLB 未丢失主体 | 融合点在 GLB AABB 内 ≥ 99%；0.5 m 体素双向覆盖 ≥ 95%；GLB 与 Poisson 包围盒差 ≤ 0.05 m | 99.251%；97.10% / 97.93%；≤ 0.0225 m | `glb_preview_preserves_main_body = true`，`glb_preview_generation_lost_main_body = false` |
| Runtime Transform 一致 | 共享同一变换；刚体；scale = 1；translation = 0；+Z→+Y；GLB 节点无额外变换 | 全部满足 | `runtime_transform_consistent = true` |
| 存在实际重建限制 | 融合点云盒外点比例 > 0.5% | 0.749% | `actual_reconstruction_limitation = true` |

## 6. 哈希绑定（全部一致）

- `scene.json` `799a0d6f…` 与 `runtime-scene.json.source.scene_manifest_sha256` 一致。
- `assets/independent-2400-fused.ply` `cce2fc0d…`、`assets/independent-2400-poisson.ply` `a18f0931…`、`assets/independent-2400-poisson-preview.glb` `5b40a394…` 均与各自 Asset Manifest 一致；GLB 的 `derived_from.source_sha256` 与 Poisson PLY 一致。

## 7. 列入人工验收的已知限制（证据事实，非人工结论）

1. 融合点云含 25,217 个（0.749%）盒外离群点，其 AABB（Runtime `74.27 × 7.21 × 51.95 m`）远大于重建网格 AABB（`41.58 × 5.65 × 39.68 m`）。
2. Viewer 总览 / 审查视角按可见对象并集 AABB 取景，离群点使主体在总览中偏小；本次未修改取景或任何 transform / scale。
3. 预览 GLB 是 Poisson 网格的抽稀派生文件（79,999 三角形），包围盒与源 Poisson PLY 相差 ≤ 2.25 cm，不替代源网格用于几何评价。
