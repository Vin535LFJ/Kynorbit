# VS2-03 真实 delivery_area package Runtime Scene 浏览器验证证据

- 日期：2026-12-25
- 结论：**VS2-03 自动与技术运行 PASS（不是 VS2-04 人工视觉验收）**。真实 delivery_area Scene Package 同次构建生成并校验了 `runtime-scene.json`，在 Viewer 中按 Runtime Scene 成功加载，坐标/尺度、来源/哈希、质量报告与负向失败路径均有证据。
- 许可与位置：ETH3D CC BY-NC-SA 4.0（仅限非商业研究，未授权商业用途）。Package 位于仓库外 `D:\KynorbitScenes\vs001-delivery-area-runtime`（约 306 MiB，不入库、不公开分发）。原始 ETH3D 素材版权与署名要求继续适用。
- VS2-04 人工视觉审查包（多视角证据 + 验收表快照）：[`review-packet/README.md`](review-packet/README.md)。项目负责人已于 2026-12-27 完成人工验收并记录 **VS2-04 = PARTIAL**（1、3 PASS；2、4、5、6、7 PARTIAL；R-001 维持既有 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27 保持 OPEN）；权威记录见 [`09-dashboard/HUMAN-ACCEPTANCE.json`](../../../09-dashboard/HUMAN-ACCEPTANCE.json)。

## 1. 构建与运行环境

- 本机：Windows（win32）；Python 3.13.14；Node v22.23.4 / npm 10.9.9。
- 浏览器：本地 Chrome 159.0.8154.58（headless，playwright-core 1.66.0，无浏览器下载）；GL：WebGL 2.0，ANGLE Intel UHD Graphics（D3D11）。
- Viewer 构建：vite 8.4.4（`npm run build` 通过）。`npm ci` 未重复执行：`npm ls --depth=0` 确认 lockfile 依赖（playwright-core 1.66.0、three 0.187.0、vite 8.4.4 等）已在本地安装；§11 的 `npm ci` 步骤在本机既有安装上等价满足。
- 代码：VS2-03 浏览器检查代码先提交于 `3d39443fde828dc7419c7849dfa60f326ea0aff1`（master 基线 `3a346b3`）；package 构建与浏览器 E2E 在该提交干净工作树上执行，`--code-commit` 记录为该 SHA。

## 2. 执行的命令

> **注意（2026-12-27 复核）：** 下方 `--package-root D:/KynorbitScenes/vs001-delivery-area-runtime` 是当时首次生成生产包的历史命令记录，**不要照抄覆盖用于 VS2-04 审查的正式目录**（`build_scene_package.py` 无覆盖确认）。如需只读复现验证，将 `--package-root` 改为独立新目录（如 `D:/KynorbitScenes/vs001-repro-check`），`--out-dir` 改为仓库外的新目录；保留 `--code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1` 与 `g3-r001-independent-2400.spec.json` 时，2026-12-27 实测可在隔离目录得到与生产包 **23/23 逐字节一致**的文件并通过 `browser-check.mjs`（改用 `independent-2400.spec.json` 或当前 HEAD 作为 `--code-commit` 都会导致部分 JSON 哈希或文件集不同，详见 `00-program/VERTICAL-SLICE-001.md` §11）。

```bash
python kynorbit-lab/scripts/build_scene_package.py \
  --spec 04-experiments/R-001-ETH3D/scene-packages/g3-r001-independent-2400.spec.json \
  --package-root D:/KynorbitScenes/vs001-delivery-area-runtime \
  --source-root R001_RUN=D:/KynorbitRuns/R001/independent-sfm-dense-2400/R-001_20261216T121257Z \
  --source-root R001_ARTIFACTS=E:/Downloads/Kynorbit/04-experiments/R-001-ETH3D/artifacts/independent-dense-2400 \
  --source-root R001_DIAGNOSTICS=D:/KynorbitHandoff/R001/closeout \
  --source-root R001_PREVIEW=D:/KynorbitScenes/g3-preview-staging \
  --data-root D:/KynorbitData \
  --code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1 \
  --link-mode copy \
  --report D:/KynorbitRuns/G3/vs001-runtime-scene-build-result.json

cd viewer
npm run build
node scripts/browser-check.mjs \
  --real-package D:/KynorbitScenes/vs001-delivery-area-runtime \
  --scale-status METRIC_VERIFIED \
  --out-dir evidence/vs001-runtime-scene
```

## 3. 构建结果

- `ok: true`；`package_validation.ok: true`（errors/warnings 均为空）；`run_manifest_errors: []`。
- `runtime_scene`：文件 `runtime-scene.json`，`scene_version = v0001`，`object_count = 3`，`scale_status = METRIC_VERIFIED`。
- `scene.json` SHA-256 = `799a0d6fe9bc0a866345398b969b6f01b107157b9e60a43da3b03cb024f9e10e`，与 `runtime-scene.json` 中 `source.scene_manifest_sha256` 完全一致；`source_scene_id = g3-r001-delivery-area-independent-2400` 与 Scene Manifest 一致。
- 源坐标系为 `+Z-up`（ETH3D reference frame，米制），Runtime Scene 对象局部四元数为 `[0.7071067811865476, -0.7071067811865476, 0, 0]`（右手 +Z→+Y），Runtime 坐标系 `+Y-up`、单位 `m`；`scale_source` 引用 ETH3D `scan_alignment.mlp` 与官方米制扫描参考。
- 资产哈希在构建报告与浏览器 `state.assets` 中逐一一致：

