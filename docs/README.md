# Kynorbit Project Portal (V3)

This directory contains the public-facing, static multi-page project portal. Portal V3 upgrades the visual system, adds a reusable Diagram & Motion Engine with interactive technical diagrams, and keeps all dynamic status data generated from canonical registries. Locked design system: [DESIGN.md](../DESIGN.md); product truth: [PRODUCT.md](../PRODUCT.md); design/QA skills (Impeccable + Hallmark + project kynorbit-* skills): [.workbuddy-ai/skills/README.md](../.workbuddy-ai/skills/README.md). Historical portal iteration reports and before/after previews were removed as process artifacts on 2026-12-27 (see Git history).

## Local preview

Run the generator from the repository root, then serve the docs directory over HTTP. Do not open the HTML files directly with file:// because the portal fetches local JSON data.

```bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
python -m http.server 8000 --directory docs
```

Open http://127.0.0.1:8000/.

## Information architecture

- index.html: spatial-sheet product narrative — hero with real Viewer scene viewport (4 real view switches, HUD chips, F1 attribution caveat), Create / Reconstruct / Organize / Experience capability rail bound to real statuses (C-001 REJECTED, R-001 PARTIAL, VS2-01 DONE, VS2-03 DONE / VS2-06 DEFERRED), five-column real status strip, "what problem → platform mechanism → real implementation/evidence" three-column strip, GSAP core work loop, three-stage real evidence chain (input photos → fused point cloud → derived GLB), explicit separation of long-term vision / current delivered / next targets, compact seven-experiment status links. No duplicated ledger table or KPI card wall (page height 4,137 px at 1440).
- strategy.html: mission, long-term goals, user value, core principles, dual tracks, A–E capability domains, AI/human responsibilities, build-vs-external boundary and explicit non-goals.
- roadmap.html: spatial Stage 0–4 + Gate flow (5 stage cards, 5 gate diamonds PASS / NOT_PASSED / PLANNED, 9 connectors, GSAP play/step/replay/reset, click stage or gate for full details), VS2 task dependency chain parsed from Backlog `dependency`, stage status table and five static stage detail panels.
- architecture.html: blueprint-aligned Layered Topology Map — six layer bands L0–L5 (defined by `ARCHITECTURE-BLUEPRINT-v0.2.md` §3.1) plus the non-numbered **FB** cross-layer evaluation/repair rail (4 modules), 25 modules with maturity labels and machine status codes (planned/deferred nodes dashed, blocked/rejected red-edged), 34 evidence-graded dependencies (8 code / 3 schema / 18 contract / 5 planned; generator verifies code/schema patterns in source), 8-step GSAP playback (6 layers + FB + feedback closure), layer highlight/dim focus (keeps all 25 modules in context), local relation view, dependency and planned-dependency toggles, 25-row module–code–evidence traceability table, cross-layer contract table, data-object table, build-vs-external boundary, mobile 7-section accordion.
- experiments.html: three distinct technical-principle templates — branching representation flow (Images → Camera Poses → Point Cloud / Mesh → Evaluation), same-camera geometry comparison (4 real review-packet presets, pc/glb/both layer switch per pane, synchronized pan + 1×–4× zoom + loupe, metric attribution table) and spatial bounds audit diagram (+Z-up → +Y-up quaternion, measured AABBs, 1%–99% core range, 25,217 fused outliers); plus seven experiment cards with search and capability/priority/status filters.
- projects.html (项目状态): project/acceptance status page — state machine with 8 lifecycle states and 9 gate transitions whose items are resolved live from EXPERIMENT-REGISTRY / ACTIVE-BACKLOG (R-001 PARTIAL, H-001/D-001 BLOCKED_LICENSE, C-001 REJECTED, R-003 BASELINE_ONLY, R-002 PLANNED, VS2-01/02/03/04 DONE; WAITING_USER is currently empty), VS2 task dependency chain, Stage 2 task list with Issue/PR/CI/evidence links, HUMAN-ACCEPTANCE record table, seven-experiment ledger and the program/specialist project portfolio.
- delivery.html: spatial-sheet playable VS001 reconstruction pipeline (Input Assets → Preprocessing → Reconstruction → Quality Evaluation → Scene Package → Runtime Viewer → Human Acceptance / Stage 2 Gate) with custom station glyphs, drawn connectors, data particles, a seven-card real-material filmstrip, real intermediate evidence per stage, plus a system-collaboration sequence diagram (6 lanes / 8 messages; all 8 messages in `state=executed`, with m8 VS2-04 resolved to `status=DONE` after the 2026-12-31 owner re-review while reconstruction m3 still reflects `experiment:R-001` PARTIAL), Stage 2 tasks, five status distinctions, real Viewer screenshot, human-acceptance records, measurement log and limitations.
- glossary.html: technical glossary and newcomer FAQ with search.

