---
name: Kynorbit Portal
description: Engineering-publication observatory for an AI-native 3D world platform
colors:
  bg: "#050a11"
  bg-2: "#08111c"
  panel: "#0c1826"
  panel-2: "#112234"
  line: "#1b3146"
  line-2: "#27455f"
  line-strong: "#3a6182"
  text: "#eef5fc"
  muted: "#9fb3c7"
  soft: "#6f8aa3"
  cyan: "#5fd4e8"
  blue: "#6fa8ff"
  green: "#6fd6a8"
  amber: "#f0b866"
  red: "#f08f8f"
  violet: "#b9a6ff"
  status-done: "#9ce5c1"
  status-wait: "#f2d18e"
  status-blocked: "#ffb3b3"
  sp-bg: "#070b10"
  sp-navy: "#0e1c31"
  sp-surface: "#0c1522"
  sp-ink: "#e8f1fb"
  sp-muted: "#93a8bf"
  sp-ice: "#7fe6f5"
  sp-blue: "#3d8bff"
  sp-violet: "#8b7cf6"
  sp-green: "#3ddc97"
  sp-amber: "#f2b65a"
typography:
  display:
    fontFamily: "Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "clamp(36px, 5vw, 62px)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.035em"
  page-title:
    fontFamily: "Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "clamp(30px, 4.4vw, 52px)"
    fontWeight: 700
    lineHeight: 1.16
    letterSpacing: "-0.03em"
  section-title:
    fontFamily: "Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "clamp(22px, 3vw, 32px)"
    fontWeight: 700
    lineHeight: 1.25
  body:
    fontFamily: "Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.72
  label:
    fontFamily: "Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "11px"
    fontWeight: 400
  mono:
    fontFamily: "Cascadia Mono, SFMono-Regular, Consolas, Liberation Mono, monospace"
    fontSize: "11px"
    fontWeight: 400
    lineHeight: 1.5
  spatial-sans:
    fontFamily: "IBM Plex Sans, Segoe UI, Noto Sans SC, PingFang SC, Microsoft YaHei, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.7
  spatial-mono:
    fontFamily: "IBM Plex Mono, Cascadia Mono, SFMono-Regular, Consolas, monospace"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.5
rounded:
  sm: "4px"
  md: "8px"
  lg: "14px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "24px"
  "6": "32px"
  "7": "48px"
  "8": "72px"
  "9": "104px"
components:
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.bg}"
    rounded: "{rounded.md}"
    padding: "10px 15px"
  button-ghost:
    backgroundColor: "{colors.bg-2}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "10px 15px"
  panel:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text}"
    rounded: "{rounded.lg}"
    padding: "22px"
  badge-done:
    backgroundColor: "#102b21"
    textColor: "{colors.status-done}"
    rounded: "999px"
    padding: "3px 9px"
  badge-wait:
    backgroundColor: "#2c2415"
    textColor: "{colors.status-wait}"
    rounded: "999px"
    padding: "3px 9px"
  badge-blocked:
    backgroundColor: "#2f1a1f"
    textColor: "{colors.status-blocked}"
    rounded: "999px"
    padding: "3px 9px"
---

# Kynorbit Portal Design System (DESIGN.md)

> Locked system for Portal V3 (`docs/assets/portal.css`, `docs/assets/portal.js`, `docs/assets/portal-diagrams.js`). Extracted with Impeccable `document` and reconciled with Hallmark v2.0.0 direction/gates. When Hallmark is invoked on this repository, this file is the locked system and overrides theme deals; project truth in `PRODUCT.md` and the repository registries overrides both.

## Overview

**Creative North Star — "Engineering Observatory / 工程观测台".** The portal should read like a well-set technical journal published by a 3D systems lab: obsidian dark surface, hairline rules, editorial section rhythm, monospaced figures and status codes, and live SVG diagrams that behave like instruments (play, step, focus, inspect). It must feel like a mature 3D platform's documentation + telemetry surface, not a generic SaaS landing page.

**Direction calibration (2026-12-25, project owner):** not a generic SaaS dashboard and not full-screen neon/particles/flashy motion. The portal must read as a mature 3D technology platform: brand character, professional engineering information, dynamic principle demonstrations, and real verifiable experimental results. The home hero therefore leads with the real Viewer capture (`hero-specimen`) and a technical status readout instead of an abstract illustration and marketing stat strip; delivery exposes a real measurement log with environment caveats; motion stays purposeful (diagram playback / edge flow / focus) with reduced-motion fallback.

- Mood: precise, quiet, high-contrast, instrument-like, evidence-first.
- Anti-references: purple-to-blue gradients, glowing accent shadows, glassmorphism headers, nested cards, identical hero + card grid + CTA on every page, decorative dotted grids, emoji icons, invented metrics.
- Page structures deliberately differ: home = editorial hero + evidence figure + capability ledger; architecture = full-width interactive 6-layer diagram + contracts; delivery = playable 7-node flow + status matrix + real screenshot; roadmap = interactive dependency timeline + text backup; experiments = R-001 principle diagram + filterable cards; strategy/projects/glossary = narrative/portfolio/index layouts.

