# Kynorbit Project Portal (V4)

This directory contains the public-facing, static multi-page project portal. Portal V4 preserves the V3 spatial system and data-driven diagrams, then adds benchmark-aligned page orientation, `Ctrl/⌘K` global search, evidence-table controls, glossary relation navigation and mobile progressive disclosure. Dynamic status still comes only from canonical registries. Locked design system: [DESIGN.md](../DESIGN.md); product truth: [PRODUCT.md](../PRODUCT.md); design/QA skills (Impeccable + Hallmark + project kynorbit-* skills): [.workbuddy-ai/skills/README.md](../.workbuddy-ai/skills/README.md). Historical portal iteration reports and pre-V4 process artifacts remain in Git history.

## Local preview

Run the generator from the repository root, then serve the docs directory over HTTP. Do not open the HTML files directly with file:// because the portal fetches local JSON data.

```bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
python -m http.server 8000 --directory docs
```

Open http://127.0.0.1:8000/.

## Information architecture

- index.html: spatial-sheet product narrative — hero with real Viewer scene viewport (4 real view switches, HUD chips, F1 attribution caveat), Create / Reconstruct / Organize / Experience capability rail bound to real statuses (C-001 REJECTED, R-001 PARTIAL, VS2-01 DONE, VS2-03 DONE / VS2-06 DEFERRED), five-column real status strip, "what problem → platform mechanism → real implementation/evidence" three-column strip, GSAP core work loop, three-stage real evidence chain (input photos → fused point cloud → derived GLB), explicit separation of long-term vision / current delivered / next targets, compact seven-experiment status links. No duplicated ledger table or KPI card wall (V4 audit height 4,678 px at 1440).
- strategy.html: mission, long-term goals, user value, core principles, dual tracks, A–E capability domains, AI/human responsibilities, build-vs-external boundary and explicit non-goals; the G01–G12 matrix renders status, maturity, gaps, next task and dependencies directly from `00-program/goal-baseline.json`.
- roadmap.html: spatial Stage 0–4 + Gate flow (5 stage cards, 5 gate diamonds PASS / NOT_PASSED / PLANNED, 9 connectors, GSAP play/step/replay/reset, click stage or gate for full details), VS2 task dependency chain parsed from Backlog `dependency`, stage status table and five static stage detail panels; a separate G01–G12 topology and overall four-phase Gate view comes from the same goal baseline without changing existing Stage 0–4 statuses.
- architecture.html: blueprint-aligned Layered Topology Map — six layer bands L0–L5 (defined by `ARCHITECTURE-BLUEPRINT-v0.2.md` §3.1) plus the non-numbered **FB** cross-layer evaluation/repair rail (4 modules), 25 modules with maturity labels and machine status codes (planned/deferred nodes dashed, blocked/rejected red-edged), 34 evidence-graded dependencies (8 code / 3 schema / 18 contract / 5 planned; generator verifies code/schema patterns in source), 8-step GSAP playback (6 layers + FB + feedback closure), layer highlight/dim focus (keeps all 25 modules in context), local relation view, dependency and planned-dependency toggles, 25-row module–code–evidence traceability table, cross-layer contract table, data-object table, build-vs-external boundary, mobile 7-section accordion.
- experiments.html: three distinct technical-principle templates — branching representation flow (Images → Camera Poses → Point Cloud / Mesh → Evaluation), same-camera geometry comparison (4 real review-packet presets, pc/glb/both layer switch per pane, synchronized pan + 1×–4× zoom + loupe, metric attribution table) and spatial bounds audit diagram (+Z-up → +Y-up quaternion, measured AABBs, 1%–99% core range, 25,217 fused outliers); plus seven experiment cards with search and capability/priority/status filters.
- projects.html (项目状态): project/acceptance status page — state machine with 8 lifecycle states and 9 gate transitions whose items are resolved live from EXPERIMENT-REGISTRY / ACTIVE-BACKLOG (R-001 PARTIAL, H-001/D-001 BLOCKED_LICENSE, C-001 REJECTED, R-003 BASELINE_ONLY, R-002 PLANNED, VS2-01/02/03/04 DONE; WAITING_USER is currently empty), VS2 task dependency chain, Stage 2 task list with Issue/PR/CI/evidence links, HUMAN-ACCEPTANCE record table, seven-experiment ledger, the program/specialist project portfolio, and the read-only Project → Dataset → Task → Experiment/Run → Artifact → Review → Delivery workspace model with its VS001 trace.
- delivery.html: spatial-sheet playable VS001 reconstruction pipeline (Input Assets → Preprocessing → Reconstruction → Quality Evaluation → Scene Package → Runtime Viewer → Human Acceptance / Stage 2 Gate) with custom station glyphs, drawn connectors, data particles, a seven-card real-material filmstrip, real intermediate evidence per stage, plus a system-collaboration sequence diagram (6 lanes / 8 messages; all 8 messages in `state=executed`, with m8 VS2-04 resolved to `status=DONE` after the 2026-12-31 owner re-review while reconstruction m3 still reflects `experiment:R-001` PARTIAL), Stage 2 tasks, five status distinctions, real Viewer screenshot, human-acceptance records, measurement log and limitations.
- glossary.html: technical glossary, newcomer FAQ, searchable 21-term index, five-stage production-chain relation map and per-term links to real modules, experiments and evidence pages.

