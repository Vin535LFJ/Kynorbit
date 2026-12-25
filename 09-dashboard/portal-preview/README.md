# Portal V2 preview screenshots (2026-12-25)

Compressed JPEG previews of the generated Kynorbit project portal, captured from the local build of `docs/` in Chrome 159.0.8154.58 (headless, Windows) via Playwright.

| File | Viewport | Page |
|---|---|---|
| `index-desktop.jpg` | 1440 px | 首页：定位、输入→处理→输出、VS001 例子、A–E、阶段、当前交付、阅读路径 |
| `strategy-desktop.jpg` | 1440 px | 目标与战略 |
| `roadmap-desktop.jpg` | 1440 px | 总体路线与 Stage 0–4 详情 |
| `architecture-desktop.jpg` | 1440 px | 系统架构 |
| `experiments-desktop.jpg` | 1440 px | 实验地图（7 个实验） |
| `projects-desktop.jpg` | 1440 px | 项目组合 |
| `delivery-desktop.jpg` | 1440 px | 当前交付（VS001） |
| `glossary-desktop.jpg` | 1440 px | 术语与 FAQ |
| `index-mobile.jpg` | 390 px | 首页（移动） |
| `roadmap-mobile.jpg` | 390 px | 路线图（移动） |
| `experiments-mobile.jpg` | 390 px | 实验地图（移动） |
| `delivery-mobile.jpg` | 390 px | 当前交付（移动） |

Reproduce:

```bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
cd viewer && npm ci && cd ..
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
```

`scripts/test_portal_browser.mjs` writes 16 full-page PNG screenshots (8 desktop + 8 mobile) and asserts CSS tokens/contrast, no horizontal overflow, machine-readable status codes, experiment filters, glossary search, keyboard focus ring, internal links, mobile navigation and the data-load failure fallback. The Program Validation CI workflow uploads those PNGs as the `kynorbit-project-portal-preview` artifact. The JPEG files here are compressed copies for review in the PR; they are not a substitute for the live site or for human acceptance.

Boundaries: this directory contains portal preview images only. It does not change project strategy, human acceptance (R-001 PARTIAL, C-001 REJECTED), Stage 2 Gate status, experiment IDs, dataset rights or ETH3D licensing (CC BY-NC-SA 4.0, non-commercial research only).