**Spatial sheet — "Spatial Computing + Digital Twin" (Portal V3.1, 2026-12-26).** Replaced the previous "Technical Blueprint & Specimen" light-paper sheet after the owner judged it too document-like and its six isometric slabs disproportionate. `home`, `architecture` and `delivery` now render on `body[data-sheet="spatial"]` with `docs/assets/portal-spatial.css`: deep graphite `#070b10`, navy `#0e1c31` surfaces, ice cyan `#7fe6f5` and electric blue `#3d8bff` signal colours, violet `#8b7cf6` used sparingly (acceptance-constraint line only), green/amber/red reserved for real status. Architecture is a **Layered Topology Map** (six horizontal layer bands, compact module nodes, lighter connectors, distinct main/feedback/constraint line styles; isometric slabs fully removed). Fonts are self-hosted **IBM Plex Sans** + **IBM Plex Mono** (SIL OFL 1.1, latin subsets; Chinese falls back to system CJK); Inter and Geist were evaluated and rejected (Inter additionally triggered Impeccable `overused-font`). GSAP 3.13.0 diagram engine is retained (`docs/assets/portal-spatial.js`, export `window.KynorbitSpatial`); mobile architecture is an expandable vertical layer accordion. Since V3.2 (2026-12-26) **all eight pages** render on `body[data-sheet="spatial"]` (single coherent sheet; `strategy` and `glossary` inherit spatial tokens). **V3.3 precision addendum (2026-12-27):** architecture cross-band dependencies (23 of 34) use right-corridor **Lane Routing** with default emphasis on code/Schema relations, module search + layer/status/evidence filters, clickable relation-evidence details and a 34-row dependency ledger (all 34 dependencies stay in the DOM). Home specimen is explicitly **STATIC CAPTURE** (never `LIVE SCENE`) with review-packet camera metadata and local Viewer serve instructions; experiments adds an anchor TOC, collapsed-by-default technical details and metric `scope` text (with identical camera position/target verified); projects adds a 17-row single-source traceability matrix (`traceability_map`). V3.1/V3.2/V3.3 iteration reports and before/after previews were process artifacts removed on 2026-12-27 (available in Git history); this file remains the consolidated design record.

## Colors

All primary colors live in `:root` tokens (`--bg`, `--bg-2`, `--panel`, `--panel-2`, `--line`, `--line-2`, `--text`, `--muted`, `--soft`, `--cyan`, `--blue`, `--green`, `--amber`, `--red`, `--violet`). Status semantics are fixed and never reused for decoration:

| State | Tone | Token family |
|---|---|---|
| DONE / ACCEPTED / ACTIVE | done | green `#6fd6a8` on `#102b21` |
| IN_PROGRESS / BASELINE_ONLY | active | blue `#6fa8ff` on `#12263a` |
| WAITING_USER / PARTIAL / READY | wait | amber `#f0b866` on `#2c2415` |
| REJECTED / BLOCKED / BLOCKED_LICENSE | blocked | red `#f08f8f` on `#2f1a1f` |
| PLANNED / DEFERRED | planned | slate `#b9c7d6` on `#182430` |

Rules: color is never the only status carrier — every badge renders Chinese label plus machine status code (`DONE`, `WAITING_USER`, `PARTIAL`, …). Primary text `--text` on `--bg`/`--panel` exceeds WCAG AA; muted text `--muted` is reserved for secondary copy.

**Spatial sheet tokens** live in `portal-spatial.css :root` (mirrored in frontmatter): `--sp-bg #070b10`, `--sp-navy #0e1c31`, `--sp-surface #0c1522`, `--sp-ink #e8f1fb`, `--sp-muted #93a8bf`, `--sp-ice #7fe6f5`, `--sp-blue #3d8bff`, `--sp-violet #8b7cf6`, `--sp-green #3ddc97`, `--sp-amber #f2b65a`, plus derived `--sp-extra-*` tokens for one-off surface tints. `body[data-sheet="spatial"]` remaps `--bg/--panel/--text/...` so shared components stay legible. Browser-measured contrast on spatial pages: body 17.29:1, h1 18.64:1, secondary text 7.50–13.20:1; WCAG AA >= 4.5 passes in `test_portal_browser.mjs` (computed ratio).

Detector status (V3.2): static six main pages → 0 warnings (6 non-blocking `design-system-color` advisories); rendered URL scans (1440×900 + 390×844): index, architecture, experiments, roadmap, projects **0 warnings**; delivery only the data-driven `repeated-container-text` "DONE" 6× (accepted exception). Hallmark `sloplint` on `portal-spatial.css` → **0 FAIL / 0 REFLEX / 0 WARN**. Mobile touch targets ≥ 44×44px on all eight pages; body/h1 contrast 17.29:1 / 18.64:1; zero horizontal overflow at 1440 and 390.

## Typography