## Assets and stack

The portal makes no remote font/icon/CDN requests. One third-party library is vendored locally:

- `docs/assets/portal.css`: V3 dark sheet — design tokens (colors, typography, spacing, radii, motion durations/easings), layout system, components, diagram styles, responsive rules and `prefers-reduced-motion` fallback. Used by all pages as the shared base and by the five dark pages (`body[data-sheet="v3"]`).
- `docs/assets/portal-spatial.css`: "Spatial Computing + Digital Twin" sheet for `body[data-sheet="spatial"]` (all eight pages since V3.2) — graphite/navy/ice-cyan tokens (`--sp-*` incl. V3.2 text/link tokens, 4px spacing scale), hero + real specimen viewport, Layered Topology Map with maturity/evidence-grade/layer-focus/local-relation styles, geometry comparison, six principle templates, task chain, ledger tables, mobile touch targets (≥44px) and reduced-motion rules.
- `docs/assets/portal-v4.css`: shared V4 layer for page-guide strips, global command palette, evidence filters/counts, glossary relation map, target highlight and mobile progressive disclosure; loaded after `portal.css` and `portal-spatial.css` on all eight pages.
- `docs/assets/portal.js`: page renderers (home, strategy, roadmap, architecture, experiments, projects, delivery, glossary) and inline SVG icon subset; reads `data/command-center.json`.
- `docs/assets/portal-diagrams.js`: V3 Diagram & Motion Engine exposing `window.KynorbitDiagrams.*`; kept loaded for backward compatibility with older shells, but no V3.2 page mounts it (roadmap and experiments now use `KynorbitPrinciples` / `KynorbitSpatial`).
- `docs/assets/portal-spatial.js`: GSAP Diagram Engine exposing `window.KynorbitSpatial.mountLoop / mountArchitecture / mountPipeline / mountStages` (timeline playback, drawn connectors, flowing particles, module details, blueprint-aligned architecture with FB rail, layer highlight/dim, local relation view, mobile accordion).
- `docs/assets/portal-principles.js`: multi-template principle engine exposing `window.KynorbitPrinciples.mountGeometryCompare / mountRepresentationFlow / mountSequence / mountStateMachine / mountSpatialBounds / mountRoadmapFlow / destroyAll`, with shared `createPlayer` GSAP controller and reduced-motion / mobile fallbacks.
- `docs/assets/fonts/`: self-hosted IBM Plex Sans (400/500/600/700 latin woff2) and IBM Plex Mono (400/600 latin woff2) with SIL OFL 1.1 license files; loaded via `@font-face`, no remote font requests.
- `docs/assets/vendor/gsap/gsap.min.js` + `LICENSE.txt`: vendored GSAP 3.13.0 (official distribution file, SHA-256 `96c01b81f44a3290e2b4532f55e2c9534b2adc43273a19f3756b2cb41f0fd0b6`) under the Webflow GSAP Standard License (not MIT; permitted for use on websites and web applications). Loaded locally with `<script defer>`; no CDN.
- `docs/assets/evidence/`: seven real VS001 evidence images copied from repository artifacts (input photo contact sheet, fused point cloud, GLB preview, point-cloud + GLB overlay, point-cloud quality report, Mesh diagnostics, Scene/Runtime panels) with provenance and CC BY-NC-SA 4.0 non-commercial restrictions in `SOURCES.md`.
- `docs/assets/evidence/portal-v4/`: design-review evidence only — 24 before + 24 after WebP captures at 1440/1024/390 plus 59 archived benchmark visit screenshots; source metadata and scores live in the two V4 JSON files.
- `docs/assets/vertical-slice-delivery-area.png`: real Viewer screenshot (`04-both-front.png` from the VS001 review packet), labelled as automated technical evidence, not human acceptance.

## Data ownership

The portal deliberately separates explanatory content from dynamic project facts:

- `docs/data/portal-content.json`: human-readable descriptions, examples, FAQ, glossary, and diagram structure/copy (`architecture_diagram`, `delivery_flow`, `experiment_principle`, `work_loop`) including `status_source` / `status_rule` references and real evidence `media` paths — **not** hard-coded dynamic statuses.
- `docs/data/benchmark-matrix-v4.json`: 9 real benchmark visits, observed interactions, Kynorbit problems, implemented changes, verification methods, screenshot provenance and the embedded DA3/VGGT license preflight summary.
- `docs/data/portal-v4-audit.json`: 8 pages × 8 experience dimensions before/after, measured overflow/console/height data, residual issues and evidence links; experience scores never replace scientific quality or human acceptance.
- `00-program/goal-baseline.json` and `schemas/goal-baseline.schema.json`: canonical G01–G12 status, maturity, dependency graph, overall phases, first-phase Backlog, workspace model, spatial audit and technical benchmark references; `generate_dashboard.py` embeds this source as `goal_program`.
- `03-projects/PROJECT-REGISTRY.json` and `PROJECT-STATUS.json`: project identity and current status.
- `04-experiments/EXPERIMENT-REGISTRY.json`: experiment identity, lifecycle, priorities, research question and evidence.
- `05-datasets/DATASET-REGISTRY.json`: dataset version, rights, permitted purpose and acquisition status.
- `09-dashboard/HUMAN-ACCEPTANCE.json`: owner decisions and acceptance boundaries.
- `00-program/DELIVERY-ROADMAP-v1.0.md` and `ACTIVE-BACKLOG.md`: stage and active task definitions.
- `04-experiments/STAGE-3-MINIMUM-START-PLAN.md` and `04-experiments/stage3-preflight.json`: proposal and preflight evidence for Stage 3; they do not authorize downloads or GPU execution.

The generator resolves diagram statuses from those sources (e.g. `experiment:R-001` → `PARTIAL`, `task:VS2-04` → `DONE`, `human:R-001-VISUAL` → `PARTIAL`) — including the seven `work_loop` stations — and fails loudly if a referenced source or evidence path is missing.

Run `python scripts/generate_dashboard.py` after changing explanatory content or canonical source files. The generator writes the committed page shells (including `<noscript>` fallback), `docs/data/command-center.json`, `docs/data/project-dashboard.json` and `09-dashboard/PROJECT-OVERVIEW.md`. Use `python scripts/generate_dashboard.py --check` to verify committed outputs are up to date (CI enforces this with `git diff --exit-code`). `docs/data/site-build.json` is build/deploy identity: git-ignored, written locally from git HEAD for preview, and overwritten by the Pages workflow with the actual commit and run id at deploy time.

Run `python scripts/validate_portal.py` to check content coverage, critical status/rights boundaries, the six-layer architecture diagram, the seven-node delivery flow (`quality` node must stay `PARTIAL` while R-001 is PARTIAL and `human_acceptance` node is `DONE` after Stage 2 Gate passes), the five-stage R-001 principle diagram (F1 only for fused point cloud; no official F1 for Mesh), repository source links, page assets and no-script fallback. V4 checks also enforce 8 page guides, 21 glossary relation mappings and five-stage flow, 9 benchmarks, 48 archived page screenshots, all eight after scores ≥4, zero overflow/console errors and the unexecuted Stage 3 preflight boundaries. GitHub Pages runs the same generation and validation steps before publishing.

Browser smoke and visual checks (requires local Chrome/Edge and `viewer/node_modules`):

```bash
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
CHROME_PATH=<chrome-or-edge> node scripts/capture_portal_audit.mjs <audit-output-dir>
```

The test loads all eight pages at desktop (1440px) and mobile (390px) sizes and asserts: CSS root tokens and WCAG AA text contrast (computed contrast ratio); no horizontal overflow; status badges with machine codes; V4 page purpose/decision/anchors, command-palette search/arrow/Escape/focus restoration, architecture evidence filters/count/reset/topology focus, experiment count/reset, glossary relation map/count/search and mobile disclosure open/closed states; home narrative and real specimen switching; architecture 25 modules/34 dependencies; delivery pipeline/sequence status boundaries; representation flow, geometry compare and spatial bounds; roadmap/projects state machine; keyboard focus ring; internal `.html` links; data-load failure fallback; reduced-motion behaviour for all nine timeline diagrams; no-script fallback; mobile layouts. It writes 31 screenshots to `PORTAL_EVIDENCE_DIR`; CI uploads them as the `kynorbit-project-portal-preview` artifact. The separate `capture_portal_audit.mjs` captures the 24 page screenshots + DOM measurements used for design-audit updates.

