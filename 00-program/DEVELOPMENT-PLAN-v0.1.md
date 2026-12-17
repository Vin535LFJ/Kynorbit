# Kynorbit Development Plan v0.1

- **Status:** DEVELOPMENT PLAN v0.1 — original G3 vertical-slice design. Its implementation details remain useful; current task priority and parallel execution are governed by [IMPLEMENTATION-BACKLOG-v0.2.md](IMPLEMENTATION-BACKLOG-v0.2.md). This document does not claim code implementation.
- **Date:** 2026-12-17
- **Baseline:** `REFERENCE-BASELINE-v1.2.md` (unchanged)
- **Current phase:** P2 IN_PROGRESS; P3/P4/P5 remain DEFERRED.
- **Architecture:** `ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md` and ADR-0005–ADR-0011.
- **Benchmark:** `BENCHMARK-SUITE-PLAN-v0.1.md` and ADR-0008–ADR-0010.

---

## 0. Purpose and execution principle

This plan moves Kynorbit from architecture/experiment planning into staged implementation. It does not replace the long-term A–E vision, P0–P5 roadmap, G0–G6 engineering gates, or accepted ADRs.

The first objective is **one real, small, end-to-end product slice**, not a complete platform:

> Take a real reconstruction result that already exists, register its native assets and provenance, expose it through versioned manifests and a quality report, and let the user open and inspect it in a local browser-based Viewer.

Use the existing R-001 ETH3D `delivery_area` result as the first engineering fixture. This is a research-only engineering asset under the existing ETH3D non-commercial terms; it is not a commercial-ready sample.

Execution principles:

1. Deliver vertically: a working workflow from input to visible output is more valuable than disconnected framework scaffolding.
2. Reuse existing Python Lab scripts and mature tools; do not rewrite COLMAP, Blender, Open3D, Three.js, or model code.
3. Keep the first runtime a modular monolith with independent local compute processes and file/JSON contracts.
4. Keep original representations and evidence. Any conversion/decimation creates a new derived asset with provenance; never overwrite source assets.
5. Separate code validation, runtime execution, quality evidence, and user acceptance.
6. Do not start C++ merely because its long-term role is accepted. ADR-0005 remains the admission gate.
7. A milestone is complete only when its exit evidence exists. No date estimate substitutes for an exit gate.

## 1. Product slice and scope

### 1.1 First deliverable: G3 Minimal Vertical Slice v0.1

The first visible software deliverable is a local Kynorbit scene/asset inspection workflow built around one real R-001 scene package.

It must allow the user to:

- Open a Scene Manifest and load its referenced assets.
- View a Point Cloud (PLY) and a Mesh (GLB) as separate representations.
- Orbit, pan, zoom, fit-to-view, reset camera, and toggle asset visibility.
- Inspect asset identity, representation, coordinate frame/unit, source dataset, producing run/tool/version, hashes, and rights metadata.
- Read a Quality Report, clearly separating point-cloud metrics from mesh diagnostics.
- Reopen the same package and obtain the same scene/asset presentation.

The first slice is an **inspection Viewer**, not a full editor. Object-level transform editing, materials editing, undo/redo, physics, collaboration, and Studio are out of scope for v0.1.

### 1.2 Explicit non-goals

Do not build in this plan:

- A complete game engine or general-purpose renderer.
- A general autonomous World Orchestrator or arbitrary DAG scheduler.
- Database, message queue, gRPC, microservices, distributed GPU scheduling, cloud execution, or multi-user auth.
- A universal asset format or forced conversion of Gaussian/NeRF/COLMAP/Rig into Mesh.
- A complete scene editor or physics engine.
- C++ `kynorbit-core`, `geometry`, `io`, `adapters`, or `runtime` before ADR-0005 conditions are met.
- New professional repositories or a Studio repository.
- Commercial dataset procurement (initial budget remains USD 0).

## 2. Milestone overview

