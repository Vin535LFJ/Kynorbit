# G3 Technical Readiness Packet v0.1（DP0 交付）

- **状态：** TECHNICAL READINESS PACKET v0.1 — DP0 契约与最小技术验证已完成；**不是完整 G3 应用，不是产品能力验收，不是用户视觉验收**。
- **日期：** 2026-12-17（2026-12-18 状态更新：ADR-0012 已由用户 **ACCEPTED**；本报告正文保留 2026-12-17 评审时点描述）
- **范围：** 对应 [DEVELOPMENT-PLAN-v0.1.md](../00-program/DEVELOPMENT-PLAN-v0.1.md) 的 DP0 与 §14 第一实施包；ADR-0012 于 2026-12-18 已转为 `ACCEPTED`（见 `09-dashboard/HUMAN-ACCEPTANCE.json#ADR-0012`）。
- **基线：** `REFERENCE-BASELINE-v1.2.md` 不变；不升级 v1.3；不创建 C++ 模块、数据库、消息队列、gRPC、微服务或新专业仓库；不重写 Lab Runner。
- **真实资产：** R-001 ETH3D `delivery_area` Independent SfM-Dense 2400 px（研究用途，CC BY-NC-SA 4.0，非商业，非 commercial-ready）。

---

## 1. 本机环境与真实资产检查

### 1.1 环境（2026-12-17 实测）

| 项目 | 实测结果 |
|---|---|
| 仓库 | `E:\Downloads\Kynorbit`，`master` 更新到 `2d69f62`（含 `DEVELOPMENT-PLAN-v0.1.md`）；工作树初始干净，无用户未提交修改 |
| OS / Shell | Windows 11 + Git Bash；WSL2 Ubuntu 24.04 可用（Open3D 0.20.0 在 `kynorbit-preview` 环境） |
| Python | 3.13.14（Windows，stdlib 校验器/测试不依赖第三方包） |
| Node / npm | Node v22.23.4 / npm 10.9.9；npm registry `https://registry.npmmirror.com` 可用 |
| 浏览器 | Chrome `C:\Program Files\Google\Chrome\Application\chrome.exe`；Edge 可用；通过 `playwright-core` 驱动本机 Chrome，无浏览器下载 |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB（`nvidia-smi` 可见）；headless Chrome 本次实际使用 Intel UHD Graphics（ANGLE D3D11，见 §6） |
| 磁盘 | D: 77 GB 可用 / E: 141 GB 可用（`df -h`，2026-12-17） |
| WSL Open3D | 0.20.0（用于派生预览 GLB 简化） |

### 1.2 真实 R-001 资产核对（全部存在且哈希一致）

| 证据/资产 | 路径（本机 Git 外） | 字节数 | SHA-256 |
|---|---|---:|---|
| Independent 2400 fused Point Cloud | `D:\KynorbitRuns\R001\independent-sfm-dense-2400\R-001_20261216T121257Z\workspace\dense\fused.ply` | 90,936,559 | `cce2fc0d09c0ae51a2c9c5e47541e5cf4e40d9c7dcd0969d8c5d6e07cdca63b2` |
| Independent 2400 Poisson Mesh（源 PLY） | 同目录 `meshed-poisson.ply` | 215,790,582 | `a18f09315c0c4e7712dcdfa560bc433ef0cea9727cc90877ba91619ff872f1ac` |
| 原始 Run Manifest | `04-experiments/R-001-ETH3D/artifacts/independent-dense-2400/run_manifest.json` | 11,593 | `eedf5f68976c93b4c091de579e4c715e8a4d4ee3f69ea8210590b567d79c3cbf` |
| 官方 fused 点云评价结果 | 同目录 `evaluation/results.json` | 3,430 | `51e94368b2204245991809aade3db632d776d4dc4d519ee8feb68eb9c31c11a1` |
| Mesh/点云几何完整性诊断 | `D:\KynorbitHandoff\R001\closeout\indep_sfm_dense_2400_geometry_integrity.json` | 3,560 | `27a4b88cd46aa3e12134259e714162dec53794a099c1d38511eb03f242e2c372` |