## Assets and stack

The portal makes no remote font/icon/CDN requests. One third-party library is vendored locally:

- `docs/assets/portal.css`: V3 dark sheet — design tokens (colors, typography, spacing, radii, motion durations/easings), layout system, components, diagram styles, responsive rules and `prefers-reduced-motion` fallback. Used by all pages as the shared base and by the five dark pages (`body[data-sheet="v3"]`).
- `docs/assets/portal-spatial.css`: "Spatial Computing + Digital Twin" sheet for `body[data-sheet="spatial"]` (all eight pages since V3.2) — graphite/navy/ice-cyan tokens (`--sp-*` incl. V3.2 text/link tokens, 4px spacing scale), hero + real specimen viewport, Layered Topology Map with maturity/evidence-grade/layer-focus/local-relation styles, geometry comparison, six principle templates, task chain, ledger tables, mobile touch targets (≥44px) and reduced-motion rules.
- `docs/assets/portal.js`: page renderers (home, strategy, roadmap, architecture, experiments, projects, delivery, glossary) and inline SVG icon subset; reads `data/command-center.json`.
- `docs/assets/portal-diagrams.js`: V3 Diagram & Motion Engine exposing `window.KynorbitDiagrams.*`; kept loaded for backward compatibility with older shells, but no V3.2 page mounts it (roadmap and experiments now use `KynorbitPrinciples` / `KynorbitSpatial`).
- `docs/assets/portal-spatial.js`: GSAP Diagram Engine exposing `window.KynorbitSpatial.mountLoop / mountArchitecture / mountPipeline / mountStages` (timeline playback, drawn connectors, flowing particles, module details, blueprint-aligned architecture with FB rail, layer highlight/dim, local relation view, mobile accordion).
- `docs/assets/portal-principles.js`: multi-template principle engine exposing `window.KynorbitPrinciples.mountGeometryCompare / mountRepresentationFlow / mountSequence / mountStateMachine / mountSpatialBounds / mountRoadmapFlow / destroyAll`, with shared `createPlayer` GSAP controller and reduced-motion / mobile fallbacks.
- `docs/assets/fonts/`: self-hosted IBM Plex Sans (400/500/600/700 latin woff2) and IBM Plex Mono (400/600 latin woff2) with SIL OFL 1.1 license files; loaded via `@font-face`, no remote font requests.
- `docs/assets/vendor/gsap/gsap.min.js` + `LICENSE.txt`: vendored GSAP 3.13.0 (official distribution file, SHA-256 `96c01b81f44a3290e2b4532f55e2c9534b2adc43273a19f3756b2cb41f0fd0b6`) under the Webflow GSAP Standard License (not MIT; permitted for use on websites and web applications). Loaded locally with `<script defer>`; no CDN.
- `docs/assets/evidence/`: seven real VS001 evidence images copied from repository artifacts (input photo contact sheet, fused point cloud, GLB preview, point-cloud + GLB overlay, point-cloud quality report, Mesh diagnostics, Scene/Runtime panels) with provenance and CC BY-NC-SA 4.0 non-commercial restrictions in `SOURCES.md`.
- `docs/assets/vertical-slice-delivery-area.png`: real Viewer screenshot (`04-both-front.png` from the VS001 review packet), labelled as automated technical evidence, not human acceptance.

