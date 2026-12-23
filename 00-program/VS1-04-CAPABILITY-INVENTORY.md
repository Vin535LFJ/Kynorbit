# VS1-04 — 现有代码与能力盘点

- 盘点基准：远端 `master`，commit `05d2245164699f0e7ac909b083d5863e1c43af53`（2026-12-23，Stage 2 实现合并前快照）。
- **快照说明：** 本文件记录 VS1-04 当时对既有能力的盘点，不是当前代码状态页。后续 VS2-01/VS2-02 已由 PR #26 合并；当前状态与待办以 [DELIVERY-ROADMAP](DELIVERY-ROADMAP-v1.0.md)、[ACTIVE-BACKLOG](ACTIVE-BACKLOG.md) 和 [PROJECT-STATUS.json](../03-projects/PROJECT-STATUS.json) 为准。
- 方式：GitHub 当前仓库源码、Schema、Fixture、测试和 Actions；未访问用户本机工作树。
- 结论：已有足够能力支撑 VS001；关键缺口是 Runtime Scene 生产文件生成和 Viewer 接入，不需要重写 Runner 或 Viewer。

## 1. 代码能力矩阵

| 能力 | 代码入口 | 已有行为 | 真实验证 | VS001 结论 |
|---|---|---|---|---|
| Dataset Resolver | `kynorbit-lab/src/kynorbit_lab/datasets.py`、`scripts/dataset_manager.py` | 数据集/子集/版本解析、路径安全和许可用途门禁 | Lab 单测；R-001 实际数据预检 | 复用 |
| COLMAP Sparse SfM | `scripts/run_colmap_sparse.py` | CPU sparse、相机配置、独立模型输出和对齐 | delivery_area 44/44 注册，15,773 点 | 复用，不重写 |
| COLMAP Dense MVS | `scripts/run_r001_mvs.py` | PatchMatch Stereo、Stereo Fusion、Poisson Mesh、日志/资源 manifest | 1200/2400 本机 CUDA 真实运行；官方 fused 点云评价 | 复用；Mesh 与点云指标分开 |
| Runner | `scripts/kynorbit_runner.py` | Run Spec 校验；仅允许 `r001.scene-package`；argv 执行、无 shell=True、独立 run dir、Run Manifest | Runner 测试和既有真实 package run | 复用；不是通用 shell/调度器 |
| Scene Package Builder | `scripts/build_scene_package.py`、`src/kynorbit_lab/scene_package.py` | named source roots、Dataset Resolver、资产复制/硬链接、bytes/SHA-256、manifest/quality/evidence package | G3 E2E 成功；所有 package asset hash checks 通过 | 复用 |
| Scene Package Validator | `scripts/validate_scene_package.py`、`src/kynorbit_lab/contracts.py` | Schema + 语义检查、路径/manifest/资产一致性 | Lab tests + G3 package validation | 复用 |
| Scene Manifest v1 | `schemas/scene-manifest.schema.json` | 封闭 Scene Manifest contract | valid/invalid fixtures、Python validator、Viewer tests | 保持不变 |
| Runtime Scene v0.1 | `schemas/runtime-scene-v0.1.schema.json`、`src/kynorbit_lab/runtime_scene.py`、`viewer/src/scene/scene-document.ts` | 独立版本化 Scene Graph；Object ID、Asset Ref、TRS、父子关系、visibility；Python/TS parity | RT-004 CI、共享 fixtures、语义回归 | 契约已有；原 master 尚未接入 Viewer |
| Viewer | `viewer/src/main.ts`、`loaders/ply.ts`、`loaders/glb.ts` | Scene Manifest v1；PLY point cloud、GLB mesh；元数据、Quality Report、hash、Orbit/Zoom/Pan | synthetic + delivery_area real package browser evidence | 复用；原始 Poisson PLY Mesh unsupported |
| Security / local server | `viewer/src/security.ts`、`viewer/server/serve.mjs` | 相对 URI、安全根目录、路径穿越与 hash 检查；GET/HEAD only | Viewer server tests | 复用 |
| Runtime Scene → Viewer | 原 master 缺失 | 无 runtime-scene.json 生成器；Viewer 只消费 scene.json | 无新 Runtime Scene 实际运行证据 | VS2-001 / PR #26 已补齐并合并；并将可选 runtime_scene 配置接入 Scene Package Builder |

