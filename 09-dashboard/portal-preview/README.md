# Portal V3 preview screenshots (2026-12-25)

Compressed JPEG previews of the generated Kynorbit Portal V3, captured from the local build of `docs/` in Chrome 159.0.8154.58 (headless, Windows) via Playwright. Design document: [09-dashboard/PORTAL-V3-DESIGN.md](../PORTAL-V3-DESIGN.md).

| File | Viewport | Page / state |
|---|---|---|
| `index-desktop.jpg` | 1440 px | 首页：Hero、状态摘要、输入→处理→输出、VS001 真实例子与截图、A–E、阶段、当前交付、阅读路径 |
| `strategy-desktop.jpg` | 1440 px | 目标与战略 |
| `roadmap-desktop.jpg` | 1440 px | 总体路线（交互时间轴 + 静态详情后备） |
| `architecture-desktop.jpg` | 1440 px | 系统架构（六层交互图） |
| `architecture-focus-desktop.jpg` | 1440 px | 架构图聚焦 Specialist Capabilities 层（其他层淡化，右侧层/模块详情） |
| `experiments-desktop.jpg` | 1440 px | 实验地图（R-001 重建原理图 + 7 个实验卡） |
| `experiments-mesh-desktop.jpg` | 1440 px | 实验原理图选中 Mesh 阶段（4,820,312 顶点 / 非水密 / 无官方 F1，PARTIAL） |
| `projects-desktop.jpg` | 1440 px | 项目组合 |
| `delivery-desktop.jpg` | 1440 px | 当前交付（VS001） |
| `delivery-flow-playing-desktop.jpg` | 1440 px | 端到端流程播放中（节点点亮、连线流动、进度指示） |
| `delivery-node-selected-desktop.jpg` | 1440 px | 端到端流程选中 Quality Evaluation 节点（F1@5cm 0.824972 仅 fused point cloud，PARTIAL） |
| `glossary-desktop.jpg` | 1440 px | 术语与 FAQ |
| `index-mobile.jpg` | 390 px | 首页（移动） |
| `roadmap-mobile.jpg` | 390 px | 路线图（移动） |
| `experiments-mobile.jpg` | 390 px | 实验地图（移动） |
| `delivery-mobile.jpg` | 390 px | 当前交付（移动） |
| `delivery-mobile-diagram.jpg` | 390 px | 移动端纵向端到端流程图（选中 Input Assets 节点） |

Reproduce:

```bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
cd viewer && npm ci && cd ..
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
```

`scripts/test_portal_browser.mjs` writes 21 full-page PNG screenshots (8 desktop + 8 mobile + interaction states) and asserts CSS tokens/contrast, no horizontal overflow, real status boundaries, architecture/flow/roadmap/experiment diagrams (play/pause/step/replay, node details, keyboard, focus/reset), reduced-motion behaviour, no-script fallback, filters, glossary search, internal links and error fallback. The Program Validation CI workflow uploads the PNG set as the `kynorbit-project-portal-preview` artifact. The JPEGs here are compressed copies for PR review; they are not a substitute for the live site or human acceptance.

Boundaries: this directory contains portal preview images only. It does not change project strategy, human acceptance (R-001 PARTIAL, C-001 REJECTED), Stage 2 Gate status (NOT PASSED), VS2-04 (WAITING_USER), experiment IDs, dataset rights or ETH3D licensing (CC BY-NC-SA 4.0, non-commercial research only).

## 视觉重构纠偏对照（2026-12-26）

`v3-correction/` 保存「技术蓝图与标本」样本页（首页 / 技术架构 / 当前交付）的旧/新对照：

- `v3-correction/before/`：旧版（master `2d6ed23`，V3 深色）三页的首屏 1440×1000、整页 1440、移动端 390 截图，共 9 张。
- `v3-correction/after/`：新版（分支 `feat/portal-v3-visual-correction`）同视口截图 9 张 + 5 个交互状态（架构层聚焦、架构模块选中、交付播放中、质量评价 Mesh 报告、reduced-motion 降级）。
- `v3-correction/compare.html`：并排对照页（直接打开即可查看旧/新首屏、整页、移动端与状态截图）。

报告：[09-dashboard/PORTAL-V3-CORRECTION-REPORT.md](../PORTAL-V3-CORRECTION-REPORT.md)。对照截图仅作技术证据，不替代项目负责人对 VS2-04 的人工视觉验收。

## Portal V3.1 Spatial 精修对照（2026-12-26）

`v3.1-spatial/` 保存从「蓝图/标本」样板升级为「Spatial Computing + Digital Twin」样本页的改造前后对照：

- `v3.1-spatial/before/`：改造前（master `23e3269`，六个等距菱形层板等）14 张 JPEG。
- `v3.1-spatial/after/`：改造后同视口 14 张 JPEG（含桌面 1440 首屏与整页、移动 390 整页、架构播放/选中/聚焦、流程播放/选中）。
- `v3.1-spatial/compare.html`：并排对照页。

报告：[09-dashboard/PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md](../PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md)。

## Portal V3.2 信息设计重构对照（2026-12-26）

`v3.2-information/` 保存从 V3.1（`6e7ff4c`）到 V3.2 的改造前后对照：

- `v3.2-information/before/`：改造前 21 张 JPEG（6 页 1440 首屏/整页、6 页 390 整页、架构播放/选中/层聚焦）。
- `v3.2-information/after/`：改造后 30 张 JPEG（同视口 + 6 个新图解 + 几何对照激活态 + 架构局部关系）。
- `v3.2-information/compare.html`：并排对照页（50 张图，含 V3.2 新增多模板图解画廊）。

报告：[09-dashboard/PORTAL-V3.2-INFORMATION-REFACTOR-REPORT.md](../PORTAL-V3.2-INFORMATION-REFACTOR-REPORT.md)。

## Portal V3.3 精修对照（2026-12-27）

`v3.3-precision/` 保存 V3.2 合并版到 V3.3 的精修对照与跨引擎证据：`before/`（V3.2 截图 17 张）、`after/`（Lane Routing、过滤、关系证据、静态首页、渐进实验卡与追溯矩阵等）、`engines/`（Chrome/Firefox/WebKit 截图与 `engine-test-results.json`）、`metrics-summary.json` 与 `compare.html`。报告见 [PORTAL-V3.3-PRECISION-REFINEMENT-REPORT.md](../PORTAL-V3.3-PRECISION-REFINEMENT-REPORT.md)。
