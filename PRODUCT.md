# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **First-time visitors / external technical reviewers**: need to understand within ~3 minutes what Kynorbit is, what it is not, how its inputs become verifiable 3D scenes, and what is actually delivered today.
- **Project owner**: needs to see the current delivery stage, gates, real blockers, items awaiting their decision, and evidence without trusting marketing claims.
- **Developers and local AI agents**: need module boundaries, current implementation state, experiment map, acceptance criteria, source links and next tasks.
- **Research collaborators**: need to distinguish implemented, run, measured, human-accepted, planned and rejected capabilities.

## Product Purpose

Kynorbit is an AI-native 3D world creation, real-world reconstruction, scene organization and interactive experience R&D platform. The public portal (`docs/`) explains the project, presents the long-term A–E capability map and the staged delivery roadmap (Stage 0–4), maps all seven experiments (R-001, R-002, R-003, C-001, G-001, H-001, D-001), shows the project portfolio and architecture, and tracks the current Vertical Slice 001 (VS001) delivery and human acceptance.

Success means a reader who has never seen the repository can answer: what Kynorbit is / is not, its inputs → process → outputs, the difference between long-term capability domains and current delivery stages, what each experiment asks and has actually produced, what is done / blocked / awaiting human acceptance, and where the authoritative evidence lives.

## Positioning

Not a new game engine, not a universal foundation model, not a forced Mesh converter. Kynorbit organizes existing specialist tools and models (COLMAP, Blender, Three.js, VGGT, 3DGS, pose/rig tools) into a traceable, verifiable work system with explicit contracts (Scene Package, Runtime Scene, Provenance/License/Quality) and human-directed acceptance. The portal itself is evidence-driven: status, gates, rights and experiment states are generated from canonical registries, never hand-written into pages.

## Operating Context

- Static multi-page site under `docs/`, deployed to GitHub Pages by `.github/workflows/pages.yml`; no backend, no runtime GitHub API calls, no remote fonts/CDNs.
- Data is generated offline by `scripts/generate_dashboard.py` from `03-projects/PROJECT-REGISTRY.json`, `PROJECT-STATUS.json`, `04-experiments/EXPERIMENT-REGISTRY.json`, `05-datasets/DATASET-REGISTRY.json`, `09-dashboard/HUMAN-ACCEPTANCE.json`, `00-program/DELIVERY-ROADMAP-v1.0.md` and `00-program/ACTIVE-BACKLOG.md`; curated copy, diagram structure and V4 page guides/glossary relations live in `docs/data/portal-content.json`. Design evidence is separate from project truth: `docs/data/benchmark-matrix-v4.json` and `docs/data/portal-v4-audit.json` record reference visits, before/after scores and screenshots.
- Validation: `scripts/validate_program.py`, `scripts/validate_portal.py`, `scripts/test_portal_browser.mjs`, `scripts/capture_portal_audit.mjs`, plus CI committed-output check (`git diff --exit-code`).
- Design/QA workflow uses Impeccable (design engineering) and Hallmark (direction exploration and anti-template audit) together with project-level `kynorbit-*` skills; see `.workbuddy-ai/skills/README.md` and `DESIGN.md`.

## Capabilities and Constraints

- 8 pages: home, strategy, roadmap, architecture, experiments, projects, delivery, glossary/FAQ; generated page shells with `<noscript>` fallback and an error fallback box.
- Portal V4 shared wayfinding and evidence controls: every page has a purpose/reading-goal strip, primary action, working in-page anchors and benchmark attribution; `Ctrl/⌘K` global search indexes pages, modules, experiments, terms, stages and tasks; architecture evidence supports search/layer/maturity/count/reset/topology focus; experiment and glossary filters report counts; dense mobile evidence uses native `<details>` disclosure.
- Glossary as a navigation surface: a five-stage production-chain map and per-term links connect 21 terms to real architecture modules, experiments and evidence pages without inventing a second status source.
- Portal V3 interactive diagrams (zero-dependency SVG engine `docs/assets/portal-diagrams.js`): six-layer architecture (25 modules, real statuses, layer focus), VS001 end-to-end flow (7 nodes, play/pause/step/replay, quality node PARTIAL from R-001 while VS2-04 human acceptance node is DONE), Stage 0–4 timeline, R-001 reconstruction principle (point cloud F1 vs Mesh diagnostics kept separate).
- Hard truth boundaries that must never be upgraded by copy or visuals:
  - Stage 1 Gate = PASS; **Stage 2 Gate = PASS** (`PASSED` machine code, recorded 2026-12-31 for the VS001 non-commercial read-only review slice only); VS2-04 = **ACCEPTED** / task **DONE** (items 1,2,3,6,7 PASS; items 4,5 limits formally accepted by owner and quality verdicts retained as **PARTIAL**); VS2-01/02/03 = DONE; VS2-05/06 = DEFERRED; Stage 3/4 = PLANNED (not yet authorized to start); Issue #27 and #4 remain OPEN.
  - R-001 = **PARTIAL** (point cloud and Mesh gate; human visual acceptance recorded 2026-12-18); C-001 = **REJECTED**; R-003 = **BASELINE_ONLY**; R-002 = **PLANNED** (public preflight complete; manual gate, weights and run still pending); G-001 = **IN_PROGRESS** (M4-A is a 2D Canvas compositor, not a 3D runtime); H-001 / D-001 = **BLOCKED_LICENSE**.
  - ETH3D `delivery_area` is CC BY-NC-SA 4.0, non-commercial research only; G-001 upload permission is not an independently verified upstream content licence.
  - ETH3D official F1 applies to the fused point cloud only, never to the Poisson Mesh; A–E, Stage 0–4, P0–P5, G0–G6 and experiment IDs are separate namespaces.