- Two families: self-hosted **IBM Plex Sans** (`--sp-font-sans`, latin woff2 + CJK system fallback) for all eight spatial pages; **IBM Plex Mono** (`--sp-font-mono`) for identifiers, numeric metrics and status codes. Fonts are local files under `docs/assets/fonts/` (SIL OFL 1.1 license files alongside); no remote font/CDN requests. Inter and Geist were evaluated and rejected (Inter also triggered Impeccable `overused-font`).
- Display (home h1) `clamp(36px, 5vw, 62px)` weight 800; page title `clamp(30px, 4.4vw, 52px)`; section title `clamp(22px, 3vw, 32px)`; body 14 px / 1.72; small 12 px; micro 11 px.
- `h1, h2, h3 { text-wrap: balance }`; display headings carry `overflow-wrap: break-word; min-width: 0`.
- Labels are sentence case, untracked (no uppercase transform, no wide letter-spacing); uppercase text is reserved for machine status codes, identifiers (ETH3D, Kynorbit brand mark) and document titles. Numeric figures use `font-variant-numeric: tabular-nums`.
- Hero copy discipline: one heading, one explanatory sentence, primary actions; hero fits 1280×800 without scrolling (verified: actions end at y≈506).

## Layout

- Container `min(1240px, 100% - 48px)`, centered; gutters grow on wide screens while grids stay capped.
- Spacing scale `--sp-1..9`: 4, 8, 12, 16, 24, 32, 48, 72, 104 px. Primary section rhythm: `padding: 52px 0` with hairline separators; page hero `44px 0 28px`.
- Grids use `minmax(0, 1fr)`; no horizontal overflow at 1440 px or 390 px (`html, body { overflow-x: clip }`).
- Breakpoints: ≤1080 px (compact grids), ≤920 px (two-column collapse, diagram side panel stacks), ≤780 px (mobile nav, single-column layouts, vertical diagrams), ≤520 px (compact type and spacing).
- Diagram pages (flow / roadmap / experiment) use full-width stacked layout (`.dg-stack`); architecture uses stage + 340 px detail side panel on desktop, stacked on mobile.

## Elevation & Depth

- Flat-by-default with defined edges: panels use 1 px `--line` border + subtle tonal gradient surface, **no wide soft shadow** (Hallmark F24). Shadows are reserved for diagram/evidence containers (`.dg`, `.evidence-figure`) and the mobile nav sheet.
- No colored glow shadows (`dark-glow` removed), no glassmorphism (`backdrop-filter` removed; sticky header uses solid `#07101c`).
- Depth is communicated by surface tint steps (`--bg` → `--panel` → `--panel-2`) and hairline separators, not blur or glow.

## Shapes

- Radii: `--r-sm 4px` (pills, code badges), `--r-md 8px` (buttons, inputs, task rows, callouts, diagram nodes), `--r-lg 14px` (panels, diagram shell, evidence figure), 18 px hero art frame, 999 px status badges.
- One radius per nesting level; no card inside a card. Callouts and status rows use full borders (no left side-stripe).
- SVG diagram nodes: 7–8 px radius rects, 1.2 px stroke (`--line-2`), active state 2 px `--cyan` stroke + lighter fill; selected state white stroke; visited state mid stroke. No decorative status dots (status text carries state).

## Components

- **Header**: sticky solid bar, brand mark `K` + wordmark `Kynorbit` + sentence-case subtitle, 8-link nav with `aria-current="page"` and 2 px cyan underline, mobile `导航 ☰` toggle, 2 px scroll progress bar animated with `transform: scaleX()`.
- **V4 wayfinding**: every page opens with a purpose/reading-goal strip, one primary action, direct in-page anchors and benchmark attribution; the header also exposes `Ctrl/⌘K` global search with a labelled dialog, keyboard navigation, focus trapping and focus restoration.
- **Buttons**: `.btn` (ghost/neutral) and `.btn.primary` (solid `#184468` with `#3d8ec2` border, no glow); 10×15 px padding; inline SVG icon + text; no glued arrow glyphs.
- **Badges**: `badge(status, label)` renders `.badge.{done|active|wait|planned|blocked}` + `.badge-code` machine status; used in page meta, task rows, experiment cards, diagram detail panels.
- **Panels**: `.panel` / `.panel.pad` / `.panel.rule-top` (thin cyan top hairline), used for narrative blocks; data-heavy content uses `.data-facts`, `.task-list`, `.stage-detail`, `.reading-path`.
- **Callouts**: `.callout` and `.callout.warning` with full border + tinted background (blue info / amber warning); no side stripe.
- **Tables/lists**: `.task-list` rows (`92px minmax(0,1fr) auto`), `.task-row.status-*` border tint by status; `.stage-detail` two-column definition lists; `.glossary-grid` two-column index.
- **Evidence controls**: architecture trace rows expose search, layer, maturity, live count, reset and “在拓扑中聚焦”; experiment filters expose count + reset; glossary cards expose module/experiment/evidence relations and a five-stage production-chain relation map.
- **Mobile progressive disclosure**: native `<details>` wraps dense evidence tables and experiment cards below 780px while desktop keeps them open; summary labels, open state, touch targets and initial-hash opening are browser-tested.
- **Inputs**: `.search-input` / `.filter-select` dark surfaces with 1 px `--line-2`, 40 px min-height, cyan `:focus-visible` outline.
- **Evidence figure**: `.evidence-figure` real Viewer screenshot with caption explicitly stating automated technical evidence, not human acceptance.
- **Diagram shell** (`.dg`): header (title h2 + note + status legend), toolbar (播放 / 暂停 / 下一步 / 重播, architecture adds 聚焦当前层 / 全部视图, progress `步骤 X / N`), stage SVG, detail panel (`aria-live`), accessible text list, progress `aria-live`.
- **Footer**: three columns — brand/statement, repository docs links (START HERE, roadmap), status & build identity (last recorded verification, local preview commit or Pages run id, no claim of live GitHub state).

