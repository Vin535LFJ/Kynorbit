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