| Milestone | Priority | Goal | Main deliverables | Exit gate |
|---|---|---|---|---|
| **DP0 — Development readiness and contracts** | P0 | Freeze the smallest contracts and local environment assumptions needed for G3 | ADR-0012 or equivalent accepted schema decision; minimal schemas; valid/invalid fixtures; local data layout | Contracts are reviewable, versioned, validated, and do not conflict with ADR-0005–0011 |
| **DP1 — Asset ingestion and Scene Package** | P0 | Turn an existing R-001 run into a portable local package | Python package builder/importer; Scene/Asset/Run/Quality manifests; hashes; provenance | A real R-001 package validates and can be reopened without hidden absolute-path assumptions |
| **DP2 — Browser Viewer v0.1** | P0 | Inspect real native representations | TypeScript + Three.js Viewer; PLY point-cloud loader; GLB mesh loader; metadata and quality panels | Real R-001 Point Cloud and derived GLB Mesh display correctly, with recorded performance and user visual review |
| **DP3 — Runner v0 and G3 integration** | P0 | One repeatable local workflow creates/validates a Scene Package | Python Runner v0; one allowlisted R-001 artifact-ingest/package workflow; Run Manifest and logs | One documented command produces a valid package and the Viewer loads it end-to-end |
| **DP4 — Benchmark B1.1 expansion** | P1 | Extend the reconstruction baseline to two new development scenes | `office` and `courtyard` data; frozen dev split/config; independent per-scene runs and reports | Each scene independently preflighted, run, evaluated, visualized, and reported |
| **DP5 — Algorithm comparison** | P1 | Compare practical geometry routes on controlled data | R-003 3DGS first; R-002 VGGT-Omega license gate + smoke test; separate reports | Reproducible, held-out-safe comparison with quality/resource evidence and ADOPT/DEFER/REJECT decision |
| **DP6 — G-001 M1 closeout and M2–M5** | P1 | Progress video/reference to editable playable scene | Frozen render-fidelity test set; static scene assets; dynamic cat/hand; runtime; reference-view evaluation | M2 starts only after test split/masks/conditions/pilot thresholds are frozen; M5 has separate visual, editability, and playability acceptance |
| **DP7 — C-001 Procedural Task Suite and Pilot** | P1 | Validate AI-driven scene creation/editing | Versioned T01–T05 suite; first Pilot T01+T04+T05; automated checks and visual rubric | Tasks are reproducible, generated artifacts are inspectable, and both automatic and human gates are reported |
| **DP8 — H-001 / D-001 and further capability coverage** | P2 | Add human motion and multi-sensor dynamic-world evidence | AIST++/KITTI-360 rights and data readiness; one small, controlled experiment per route | Per-experiment acceptance and rights checks pass; no forced schedule or cross-domain metric mixing |

DP0–DP3 define the initial G3 implementation slice. Under the later user-adopted unified backlog v0.2, DP0–DP3, Smoke/Small data packaging, and B1.1 preparation are task-level parallel workstreams with explicit dependencies; do not interpret this paragraph as requiring the whole G3 slice to finish before all Benchmark work begins. GPU-heavy work remains serialized.

## 3. DP0 — Development readiness and contracts

### 3.1 Repository and environment audit

Before coding, the implementation agent must:

- Read root and relevant nested `AGENTS.md`, `START_HERE.md`, accepted ADRs, quality gates, architecture proposal, and relevant Lab/experiment docs.
- Check branch, HEAD, dirty worktree, local/remote divergence, and current GitHub Actions. Never overwrite user changes.
- Inspect actual Windows/WSL2 tool availability, disk free space, Node/package-manager availability, Python environment, browser, GPU, and asset paths. Do not assume that previously reported measurements are still current.
- Confirm the R-001 source assets and their hashes from actual local manifests. The GitHub repository alone does not prove that large local-only files are present on the development machine.

### 3.2 Minimal contracts

Before implementing the Viewer, define and validate only the fields needed by the first slice:

- **Scene Manifest:** scene ID, schema version, coordinate system, units, asset references, source/provenance references, and quality report reference.
- **Asset Manifest:** asset ID, representation type, native format, relative URI, byte size, SHA-256, coordinate frame/unit, derived-from/source references, and rights reference.
- **Run Manifest:** run ID, pipeline/task ID, status, start/end, code commit, tool/version, config hash, input/output hashes, environment, logs, and failure details.
- **Quality Report:** metric name/value/unit/tolerance, evaluated representation, reference source, method/version, known limitations, automated visual review status, and human acceptance status.

Requirements:

- JSON + JSON Schema, versioned and language-neutral.
- Use relative asset URIs inside a Scene Package; resolve them relative to the package root.
- Do not embed machine-specific absolute paths as portable asset references. Local machine roots belong in local configuration.
- Validate safe path resolution; reject traversal outside the package root.
- Preserve coordinate semantics explicitly: right-handed, +Y up, meter where known, explicit `frame_id`, camera pose direction, matrix layout, quaternion order, and pixel-center convention. If scale is unknown, use an explicitly declared arbitrary unit rather than meters.
- Use golden fixtures for coordinate transforms and camera conventions.
- Record source and derived assets separately. A GLB converted from a Poisson PLY is a derived asset, not a replacement.
- Do not claim that point-cloud F1 evaluates a Mesh. Human acceptance remains PENDING until the user decides.

