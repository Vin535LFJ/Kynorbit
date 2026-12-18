# review3d — 3D 交互评审页（人工验收辅助）

单张渲染图只能看一个角度，无法判断遮挡、空洞和内部结构。本目录提供一个**浏览器里的 3D 交互评审页**：用鼠标旋转/缩放/平移，直接对比 ETH3D 激光扫描真值、R-001 重建点云和 Poisson Mesh，并可查看 C-001 三个 pilot 场景包的真实 3D 几何。

> 定位：**人工验收的辅助查看工具**，不是 G3 产品 Viewer（后者见 `viewer/`），也不产生任何新指标。这里的点云/Mesh 都是**为浏览而降采样的显示副本**，仓库中的官方 F1/Accuracy/Completeness 均来自原始点云，不来自本目录资产。用户视觉验收已于 2026-12-18 记录：R-001 点云 PARTIAL、Mesh 门槛 PARTIAL（`09-dashboard/HUMAN-ACCEPTANCE.json`）。

## 页面内容

| 数据集 | 图层 | 来源 |
|---|---|---|
| R-001（Independent SfM-Dense 1200 px） | 灰色 = ETH3D `dslr_scan_eval` 激光扫描真值（无颜色）；彩色 = 重建 `fused.ply`；金色网格 = `meshed-poisson.ply`（20 万面简化） | `D:/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval`、`D:/KynorbitRuns/R001/independent-sfm-dense-1200/R-001_20261216T120247Z/workspace/dense` |
| C-001 T01 / T04 / T05 | 单个 GLB 场景包（可直接从仓库读取，无需复制） | `04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T0*/assets/*.glb` |

## 使用步骤

1. 安装前端依赖（若尚未安装）：`cd viewer && npm ci`
2. 生成本地显示资产（写入 `review3d/assets/`，已被 `.gitignore` 忽略，约 17 MB）。需要 WSL 的 `kynorbit-preview` 环境（Open3D + NumPy）：

   ```bash
   # 在 WSL 中执行（路径按本机情况调整）
   /home/nunaios/miniforge3/envs/kynorbit-preview/bin/python kynorbit-lab/scripts/prepare_review3d.py \
     --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval \
     --run-dir /mnt/d/KynorbitRuns/R001/independent-sfm-dense-1200/R-001_20261216T120247Z/workspace/dense \
     --out-dir /mnt/e/Downloads/Kynorbit/review3d/assets
   ```

   脚本会写出 `gt.ply`、`fused1200.ply`（二进制 little-endian，**float32** xyz，three.js `PLYLoader` 只支持 float32）、`mesh1200.glb` 和 `stats.json`（源文件 SHA-256、点数/面数、体素大小、1%–99% 分位范围）。`review3d/stats.json` 是随仓库提交的那一份记录。
3. 启动本地只读静态服务（Windows 上 Python `http.server` 常把 `.js` 当成 `text/plain` 导致 ES module 加载失败，所以用仓库自带脚本）：

   ```bash
   node review3d/serve.mjs            # 默认 http://127.0.0.1:8137/review3d/index.html
   ```
4. 浏览器打开 `http://127.0.0.1:8137/review3d/index.html`。左键旋转、右键平移、滚轮缩放、双击重置；右侧可切换图层、点大小、俯视/正视/侧视/进到建筑里、Mesh 线框。
5. 也可以从统一控制台进入：`node console/server.mjs` → `http://127.0.0.1:8140/console/index.html#/review3d`（见 `console/README.md`）。

## 怎么看（对应验收问题）

1. 只开**真值**转一圈：激光扫描本身只覆盖扫描仪打到的地方（天空、玻璃反光、被遮挡背面本来就没有点），而且 `eval` 版刻意去掉了颜色。
2. 只开**重建点云**同角度对比：真值有点、重建没有 = 漏建（空洞）。
3. 两个都开：灰点里露出的彩色 = 重建补上的表面；彩色里缺的地方 = 没重建出来。
4. 打开 **Mesh**：看它如何把点云包成面、哪里破洞、哪里外扩（官方 evaluator 不评价 Mesh）。

业内做法与此一致：CloudCompare / MeshLab 里做点云叠加与逐点距离着色，或直接看 ETH3D 官方 evaluator 输出的按容差着色的 accuracy / completeness 点云。

## 浏览器证据

`evidence/` 是 `node review3d/check.mjs` 用本机 Chrome（headless，SwiftShader）实际打开页面得到的截图与结果：

- `01-r001-gt-fused.png`：R-001 真值 + 重建点云叠加
- `02-r001-mesh-only.png`：仅 Poisson Mesh
- `03-r001-gt-only.png`：仅激光真值
- `04-r001-inside.png`：进到建筑内部的视角（GT + 重建 + Mesh）
- `05-c001-T01.png` / `05-c001-T04.png` / `05-c001-T05.png`：C-001 三个 3D 场景包
- `check-result.json`：各步骤状态文本与错误列表（本次 0 console error / 0 page error / 0 failed request）

重新生成证据：`node review3d/check.mjs`（需先生成 `review3d/assets/`，依赖 `viewer/node_modules/playwright-core` 与本机 Chrome/Edge）。

## 显示资产统计（来自 `stats.json`）

| 图层 | 源 | 显示副本 | 说明 |
|---|---|---|---|
| GT（`gt.ply`） | scan1 + scan2 按 `scan_alignment.mlp` 对齐合并，24,898,515 点 | 233,195 点，体素 8.54 cm，无颜色 | 仅显示 |
| fused（`fused1200.ply`） | `fused.ply` 930,779 点 | 415,878 点，体素 3.80 cm，保留 RGB | 仅显示 |
| Mesh（`mesh1200.glb`） | `meshed-poisson.ply` 3,330,103 面 | 200,000 面 / 106,863 顶点 | 仅显示 |

## 限制

- 显示副本经过体素降采样/网格简化，不能用于精度测量；点数与体素大小见 `stats.json`。
- R-001 页面只包含 Independent SfM-Dense **1200 px** 一组（已知与 Known-Pose 1200 指标几乎一致：F1@5cm 0.754 vs 0.751）；2400 px 与 Known-Pose 对照仍以 `04-experiments/R-001-ETH3D/artifacts/previews-*` 的渲染图为准。
- C-001 的 GLB 是程序化盒体示意几何，不是写实场景。
- 页面需要本地 HTTP 服务（ES module + import map 从 `viewer/node_modules/three` 加载 three.js），不能直接双击 `file://` 打开。