## Do's and Don'ts

**Do**
- Generate every status, gate, metric and link from canonical sources (`command-center.json`); keep status text + machine code together.
- Keep the four interactive diagrams data-driven: statuses resolved by `scripts/generate_dashboard.py` (`status_source` / `status_rule`); missing sources fail loudly.
- Keep `<noscript>` fallback, error fallback, reduced-motion fallback and keyboard operation working; rerun `scripts/validate_portal.py` and `scripts/test_portal_browser.mjs` for any change.
- Use the design tokens; add new tokens to `:root` and update this file when introducing a new semantic role.
- Preserve page-specific structures (no universal Hero + Cards + CTA template).
- Reuse the benchmark matrix to justify a design change with an observed interaction, a Kynorbit problem and a verification method; keep benchmark screenshots and before/after audit data in the repository.
- Keep dense mobile evidence discoverable through native disclosures and visible counts, and preserve the full data in the DOM instead of removing it for visual brevity.

**Don't**
- Don't let animation imply progress, quality or acceptance that evidence does not support; never show the VS001 flow as all-DONE (`quality = PARTIAL` from R-001 stays visible even though `human_acceptance = DONE` after the 2026-12-31 owner record and Stage 2 Gate = PASSED for the read-only review slice only).
- Don't attribute ETH3D fused-point-cloud F1 to the Poisson Mesh; don't describe G-001 M4-A as a 3D WebGL runtime; don't call arbitrary/relative scale metric.
- Don't use colored glow shadows, gradient text, glass panels, nested cards, decorative dot grids, emoji icons, tracked-uppercase eyebrows, or arrow glyphs glued to link labels.
- Don't change project strategy, experiment IDs, data splits, ADRs, human acceptance (`R-001 PARTIAL`, `C-001 REJECTED`), Stage 2 Gate or ETH3D licence scope for visual reasons.
- Don't turn a visual score or benchmark observation into scientific, quality or human-acceptance evidence; design audit scores evaluate product experience only.

## Motion

- Tokens: `--dur-fast 160ms`, `--dur-base 300ms`, `--dur-slow 620ms`, `--ease-out cubic-bezier(.22,.61,.36,1)`, `--ease-in-out cubic-bezier(.65,.05,.36,1)`.
- V3 engine (`portal-diagrams.js`, roadmap + experiments): flow/experiment/roadmap step ≈ 950–1000 ms, architecture ≈ 1050 ms (first step after 320 ms); timers are cleared on pause/step/replay/destroy; play ends on the final step. SVG edges: `pathLength="1"`, active `stroke-dasharray:.028 .022` + `@keyframes dg-dash` flow.
- Spatial engine (`portal-spatial.js`, home loop / architecture / delivery pipeline / home stages) — GSAP 3.13.0 timeline, vendored locally under Webflow GSAP Standard License (not MIT): each logical step starts at integer timeline time (`Math.floor(tl.time())` = completed steps, duration pinned to `total`); node/slab/stage reveal 0.45–0.5 s `power2.out` with 0.055 s stagger; edge drawing `strokeDashoffset 1 → 0` over 0.85 s `power1.inOut`; data particles follow `path.getPointAtLength()` on repeating linear tweens (2.4–3.2 s) that are paused on pause/complete/reduced-motion; single-step tweens `tl.time` through a proxy in 0.32 s `power2.out`; layer expand/collapse re-renders the band layout and restores the current step; playback `timeScale(1.2)`. `data-state` ∈ `idle | playing | paused | stepping | complete | reduced-static | static-fallback`; `data-step`, `data-total` and `.sp-progress` stay in sync. No decorative loops, no scroll-triggered or parallax motion.
- `prefers-reduced-motion: reduce`: blueprint engine jumps straight to `reduced-static` at `step = total` and hides `.sp-particle-layer`; CSS transitions/animations disabled; node details, step/reset and layer focus remain interactive. Without GSAP the engine renders `static-fallback`; without JS the `<noscript>` fallback applies.

## Dynamic Diagram Component Specification