## Data ownership

The portal deliberately separates explanatory content from dynamic project facts:

- `docs/data/portal-content.json`: human-readable descriptions, examples, FAQ, glossary, and diagram structure/copy (`architecture_diagram`, `delivery_flow`, `experiment_principle`, `work_loop`) including `status_source` / `status_rule` references and real evidence `media` paths — **not** hard-coded dynamic statuses.
- `03-projects/PROJECT-REGISTRY.json` and `PROJECT-STATUS.json`: project identity and current status.
- `04-experiments/EXPERIMENT-REGISTRY.json`: experiment identity, lifecycle, priorities, research question and evidence.
- `05-datasets/DATASET-REGISTRY.json`: dataset version, rights, permitted purpose and acquisition status.
- `09-dashboard/HUMAN-ACCEPTANCE.json`: owner decisions and acceptance boundaries.
- `00-program/DELIVERY-ROADMAP-v1.0.md` and `ACTIVE-BACKLOG.md`: stage and active task definitions.

The generator resolves diagram statuses from those sources (e.g. `experiment:R-001` → `PARTIAL`, `task:VS2-04` → `DONE`, `human:R-001-VISUAL` → `PARTIAL`) — including the seven `work_loop` stations — and fails loudly if a referenced source or evidence path is missing.

Run `python scripts/generate_dashboard.py` after changing explanatory content or canonical source files. The generator writes the committed page shells (including `<noscript>` fallback), `docs/data/command-center.json`, `docs/data/project-dashboard.json` and `09-dashboard/PROJECT-OVERVIEW.md`. Use `python scripts/generate_dashboard.py --check` to verify committed outputs are up to date (CI enforces this with `git diff --exit-code`). `docs/data/site-build.json` is build/deploy identity: git-ignored, written locally from git HEAD for preview, and overwritten by the Pages workflow with the actual commit and run id at deploy time.

Run `python scripts/validate_portal.py` to check content coverage, critical status/rights boundaries, the six-layer architecture diagram, the seven-node delivery flow (`quality` node must stay `PARTIAL` while R-001 is PARTIAL and `human_acceptance` node is `DONE` after Stage 2 Gate passes), the five-stage R-001 principle diagram (F1 only for fused point cloud; no official F1 for Mesh), repository source links, page assets and no-script fallback. GitHub Pages runs the same generation and validation steps before publishing.

Browser smoke and visual checks (requires local Chrome/Edge and `viewer/node_modules`):

```bash
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
```

The test loads all eight pages at desktop (1440px) and mobile (390px) sizes and asserts: CSS root tokens and WCAG AA text contrast (computed contrast ratio); no horizontal overflow; status badges with machine codes; home narrative (4 capability items with real status, 7 experiment links, loop GSAP controls/particles/keyboard, real specimen switching, evidence images); architecture (7 bands incl. FB, 25 modules, maturity counts 14 active / 4 research / 4 planned / 3 blocked, 34 dependencies in 4 evidence grades, playback, filters, module detail with code evidence, local relation view, layer highlight/dim, reset, keyboard, traceability table 25 rows); delivery pipeline (7 stations, quality PARTIAL and human acceptance DONE, Stage 2 Gate PASSED, F1 attribution, report switch, alignment SVG, filmstrip, particles) and sequence (6 lanes, 8 messages all `state=executed` with m8 `DONE`, no pending, click message/lane, controls); representation flow (5 nodes/5 edges, branching, F1 vs no official F1), geometry compare (4 presets, real pc/glb/both captures, zoom/loupe/reset), spatial bounds (3 AABB boxes, 4 steps, audit numbers); roadmap (5 stages, 5 gates, 9 connectors, Stage 0/1/2 Gate PASS and Stage 3/4 PLANNED, task chain); projects state machine (8 states, 9 transitions, PARTIAL contains R-001, DONE contains VS2-01..04, WAITING_USER empty, task chain, acceptance records); experiment filters and glossary search; keyboard focus ring; internal `.html` links; data-load failure fallback; reduced-motion behaviour for all nine timeline diagrams (jump to final step, particles hidden, details interactive); no-script fallback; mobile layouts (architecture 7-section accordion, sequence 8 items, representation stack, bounds summary, geometry stacked panes, roadmap list, state list). It writes 31 screenshots to `PORTAL_EVIDENCE_DIR`; CI uploads them as the `kynorbit-project-portal-preview` artifact.

