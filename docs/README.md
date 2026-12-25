# Kynorbit Project Portal (V3)

This directory contains the public-facing, static multi-page project portal. Portal V3 upgrades the visual system, adds a reusable Diagram & Motion Engine with interactive technical diagrams, and keeps all dynamic status data generated from canonical registries. Design rationale and trade-offs: [09-dashboard/PORTAL-V3-DESIGN.md](../09-dashboard/PORTAL-V3-DESIGN.md). Locked design system: [DESIGN.md](../DESIGN.md); product truth: [PRODUCT.md](../PRODUCT.md); design skill installation and collaboration record (Impeccable + Hallmark + kynorbit-*): [09-dashboard/PORTAL-V3-SKILLS.md](../09-dashboard/PORTAL-V3-SKILLS.md).

## Local preview

Run the generator from the repository root, then serve the docs directory over HTTP. Do not open the HTML files directly with file:// because the portal fetches local JSON data.

```bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
python -m http.server 8000 --directory docs
```

Open http://127.0.0.1:8000/.

## Information architecture

- index.html: blueprint-sheet home — engineering title-block masthead (real stage/gate/acceptance/licence readout), full-width GSAP "core work loop" diagram (7 status-bound stations), real VS001 evidence specimen showcase with four view switches, inputs → process → outputs drafting columns, playable Stage 0–4 roadmap with expandable gate/dependency details, experiment status ledger table, and current delivery / next-gate columns.
- strategy.html: mission, long-term goals, user value, core principles, dual tracks, A–E capability domains, AI/human responsibilities, build-vs-external boundary and explicit non-goals.
- roadmap.html: interactive Stage 0–4 dependency timeline (play/step/click details) plus full static text details for every stage.
- architecture.html: blueprint-sheet isometric six-layer architecture diagram — 6 slabs (L0–L5), 25 status-bound modules, 31 real `depends_on` curves, cross-layer data-flow edges, GSAP playback, module click/keyboard detail, layer focus (viewBox zoom + layer detail panel); plus cross-layer contract table, data-object table and build-vs-external boundary.
- experiments.html: interactive R-001 reconstruction principle diagram (Images → Camera Poses → Point Cloud → Mesh → Evaluation) plus the seven experiment cards with search and capability/priority/status filters.
- projects.html: program and specialist project portfolio, lifecycle, dependencies and repository boundaries.
- delivery.html: blueprint-sheet playable VS001 reconstruction pipeline (Input Assets → Preprocessing → Reconstruction → Quality Evaluation → Scene Package → Runtime Viewer → Human Acceptance / Stage 2 Gate) with custom station glyphs, drawn connectors, data particles, a seven-card real-material filmstrip, real intermediate evidence per stage (source photos, fused point cloud, point-cloud/Mesh quality reports, Scene/Runtime panels, GLB preview, alignment-error SVG), Stage 2 tasks, five status distinctions, real Viewer screenshot, human-acceptance records, measurement log and limitations.
- glossary.html: technical glossary and newcomer FAQ with search.

## Assets and stack

The portal makes no remote font/icon/CDN requests. One third-party library is vendored locally:

- `docs/assets/portal.css`: V3 dark sheet — design tokens (colors, typography, spacing, radii, motion durations/easings), layout system, components, diagram styles, responsive rules and `prefers-reduced-motion` fallback. Used by all pages as the shared base and by the five dark pages (`body[data-sheet="v3"]`).
- `docs/assets/portal-blueprint.css`: "Technical Blueprint & Specimen" sheet for `body[data-sheet="blueprint"]` (home, architecture, delivery) — blueprint tokens (`--bp-*`), masthead/title-block, `.bp-diagram` shell, SVG slab/node/edge/particle styles, specimen showcase, filmstrip, stage expanders, ledger tables, responsive and reduced-motion rules.
- `docs/assets/portal.js`: page renderers (home, strategy, roadmap, architecture, experiments, projects, delivery, glossary) and inline SVG icon subset; reads `data/command-center.json`.
- `docs/assets/portal-diagrams.js`: V3 Diagram & Motion Engine exposing `window.KynorbitDiagrams.mountArchitecture / mountFlow / mountRoadmap / mountExperimentPrinciple / destroyAll`; still used by roadmap and experiments.
- `docs/assets/portal-blueprint.js`: GSAP Diagram Engine exposing `window.KynorbitBlueprint.mountLoop / mountArchitecture / mountPipeline / mountStages` for the three blueprint pages (timeline playback, drawn connectors, flowing particles, node details, layer focus, stage expansion).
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