| Diagram | Mount | Nodes | Data | Controls | Interactions |
|---|---|---|---|---|---|
| Architecture | `mountArchitecture(el, d.architecture_diagram)` | 6 layers L0–L5, 25 modules | module `status_source` → experiment/task/human/literal status; edges incl. feedback arc | play, pause, step, replay, 聚焦当前层, 全部视图, progress 7 steps | module click/Enter → detail; layer label click → layer detail + focus/dim; Arrow keys move selection; mobile 2-column bands |
| Delivery flow | `mountFlow(el, d.delivery.flow)` | 7 nodes: input → preprocessing → reconstruction → quality → scene_package → runtime_viewer → human_acceptance | `status_rule` resolved from DS-ETH3D / R-001 / HUMAN-ACCEPTANCE / Backlog / Stage 2 gate | play, pause, step, replay, progress 7 steps | node click/Enter → inputs, outputs, components, metrics, evidence; `quality` remains PARTIAL while R-001 is PARTIAL, while `human_acceptance` is DONE once Stage 2 Gate is PASSED |
| Roadmap | `mountRoadmap(el, { stages })` | Stage 0–4 with dependency edges | `command-center.stages` (status from roadmap/phase/backlog) | play, pause, step, replay | node click → full stage detail (why, dependencies, inputs, modules, tests, evidence, licence, risks, gate, non-goals, sources); static `<details>` backup |
| R-001 principle | `mountExperimentPrinciple(el, d.experiment_principle)` | Images → Camera Poses → Point Cloud → Mesh → Evaluation | curated real R-001 values; Point Cloud F1 0.824972 only fused point cloud; Mesh non-watertight, no official F1 | play, pause, step, replay | stage click → metrics, details, representation pill (`point_cloud`/`mesh`), evidence links |

Shared DOM contract: `.dg[data-diagram]` → `.dg-head` (h2 + note + legend), `.dg-toolbar` (`[data-action=play|pause|step|replay|focus|reset]`, `.dg-progress`), `.dg-stage > .dg-svg-wrap > svg.dg-svg`, `.dg-side > .dg-detail` (`aria-live="polite"`) + `details.dg-a11y > ol.dg-a11y-list`. Node elements: `<g class="dg-node tone-<tone>" data-id tabindex="0" role="button" aria-label>` with `<title>`, `.dg-node-box`, `.dg-node-title`, `.dg-node-status`. Events use delegation on `.dg-svg-wrap`; `ResizeObserver` re-renders on horizontal/vertical breakpoint change.

**Spatial diagrams (GSAP 3.13.0, `window.KynorbitSpatial`, `body[data-sheet="spatial"]`)**:

| Diagram | Mount | Structure | Controls / interactions |
|---|---|---|---|
| Core work loop (home) | `mountLoop(el, d.work_loop)` | 7 status-bound stations on an elliptical closed loop, centre badge = current stage (`Stage 2 / DONE / Gate PASSED` after the 2026-12-31 closure; dynamic from `work_loop.center`), orange feedback arc, 7 particles | play/pause/step/replay/reset (7 steps); node click or Enter → role, status explanation, inputs, outputs, evidence; mobile vertical loop |
| Stage roadmap (home) | `mountStages(el, d.stages)` | Stage 0–4 ruler with dependency arcs + 5 expandable `<details>` (gate, original `depends_on`, modules, deliverables); IN_PROGRESS stage open by default | play/pause/step/replay/reset (5 steps); click mark toggles its details; auto-opens the active stage while playing |
| Architecture (architecture) | `mountArchitecture(el, d.architecture_diagram)` | Layered Topology Map: 6 horizontal bands L0–L5 (layer number, name, role on left tags), 25 compact module nodes, 31 `depends_on` curves (toggleable via 依赖连线), 7 cross-layer edges (5 blue main-flow U-conduits + 1 orange dashed feedback on right + 1 violet dashed constraint on far left); no isometric slabs | play/pause/step/replay/reset (6 steps); module click/Enter → two-column detail below diagram + dependency emphasis + dim unrelated; layer tag click → collapse other five layers and expand focused band + layer detail; reset/double-click blank restores all layers; mobile expandable vertical layer accordion (`.sp-m-acc`) |
| Delivery pipeline (delivery) | `mountPipeline(el, d.delivery.flow)` | 7 stations with custom glyphs, status rings, 6 drawn edges + 6 particles, 7-card real-material filmstrip, two-column detail (real image / alignment-error SVG + metrics, status, inputs, outputs, components, evidence) | play/pause/step/replay/reset (7 steps) with auto-follow; station or filmstrip click pins selection (shows “恢复跟随播放进度”; double-click blank resumes follow); quality node switches point-cloud ↔ Mesh report; mobile vertical pipeline + 2-column filmstrip |

Spatial DOM contract: `.sp-diagram[data-sp-diagram="loop|stages|architecture|pipeline"][data-engine="gsap"][data-state][data-step][data-total]` → `.sp-head` (title, note, `.sp-legend`), `.sp-toolbar` (`[data-action=play|pause|step|replay|reset]` and architecture `[data-action=toggle-deps]`, `.sp-progress` `aria-live`), `.sp-body > .sp-stage > svg.sp-svg` (`.sp-band` / `.sp-layer-tag` / `.sp-node[data-id][role=button][tabindex=0]` / `.sp-edge.sp-flow-seg` / `.sp-dep-edge` / `.sp-particle-layer`) + full-width `.sp-detail-full > .sp-detail` (`aria-live`, two-column `.sp-detail-grid` for module detail), or mobile `.sp-m-acc` accordion + `.sp-detail-full`, `.sp-a11y` text node list. Events are delegated on `.sp-stage` / `.sp-diagram`; `ResizeObserver` switches desktop/mobile at 760 px and restores the current step.

