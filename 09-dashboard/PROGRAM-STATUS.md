# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: master
- Reference baseline: [v1.2](../00-program/REFERENCE-BASELINE-v1.2.md)
- Long-term capability map: A–E; see [VISION.md](../00-program/VISION.md).
- Program roadmap: P0–P5; execution gates: G0–G6. These numbering systems are separate.
- Reviewed code/test commit: [94103aa](https://github.com/Vin535LFJ/Kynorbit/commit/94103aa537a31503c5f4694440b0986199a6ac87).
- Post-patch validation: [Actions #49783711500](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49783711500) — **PASS**. It passed repository validation, dashboard generation, Lab script compilation, JSON/TOML checks, all 36 Lab unit tests (including the new R-001 Runner tests), safety/preflight checks and whitespace.
- CI #118 skipped R-001's heavy download, COLMAP, evaluator and evidence-upload steps. It verifies code/tests, not a new GPU/Dense experiment.
- R-001 published artifact commit: [5d7de65](https://github.com/Vin535LFJ/Kynorbit/commit/5d7de65fed1d515cb9090c3774534daf7d9ea0d8).
- G-001 M1 depth probe: [fd587bceb](https://github.com/Vin535LFJ/Kynorbit/commit/fd587bceb77409673f62a7339ecf1a6f1ee586c4).
- G-001 M1 scene parsing step 2: [4074026](https://github.com/Vin535LFJ/Kynorbit/commit/407402669871982efebb17645ba4ee6935825d5c) — registration, plate semantics, instance masks, camera evidence, uncertainty proxy, temporal consistency; M1 remains IN_PROGRESS.
- v0.1 review refinements: [631f89b](https://github.com/Vin535LFJ/Kynorbit/commit/631f89b) — CI #127 PASS (reported).
- Decision records (2026-12-17): ADR-0005～ADR-0011 codify language division/C++ gate, phase-1 runtime form, asset formats, Benchmark Suite/ETH3D B1 scenes & minimal package, evaluation discipline, Research/Commercial-ready data tracks, and C-001 Procedural Task Suite prerequisite. Baseline remains v1.2 (no v1.3 upgrade).
- DP0 / G3 technical readiness (2026-12-17): ADR-0012 is PROPOSED; four v1 JSON Schemas (scene/asset/run/quality) + valid/invalid fixtures + stdlib validator + golden tests added; real R-001 Independent 2400 px scene package built outside Git at `D:\KynorbitScenes\r001-delivery-area-independent-2400` and validated (fused PLY, source Poisson PLY, derived preview GLB, separate point-cloud and mesh quality reports); minimal TypeScript + Three.js WebGL2 viewer tech validation built and browser-tested with synthetic fixtures and the real R-001 package; evidence in `viewer/evidence/`. This is technical readiness only, not full G3 product delivery or visual acceptance.
- DP0 readiness report: [02-architecture/G3-TECHNICAL-READINESS-PACKET-v0.1.md](../02-architecture/G3-TECHNICAL-READINESS-PACKET-v0.1.md).
- DP0 packet commit: [5af956c](https://github.com/Vin535LFJ/Kynorbit/commit/5af956c1b437e5ba1632b78ee5e813edb2791826) — GitHub Actions [#140](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49968727787) **PASS** (Python validation/tests + viewer npm unit/server tests + TypeScript/Vite build).
- R-001 G0 closeout report: [04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md](../04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md) — local 2026-12-16 Independent Sparse SfM + Independent Dense 1200/2400 px runs and official evaluation; user visual acceptance remains PENDING.
- R-001 G0 evidence/report commit: [4fc8544](https://github.com/Vin535LFJ/Kynorbit/commit/4fc85441b716c20969d9f94f735a5499b80d226e) — CI [Actions #49797951698](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49797951698) **PASS** (static validation, dashboard, Lab compile/JSON, Lab tests, whitespace); R-001 heavy steps skipped.
- Post-patch CI on `200c05a`: [Actions #49784002469](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49784002469) — **PASS** (static validation, dashboard, Lab compile/JSON, Lab tests, whitespace); R-001 heavy steps skipped.

## Program phases

| Phase | State | Meaning |
|---|---|---|
| P0 | DONE | Total-control repository baseline |
| P1 | DONE | Experiment infrastructure |
| P2 | IN_PROGRESS | R/H/D/C capability verification plus G-001 cross-domain experiment |
| P3 | DEFERRED | Professional repository splits after evidence |
| P4 | DEFERRED | Shared foundation after real reuse |
| P5 | DEFERRED | Studio after representation/edit contracts stabilize |

## R-001 current evidence

- CPU COLMAP Sparse (GitHub Actions, COLMAP 3.7): 44/44 images registered, 15,820 sparse points.
- Local Independent CPU Sparse SfM (WSL2, COLMAP 3.13.0, 2026-12-16): 44/44 registered, 15,773 points; `model_aligner` succeeded on first threshold 0.5 (mean 3.877 mm, median 3.522 mm; independent check 44/44, max 8.999 mm, rotation mean 0.0277°).
- Known-Pose Dense 1200px and 2400px have run with official ETH3D evaluation on fused point clouds.
- 2400px official F1: 1cm 0.459391; 5cm 0.820659.
- Independent SfM-Dense 1200px (current Runner `--input-model` + `--input-model-aligned-to-reference`): fused.ply 930,779 pts; official fused F1 at 1/2/5/10/20/50 cm = 0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127.
- Independent SfM-Dense 2400px: fused.ply 3,368,012 pts; official fused F1 = 0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631.
- All four Dense runs are independent runs; metrics apply to each run's fused.ply only, not to Poisson Mesh.
- Runner in-run `--run-evaluator` docker build failed on Independent 1200 because Docker Hub metadata was unreachable; official evaluation used the same pinned local image separately. Manifest kept the original FAILED status; reconstruction steps all SUCCESS.
- AI-side geometric integrity diagnostics and same-camera comparison previews for all four runs are recorded in the G0 closeout report.
- User visual acceptance remains PENDING.
- Runner maps PatchMatch geom_consistency=true to Stereo Fusion geometric and false to photometric.
- Runner Run Manifest records both effective configurations and hashes the source COLMAP model files.
- Custom COLMAP text models can be supplied to the Dense Runner; official ETH3D evaluation requires the caller to explicitly assert alignment to the ETH3D reference camera-center frame.
- New Runner regression tests passed in Actions #49783711500 and post-patch CI #49784002469. This does not imply a new Dense reconstruction run.

## R-002 / R-003

- R-002 VGGT-Omega is formally registered as PLANNED; no model checkpoint has been run.
- R-003 Splatfacto / gsplat is formally registered as PLANNED; no Gaussian training run has been performed.
- Each has an independent README and ACCEPTANCE.md. Rights, input hashes, Run Manifest, quality report and technical decision are required before adoption.

## G-001 current evidence

- Registered as Single Video / Reference Image to Editable Playable Scene; M1 remains **IN_PROGRESS** (not complete; M2 not started).
- Video: 15.04 s, 1280×720, 24 FPS, fixed camera; AIGC source.
- References: 2731×1536 clean room background plate and 2944×1472 cat turnaround.
- User authorized public upload to this repository for expert discussion. This is not an independently verified content license, broad redistribution right or commercial authorization.
- M1 depth probe (Depth Anything V2 Small): relative inverse depth only; no calibrated per-pixel confidence and no metric scale.
- M1 step 2 completed (commit 4074026): clean-plate-to-video registration (near-identity homography); SegFormer-B4 ADE20K plate semantics; SAM ViT-Base cat and hand/forearm masks for all 30 extracted frames (27 frames ≤7% changed-region unassigned; f_020/f_021/f_026 lying-cat frames 32–35% unassigned); camera horizon/vanishing-point/roll evidence (roll 0.12°, yaw negligible); depth uncertainty proxy (flip + multi-scale disagreement after scale+shift alignment: mean 0.85%, p95 2.6% of reference disparity range; **proxy, not calibrated confidence**); 30-frame static-background temporal consistency (per-frame scale 30.1–39.9, about 33% drift; unaligned fusion prohibited; aligned static residual about 1%).
- Unresolved: camera focal length is NOT determined (only a candidate f/pitch coupling table); no absolute scale anchor — **Arbitrary Scene Units accepted as the current explicit limitation**, no metric geometry claims; no multi-frame depth fusion; focal length may be fitted on development frames only if labelled ESTIMATED/ASSUMED with candidate range and uncertainty, never repeatedly fitted on final held-out test frames; no M2 asset creation or runtime.
- G-001 target-project ownership is provisional and will be decided at P3.
- A source-view render test-set template is pre-registered, but frame IDs, masks and pilot-derived metric thresholds are not yet frozen. `RENDER-FIDELITY-TESTSET.json` must be frozen before M2 starts.
- **Source-view render fidelity is a hard acceptance gate**, separate from editability/playability and novel-view quality.

## Next execution

1. Complete R-001 user visual review (PASS / PARTIAL / FAIL); Known-Pose and Independent SfM-Dense runs and official fused-point-cloud evaluation are complete — see the G0 closeout report. AI must not mark Human Acceptance as PASS.
2. B1.1 preparation (office + courtyard dev): parameterize/verify download/preflight/Runner for multi-scene, freeze split and 1200 px config, recheck current disk space, then download minimal archives, verify SHA-256/bytes/7z listing and preflight, and run 1200 px separately per scene; 2400 px only after 1200 px results and resource checks pass. B1.2 facade held-out only after Runner/config/metrics/evaluation are frozen.
3. Start R-003 only after freezing held-out views and checking exact software/dependency licenses.
4. Check R-002 checkpoint rights before downloading or executing weights; do not claim hardware performance before actual local test.
5. Continue G-001 M1: record/accept Arbitrary Scene Units limitation; choose and validate a focal-length planning assumption on development frames only (ESTIMATED/ASSUMED, report candidate range and uncertainty); improve the three lying-cat masks; freeze `RENDER-FIDELITY-TESTSET.json` and pilot thresholds before M2.
6. Build the G3 minimal Viewer / Vertical Slice after R-001 or R-003 yields stable assets.
7. Preserve C-001 (Procedural Task Suite prerequisite; first pilot T01+T04+T05), H-001 and D-001 in P2; World Model / VLA remain long-term extensions.

## Workflow and evidence discipline

- Repository commits, static CI, real experiment runs and human acceptance are tracked separately.
- CI validation does not imply that skipped heavy geometry experiments were rerun.
- Runtime PASS on a depth probe does not mean a scene runtime exists.
- Record Run Manifest, code Commit, model snapshot, config hash, dataset rights and input hashes for each run.
- Human visual acceptance is reserved for the user; AI must not mark it accepted.