The generator resolves diagram statuses from those sources (e.g. `experiment:R-001` → `PARTIAL`, `task:VS2-04` → `WAITING_USER`, `human:R-001-VISUAL` → `PARTIAL`) — including the seven `work_loop` stations — and fails loudly if a referenced source or evidence path is missing.

Run `python scripts/generate_dashboard.py` after changing explanatory content or canonical source files. The generator writes the committed page shells (including `<noscript>` fallback), `docs/data/command-center.json`, `docs/data/project-dashboard.json` and `09-dashboard/PROJECT-OVERVIEW.md`. Use `python scripts/generate_dashboard.py --check` to verify committed outputs are up to date (CI enforces this with `git diff --exit-code`). `docs/data/site-build.json` is build/deploy identity: git-ignored, written locally from git HEAD for preview, and overwritten by the Pages workflow with the actual commit and run id at deploy time.

Run `python scripts/validate_portal.py` to check content coverage, critical status/rights boundaries, the six-layer architecture diagram, the seven-node delivery flow (must keep `PARTIAL` and `WAITING_USER` visible), the five-stage R-001 principle diagram (F1 only for fused point cloud; no official F1 for Mesh), repository source links, page assets and no-script fallback. GitHub Pages runs the same generation and validation steps before publishing.

Browser smoke and visual checks (requires local Chrome/Edge and `viewer/node_modules`):

```bash
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
```

The test loads all eight pages at desktop (1440px) and mobile (390px) sizes and asserts: CSS root tokens and WCAG AA text contrast (computed contrast ratio, light or dark sheet); no horizontal overflow; status badges with machine codes; blueprint home (GSAP engine, 7-station loop, title-block readout, specimen view switching, 7-row ledger, playable/expandable Stage 0–4 roadmap); blueprint architecture (6 isometric slabs, 25 modules, real statuses, dependency highlight, layer focus + layer detail + reset, keyboard Enter); blueprint delivery pipeline (7 stations, PARTIAL + WAITING_USER kept, real point-cloud F1 attribution, point-cloud ↔ Mesh report switch, alignment SVG, 7-card real-material filmstrip, play/pause/step/replay, particles moving/stopped); roadmap timeline + static detail backup; experiment principle stages (point-cloud F1 vs Mesh diagnostics); all experiment filters and glossary search; keyboard focus ring; internal `.html` links; data-load failure fallback; reduced-motion behaviour (blueprint diagrams render complete static state, particles hidden, details still interactive; V3 diagrams jump to final step); no-script fallback; mobile vertical diagram layout. It writes 8 desktop + 8 mobile + interaction-state screenshots (e.g. `architecture-focus-desktop.png`, `delivery-flow-playing-desktop.png`, `delivery-node-selected-desktop.png`, `experiments-mesh-desktop.png`, `delivery-mobile-diagram.png`) to `PORTAL_EVIDENCE_DIR`. CI uploads them as the `kynorbit-project-portal-preview` artifact; compressed previews and the before/after correction comparison (`09-dashboard/portal-preview/v3-correction/compare.html`) are kept in `09-dashboard/portal-preview/`.

The browser does not call GitHub APIs. It loads the locally generated `data/command-center.json` and optional `data/site-build.json`. The footer distinguishes the last recorded project verification (from `PROJECT-STATUS.json`), the local/build commit and the Pages deployment run identity. Without JavaScript, each page renders a `<noscript>` fallback with key project status, boundaries and repository documentation links.

## Status and legal boundaries

- A–E are long-term capability domains; Stage 0–4 are delivery stages; experiment IDs are a separate namespace.
- Planned projects are not presented as already-created standalone repositories.
- CI, synthetic E2E, real-data execution, quality metrics and human acceptance remain separate.
- ETH3D delivery_area remains restricted to the user-confirmed non-commercial research scope under CC BY-NC-SA 4.0.
- The G-001 source content rights have not been independently verified; upload authorization is not a commercial or broad redistribution license.
- Portal V3 does not change strategy, experiment IDs, data splits, ADRs, human acceptance (R-001 PARTIAL, C-001 REJECTED), Stage 2 Gate status (NOT PASSED), VS2-04 (WAITING_USER) or Issue state.

## Project-level AI skills

Reusable development conventions live in `.workbuddy-ai/skills/` (tracked in git):

- `kynorbit-visual-design`: design tokens, typography, layout and component rules.
- `kynorbit-motion-design`: motion timings, playback architecture and reduced-motion rules.
- `kynorbit-diagram-engineering`: data-driven SVG diagram and evidence-binding rules.
- `kynorbit-visual-qa`: required validators, browser checks, screenshots and QA evidence.