The browser does not call GitHub APIs. It loads the locally generated `data/command-center.json` and optional `data/site-build.json`. The footer distinguishes the last recorded project verification (from `PROJECT-STATUS.json`), the local/build commit and the Pages deployment run identity. Without JavaScript, each page renders a `<noscript>` fallback with key project status, boundaries and repository documentation links.

## Status and legal boundaries

- A–E are long-term capability domains; Stage 0–4 are delivery stages; experiment IDs are a separate namespace.
- Planned projects are not presented as already-created standalone repositories.
- CI, synthetic E2E, real-data execution, quality metrics and human acceptance remain separate.
- ETH3D delivery_area remains restricted to the user-confirmed non-commercial research scope under CC BY-NC-SA 4.0.
- The G-001 source content rights have not been independently verified; upload authorization is not a commercial or broad redistribution license.
- G01–G12 are long-term goal IDs and their four overall phases are distinct from the existing Stage 0–4 delivery stages. All four overall phase Gates remain `NOT_PASSED`; the goal baseline does not authorize new GPU runs or weight downloads.
- Portal V4 renders canonical statuses and never auto-upgrades them: human acceptance changes (VS2-04 = ACCEPTED on 2026-12-31; R-001 PARTIAL and C-001 REJECTED unchanged), Stage 2 Gate status (`PASSED` for the VS001 read-only review slice only, R-001 and VS2-04 items 4/5 quality limits still PARTIAL), the merged PR #41 Viewer implementation and Issue state (Issue #27 and #4 OPEN) all come from canonical registries and explicit owner decisions. Stage 3 remains PLANNED and its preflight is not execution authorization.

## Project-level AI skills

Reusable development conventions live in `.workbuddy-ai/skills/` (tracked in git):

- `kynorbit-visual-design`: design tokens, typography, layout and component rules.
- `kynorbit-motion-design`: motion timings, playback architecture and reduced-motion rules.
- `kynorbit-diagram-engineering`: data-driven SVG diagram and evidence-binding rules.
- `kynorbit-visual-qa`: required validators, browser checks, screenshots and QA evidence.

## V4 benchmark-aligned upgrade (2026-12-31)

- Eight page-guide strips answer “what is this page for → what should the reader decide → where to go next”; the benchmark names come from `docs/data/benchmark-matrix-v4.json`.
- `Ctrl/⌘K` global search indexes pages, architecture modules, experiments, terms, stages and tasks. It supports ArrowUp/Down, Enter, Escape, focus trap/restoration, same-page topology focus and cross-page module/term deep links.
- Architecture evidence adds search/layer/maturity/count/reset and “在拓扑中聚焦”; experiments add live counts/reset; glossary adds per-term module/experiment/evidence links and a five-stage production-chain relation map covering all 21 terms.
- Dense mobile evidence uses labelled native `<details>` while desktop stays expanded. Browser tests assert initial collapsed state, expansion, scroll containment and no page overflow.
- `docs/data/portal-v4-audit.json` records all 8 pages and 8 dimensions before/after; every after score is ≥4. `scripts/validate_portal.py` enforces the score floor, 9-benchmark coverage, 48 page screenshot files, glossary relations and Stage 3 preflight boundaries. Benchmark observations are design evidence, never project-quality or human-acceptance evidence.

## V3.3 precision & cross-engine verification (2026-12-27)

- `architecture.html` now uses right-corridor Lane Routing for cross-band `depends_on` edges, defaults to emphasizing code/Schema relations, and provides module search, layer/status filters, relation-evidence panels and a 34-row dependency ledger. `validate_portal.py` and `test_portal_browser.mjs` enforce that all 25 modules and 34 dependencies remain present and traceable.
- `index.html` labels specimen captures as `STATIC CAPTURE` (non-live) with camera metadata and local Viewer serve commands; `experiments.html` provides a TOC, collapsed `<details>` technical sections, metric scopes and camera-locked comparison; `projects.html` renders the single-source 17-row traceability matrix (`traceability_map`).
- Cross-engine check (requires Playwright Firefox and WebKit builds installed; not part of default CI because CI installs Chromium only):

```bash
node --check scripts/test_portal_engines.mjs
CHROME_PATH="<chrome>" node scripts/test_portal_engines.mjs
```

It writes JSON results and screenshots to `PORTAL_ENGINE_OUT` or the OS temp directory (`kynorbit-portal-engines/`); no preview files are committed to the repository. macOS Safari itself must be verified on macOS; the script's WebKit run is an engine-port proxy.
