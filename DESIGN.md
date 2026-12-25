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

## Colors

All primary colors live in `:root` tokens (`--bg`, `--bg-2`, `--panel`, `--panel-2`, `--line`, `--line-2`, `--text`, `--muted`, `--soft`, `--cyan`, `--blue`, `--green`, `--amber`, `--red`, `--violet`). Status semantics are fixed and never reused for decoration:

| State | Tone | Token family |
|---|---|---|
| DONE / ACCEPTED / ACTIVE | done | green `#6fd6a8` on `#102b21` |
| IN_PROGRESS / BASELINE_ONLY | active | blue `#6fa8ff` on `#12263a` |
| WAITING_USER / PARTIAL / READY | wait | amber `#f0b866` on `#2c2415` |
| REJECTED / BLOCKED / BLOCKED_LICENSE | blocked | red `#f08f8f` on `#2f1a1f` |
| PLANNED / DEFERRED | planned | slate `#b9c7d6` on `#182430` |

Rules: color is never the only status carrier — every badge renders Chinese label plus machine status code (`DONE`, `WAITING_USER`, `PARTIAL`, …). Primary text `--text` on `--bg`/`--panel` exceeds WCAG AA; muted text `--muted` is reserved for secondary copy. Impeccable detector reports 0 warnings/slop findings on `docs/` (152 non-blocking `design-system-*` advisories remain for one-off surface tints and compact sizes; see gate 48 waiver).

## Typography

- Two families only: `--font-sans` (system UI + CJK) for headings/body/labels; `--font-mono` for identifiers, numeric metrics, status codes, diagram node status and file paths. No remote font requests.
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
- **Buttons**: `.btn` (ghost/neutral) and `.btn.primary` (solid `#184468` with `#3d8ec2` border, no glow); 10×15 px padding; inline SVG icon + text; no glued arrow glyphs.
- **Badges**: `badge(status, label)` renders `.badge.{done|active|wait|planned|blocked}` + `.badge-code` machine status; used in page meta, task rows, experiment cards, diagram detail panels.
- **Panels**: `.panel` / `.panel.pad` / `.panel.rule-top` (thin cyan top hairline), used for narrative blocks; data-heavy content uses `.data-facts`, `.task-list`, `.stage-detail`, `.reading-path`.
- **Callouts**: `.callout` and `.callout.warning` with full border + tinted background (blue info / amber warning); no side stripe.
- **Tables/lists**: `.task-list` rows (`92px minmax(0,1fr) auto`), `.task-row.status-*` border tint by status; `.stage-detail` two-column definition lists; `.glossary-grid` two-column index.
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

**Don't**
- Don't let animation imply progress, quality or acceptance that evidence does not support; never show the VS001 flow as all-DONE (quality = PARTIAL, human acceptance = WAITING_USER, Stage 2 Gate = NOT_PASSED).
- Don't attribute ETH3D fused-point-cloud F1 to the Poisson Mesh; don't describe G-001 M4-A as a 3D WebGL runtime; don't call arbitrary/relative scale metric.
- Don't use colored glow shadows, gradient text, glass panels, nested cards, decorative dot grids, emoji icons, tracked-uppercase eyebrows, or arrow glyphs glued to link labels.
- Don't change project strategy, experiment IDs, data splits, ADRs, human acceptance (`R-001 PARTIAL`, `C-001 REJECTED`), Stage 2 Gate or ETH3D licence scope for visual reasons.

## Motion

- Tokens: `--dur-fast 160ms`, `--dur-base 300ms`, `--dur-slow 620ms`, `--ease-out cubic-bezier(.22,.61,.36,1)`, `--ease-in-out cubic-bezier(.65,.05,.36,1)`.
- Playback: flow/experiment/roadmap step ≈ 950–1000 ms, architecture ≈ 1050 ms (first step after 320 ms); timers are cleared on pause/step/replay/destroy; play ends on the final step.
- SVG edges: `pathLength="1"`, inactive dashed low-opacity, active `stroke-dasharray:.028 .022` + `@keyframes dg-dash` flow; architecture feedback edge violet; no continuous rAF loops.
- `prefers-reduced-motion: reduce`: animations/transitions disabled; `play()` jumps to final step; edges render solid (`stroke-dasharray:none`); node details remain interactive.

## Dynamic Diagram Component Specification

