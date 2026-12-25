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

- index.html: plain-language introduction, inputs → process → outputs, VS001 real example, A–E capability map, Stage 0–4 timeline, current position and newcomer reading path.
- strategy.html: mission, long-term goals, user value, core principles, dual tracks, A–E capability domains, AI/human responsibilities, build-vs-external boundary and explicit non-goals.
- roadmap.html: interactive Stage 0–4 dependency timeline (play/step/click details) plus full static text details for every stage.
- architecture.html: interactive six-layer architecture diagram (25 modules, playback, layer focus, module detail panel) plus data flow, core contracts and responsibility boundaries.
- experiments.html: interactive R-001 reconstruction principle diagram (Images → Camera Poses → Point Cloud → Mesh → Evaluation) plus the seven experiment cards with search and capability/priority/status filters.
- projects.html: program and specialist project portfolio, lifecycle, dependencies and repository boundaries.
- delivery.html: playable VS001 end-to-end flow (Input Assets → Preprocessing → Reconstruction → Quality Evaluation → Scene Package → Runtime Viewer → Human Acceptance / Stage 2 Gate), Stage 2 tasks, five status distinctions, real Viewer screenshot, human-acceptance records and limitations.
- glossary.html: technical glossary and newcomer FAQ with search.

## Assets and stack

Portal V3 adds no third-party runtime dependencies and makes no remote font/icon/CDN requests:

- `docs/assets/portal.css`: design tokens (colors, typography, spacing, radii, motion durations/easings), layout system, components, diagram styles, responsive rules and `prefers-reduced-motion` fallback.
- `docs/assets/portal.js`: page renderers (home, strategy, roadmap, architecture, experiments, projects, delivery, glossary) and inline SVG icon subset; reads `data/command-center.json`.
- `docs/assets/portal-diagrams.js`: reusable Diagram & Motion Engine exposing `window.KynorbitDiagrams.mountArchitecture / mountFlow / mountRoadmap / mountExperimentPrinciple / destroyAll`. Provides SVG layouts (horizontal desktop / vertical mobile), play/pause/step/replay controls, node details, keyboard navigation, layer focus and reduced-motion behaviour.
- `docs/assets/vertical-slice-delivery-area.png`: real Viewer screenshot (`04-both-front.png` from the VS001 review packet), labelled as automated technical evidence, not human acceptance.

## Data ownership

The portal deliberately separates explanatory content from dynamic project facts:

- `docs/data/portal-content.json`: human-readable descriptions, examples, FAQ, glossary, and diagram structure/copy (`architecture_diagram`, `delivery_flow`, `experiment_principle`) including `status_source` / `status_rule` references — **not** hard-coded dynamic statuses.
- `03-projects/PROJECT-REGISTRY.json` and `PROJECT-STATUS.json`: project identity and current status.
- `04-experiments/EXPERIMENT-REGISTRY.json`: experiment identity, lifecycle, priorities, research question and evidence.
- `05-datasets/DATASET-REGISTRY.json`: dataset version, rights, permitted purpose and acquisition status.
- `09-dashboard/HUMAN-ACCEPTANCE.json`: owner decisions and acceptance boundaries.
- `00-program/DELIVERY-ROADMAP-v1.0.md` and `ACTIVE-BACKLOG.md`: stage and active task definitions.

The generator resolves diagram statuses from those sources (e.g. `experiment:R-001` → `PARTIAL`, `task:VS2-04` → `WAITING_USER`, `human:R-001-VISUAL` → `PARTIAL`) and fails loudly if a referenced source or evidence path is missing.

Run `python scripts/generate_dashboard.py` after changing explanatory content or canonical source files. The generator writes the committed page shells (including `<noscript>` fallback), `docs/data/command-center.json`, `docs/data/project-dashboard.json` and `09-dashboard/PROJECT-OVERVIEW.md`. Use `python scripts/generate_dashboard.py --check` to verify committed outputs are up to date (CI enforces this with `git diff --exit-code`). `docs/data/site-build.json` is build/deploy identity: git-ignored, written locally from git HEAD for preview, and overwritten by the Pages workflow with the actual commit and run id at deploy time.

Run `python scripts/validate_portal.py` to check content coverage, critical status/rights boundaries, the six-layer architecture diagram, the seven-node delivery flow (must keep `PARTIAL` and `WAITING_USER` visible), the five-stage R-001 principle diagram (F1 only for fused point cloud; no official F1 for Mesh), repository source links, page assets and no-script fallback. GitHub Pages runs the same generation and validation steps before publishing.

Browser smoke and visual checks (requires local Chrome/Edge and `viewer/node_modules`):

```bash
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
```

The test loads all eight pages at desktop (1440px) and mobile (390px) sizes and asserts: CSS root tokens and readable text contrast; no horizontal overflow; status badges with machine codes; home evidence image; architecture diagram (6 layers / 25 modules / real statuses / play-pause-step-replay / module click / keyboard Enter / layer focus + reset); delivery flow (7 nodes / non-all-DONE / real F1 attribution / play-pause-step-replay / node details); roadmap timeline + static detail backup; experiment principle stages (point-cloud F1 vs Mesh diagnostics); all experiment filters and glossary search; keyboard focus ring; internal `.html` links; data-load failure fallback; reduced-motion behaviour (jump to final step, animations off, details still interactive); no-script fallback; mobile vertical diagram layout. It writes 8 desktop + 8 mobile + interaction-state screenshots (e.g. `architecture-focus-desktop.png`, `delivery-flow-playing-desktop.png`, `delivery-node-selected-desktop.png`, `experiments-mesh-desktop.png`, `delivery-mobile-diagram.png`) to `PORTAL_EVIDENCE_DIR`. CI uploads them as the `kynorbit-project-portal-preview` artifact; compressed previews are kept in `09-dashboard/portal-preview/`.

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
