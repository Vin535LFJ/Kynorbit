# VS2-03 真实 delivery_area package Runtime Scene 浏览器验证证据

- 日期：2026-12-25
- 结论：**VS2-03 自动与技术运行 PASS（不是 VS2-04 人工视觉验收）**。真实 delivery_area Scene Package 同次构建生成并校验了 `runtime-scene.json`，在 Viewer 中按 Runtime Scene 成功加载，坐标/尺度、来源/哈希、质量报告与负向失败路径均有证据。
- 许可与位置：ETH3D CC BY-NC-SA 4.0（仅限非商业研究，未授权商业用途）。Package 位于仓库外 `D:\KynorbitScenes\vs001-delivery-area-runtime`（约 306 MiB，不入库、不公开分发）。原始 ETH3D 素材版权与署名要求继续适用。
- VS2-04 人工视觉审查包（多视角证据 + 验收表快照）：[`review-packet/README.md`](review-packet/README.md)。项目负责人于 2026-12-27 首次记录 **VS2-04 = PARTIAL**（该历史结论完整保留在 `previous_decision_2026_12_27`）；PR #41 合并后，负责人于 **2026-12-31** 在合并后的 Viewer 上完成复验并确认效果符合要求，当前生效结论为 **VS2-04 = ACCEPTED**（第 1、2、3、6、7 项 PASS，第 4、5 项已知质量限制正式接受并保留 PARTIAL），整体决定 PASS，**Stage 2 Gate = PASSED**（仅 VS001 只读审查切片范围；R-001 维持 PARTIAL，Issue #27 / #4 保持 OPEN）；权威记录见 [`09-dashboard/HUMAN-ACCEPTANCE.json`](../../../09-dashboard/HUMAN-ACCEPTANCE.json)。

## 1. 构建与运行环境

- 本机：Windows（win32）；Python 3.13.14；Node v22.23.4 / npm 10.9.9。
- 浏览器：本地 Chrome 159.0.8154.58（headless，playwright-core 1.66.0，无浏览器下载）；GL：WebGL 2.0，ANGLE Intel UHD Graphics（D3D11）。
- Viewer 构建：vite 8.4.4（`npm run build` 通过）。`npm ci` 未重复执行：`npm ls --depth=0` 确认 lockfile 依赖（playwright-core 1.66.0、three 0.187.0、vite 8.4.4 等）已在本地安装；§11 的 `npm ci` 步骤在本机既有安装上等价满足。
- 代码：VS2-03 浏览器检查代码先提交于 `3d39443fde828dc7419c7849dfa60f326ea0aff1`（master 基线 `3a346b3`）；package 构建与浏览器 E2E 在该提交干净工作树上执行，`--code-commit` 记录为该 SHA。

## 2. 执行的命令

> **注意（2026-12-27 复核）：** 下方命令块是首次生成生产包的历史执行记录，**不可直接照抄**。`build_scene_package.py` 直接写 `--package-root` 且无覆盖确认，`browser-check.mjs` 也会写入 `--out-dir`。安全复现时，将构建命令的 `--package-root` 与 `--report` 分别改为独立新包目录和独立新报告路径，再将 browser-check 的 `--real-package` 与 `--out-dir` 改为该复现包和 gitignored 或仓库外的新输出目录。保留 `--code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1` 与 `g3-r001-independent-2400.spec.json` 时，2026-12-27 实测可在隔离目录得到与生产包 **23/23 逐字节一致**的文件并通过 `browser-check.mjs`（改用 `independent-2400.spec.json` 或当前 HEAD 作为 `--code-commit` 都会导致部分 JSON 哈希或文件集不同，详见 `00-program/VERTICAL-SLICE-001.md` §11）。历史 `review-packet/README.md` 中的校验重定向与 `review-packet.mjs --out-dir` 同样只用于追溯，直接执行会覆盖受保护的 `package-validation.json` 和 20 张审查截图。