核对结论：文件存在、字节数与既有 G0 报告/manifest 一致；原始数据仍留在 Git 外，未提交任何大二进制。`D:\KynorbitData\ETH3D\archives` 两个原始归档仍与 `DS-ETH3D` 登记一致（478,076,254 / 122,553,428 bytes）。

---

## 2. ADR-0012 草案

已新增 [ADR-0012：最小 Manifest 契约与 Schema 版本化策略（ACCEPTED 2026-12-18；提出时 PROPOSED）](../07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)，明确：

- JSON Schema Draft 2020-12、整数 `schema_version = 1`、`kind` 判别、封闭 v1 契约与版本递增/兼容规则；
- Scene / Asset / Run / Quality 四类最小字段；
- 相对 URI 语法与本地资产根目录解析、路径穿越/符号链接逃逸拒绝；
- `bytes` 与 `sha256` 校验；
- 坐标系、单位、变换布局、位姿方向 `T_cw`/`T_wc`、四元数顺序、像素中心约定；
- 缺失文件、无效哈希、未知表示与不支持的合法表示的处理；
- 点云指标与 Mesh 质量报告的强制分离（`representation_type` + `metric_family` + 语义校验）。

**状态：ACCEPTED（2026-12-18 用户通过人工验收包接受；2026-12-17 评审时点为 PROPOSED）。**

---

## 3. Schemas、Fixtures 与 Golden Tests

### 3.1 文件

- `schemas/scene-manifest.schema.json`
- `schemas/asset-manifest.schema.json`
- `schemas/run-manifest.schema.json`
- `schemas/quality-report.schema.json`
- `schemas/fixtures/valid/`：6 个有效 fixture（Scene、Point Cloud Asset、Derived Mesh Asset、Run、Point Cloud Quality、Mesh Quality）
- `schemas/fixtures/invalid/`：8 个无效 fixture（缺坐标系、绝对 URI、路径穿越、错误 SHA-256、未知表示、派生缺源、FAILED 缺 failure、点云 F1 填入 Mesh）
- `schemas/fixtures/golden/coordinate-conversions.golden.json`
- `kynorbit-lab/src/kynorbit_lab/contracts.py`：纯标准库 Schema 校验器、URI 安全解析、哈希校验、坐标/单位/相机约定、Scene Package 校验
- `kynorbit-lab/scripts/validate_scene_package.py`：Scene Package 校验 CLI
- `kynorbit-lab/tests/test_contracts.py`：DP0 契约测试

### 3.2 测试结果

命令：`python -m unittest kynorbit-lab/tests/test_contracts.py -v`

- 共 **20 项**：**19 passed, 1 skipped**（跳过项为 Windows 无权限创建符号链接的逃逸测试；URI 解析/遍历拒绝测试通过）。
- 覆盖：有效/无效 fixtures、未知 `schema_version`、未知字段、点云 F1/Mesh 分离（Schema + 语义双层）、坐标旋转 golden、刚体位姿 `T_cw`/`T_wc` 与逆变换 golden、矩阵布局转换、单位换算、主点像素中心转换、针孔投影、相对 URI 安全解析（绝对路径/盘符/scheme/反斜杠/`..`/百分号编码/空段）、SHA-256 与字节数校验、合成 Scene Package 校验（正常/哈希损坏/缺文件/质量报告 subject 不匹配）。

---

## 4. 真实 R-001 Scene Package 登记

