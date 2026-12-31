# Portal Evidence Image Provenance & License Scope

本目录中的图像是从仓库内已存在的真实实验 / Viewer 运行证据中复制（仅调整展示用途，不做内容篡改、不修改几何或指标）的静态证据图，用于门户首页标本展示和 VS001 重建流水线中间结果展示。

## 许可与用途边界

- 场景数据来自 **ETH3D `delivery_area`**，许可为 **CC BY-NC-SA 4.0**，仅限非商业研究用途（NonCommercial）。
- 展示这些截图不构成 ETH3D 商业演示、客户交付或商业训练授权。
- 官方 ETH3D F1 仅适用于融合点云（fused point cloud），不适用于 Poisson Mesh 或派生 GLB。
- 所有画面属于自动技术证据，截图本身保持采集时原貌（部分面板内文字为采集时的历史状态）；最新人工验收口径以 `09-dashboard/HUMAN-ACCEPTANCE.json` 为准：`R-001` 人工视觉验收仍为 `PARTIAL`，`VS2-04` 曾于 2026-12-27 记录 `PARTIAL`（历史保留）并于 2026-12-31 合并后复验记录为 `ACCEPTED`（第 4、5 项质量限制保留 `PARTIAL`），Stage 2 Gate 为 `PASSED`（仅 VS001 只读审查切片范围）。

## 文件来源对照

| 门户资产文件 | 仓库原始来源 | 展示内容 |
|---|---|---|
| `source-photos.jpg` | `04-experiments/R-001-ETH3D/artifacts/previews-1200/verify/source_contact_sheet.jpg` | ETH3D DSLR 原始照片拼版（输入素材） |
| `fused-pointcloud.png` | `viewer/evidence/vs001-runtime-scene/review-packet/02-pointcloud-iso.png` | Independent SfM-Dense 融合点云 Viewer 视角 |
| `glb-preview.png` | `viewer/evidence/vs001-runtime-scene/review-packet/03-glb-iso.png` | 派生 GLB 预览（43,873 顶点 / 79,999 三角形） |
| `both-overlay.png` | `viewer/evidence/vs001-runtime-scene/review-packet/04-both-iso.png` | 融合点云与 GLB 同屏叠加 |
| `quality-pointcloud.png` | `viewer/evidence/vs001-runtime-scene/review-packet/06-quality-pointcloud.png` | 官方点云质量报告面板（F1@5cm 仅点云） |
| `quality-mesh.png` | `viewer/evidence/vs001-runtime-scene/review-packet/06-quality-mesh.png` | Mesh 拓扑/几何诊断面板 |
| `runtime-panels.png` | `viewer/evidence/vs001-runtime-scene/review-packet/05-coordinate-scale-panels.png` | Runtime Scene 坐标、尺度与图层面板 |

注意：`04-experiments/R-001-ETH3D/artifacts/previews-2400/` 下另有 **Known-Pose** 结果图（3,327,898 点、F1 0.820659），与 VS001 主线采用的 **Independent SfM-Dense** 指标不同，门户刻意未用其冒充 Independent 阶段产物。