```bash
# 历史执行记录，不可直接照抄；安全复现命令见 00-program/VERTICAL-SLICE-001.md §11。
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
5. **VS2-04 人工验收状态（当前生效为 2026-12-31 ACCEPTED；2026-12-27 为历史记录）**：2026-12-27 首次记录为 PARTIAL（第 1、3 项 PASS，其余 PARTIAL，当时缺少 XYZ 轴与图层透明度/颜色控制）；PR #41 合并后，负责人于 **2026-12-31** 完成合并后目视复验并确认效果符合要求，更新为 **ACCEPTED**——第 1、2、3、6、7 项 **PASS**，第 4、5 项（fused 离群点/局部覆盖限制、原始 Poisson 非水密且不原生渲染、GLB 简化预览）经负责人正式接受并保留 **PARTIAL** 质量结论。**Stage 2 Gate = PASSED**（仅限 VS001 非商业只读审查切片，不代表 R-001 或第 4、5 项质量 PASS）；R-001 维持既有 PARTIAL，Issue #27 保持 OPEN。

## 7. 后续只读审查补充（2026-12-25）

- 审查包纠偏后重新生成 20 张多视角/面板截图（默认关闭参考网格，另含 `07-grid-off-*` / `07-grid-on-*` 对照），并修复质量报告表格 Family 列截断；详见 [`review-packet/README.md`](review-packet/README.md)。
- 新增只读 PLY/GLB 几何一致性审计 [`review-packet/ply-glb-consistency-audit.json`](review-packet/ply-glb-consistency-audit.json) 与简明结论 [`review-packet/GEOMETRY-AUDIT.md`](review-packet/GEOMETRY-AUDIT.md)：Runtime transform 一致（+Z→+Y 刚体旋转、scale 1、translation 0），GLB 预览与源 Poisson PLY 包围盒差 ≤ 2.25 cm，未丢失主体；fused 点云含 0.749% 离群点使 AABB 偏大，已列入人工验收限制。
- 本目录的 VS2-03 运行证据（`summary.json`、`package-build-result.json`、截图与状态）保持原样未改动，`review-packet/` 与 `candidate-review/` 也均作为历史/采集快照原样保留。VS2-04 于 2026-12-27 首次记录 PARTIAL，并于 **2026-12-31** 经负责人合并后复验更新为 **ACCEPTED**（第 4、5 项限制保留 PARTIAL），Stage 2 Gate = **PASSED**（VS001 只读审查切片范围）；R-001 保持 PARTIAL，Issue #27 / #4 保持 OPEN。权威记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`。

## 8. VS2-04 最小 Viewer 修复与合并后复验（PR #41 已合并，负责人已于 2026-12-31 完成复验）

PR #41 已合并为 `eab52bb1a676bd71d97658f02b3671450dbb45f9`，将第 2、6 项对应的 Viewer 展示修复带入 master。项目负责人已于 **2026-12-31** 完成合并后复验并正式更新 `09-dashboard/HUMAN-ACCEPTANCE.json`（`VS2-04 = ACCEPTED`，第 4、5 项限制保留 PARTIAL，Stage 2 Gate = `PASSED`）；本轮收尾不启动 VS2-05 原始 Poisson 原生渲染，不修改 Scene Package、原始数据或 Runtime transform，也不关闭 Issue #27 / #4。

受 Git 跟踪的 [`candidate-review/README.md`](candidate-review/README.md) 保留为**合并前证据快照**，其“PR #41 未合并”等文字是采集时历史事实。负责人可在最新 master 上从 `http://127.0.0.1:4175/?package=/package/` 或标准入口 `http://127.0.0.1:4173/?package=/package/` 复验；历史 `review-packet/` 继续保持 PR #40 审查时快照不变。

### 8.1 新增能力与边界

- 增加随相机旋转的 XYZ 轴方向指示器：X 红、Y 绿、Z 蓝；实心端点表示正轴朝向相机，空心实线圆环表示位于屏幕平面内，空心虚线圆环表示背离相机。图注显示当前 `Scene` / `Runtime` 坐标系和 up axis，真实 Runtime Scene 下显示 `Runtime axes · +Y up`。
- 轴指示器、Reference Grid 均为显示辅助，不属于 Scene Asset，不出现在 Layers，不计入 `visibleObjectCount`、Runtime Scene 对象数或质量报告数。
- 每个可渲染点云或 GLB 图层增加透明度（0–100%）、颜色覆盖和 `Reset display`。控件只修改内存材质；逐材质保存 **Viewer 初次加载后的材质基线**（颜色、顶点色、透明度、`transparent` 与 `depthWrite`），Reset 只恢复该基线，不重新读取或恢复 GLB 文件声明的材质属性。
- 显示操作不改变几何、transform、可见性、Scene Package 文件或资产 SHA-256；原始 Poisson PLY 保持 `unsupported / not rendered`，不伪造控制能力。

### 8.2 实际执行的自动验证（合并前候选基线 `08fc610`；运行时代码与合并后的 master 一致）

