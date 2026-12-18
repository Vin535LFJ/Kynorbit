# PD-006 G3 End-to-End Acceptance（2026-12-17）

链路：`Dataset Resolver → RunSpec → Python Runner → Scene Package → Viewer → Quality Report`

## 1. 真实运行

- **Run ID：** `g3-r001-independent-2400-v1`
- **Workflow：** `r001.scene-package`（Runner v0 allowlist，argv 数组，无 shell）
- **RunSpec：** `04-experiments/R-001-ETH3D/run-specs/g3-r001-independent-2400.run-spec.json`
- **Scene Package Spec：** `04-experiments/R-001-ETH3D/scene-packages/g3-r001-independent-2400.spec.json`
  - 在 `independent-2400.spec.json` 基础上新增一个 `DATASET` source root 输入（`inputs/official_calibration/cameras.txt`），由 Dataset Resolver 经 `--data-root D:/KynorbitData` 解析 `DS-ETH3D / delivery_area` 得到，证明 Resolver 在真实构建中被使用。
- **运行目录：** `D:/KynorbitRuns/G3/r001.scene-package/g3-r001-independent-2400-v1`（不入 Git）
- **新生成 Scene Package：** `D:/KynorbitScenes/g3-r001-independent-2400`（本地，不入 Git）
- **结果：** `status = SUCCESS`，`exit_code = 0`，Run Manifest 校验 0 错误；`uses_gpu = false`（CPU/IO 任务）。

```bash
python kynorbit-lab/scripts/kynorbit_runner.py \
  --run-spec 04-experiments/R-001-ETH3D/run-specs/g3-r001-independent-2400.run-spec.json \
  --runs-root D:/KynorbitRuns/G3 \
  --data-root D:/KynorbitData \
  --report 04-experiments/R-001-ETH3D/artifacts/g3-e2e/run-report.json
```

## 2. 产物与校验

- Scene Package 校验：`validate_scene_package.py D:/KynorbitScenes/g3-r001-independent-2400` → `ok = true`，0 错误。
- 3 个资产：fused 点云 PLY（90,936,559 bytes）、Poisson 源网格 PLY（215,790,582 bytes）、派生预览 GLB（2,540,492 bytes）；逐文件字节数与 SHA-256 与 Asset Manifest 一致。
- 2 个分离质量报告：点云官方评价 18 项指标（`quality-pointcloud.json`）；Mesh 诊断 17 项指标（`quality-mesh.json`）。
- Run Manifest 输入/输出哈希复核通过：`run_spec.json`、`build_result.json`。
- 证据文件：`run-report.json`、`e2e-evidence.json`。

## 3. Viewer 打开与关闭重开一致性

```bash
cd viewer
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/g3-r001-independent-2400 \
  --label g3-e2e-viewer --out-dir evidence
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/g3-r001-independent-2400 \
  --label g3-e2e-viewer-reopen --out-dir evidence
```

- 两次打开均 `status = ready`、`errors = []`、`consoleErrors = []`。
- 关闭后重新打开：`sceneId`、`sceneName`、资产列表（ID / 状态 / bytes / SHA-256 / 点数/面数）、质量报告数量、错误/警告列表完全一致（`state_consistent_after_reopen = true`）。
- 实际加载：3,368,012 点 PLY 点云 + 79,999 三角面 GLB 预览网格；2 个质量报告；cold load 约 2.1 s，约 16.6 FPS（软件 WebGL / Intel UHD 浏览器环境）。
- 截图与状态：`viewer/evidence/g3-e2e-viewer.png` / `g3-e2e-viewer-state.json`、`viewer/evidence/g3-e2e-viewer-reopen.png` / `g3-e2e-viewer-reopen-state.json`。

## 4. 结论与限制

- G3 端到端链路已用**新 Run** 实际生成新包并在浏览器加载验证，不是打开手工固定包。
- 该 Run 为 CPU/IO 的 Scene Package 构建；未启动 GPU 渲染/训练。
- 预览 GLB 为既有派生资产（源网格 SHA-256 已在 spec 中记录），本次未重新执行 decimation。
- 用户视觉验收仍为 `PENDING`，本报告不构成人工视觉 PASS。