- Statuses must always be shown as human-readable Chinese label **plus** machine status code; automated screenshots, CI, synthetic E2E and real-package runs are not human acceptance.

## Brand Commitments

- Name: Kynorbit. Tagline: Create · Reconstruct · Organize · Experience. Positioning: AI-native 3D world creation, real-world reconstruction, scene organization and interactive experience R&D platform.
- Voice: precise, engineering-factual, Chinese-first with English technical terms; no marketing exaggeration, no invented metrics, testimonials or progress.
- Visual direction: high-end technical platform + engineering publication + interactive technical visualization; dark "observatory" theme with semantic status colors; see `DESIGN.md`.

## Evidence on Hand

- Real Viewer screenshot: `docs/assets/vertical-slice-delivery-area.png` (from `viewer/evidence/vs001-runtime-scene/review-packet/04-both-front.png`, headless Chrome + ANGLE Intel UHD, technical evidence only).
- Design evidence: `docs/data/benchmark-matrix-v4.json` covers 9 actual reference visits with 59 archived screenshots; `docs/data/portal-v4-audit.json` records 8 pages × 8 dimensions before/after; `docs/assets/evidence/portal-v4/{before,after}/` keeps 24 + 24 WebP captures at 1440/1024/390. These evaluate portal experience only and do not alter experiment quality or human acceptance.
- Stage 3 preflight: `04-experiments/STAGE-3-MINIMUM-START-PLAN.md` and `04-experiments/stage3-preflight.json` fix the proposed `courtyard` Dev, COLMAP/DA3/VGGT protocol, licenses, RTX 4060 Laptop 8188 MiB budget and R-003 30/4/4 split while leaving Stage 3 `PLANNED`, weights undownloaded and GPU runs unexecuted.
- Real metrics: 44 DSLR images 6208×4135; 44/44 registered; 15,773 sparse points; alignment mean 3.877 mm / median 3.522 mm; 3,368,012 fused points; official fused F1@5cm 0.824972; Poisson mesh 4,820,312 vertices / 9,554,102 triangles, non-watertight, 87 boundary loops, 171 components; GLB preview 79,999 triangles; 0 console errors in VS2-03 browser run.
- Absences to preserve: R-001 remains PARTIAL and the Poisson Mesh still has no quantitative quality gate; VS2-04 is ACCEPTED only as the completed read-only review task with items 4/5 quality limits retained as PARTIAL; no commercial licence, no final G-001 visual acceptance and no R-002/Stage 3 run.

## Product Principles

1. **Truth before polish**: every status, gate, metric and rights statement comes from canonical sources; visuals may not imply progress that evidence does not support.
2. **Explain, then prove**: each claim links to evidence (registry, report, manifest, screenshot, Issue) and distinguishes automated checks from human acceptance.
3. **One namespace per concept**: capability domains, delivery stages, maturity levels, technical gates and experiment IDs are never conflated.
4. **Progressive disclosure**: homepage explains the project in minutes; topic pages carry depth; interactive diagrams let readers explore without turning the home page into a document wall.
5. **Static, offline, low-cost**: zero runtime backend, zero remote font/CDN dependencies, deterministic generation, accessible and readable without JavaScript.
6. **Reference-led, evidence-backed design**: each design improvement maps a real observed reference interaction to a Kynorbit problem, an implemented change and a repeatable browser/audit check; benchmark observations never masquerade as project results.

## Accessibility & Inclusion

- Semantic headings, skip link, visible `:focus-visible` ring, keyboard-operable diagram controls and nodes (Enter/Space/Arrow keys), `aria-live` progress/detail panels, `aria-current` state, text node list, `<noscript>` fallback.
- Global search uses a labelled `role="dialog"` with `aria-modal`, input focus, arrow-key active option, Enter/Escape, focus trapping and focus restoration. Mobile evidence disclosures use native `<details>` summaries and retain the complete DOM content.
- `prefers-reduced-motion: reduce`: animations/transitions disabled, playback jumps to final step, details remain interactive.
- Responsive at 1440, 1024 and 390 px with no horizontal overflow; color is never the only carrier of status (Chinese label + machine code always present).