- `npm test`：9 个测试文件、46 个测试全部通过；包含轴投影、无顶点色点云基线、透明材质基线、多材质 GLB 独立基线与 Reset 恢复单测。
- `npm run test:server`：4/4 通过（沙箱外执行；沙箱内对系统临时目录的 `realpath` 权限导致与代码无关的 400 误报）。
- `tsc --noEmit`：PASS。隔离输出 Vite build：PASS（`.scratch/viewer-review-controls-v5-dist`，未覆盖正式 `viewer/dist`）。
- `browser-check.mjs`：合成 fixture、5 个负向错误包、真实 `D:/KynorbitScenes/vs001-delivery-area-runtime` 全部 PASS，0 unexpected console errors；无 `runtime-scene.json` 的 legacy fixture 在 `--allow-legacy-real` 下也 PASS。legacy 运行属于本地补充验证，摘要保存在 gitignored `.scratch/viewer-review-controls-legacy-*`，不纳入 `candidate-review/SHA256SUMS.txt`。
- 真实包仍加载 Runtime Scene `v0001`、3 objects、`METRIC_VERIFIED`、`+Y`；fused PLY 3,368,012 点；GLB 43,873 顶点 / 79,999 三角形；原始 Poisson PLY 保持 unsupported。
- 轴投影在 front / top / back / iso 视图随相机变化；front 下 `+X` 向右、`+Y` 向上且二者为 in-plane，`+Z` 朝向相机；top 下深度占优的 `+Y` 使用实心 toward 标记；back 下 `+Z` 使用虚线 away 标记。
- 真实 fused 点云设为 55% / `#ff8a4c` 后，最终复跑画布 SHA-256 由 `260473728f…` 变为 `c1756d8539…`，Reset 后精确恢复 `260473728f…`；真实 GLB 设为 45% / `#38d6ff` 后由 `260473728f…` 变为 `c0c84c934b…`，Reset 后精确恢复 `260473728f…`。
- 双层同时设为上述样式后，画布 SHA-256 为 `8ea758403f…`；仅 Reset 点云后，GLB 样式仍保持；再 Reset GLB 后，画布逐字节恢复 `260473728f…`。该组合场景与单层场景均由 `browser-check.mjs` 自动断言。
- 上述 styled 静态帧哈希记录合并前候选采集；同一次运行内的 Reset 恢复是逐字节断言。独立复跑中观察到点云 styled 帧出现 1 个像素、单通道 1 级的光栅化差异；Reset、双层独立性、计数与几何断言不受影响。
- 上述点云与 GLB 操作前后，`visibleObjectCount = 3`、Runtime Scene object count = 3、quality report count = 2 均不变。最终复跑 headless 记录 cold load `1334.3 ms`、FPS `30.25`、JS heap `186,644,977 B`；这些只是当前工作站自动运行记录，不代替人工体验或性能验收。
- 合并前候选隔离采集共 23 张图，包含 front/top/iso/back、2× back 轴细节以及同时展示两层控件与 Reset 的 `08-candidate-layers.png`；精选图、机器可读摘要和构建哈希已纳入受 Git 跟踪的 [`candidate-review/`](candidate-review/README.md)，未覆盖历史 `review-packet/` 中负责人已审查的 20 张快照。

### 8.3 负责人合并后复验内容（已于 2026-12-31 完成，以下清单保留作复验步骤记录）

1. 打开合并后的 Viewer，在 front / top / iso / back 间旋转，确认 X 红 / Y 绿 / Z 蓝、toward / in-plane / away 三态和 `Runtime axes · +Y up` 图注清晰；back 视角必须看到 +Z 的虚线空心 away 标记。
2. 同时显示 fused 点云与派生 GLB，分别改变透明度与高对比颜色，检查平移、旋转、尺度贴合；逐层 Reset，确认只恢复对应图层，并核对 Reset 恢复的是 Viewer 初次加载后的外观。
3. 对第 2、6、7 项给出新的明确判断，并单独说明第 4、5 项已知质量限制是否仍保留。自动测试、截图与像素哈希不能代替负责人视觉决定。

标准机位可在当前 Viewer 页 Console 中使用 `window.__KYNORBIT_VIEW__.setView("front"|"top"|"iso"|"back")` 切换，`window.__KYNORBIT_VIEW__.views` 可列出支持的视角。完整命令、第 4/5 项历史证据入口和可复制的负责人决定模板见 [`candidate-review/README.md`](candidate-review/README.md)。

**当前边界（2026-12-31 更新）：** PR #41 已合并且自动验证完成，项目负责人已于 **2026-12-31** 基于合并后的 Viewer 完成复验并确认效果符合要求。当前生效状态：**VS2-04 = ACCEPTED**（审查任务 `DONE`；第 1、2、3、6、7 项 PASS，第 4、5 项质量结论保留 **PARTIAL**），**Stage 2 Gate = PASSED**（仅覆盖 VS001 非商业研究型只读审查切片）。第 4、5 项的点云/Mesh 质量限制未被 Viewer 显示修复消除，已由负责人正式接受；`R-001-VISUAL` 与 `R-001-MESH-GATE` 仍为 **PARTIAL**，VS2-05 保持 **DEFERRED**，Issue #27 / #4 保持 **OPEN**。