**V3.2 information-design architecture & principle templates (2026-12-26):**

- **Architecture data model** (resolved in `command-center.json.architecture_diagram`): `source_ref` → `00-program/ARCHITECTURE-BLUEPRINT-v0.2.md` §3.1; six `layers` L0–L5 (each with `tag_name` / `tag_role`) + `feedback_group` `FB` (non-numbered cross-layer evaluation/repair rail, 4 modules) = **25 modules**. Each module carries `code_files`, `contract_files`, `evidence`, `status`/`status_label`, `maturity` ∈ `active | research | planned | blocked | waiting`, `dep_relations` (effective kind `code | schema | contract | planned`) and `dependents`. Generator verifies every path, and for `code`/`schema` relations matches the declared `pattern` string inside the evidence file; planned/deferred modules must have empty `code_files`.
- **Architecture DOM/behaviour**: 7 `.sp-band` (6 layers + FB) + 7 `.sp-layer-tag`; 25 `.sp-node[data-maturity][data-layer]`; 34 `.sp-dep-edge.dep-{code|schema|contract|planned}`; 8 `.sp-flow-seg` (`data-kind="main|feedback|constraint"`); toolbar adds `toggle-deps`, `toggle-planned-deps`, `isolate-related`. Layer focus adds `.is-focus-layer` / `.is-layer-dim` (CSS `!important` overrides GSAP inline opacity) plus `.is-focus-node` / `.is-dim-layer-node` on nodes; local relation mode adds `.is-local-hidden` / `.is-local-empty` and `data-local="true"`; 8-step timeline (6 layers + FB + feedback closure).
- **Principle templates** (`docs/assets/portal-principles.js`, `window.KynorbitPrinciples`, all data from `command-center.json.principles` / `.experiment_principle` / `.stages`): `mountGeometryCompare` (4 real camera presets × pc/glb/both, synchronized pan/zoom 1×–4×, loupe; no timeline, `data-state="static"`), `mountRepresentationFlow` (5 stages, 5 edges, branching poses→{pointcloud, mesh}), `mountSequence` (6 lanes, 8 recorded messages; m8 resolves to `task:VS2-04 = DONE` (`state=executed`, `status=DONE` after the 2026-12-31 owner re-review) and is not `.is-pending`), `mountStateMachine` (8 states, 9 transitions, numbered badges + `.sm-legend`, items resolved from live registries), `mountSpatialBounds` (4 steps; AABB/quantiles/quaternion from `ply-glb-consistency-audit.json`), `mountRoadmapFlow` (5 stage cards + 5 gate diamonds + 9 connectors). Each timeline template uses `createPlayer` (play/pause/step/replay/reset, `data-step`/`data-total`/`data-state`, reduced-motion jump to final step) and switches to stacked mobile lists under 760px.

## Hallmark & Impeccable Integration Record

**V3.1 spatial refinement round (2026-12-26):** Hallmark re-evaluated direction and architecture layouts — visual directions A *Precision Digital Twin Workbench* (adopted) vs B *Neon HUD Cockpit* (rejected: neon glow and dark-tech clichés); architecture layouts 1 *Layered Topology Map* (adopted) vs 2 *Spatial Architecture Map* (rejected: retains pseudo-3D depth that competes with modules) vs 3 *Central System Hub* (rejected for strict six-layer hierarchy, usable later for capability maps). `sloplint` on `portal-spatial.css` → **0 FAIL / 0 REFLEX / 0 WARN** (123 tokens in `:root`, 4px spacing scale, no F24 shadow-hairline conflict, sans labels). Impeccable ran detector (static + rendered URL at 1440×900 and 390×844), `measure align` and `impeccable context`; per-page critique (degraded single-context banner), polish and audit were recorded in the V3.1 iteration report (removed as a process artifact on 2026-12-27; see Git history). Real fixes from detector/critique: Inter → IBM Plex Sans (`overused-font`); skip-link colour `#9cc9ff` on white → `--sp-ink` on `--sp-ink` bg (static `low-contrast` 1.7:1 fixed); task-row 11px text → 13px and 10px `task-evidence` → 12px; unboxed mobile accordion rows and status notes (removed `nested-cards`); titleblock padding and 4px alignment (`cramped-padding`, `measure align`). Detector totals after polish: static `docs/` 0 warnings (160 advisories); rendered URL 0 warnings on index & architecture, delivery 1440 only the data-driven repeated "DONE" warning.