## 2. 目录与职责

- `kynorbit-lab/`：实验执行、数据集、Runner、Scene Package、评估和可复现脚手架；仍是 monorepo 内自包含项目目录。
- `schemas/`：Scene/Asset/Run/Quality/Runtime Scene/数据集/实验契约及 fixtures。
- `viewer/`：TypeScript + Three.js WebGL2 浏览器 Viewer、受限本地 HTTP server、单元/服务测试和手动 Playwright browser-check。
- `04-experiments/R-001-ETH3D/`：实验报告、评价结果、预览、许可 Notice、Scene Package Spec 和历史 G3 E2E 证据。
- `03-projects/PROJECT-STATUS.json`：总控状态；本次发现其 master SHA/CI 和 current_phase 过期，已在 Stage 1 PR 中同步。

## 3. 测试与 CI 盘点

master 最新验证：Actions [51308869194](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51308869194)，commit `05d2245`，SUCCESS。

成功步骤：Registry/文件/Markdown link 校验、Dashboard 生成一致性、Lab scripts/package/tests 编译、JSON/TOML manifest 校验、Lab safety/dataset preflight tests、whitespace、Python/TypeScript Runtime Scene validator parity、Viewer Vitest + Node local-server tests、TypeScript + Vite build。

正常 CI 中 R-001 重型数据下载、COLMAP 运行、官方 evaluator 和大文件上传步骤为 SKIPPED；不能把静态 CI PASS 描述成 GPU 实验重新运行。

- Lab 测试目录：`kynorbit-lab/tests/`，覆盖 Runner、Scene Package、数据集/许可/路径、安全、COLMAP 参数映射、Runtime Scene 合同、G-001/C-001 实验。
- Viewer 测试目录：`viewer/tests/`，覆盖 PLY、Scene Document、Manifest validation、URI/security、local server。
- Browser E2E：`viewer/scripts/browser-check.mjs`，需要用户本机 Chrome/Edge 和实际 package root，不是每次普通 CI 自动执行。

## 4. 已知缺口与技术债

1. Runtime Scene v0.1 原 master 只有 schema/validator/fixtures；VS2-001 / PR #26 增加生产生成器、Scene Package Builder 可选集成和 Viewer adapter；CI Run 51314164076 已通过 Chromium synthetic browser E2E，真实 delivery_area package E2E 仍待用户本机验证。
2. Viewer 支持 PLY point cloud 和 GLB mesh；不支持原始 Poisson PLY Mesh，当前用派生 GLB preview。
3. Runner 目前仅有一个 allowlisted `r001.scene-package` 工作流；尚未把下载、COLMAP、MVS、评估和 package build 编排成单一自动化全链路。
4. G3 真实 package E2E 证据来自 2026-12-17；PR #26 的新 Runtime Scene 代码仍需本机真实 package browser run。
5. R-001 点云视觉验收 PARTIAL，Mesh gate PARTIAL；自动几何分数不替代人工视觉判断。
6. ETH3D 仅 CC BY-NC-SA 4.0 非商业研究用途；商业化验证必须改用权利清晰的自采/授权数据。
7. 当前没有用户确认的语义对象编辑需求；不启动通用编辑器、Save/Load 或完整 RT-005。

## 5. 结论

VS1-04 完成。已有真实重建、资产封装、验证、Viewer 和测试底座。VS001 的最小工程增量是 Runtime Scene Document 生成与只读 Viewer 接入，而不是重写整个平台。
