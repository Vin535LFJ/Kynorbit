# Kynorbit Project Portal

This directory contains the public-facing, static multi-page project portal.

## Local preview

Run the generator from the repository root, then serve the docs directory over HTTP. Do not open the HTML files directly with file:// because the portal fetches local JSON data.

~~~bash
python scripts/generate_dashboard.py
python scripts/validate_portal.py
python -m http.server 8000 --directory docs
~~~

Open http://127.0.0.1:8000/.

## Information architecture

- index.html: plain-language project introduction and visitor reading path.
- strategy.html: mission, long-term goals, A–E capability map and product principles.
- roadmap.html: Stage 0–4 delivery roadmap, goals, work, deliverables and exit gates.
- architecture.html: six logical layers, data flow, core contracts and responsibility boundaries.
- experiments.html: registered experiments with research question, methods, data rights, results, limitations and next gate.
- projects.html: program and specialist project portfolio, lifecycle and repository boundaries.
- delivery.html: current VS001 vertical slice and Stage 2 task / acceptance status.
- glossary.html: technical glossary and newcomer FAQ.

## Data ownership

The portal deliberately separates explanatory content from dynamic project facts:

- docs/data/portal-content.json: human-readable descriptions, examples, diagram labels, FAQ and glossary.
- 03-projects/PROJECT-REGISTRY.json and PROJECT-STATUS.json: project identity and current status.
- 04-experiments/EXPERIMENT-REGISTRY.json: experiment identity, lifecycle, priorities, research question and data links.
- 05-datasets/DATASET-REGISTRY.json: dataset version, rights, permitted purpose and acquisition status.
- 09-dashboard/HUMAN-ACCEPTANCE.json: owner decisions and acceptance boundaries.
- 00-program/DELIVERY-ROADMAP-v1.0.md and ACTIVE-BACKLOG.md: stage and active task definitions.

Run python scripts/generate_dashboard.py after changing explanatory content or canonical source files. The generator writes the committed page shells, docs/data/command-center.json, docs/data/project-dashboard.json and 09-dashboard/PROJECT-OVERVIEW.md. Use python scripts/generate_dashboard.py --check to verify those committed outputs are up to date (CI enforces this with git diff). docs/data/site-build.json is build/deploy identity: it is git-ignored, written locally by the generator from git HEAD for preview, and overwritten by the Pages workflow with the actual commit and run id at deploy time.

Run python scripts/validate_portal.py to check content coverage and critical status / rights boundaries. GitHub Pages runs the same generation and validation steps before publishing.

Browser smoke and visual checks (requires the local Chrome/Edge and viewer/node_modules):

~~~bash
PORTAL_EVIDENCE_DIR=<screenshot-dir> CHROME_PATH=<chrome-or-edge> node scripts/test_portal_browser.mjs
~~~

The test loads all eight pages at desktop (1440px) and mobile (390px) sizes, asserts CSS root tokens and readable text contrast, no horizontal overflow, status badges with machine codes, Stage 0–4 detail fields, all experiment filters (capability / priority / status / search), glossary search, keyboard focus ring, mobile navigation, internal .html links and the data-load failure fallback. It writes 16 full-page screenshots (8 desktop + 8 mobile) to PORTAL_EVIDENCE_DIR.

The browser does not call GitHub APIs. It loads the locally generated data/command-center.json and an optional deployment data/site-build.json. The footer distinguishes the last recorded project verification (from PROJECT-STATUS.json), the local/build commit and the Pages deployment run identity.

## Status and legal boundaries

- A–E are long-term capability domains; Stage 0–4 are delivery stages; experiment IDs are a separate namespace.
- Planned projects are not presented as already-created standalone repositories.
- CI, synthetic E2E, real-data execution, quality metrics and human acceptance remain separate.
- ETH3D delivery_area remains restricted to the user-confirmed non-commercial research scope under CC BY-NC-SA 4.0.
- The G-001 source content rights have not been independently verified; upload authorization is not a commercial or broad redistribution license.