- **Hallmark v2.0.0** (MIT, commit `04977e15…`): used for direction exploration and anti-template audit; this `DESIGN.md` is the locked system so theme deals are not applied. Direction explored: custom "Engineering Observatory" (chosen) vs generic dark SaaS / blueprint grid / terminal themes (rejected as either template-like or mismatched with publication tone).
- **Hallmark audit result (rendered snapshots, static sloplint):** before polish 200 FAIL / 126 REFLEX / 5 WARN (index); after polish: gate 54 eyebrows 0, gate 63 chrome middots removed, gate 10a width transition removed, gate 34 `overflow-x: clip` added, gate 20 stamp added, gate 29 glass removed, gate 3 side stripes removed, gate F3/F6/F24 fixed. Remaining FAILs are documented waivers: **48** (one-off surface tints pending token extraction; core palette is tokenized), **67** (uppercase machine status codes / proper nouns / document titles — required by `PRODUCT.md` truth rules), **19** (A–E range dash), plus Reflex **24b** (compact diagram chrome spacing) and **64** (mono retained for codes/figures; labels moved to body face).
- **Impeccable v4.13.20** (Apache-2.0, commit `dfc1d237…`): workflow applied — `init` → `PRODUCT.md`; `document` → this file; `shape` → page plans (recorded in this file and Git history); `extract` → tokens/components above; `animate` → playback/reduced-motion spec; `adapt` → responsive rules + vertical diagrams; `optimize` → zero-dependency assets (CSS gzip 7.4 KB, JS gzip 28.4 KB); `critique`/`audit`/`polish` → fixes recorded in this file / Git history; detector `npx impeccable detect docs/`: **37 warnings/slop findings → 0 warnings/slop (exit 0)**; 152 non-blocking `design-system-*` advisories recorded under the gate 48 waiver.

**Correction round (2026-12-26, blueprint sample pages):**

**V3.2 information-design round (2026-12-26):** Hallmark `sloplint` on the extended `portal-spatial.css` → **0 FAIL / 0 REFLEX / 0 WARN** after tokenizing 3 new colour literals, removing uppercase/tracking from the eyebrow and rounding all new spacing to the 4px scale (and switching six mono label voices to sans). Impeccable ran static `detect` on six pages (0 warnings) and rendered URL `detect` at 1440×900 + 390×844; actual fixes: capability text 11.5→12.5px, tags 10.5→11px, traceability `details` un-nested from card, table link hover layout shift removed, search placeholder contrast 4.0→≥4.5:1, experiment/project IDs 11→12px, metric chip labels 10.5→11px, mobile metric chips unboxed, geometry detail heading hierarchy fixed, long detail paragraphs capped at 68ch. Full record was in the V3.2 iteration report (removed as a process artifact on 2026-12-27; see Git history).

- **Hallmark v2.0.0** — three directions explored: A *Technical Blueprint & Specimen* (adopted), B *Spatial Workbench* (rejected: too close to the previous dark V3 sheet and to the "neon on near-black" cliché), C *Archive Sheet* (rejected: loses status colour semantics). Avoids every "Spent" cliché: steel-blue paper (not cream/beige), cobalt accent (not clay), masthead + full-width diagram (not split hero), no 3-step cards, no near-black neon. `sloplint.mjs docs/assets/portal-spatial.css --genre modern-minimal --json` → **0 FAIL / 0 REFLEX / 0 WARN**. Rendered-snapshot scan (3 hydrated pages, inlined `portal.css` + `portal-spatial.css`): 468 FAIL / 348 REFLEX / 20 WARN, of which only 10 touch new blueprint selectors — 4× gate 67 (machine status codes `ACTIVE` / status copy) and 6× gate 40 contrast warnings that are false positives (sloplint cannot resolve `var()`; browser-measured 7.56–9.71:1). The other 826 belong to the unchanged V3 `portal.css` and fall under the previous round's recorded waivers (gate 48 colour literals 432, 24b spacing 345, 67 caps 31, 41 6, 64 3, 40 3, F24 3, 58 2, 19 1). Gate 58 (word count) dismissed: the redesign rule keeps all existing content; Chinese is counted per character.
- **Impeccable v4.13.20** — `scripts/impeccable context` engine download failed on this machine (`schannel: server closed abruptly`); used the npm-bundled `@impeccable/cli-windows-x64` binary for `context` and `measure align` (1 optical-alignment note per page: rounded `brand-mark` 13.7 px left of `h1`; DOM left edges are both x=100, recorded as P3 open), and `npx --yes impeccable@4.13.20 detect` for static and rendered-URL scans. `critique` ran sequentially in a single context (no isolated sub-agent) and is therefore reported with the `⚠️ DEGRADED: single-context (...)` banner per `reference/critique.md`; no `.impeccable/critique` snapshot was persisted. Per-page critique, polish and audit results were recorded in the V3 correction report (removed as a process artifact on 2026-12-27; see Git history).

## Portal V4 Benchmark-Aligned Experience Upgrade (2026-12-31)