| Diagram | Mount | Nodes | Data | Controls | Interactions |
|---|---|---|---|---|---|
| Architecture | `mountArchitecture(el, d.architecture_diagram)` | 6 layers L0–L5, 25 modules | module `status_source` → experiment/task/human/literal status; edges incl. feedback arc | play, pause, step, replay, 聚焦当前层, 全部视图, progress 7 steps | module click/Enter → detail; layer label click → layer detail + focus/dim; Arrow keys move selection; mobile 2-column bands |
| Delivery flow | `mountFlow(el, d.delivery.flow)` | 7 nodes: input → preprocessing → reconstruction → quality → scene_package → runtime_viewer → human_acceptance | `status_rule` resolved from DS-ETH3D / R-001 / HUMAN-ACCEPTANCE / Backlog / Stage 2 gate | play, pause, step, replay, progress 7 steps | node click/Enter → inputs, outputs, components, metrics, evidence; statuses keep PARTIAL + WAITING_USER |
| Roadmap | `mountRoadmap(el, { stages })` | Stage 0–4 with dependency edges | `command-center.stages` (status from roadmap/phase/backlog) | play, pause, step, replay | node click → full stage detail (why, dependencies, inputs, modules, tests, evidence, licence, risks, gate, non-goals, sources); static `<details>` backup |
| R-001 principle | `mountExperimentPrinciple(el, d.experiment_principle)` | Images → Camera Poses → Point Cloud → Mesh → Evaluation | curated real R-001 values; Point Cloud F1 0.824972 only fused point cloud; Mesh non-watertight, no official F1 | play, pause, step, replay | stage click → metrics, details, representation pill (`point_cloud`/`mesh`), evidence links |

Shared DOM contract: `.dg[data-diagram]` → `.dg-head` (h2 + note + legend), `.dg-toolbar` (`[data-action=play|pause|step|replay|focus|reset]`, `.dg-progress`), `.dg-stage > .dg-svg-wrap > svg.dg-svg`, `.dg-side > .dg-detail` (`aria-live="polite"`) + `details.dg-a11y > ol.dg-a11y-list`. Node elements: `<g class="dg-node tone-<tone>" data-id tabindex="0" role="button" aria-label>` with `<title>`, `.dg-node-box`, `.dg-node-title`, `.dg-node-status`. Events use delegation on `.dg-svg-wrap`; `ResizeObserver` re-renders on horizontal/vertical breakpoint change.

## Hallmark & Impeccable Integration Record

- **Hallmark v2.0.0** (MIT, commit `04977e15…`): used for direction exploration and anti-template audit; this `DESIGN.md` is the locked system so theme deals are not applied. Direction explored: custom "Engineering Observatory" (chosen) vs generic dark SaaS / blueprint grid / terminal themes (rejected as either template-like or mismatched with publication tone).
- **Hallmark audit result (rendered snapshots, static sloplint):** before polish 200 FAIL / 126 REFLEX / 5 WARN (index); after polish: gate 54 eyebrows 0, gate 63 chrome middots removed, gate 10a width transition removed, gate 34 `overflow-x: clip` added, gate 20 stamp added, gate 29 glass removed, gate 3 side stripes removed, gate F3/F6/F24 fixed. Remaining FAILs are documented waivers: **48** (one-off surface tints pending token extraction; core palette is tokenized), **67** (uppercase machine status codes / proper nouns / document titles — required by `PRODUCT.md` truth rules), **19** (A–E range dash), plus Reflex **24b** (compact diagram chrome spacing) and **64** (mono retained for codes/figures; labels moved to body face).
- **Impeccable v4.13.20** (Apache-2.0, commit `dfc1d237…`): workflow applied — `init` → `PRODUCT.md`; `document` → this file; `shape` → page plans in `09-dashboard/PORTAL-V3-DESIGN.md`; `extract` → tokens/components above; `animate` → playback/reduced-motion spec; `adapt` → responsive rules + vertical diagrams; `optimize` → zero-dependency assets (CSS gzip 7.4 KB, JS gzip 28.4 KB); `critique`/`audit`/`polish` → fixes recorded in `09-dashboard/PORTAL-V3-DESIGN.md`; detector `npx impeccable detect docs/`: **37 warnings/slop findings → 0 warnings/slop (exit 0)**; 152 non-blocking `design-system-*` advisories recorded under the gate 48 waiver.