The browser does not call GitHub APIs. It loads the locally generated `data/command-center.json` and optional `data/site-build.json`. The footer distinguishes the last recorded project verification (from `PROJECT-STATUS.json`), the local/build commit and the Pages deployment run identity. Without JavaScript, each page renders a `<noscript>` fallback with key project status, boundaries and repository documentation links.

## Status and legal boundaries

- A–E are long-term capability domains; Stage 0–4 are delivery stages; experiment IDs are a separate namespace.
- Planned projects are not presented as already-created standalone repositories.
- CI, synthetic E2E, real-data execution, quality metrics and human acceptance remain separate.
- ETH3D delivery_area remains restricted to the user-confirmed non-commercial research scope under CC BY-NC-SA 4.0.
- The G-001 source content rights have not been independently verified; upload authorization is not a commercial or broad redistribution license.
- Portal V3 renders canonical statuses and never auto-upgrades them: human acceptance changes (VS2-04 = ACCEPTED on 2026-12-31; R-001 PARTIAL and C-001 REJECTED unchanged), Stage 2 Gate status (`PASSED` for the VS001 read-only review slice only, R-001 and VS2-04 items 4/5 quality limits still PARTIAL), the merged PR #41 Viewer implementation and Issue state (Issue #27 and #4 OPEN) all come from canonical registries and explicit owner decisions.

## Project-level AI skills

Reusable development conventions live in `.workbuddy-ai/skills/` (tracked in git):

- `kynorbit-visual-design`: design tokens, typography, layout and component rules.
- `kynorbit-motion-design`: motion timings, playback architecture and reduced-motion rules.
- `kynorbit-diagram-engineering`: data-driven SVG diagram and evidence-binding rules.
- `kynorbit-visual-qa`: required validators, browser checks, screenshots and QA evidence.

## V3.3 precision & cross-engine verification (2026-12-27)

- `architecture.html` now uses right-corridor Lane Routing for cross-band `depends_on` edges, defaults to emphasizing code/Schema relations, and provides module search, layer/status filters, relation-evidence panels and a 34-row dependency ledger. `validate_portal.py` and `test_portal_browser.mjs` enforce that all 25 modules and 34 dependencies remain present and traceable.
- `index.html` labels specimen captures as `STATIC CAPTURE` (non-live) with camera metadata and local Viewer serve commands; `experiments.html` provides a TOC, collapsed `<details>` technical sections, metric scopes and camera-locked comparison; `projects.html` renders the single-source 17-row traceability matrix (`traceability_map`).
- Cross-engine check (requires Playwright Firefox and WebKit builds installed; not part of default CI because CI installs Chromium only):

```bash
node --check scripts/test_portal_engines.mjs
CHROME_PATH="<chrome>" node scripts/test_portal_engines.mjs
```

It writes JSON results and screenshots to `PORTAL_ENGINE_OUT` or the OS temp directory (`kynorbit-portal-engines/`); no preview files are committed to the repository. macOS Safari itself must be verified on macOS; the script's WebKit run is an engine-port proxy.