**Scope.** V4 preserves the V3 spatial sheet, data-driven diagrams and canonical status resolution, and adds wayfinding, global search, evidence controls and mobile disclosure. It does not introduce a frontend framework, remote fonts, CDNs or new scientific claims. The durable evidence is in [`docs/data/benchmark-matrix-v4.json`](docs/data/benchmark-matrix-v4.json) (9 real references, 59 archived visit screenshots), [`docs/data/portal-v4-audit.json`](docs/data/portal-v4-audit.json) (8 pages × 8 dimensions × before/after) and [`docs/assets/evidence/portal-v4/`](docs/assets/evidence/portal-v4/) (24 before + 24 after WebP captures at 1440/1024/390).

### Reference-to-design rules

| Reference (actual visit) | Observed principle worth adopting | Kynorbit expression | Guardrail / anti-pattern |
|---|---|---|---|
| Cesium Stories | one scene topic, synced narrative + camera state, persistent attribution | page purpose/decision strip; stepwise delivery narrative; source/licence links near evidence | do not overlay a 450px card on mobile; static capture stays explicitly `STATIC CAPTURE` |
| Sketchfab 3D Viewer | canvas-first focus, hover-discoverable tools, in-scene annotation/numbering | compact controls, direct module-to-topology focus, status + machine code | do not hide essential meaning only in icon-only tooltips |
| Polycam Model Viewer | explicit supported formats and simple upload/usage framing | format/loader limits and unsupported raw Poisson boundary stay explicit | do not claim a live upload or render control that was not verified |
| Polycam Virtual Walkthrough | frame/step feedback and visible pause/position controls | delivery/sequence/roadmap progress `步骤 X / N` + pause/reset | do not rely on unlabelled motion; keep text fallback and reduced-motion state |
| Nerfstudio Docs | task-oriented technical docs with resource tables, warnings and evaluation boundaries | experiment question → results → limits → next Gate; metric `scope` on every value | do not mix new-view quality with point-cloud F1 or Mesh quality |
| Observable | narrative + data + controls in one explainable flow | data-driven architecture/flow/geometry diagrams; live counts and reset | do not add animation without an explanatory state |
| Three.js Examples | canvas-first technical inspection with lightweight overlay controls | Viewer evidence figure, synchronized geometry comparison, local-only real Viewer link | do not copy developer-only labels, missing units or inaccessible hover hints |
| Linear | compact hierarchy, dependency lines and stable IDs instead of card piles | 25-module trace table, 34-edge dependency ledger, compact roadmap/state views | do not let overview cards duplicate the authoritative task/status tables |
| Apple HIG | hierarchy, progressive disclosure, feedback, keyboard and contrast discipline | native `<details>`, focus trap/restore, ≥44px mobile controls, reduced-motion fallback | color is never the only state carrier; animation never blocks content |

### Shared V4 interaction contract

- **Page orientation:** all eight pages expose `purpose`, `decision`, one primary action, ≥3 working in-page anchors and the reference names used. Anchor aliases are created only for the current page's guide links and never overwrite an existing ID.
- **Global search:** `Ctrl/⌘K` opens a local index of pages, architecture modules, experiments, terms, stages and tasks. Arrow keys change `aria-activedescendant`, Enter navigates, Escape restores focus; same-page architecture results select the topology node; cross-page module/term hashes open their containing `<details>`.
- **Architecture evidence:** the 25-row trace table supports search + layer + maturity filters, live `显示 n / 25`, Reset and “在拓扑中聚焦” through `KynorbitSpatial.selectArchitectureModule(id)`. All 34 dependency rows remain in the DOM.
- **Experiments and glossary:** experiment filters expose live counts and Reset; glossary adds a five-stage production-chain map and per-term links to real architecture modules, experiments and evidence pages. Every term appears once in the map and all relation targets are validated.
- **Mobile disclosure:** dense evidence tables, task lists, measurement tables and experiment cards are wrapped in labelled native `<details>` below 780px; desktop keeps them open. This reduced the audited mobile page heights materially on architecture, projects, delivery and experiments while keeping the content in the DOM.

### Scoring and verification boundary

The 0–5 scale measures product experience only: information hierarchy, purpose clarity, technical explanation, interaction feedback, evidence traceability, responsive layout, accessibility/reading and performance/motion. `scripts/validate_portal.py` enforces 8 pages × 8 dimensions, all after scores ≥4, zero horizontal overflow at 1440/1024/390, zero console errors, before/after screenshot existence and the nine-benchmark coverage. `scripts/test_portal_browser.mjs` verifies page guides, command palette keyboard/focus behaviour, filters/counts/reset, glossary relations, mobile disclosure expansion, deep links, reduced motion and no-script fallback. `scripts/capture_portal_audit.mjs` reproduces the three-viewport DOM audit; the archived WebP evidence is a design-review artifact and is never human acceptance or experiment quality evidence.

Remaining limits are recorded page-by-page in `portal-v4-audit.json`: the public portal cannot embed the local 305.9 MiB Scene Package, narrow screens use an accordion for the full 2D architecture topology, and the glossary relation map is deliberately a production-chain overview rather than a full ontology. These are scope choices with explicit evidence, not hidden passes.