The schema set and version policy should be recorded as ADR-0012 before or alongside implementation. Avoid designing a generic schema framework beyond the first use case.

### 3.3 Local storage layout

Keep datasets, cache, run outputs, converted assets, and Scene Packages outside the Git working tree. A suggested local layout (adapt to the user's actual drives after checking free space):

```text
KynorbitData/
  datasets/
  assets/
KynorbitRuns/
  <run-id>/
    inputs/
    outputs/
    logs/
    manifests/
    reports/
KynorbitScenes/
  <scene-id>/
    scene.json
    assets/
    reports/
```

Do not commit raw ETH3D archives, original scan data, large model weights, or large reconstruction outputs to Git. Use references, hashes, and permitted release artifacts according to the existing policy.

## 4. DP1 — Asset ingestion and Scene Package

Implement one narrow Python workflow for the existing R-001 result:

1. Read a selected R-001 run directory and its original Run Manifest/evaluation/diagnostic evidence.
2. Verify each selected source file exists and matches its recorded SHA-256/byte count where available.
3. Register at least the original fused Point Cloud and original Poisson Mesh as separate source assets.
4. Produce a browser-appropriate GLB Mesh derivative if needed. Any simplification/decimation must record the source hash, tool/version, parameters, output hash, and that it is a preview derivative.
5. Generate Scene Manifest, Asset Manifests, and Quality Report references.
6. Preserve the official ETH3D F1 values only on the corresponding `fused.ply` asset/report. Put Poisson topology/connected-component/boundary/holes diagnostics in the Mesh section; do not assign the point-cloud F1 to the Mesh.
7. Record ETH3D's non-commercial research rights; do not label this sample commercial-ready.
8. Produce a local package that the Viewer can load using relative URIs.

Initial source scene: R-001 `delivery_area`. Keep Known-Pose and Independent SfM-Dense outputs as distinct runs and separate assets. Do not overwrite either.

## 5. DP2 — Browser Viewer v0.1

### 5.1 Technology

- TypeScript + Three.js.
- Start with Three.js WebGLRenderer / WebGL 2 as the compatibility baseline.
- Use a minimal, maintained TypeScript build tool (Vite is the initial candidate); inspect current package licenses and versions before adding dependencies.
- Do not start WebGPU implementation in v0.1; WebGPU remains a separately validated future path.
- No product C++ dependency.

### 5.2 Required functions

- Load Scene Manifest and its relative asset references.
- Display PLY Point Cloud and GLB Mesh as separate selectable/visible layers.
- Orbit / pan / zoom / fit-to-bounds / reset camera.
- Show scene bounds, coordinate/unit label, selected representation, and asset metadata.
- Provide a compact provenance panel: source dataset, source run, tool/version, commit/config hash, asset hash, and rights status.
- Display Quality Report with the metric-to-representation binding explicit.
- Show load errors, missing assets, unsupported formats, and invalid schema as actionable messages.
- Provide a clear loading/progress state for large assets.

### 5.3 Out of scope for Viewer v0.1

- Object transform editing, material editing, undo/redo, collaboration, animation timeline, physics, arbitrary scene construction, and all-representation universal rendering.
- Do not implement Gaussian/NeRF/Rig renderers in this first Viewer. Add them only with their own real test assets and acceptance criteria.

### 5.4 Performance and visual evidence

Do not invent FPS or loading thresholds before a baseline. Record:
- asset size and vertex/point/triangle counts;
- cold/warm load time;
- FPS/frame time at a documented viewport size;
- browser, GPU, driver, memory/VRAM if observable;
- failures and visual artifacts.

Use a small fixture for automated browser tests and the actual R-001 package for manual performance/visual review. A successful page load is not visual acceptance.

## 6. DP3 — Runner v0 and end-to-end integration

Runner v0 is intentionally narrow:

- Accept a versioned RunSpec or task config.
- Support one explicitly allowlisted workflow initially: `r001.scene-package` (verify/import selected R-001 outputs, create derived preview assets if needed, write manifests/reports).
- Use subprocess argument arrays, not shell-string execution. Capture stdout/stderr, exit code, timestamps, environment, tool versions, config hash, and input/output hashes.
- Create a unique run directory outside Git; never overwrite an existing run by default.
- Validate generated manifests and output files before marking the task complete.
- Distinguish `SUCCESS`, `FAILED`, `PARTIAL`, and `BLOCKED`; preserve failure evidence.
- Do not expose arbitrary command execution from untrusted manifest values.
- Do not create a general DAG, distributed queue, database, or service.
- Keep existing R-001 specialist scripts as they are; only add a thin adapter/packaging workflow unless a verified defect requires a minimal fix.

End-to-end acceptance:

`RunSpec → Python Runner → verified Scene Package → Scene/Asset Registry files → browser Viewer → Quality Report`

A documented local command must produce a fresh package from the selected real R-001 run and open it in the Viewer. Include an example RunSpec and a reproducible local launch command.

## 7. DP4 — Benchmark B1.1: office + courtyard

B1.1 is a research benchmark expansion, not a product-code rewrite.

1. Re-check disk capacity and exact archive metadata immediately before download.
2. Confirm current ETH3D rights/use scope and preserve the existing non-commercial restriction.
3. Freeze the dev split and configuration before running.
4. Download only the two minimum archives per scene: `*_dslr_undistorted.7z` and `*_dslr_scan_eval.7z`.
5. Verify bytes, SHA-256, `7z l` contents, extracted image/calibration/scan files, and preflight before any reconstruction.
6. Run `office` and `courtyard` independently, first at 1200 px. Separate output roots, Run Manifests, evaluations, and visual reports.
7. Decide on 2400 px only after reviewing 1200 px outputs and local resource use.
8. Do not download `facade` until the Runner/config/evaluation path is frozen for B1.2 held-out final validation.
9. Never combine scene point clouds to create one pooled F1. Report per-scene metrics and optional Macro Average/Median per ADR-0009.

The Runner's multi-scene support is a separate acceptance item. If the current R-001 scripts assume one scene or hard-code paths, first write a small design/test plan, then implement the smallest reusable change with regression tests.

## 8. DP5 — Algorithm comparison tracks

### R-003: 3D Gaussian Splatting

- Use `delivery_area` as development data only; freeze training/validation/held-out views before training.
- Verify exact Nerfstudio, Splatfacto, gsplat versions, code/dependency licenses, and any pretrained weights.
- Use consistent COLMAP cameras/sparse points and scene frame.
- Measure held-out view image quality, visual results, training time, load time, FPS, asset size, and VRAM.
- Do not interpret Gaussian image quality as Mesh geometry accuracy.

### R-002: VGGT-Omega

- Verify the exact repository, code license, checkpoint/weight license, and usage terms before download.
- Run a 4–6 view smoke test before full sequence/window experiments.
- Preserve native scale and distinguish native scale from post-hoc Sim(3) alignment.
- Serialize GPU use with B1.1/R-003 and report ADOPT/DEFER/REJECT.

R-002 and R-003 are separate experiments. Do not let one experiment's metrics substitute for another's.

## 9. DP6 — G-001 video-to-scene

G-001 remains an independent M1–M5 research/development track. It can reuse the G3 Viewer when available, but must retain its own hard acceptance gates.

### M1 closeout before M2

- Preserve the completed registration, segmentation, 30-frame masks, camera horizon/vanishing-point/roll evidence, uncertainty proxy, and temporal consistency evidence.
- Improve/annotate the known difficult cat masks in the three lying-cat frames; record any unresolved regions.
- Record focal length as NOT_DETERMINED or ESTIMATED/ASSUMED with candidate range. Do not claim calibration.
- Accept Arbitrary Scene Units as the current scale limitation; no metric geometry claim without a traceable scale anchor.
- Do not fuse unaligned per-frame relative depth; the observed scale drift is about 33%.
- Freeze frame split, masks, render camera/crop/color conditions, pilot thresholds, and hashes in `RENDER-FIDELITY-TESTSET.json` before M2. Never invent IDs/thresholds without inspecting the actual frames and conducting the pilot.

### M2–M5

- M2: decompose static room structure and major objects into separate editable assets; tag hidden/backside geometry as estimated/generated, not measured.
- M3: separate cat/hand dynamics and define character/action state representation.
- M4: Three.js/WebGL2 code-native scene runtime with object selection/transform, save/reload, navigation, and basic interaction.
- M5: source-camera/time rendering comparison, temporal consistency, editability, playability, novel-view quality, and human review as separate axes.

Do not start M2 until the M1 test-set gate is frozen. Keep all rights claims within the existing user-authorized discussion scope unless independently verified.

## 10. DP7 — C-001 procedural creation

Before C-001 starts, create a versioned, project-owned Procedural Task Suite with five tasks:

- T01 indoor room
- T02 small urban block
- T03 terrain/nature
- T04 parameterized prop editing
- T05 composed scene and camera delivery

First Pilot: **T01 + T04 + T05**.

Each task must include a fixed brief, machine-checkable constraints, seed, expected outputs, automated checks, visual rubric, version, and hash. Start with 2–3 Pilot tasks. Keep `DS-C001-PROCEDURAL-TASKS` unregistered until the suite specification is complete and formally ready for the experiment.

The goal is to verify the chain **create → edit → assemble/export**, not just generate one attractive screenshot.

## 11. DP8 — H-001 and D-001

- H-001: complete exact AIST++ annotation/video/SMPL rights review before acquiring data; begin with coordinate/joint/time alignment on a small permitted subset; then pose and retargeting.
- D-001: complete KITTI-360 registration/terms/privacy review before acquisition; begin with one short sequence and the smallest camera/LiDAR/pose package; keep multi-sensor results distinct from monocular claims.
- Do not remove either experiment from P2; sequence them according to legal readiness, hardware and evidence.

## 12. Cross-cutting engineering quality gates

Every implementation milestone must include:

- Unit tests for schema, path safety, hash verification, coordinate conversions, and format handling as applicable.
- Golden tests for coordinate axes, handedness, units, camera pose direction, pixel-center convention, and round-trip transforms.
- Real integration tests with at least one actual asset/run, not only synthetic mocks.
- Failure tests: missing file, corrupted hash, malformed manifest, unsupported representation, invalid URI, process timeout/exit failure.
- A recorded command, environment, commit, tool version, configuration, logs, outputs, and manifest.
- Visual evidence for any renderer/Viewer milestone.
- Human acceptance explicitly marked PENDING until the user reviews it.

No arbitrary quality thresholds are to be added. Establish pilot baselines first, then freeze thresholds before held-out evaluation.

## 13. Work sequencing and resource rules

Recommended order:

1. DP0 contracts and environment readiness.
2. DP1/DP2/DP3 G3 vertical slice using existing R-001 outputs.
3. DP4 B1.1 office + courtyard; data preparation may overlap G3, but GPU runs must be serialized.
4. DP5 R-003, then R-002 smoke according to exact license/hardware readiness.
5. DP6 G-001 M1 closeout/test-set freeze, then M2–M5.
6. DP7 C-001 Task Suite and Pilot.
7. DP8 H-001/D-001 as rights and resources permit.

This sequence does not change P2 status and does not imply that experiments are complete. G1/G2 can be prepared independently, and no milestone requires simultaneous GPU jobs. R-001 human visual acceptance should be completed by the user in parallel with development when convenient.

## 14. First implementation packet (what the coding agent should do next)

The next coding task is **not** "implement the whole plan." It is a bounded G3 implementation-preparation packet:

1. Inspect latest master/working tree and all relevant rules/ADRs.
2. Propose ADR-0012: minimum Scene/Asset/Run/Quality schema versioning and compatibility rules.
3. Create minimal valid/invalid JSON fixtures for the R-001 scene package.
4. Prototype loading one small PLY point-cloud fixture and one GLB mesh fixture in Three.js WebGL2.
5. Verify local serving/loading of relative URIs without exposing arbitrary filesystem paths.
6. Inspect the actual R-001 source assets and determine an evidence-backed preview derivative/GLB conversion strategy.
7. Produce a G3 implementation breakdown with file paths, tests, commands, risks, and measurable exit checks.
8. Do not yet create the full Runner, full UI, C++ modules, databases, or services until this packet is reviewed and accepted.

After this packet passes review, implement DP1–DP3 in small, reviewable commits.

## 15. Current blockers and acceptance ownership

- R-001 human visual acceptance: PENDING user review.
- Poisson Mesh quality acceptance: no project-specific pass threshold yet; point-cloud F1 does not apply.
- B1.1 archives: NOT_DOWNLOADED; check current disk capacity before download.
- G-001 M1: IN_PROGRESS; test-set freeze is the M2 blocker.
- R-002/R-003/H-001/D-001/C-001: do not mark RUNNING until their real execution gates are met.
- Commercial-ready data: planning only; current initial budget is USD 0.
- C++ core: not admitted; follow ADR-0005.

**Only the user can approve human visual acceptance, commercial purchases, new public data use beyond existing permissions, or a change to the accepted architecture.**