本机包根目录（Git 外，可重复生成）：`D:\KynorbitScenes\r001-delivery-area-independent-2400\`

| 对象 | 登记结果 |
|---|---|
| Scene Manifest | `scene.json` — `r001-delivery-area-independent-2400`；坐标系 `eth3d_delivery_area_reference`，右手系，**+Z up**，单位 m；约定 `T_cw` / `row_major` / `wxyz` / `pixel_center=integer` |
| Independent 2400 fused Point Cloud | `assets/independent-2400-fused.ply`（90,936,559 bytes，SHA-256 `cce2fc0d…a63b2`）；`point_cloud/ply`；研究用途 rights |
| Independent 2400 Poisson Mesh（源） | `assets/independent-2400-poisson.ply`（215,790,582 bytes，SHA-256 `a18f0931…f1ac`）；`mesh/ply`；保留源资产 |
| Derived preview GLB | `assets/independent-2400-poisson-preview.glb`（2,540,492 bytes，SHA-256 `5b40a394…42cb`）；`mesh/glb`，`is_derived=true`，`derived_from` 指向源 Poisson PLY 并记录源哈希、Open3D 0.20.0、简化参数 |
| 原始 Run Manifest | `runs/independent-2400.run.json`（v1 映射，`status=PARTIAL`，说明原始 manifest 状态为 `RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN`、重建阶段全部 SUCCESS、官方评价单独执行）；原始文件副本在 `evidence/original_run_manifest.json` |
| 官方 fused 点云评价 | `reports/quality-pointcloud.json`：`evaluated_representation=point_cloud`，18 条 metric（Accuracy/Completeness/F1 × 6 容差），全部 `metric_family=point_cloud_geometry`；数值来自原始 `results.json` 未改动；`human_acceptance=PENDING` |
| Mesh 拓扑/边界诊断 | `reports/quality-mesh.json`：`evaluated_representation=mesh`，17 条诊断（watertight=false、edge/vertex manifold=true、boundary_edges=86,200、boundary_loops=87、connected_components=171、total_area=1189.3148 m²、zero_area_fraction 等），**不含任何点云 F1/Accuracy/Completeness**；`human_acceptance=PENDING` |

校验命令：

```bash
python kynorbit-lab/scripts/validate_scene_package.py D:/KynorbitScenes/r001-delivery-area-independent-2400
```

结果：`ok: true`，3 个 assets、2 个 quality reports，无错误；Run Manifest 单独校验通过。

### 4.1 派生预览 GLB 转换记录

- 源：`meshed-poisson.ply`（4,820,312 vertices / 9,554,102 triangles，SHA-256 `a18f0931…f1ac`）
- 工具：WSL `kynorbit-preview` Python + Open3D 0.20.0 + `kynorbit-lab/scripts/make_preview_glb.py`（纯 Python GLB writer）
- 参数：`simplify_quadric_decimation(target_number_of_triangles=80000)` + `remove_unreferenced_vertices` + 保留顶点颜色/法线；输出 43,873 vertices / 79,999 triangles，2,540,492 bytes，耗时 121.22 s
- 输出 SHA-256：`5b40a394e72ffafbd2a347f06e972ac0fae29b2bcf9f299e9efac3e2279342cb`
- 记录：`evidence/preview_glb_conversion.json`；**仅作浏览器预览派生资产，不替代源 Poisson Mesh，不用于官方评价**。

---

## 5. Three.js 最小加载技术验证

位置：`viewer/`（TypeScript + Three.js + Vite；非完整 G3 应用）。

### 5.1 静态验证结果

- `npm test`（Vitest）：3 个测试文件、**8 tests passed**（URI 安全、Manifest 校验、二进制 PLY 解析）。
- `npm run test:server`（Node test runner）：**4 tests passed**（静态/包服务、缺失文件明确错误、路径穿越/编码穿越拒绝、非 GET/目录列表拒绝）。
- `npm run build`（`tsc --noEmit && vite build`）：**PASS**；产物 `viewer/dist/`（约 659 kB JS，gzip 165 kB）。仅出现 Vite chunk 大小提示，不影响构建。

### 5.2 浏览器真实运行结果（Chrome headless + playwright-core，2026-12-17）

命令：

```bash
cd viewer
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/r001-delivery-area-independent-2400 --out-dir evidence
```

环境：Chrome（本机安装），headless，viewport 1280×800，canvas 实际 860×742 @1x；WebGL2 = `WebGL 2.0 (OpenGL ES 3.0 Chromium)`；实际 renderer 为 **ANGLE Intel UHD Graphics Direct3D11**（headless Chrome 未选用 RTX 4060；因此性能数据是集成显卡上的结果，不是 RTX 4060 性能）。

| 用例 | 结果 |
|---|---|
| 合成包（256 点 PLY + 4 面 GLB） | `ready`；2 assets loaded；2 quality reports；cold load 293.2 ms；60.0 FPS / 16.66 ms；orbit Δ=2.66、zoom Δ=0.94、pan Δ=0.25；console errors 0；截图 `viewer/evidence/synthetic-viewer.png` |
| 真实 R-001 2400 包 | `ready`；fused PLY 3,368,012 点加载（fetch+SHA-256+解析）1,113.6 ms；derived GLB 43,873 顶点 / 79,999 三角面加载 17 ms；cold load 1,408.7 ms；**26.5 FPS / 37.8 ms**；orbit Δ=70.89、zoom Δ=30.80、pan Δ=6.45；console errors 0；2 quality reports 显示；源 Poisson PLY 以 `UNSUPPORTED_REPRESENTATION` 警告列出（v1 不渲染 Mesh PLY，仅渲染派生 GLB）；截图 `viewer/evidence/r001-2400-viewer.png` |
| 错误用例：missing-asset | `error` 状态；错误面板可见并显示 `ASSET_FILE_MISSING` |
| 错误用例：hash-mismatch | `error` 状态；错误面板可见并显示 `ASSET_HASH_MISMATCH` |
| 错误用例：invalid-manifest | `error` 状态；错误面板可见并显示 `SCHEMA_VERSION_UNSUPPORTED` |

状态 JSON：`viewer/evidence/synthetic-viewer-state.json`、`viewer/evidence/r001-2400-viewer-state.json`。

**实际查看截图结论（AI 侧技术检查，不是用户验收）：** 真实 R-001 截图中可见彩色 fused 点云与简化预览 Mesh 表面；右侧 Scene/Layers/Quality Reports 面板显示坐标系、单位、哈希、资产状态与点云/Mesh 分离的质量报告。合成截图中可见 256 点彩色点云与四面体 GLB。页面打开成功与合成 fixture 通过**不等于**真实资产视觉验收或产品能力验收；Human Acceptance 仍为 `PENDING`。

---

## 6. 本地资产访问安全方案

- 采用 `viewer/server/serve.mjs`（Node 标准库，无第三方服务依赖）：只允许 `GET`/`HEAD`；只服务 `viewer/dist/` 与**单一配置的 package root**（`/package/...`）。
- 路径处理：`decodeURIComponent` 一次 → 拒绝 NUL/反斜杠/`.`/`..` 段/绝对路径/百分号编码穿越 → `path.resolve` 后校验前缀 → `fs.realpathSync` 再校验符号链接逃逸；禁止目录列表；返回 `X-Content-Type-Options: nosniff`、`Cache-Control: no-store`；缺失文件返回 JSON `ASSET_FILE_MISSING`。
- 客户端二次校验：`validateRelativeUri` 保守语法拒绝 scheme/绝对路径/反斜杠/`..`/`%`；`resolvePackageUri` 确认仍在 package base 前缀下；加载二进制后校验字节数与 SHA-256，失败不渲染并显示错误。
- 无云端 API、认证系统、数据库、消息队列或微服务；本地服务仅绑定 `127.0.0.1`。

---

## 7. B1.1 多场景 Runner 当前支持情况与缺口

本轮只做检查与准备，**未下载 office/courtyard/facade 归档，未运行新实验**。

| 工具 | 当前支持 | B1.1 缺口 |
|---|---|---|
| `kynorbit-lab/scripts/download_eth3d.py` | 仅支持 delivery_area 两个归档（第 16–17 行硬编码）；manifest `scene` 写死 `delivery_area`（第 140 行）；下载后计算 SHA-256 sidecar | 需增加 `--scene`（office/courtyard/facade 白名单）与每场景两归档映射；manifest scene/URL/说明参数化；补充单测 |
| `kynorbit-lab/scripts/validate_r001_dataset.py` | 支持 `--expected-images`（默认 44）；但 manifest `scene` 写死 `delivery_area`（第 289 行） | 需增加 `--scene`/场景白名单并写入报告；office=26、courtyard=38、facade=76 期望数；补充不同图像数测试 |
| `kynorbit-lab/scripts/run_colmap_sparse.py` | 基本场景无关；manifest `experiment_id` 仍为 R-001（第 259 行） | 需参数化实验/场景标识（或允许 `--experiment-id`），补回归测试 |
| `kynorbit-lab/scripts/run_r001_mvs.py` | 硬编码期望归档集合为 delivery_area 两归档（第 89–98 行）；manifest `scene` 写死 `delivery_area`（第 474 行）；调用 `validate_dataset(data_root)` 未传期望图像数（第 458 行，默认 44） | 需增加 `--scene`/`--expected-images`；按场景校验归档集合；manifest 写入实际 scene；输出目录命名可保留前缀但需区分场景；补充测试 |
| `kynorbit-lab/scripts/prepare_r001_ground_truth_mlp.py` / evaluator Dockerfile | 读 scan_alignment.mlp 与固定 evaluator 镜像，场景无关（需在真实新场景归档上复核 scan1/scan2 结构） | 下载后先 `7z l` 核对新场景 scan_eval 内容是否同为 scan1/scan2/scan_alignment.mlp；必要时最小适配 |
| 测试 | `test_download_eth3d.py`、`test_validate_r001_dataset.py`、`test_run_r001_mvs.py` 含 44 图/delivery_area 断言 | 参数化后同步更新并新增 office/courtyard 场景测试；不得破坏 R-001 历史行为 |

B1.1 就绪条件（详见 [BENCHMARK-SUITE-PLAN-v0.1.md](../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md) §6.1）：复查磁盘（2026-12-17 实测 D: 77 GB、E: 141 GB）→ 参数化上述脚本并测试 → 冻结 split/1200px 配置 → 下载 `office`+`courtyard` 最小归档（合计 1,124,928,002 bytes）→ `7z l`/SHA-256/字节数/预检 → 两场景分别 1200 px 运行并独立报告；`facade` 留到 B1.2 冻结后只评一次。

---

## 8. DP1–DP3 最小实现任务拆分

| 任务 | 范围/文件路径 | 测试与命令 | 风险/边界 | 可测出口 |
|---|---|---|---|---|
| **DP1-A** Scene Package Builder | `kynorbit-lab/scripts/build_r001_readiness_package.py` 扩展为可复用 `r001.scene-package` 构建器；输出 `D:\KynorbitScenes\<scene-id>\`；复用 `contracts.py` | `python -m unittest kynorbit-lab/tests/test_contracts.py`；对新包跑 `validate_scene_package.py` | 不覆盖源运行目录；大文件留 Git 外；只引用已有证据 | 一条命令从 R-001 原始 run 生成有效 v1 包，`ok=true` |
| **DP1-B** Registry 索引 | 生成 `Scene/Asset Registry` 轻量 JSON 索引（场景 ID、资产 ID、路径、哈希、质量报告） | 与包校验联合测试；检查相对 URI | 不引入数据库；不提交大文件 | 索引可重建且与包内容哈希一致 |
| **DP2-A** Viewer 产品化边界 | `viewer/src/` 增加加载进度、资产可见性切换、质量报告表格改进、错误码分类；保持无编辑功能 | `npm test`、`npm run test:server`、`npm run build`、`scripts/browser-check.mjs` | 不实现编辑/材质/物理/Gaussian；不引入 WebGPU | 合成包与真实 R-001 包浏览器检查全通过，截图/性能记录更新 |
| **DP2-B** 真实资产视觉记录 | `viewer/evidence/` 增加不同视口/相机预设截图；记录 GPU/renderer 信息 | 浏览器脚本重跑；人工查看截图（AI 技术检查） | 用户视觉验收仍 PENDING；不得宣称 PASS | 可复现截图 + 状态 JSON + 明确未验收声明 |
| **DP3-A** Runner v0 | 新增 `kynorbit-lab/scripts/run_kynorbit_runner.py`（或等价最小 CLI）：`RunSpec` 输入、仅 allowlist `r001.scene-package`、subprocess 参数数组、run 目录 Git 外、`SUCCESS/FAILED/PARTIAL/BLOCKED`、Run Manifest/logs | 单测：正常包、缺失文件、哈希不匹配、非法 workflow；CLI 端到端 | 不实现通用 DAG/队列/数据库；不暴露任意命令；不改现有 R-001 专用脚本 | 文档化命令生成新包并写 v1 Run Manifest，Viewer 加载端到端通过 |
| **DP3-B** 端到端集成 | 组合 `RunSpec → Runner → Scene Package → Viewer → Quality Report`；示例 RunSpec 与启动脚本 | CI：Python tests + viewer tests/build；本地 browser-check | 重型 GPU 任务串行；不启动 B1.1 之外新实验 | 一次本地命令 + 浏览器脚本全流程成功，日志/哈希/状态齐全 |

---

## 9. 本轮明确未做 / 边界

- 未启动完整 G3 应用；未实现对象编辑、材质编辑、撤销/重做、物理、Gaussian/NeRF Renderer。
- 未创建 C++ 模块；未重写现有 Python Lab Runner；未引入数据库、消息队列、gRPC、微服务；未创建新专业仓库。
- 未启动 G-001 M2；未下载 B1.1 归档；未采购商业数据。
- 未修改 `REFERENCE-BASELINE-v1.2.md`；ADR-0012 在 2026-12-17 时点为 `PROPOSED`，2026-12-18 已由用户 `ACCEPTED`。
- 未把 synthetic fixture 通过写成真实资产验收通过；未把页面可打开写成 Viewer 视觉验收完成；R-001 Human Visual Acceptance 在 2026-12-17 时点为 `PENDING`，2026-12-18 已记录为 `PARTIAL`（点云视觉与 Mesh 门槛均 PARTIAL）。
- 真实 R-001 包与截图仅研究用途（CC BY-NC-SA 4.0），非 commercial-ready。

---

## 10. 复现命令

```bash
# DP0 contracts & fixtures
python -m unittest kynorbit-lab/tests/test_contracts.py -v

# Real R-001 scene package (local, outside Git)
python kynorbit-lab/scripts/build_r001_readiness_package.py \
  --package-root D:/KynorbitScenes/r001-delivery-area-independent-2400 \
  --original-run-manifest 04-experiments/R-001-ETH3D/artifacts/independent-dense-2400/run_manifest.json \
  --evaluation-results 04-experiments/R-001-ETH3D/artifacts/independent-dense-2400/evaluation/results.json \
  --diagnostics D:/KynorbitHandoff/R001/closeout/indep_sfm_dense_2400_geometry_integrity.json \
  --input-model-dir 04-experiments/R-001-ETH3D/artifacts/independent-sfm/aligned_model_text \
  --logs-dir 04-experiments/R-001-ETH3D/artifacts/independent-dense-2400/logs \
  --preview-stats D:/KynorbitScenes/r001-delivery-area-independent-2400/evidence/preview_glb_conversion.json
python kynorbit-lab/scripts/validate_scene_package.py D:/KynorbitScenes/r001-delivery-area-independent-2400

# Viewer validation
cd viewer
npm ci
npm test
npm run test:server
npm run build
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/r001-delivery-area-independent-2400 --out-dir evidence
```