| asset_id | 浏览器状态 | bytes | SHA-256 | 规模 |
|---|---|---|---|---|
| `r001-delivery-area-independent-2400-fused` | loaded | 90,936,559 | `cce2fc0d09c0ae51a2c9c5e47541e5cf4e40d9c7dcd0969d8c5d6e07cdca63b2` | 3,368,012 点 |
| `r001-delivery-area-independent-2400-poisson` | unsupported（原生 PLY Mesh 不渲染，符合预期） | 215,790,582 | `a18f09315c0c4e7712dcdfa560bc433ef0cea9727cc90877ba91619ff872f1ac` | — |
| `r001-delivery-area-independent-2400-poisson-preview` | loaded | 2,540,492 | `5b40a394e72ffafbd2a347f06e972ac0fae29b2bcf9f299e9efac3e2279342cb` | 43,873 顶点 / 79,999 三角形 |

## 4. 浏览器 E2E 结果

- 合成 fixture：`ready`，Runtime Scene 已加载（v0001，3 对象，`UNKNOWN` scale）。
- 负向错误包（5 个，均返回预期 `error` 状态并在错误面板显示对应码）：
  - `missing-asset` → `ASSET_FILE_MISSING`
  - `hash-mismatch` → `ASSET_HASH_MISMATCH`
  - `invalid-manifest` → `SCHEMA_VERSION_UNSUPPORTED`
  - `runtime-source-mismatch` → `RUNTIME_SCENE_SOURCE_MISMATCH`
  - `runtime-invalid-schema` → `RUNTIME_SCENE_INVALID`
- 真实 package：
  - `status = ready`，`webgl2 = true`，`errors = []`，`consoleErrors = []`。
  - `runtimeScene = { status: loaded, sceneVersion: v0001, objectCount: 3, scaleStatus: METRIC_VERIFIED, upAxis: +Y }`；右侧 Runtime Scene 面板显示的版本、scale 和对象列表数量与 state 一致。
  - 交互：Orbit delta 67.38、Zoom delta 31.96、Pan delta 6.62；层显隐切换 fused 图层后可见对象数 3 → 2 → 3（恢复）。
  - 性能与规模：cold load `coldLoadMs = 951.0 ms`；FPS（1.5 s 采样）`21.64`（frame time 46.20 ms）；JS heap 已用 `185,865,545 B`（约 177.3 MiB）/ 总量 `190,730,725 B`；package 磁盘大小 `320,724,618 B`（约 305.9 MiB）。历史 G3 基线（2054.3 ms / 31.7 FPS）来自旧代码与旧运行，仅作参考对比，不作阈值判定。

## 5. 证据文件

- `package-build-result.json`：Scene Package 构建结果（完整源/目标路径、资产与文件哈希、package validation 结果）。
- `summary.json`：browser-check 完整输出（synthetic、5 个负向 error 结果、real 完整 state/GL 信息/交互/内存/资产尺寸）。
- `r001-2400-viewer.png` 与 `r001-2400-viewer-state.json`：真实 package 浏览器截图与状态 JSON。
- `synthetic-viewer.png` 与 `synthetic-viewer-state.json`：同次运行的合成 fixture 证据。

自动查看截图确认：点云与 GLB 预览已渲染、右侧面板显示 Runtime Scene v0001 / METRIC_VERIFIED / 3 对象且无错误横幅。**这是自动技术检查，不是人工视觉验收。**

## 6. 已知限制（须带入 VS2-04 / Stage 2 Gate 记录）

1. 内存指标仅为浏览器 JS heap（`performance.memory`），不含 WebGL 纹理/显存或进程总 RSS。
2. 性能在 headless Chrome + ANGLE Intel UHD 集显（D3D11）下采样，不是 RTX 4060，也不是人工交互窗口帧率；FPS 21.64 低于历史 31.7 但非同环境对照。
3. 负向失败路径用合成错误包验证；真实 package 本次只跑了正常加载路径（Viewer 对 hash/schema 校验是同一代码路径，但真实包损坏态未单独构造）。
4. 原始 Poisson PLY Mesh 仍为 unsupported（预期，VS2-05 DEFERRED）；画面中叠加可见的网格预览是派生 GLB preview（80k 三角形简化预览），不代表原始 Poisson 网格细节。
5. **VS2-04 人工验收已记录为 PARTIAL（2026-12-27）**：第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL（缺 XYZ 轴方向指示与图层透明度/颜色控制；fused 离群点/局部覆盖限制；原始 Poisson 非水密且不原生渲染；GLB 为简化预览；整体审查链路可用但不足以宣布整体通过）。R-001 维持既有 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED，Issue #27 保持 OPEN。

## 7. 后续只读审查补充（2026-12-25）

- 审查包纠偏后重新生成 20 张多视角/面板截图（默认关闭参考网格，另含 `07-grid-off-*` / `07-grid-on-*` 对照），并修复质量报告表格 Family 列截断；详见 [`review-packet/README.md`](review-packet/README.md)。
- 新增只读 PLY/GLB 几何一致性审计 [`review-packet/ply-glb-consistency-audit.json`](review-packet/ply-glb-consistency-audit.json) 与简明结论 [`review-packet/GEOMETRY-AUDIT.md`](review-packet/GEOMETRY-AUDIT.md)：Runtime transform 一致（+Z→+Y 刚体旋转、scale 1、translation 0），GLB 预览与源 Poisson PLY 包围盒差 ≤ 2.25 cm，未丢失主体；fused 点云含 0.749% 离群点使 AABB 偏大，已列入人工验收限制。
- 本目录的 VS2-03 运行证据（`summary.json`、`package-build-result.json`、截图与状态）保持原样未改动。2026-12-27 项目负责人完成 VS2-04 人工验收并记录 PARTIAL（1、3 PASS；2、4、5、6、7 PARTIAL；R-001 维持既有 PARTIAL）；Stage 2 Gate 仍为 NOT_PASSED，Issue #27 保持 OPEN，权威记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`。
