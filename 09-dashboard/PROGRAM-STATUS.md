# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: master
- Reference baseline: [v1.2](../00-program/REFERENCE-BASELINE-v1.2.md)
- Long-term capability map: A–E; see [VISION.md](../00-program/VISION.md).
- Program roadmap: P0–P5; execution gates: G0–G6. These numbering systems are separate.
- Reviewed master code snapshot: [2913374](https://github.com/Vin535LFJ/Kynorbit/commit/291337491712535d2f10c06826911f816706067e) (Runner implementation and regression-test commit; status-only commits may advance master).
- Validation after that snapshot: [Actions #49783188334](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49783188334) — pending with no jobs surfaced at the status snapshot. Attempts #109 / #112 were cancelled by newer pushes.
- Last fully successful static CI: [Actions #49778914543](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49778914543) at [f9d37d3](https://github.com/Vin535LFJ/Kynorbit/commit/f9d37d3b5e551f7d5070401080be06d1db0d56e8). It passed registry/link validation, dashboard generation, Lab compile, JSON/TOML checks, safety/preflight tests and whitespace. R-001 heavy workflow steps were skipped, and this run predates the current Runner patch.
- R-001 published artifact commit: [5d7de65](https://github.com/Vin535LFJ/Kynorbit/commit/5d7de65fed1d515cb9090c3774534daf7d9ea0d8).
- G-001 M1 depth probe: [fd587bceb](https://github.com/Vin535LFJ/Kynorbit/commit/fd587bceb77409673f62a7339ecf1a6f1ee586c4).
- Runner mode fix: [a471599](https://github.com/Vin535LFJ/Kynorbit/commit/a4715994294fc4c98ccebb72fdb7ef346225a83d); regression tests: [fdcafe0](https://github.com/Vin535LFJ/Kynorbit/commit/fdcafe0008c30fb2cb2518fbf9113834bdcd3c5b), with subsequent source-model hash audit test in [2913374](https://github.com/Vin535LFJ/Kynorbit/commit/291337491712535d2f10c06826911f816706067e). Regression tests are committed but not yet confirmed by a successful post-patch CI run.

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

- CPU COLMAP Sparse: 44/44 images registered, 15,820 sparse points.
- Known-Pose Dense 1200px and 2400px have run with official ETH3D evaluation on fused point clouds.
- 2400px official F1: 1cm 0.459391; 5cm 0.820659.
- These scores apply to fused.ply, not Poisson Mesh.
- User visual acceptance remains pending.
- Independent SfM → Dense MVS remains pending and must be a separate run from Known-Pose Dense.
- Runner now maps PatchMatch geometric consistency to the corresponding Stereo Fusion input type and records both configurations.
- Custom COLMAP text models can be supplied to the Dense Runner; official ETH3D evaluation requires the caller to explicitly assert alignment to the ETH3D reference camera-center frame. Input model file hashes are recorded in the Run Manifest.
- The Runner patch and tests are committed; CI verification remains pending at this snapshot.

## R-002 / R-003

- R-002 VGGT-Omega is formally registered as PLANNED; no model checkpoint has been run.
- R-003 Splatfacto / gsplat is formally registered as PLANNED; no Gaussian training run has been performed.
- Each has an independent README and ACCEPTANCE.md. Rights, input hashes, Run Manifest, quality report and technical decision are required before adoption.

## G-001 current evidence

- Registered as Single Video / Reference Image to Editable Playable Scene.
- Video: 15.04 s, 1280×720, 24 FPS, fixed camera; AIGC source.
- References: 2731×1536 clean room background plate and 2944×1472 cat turnaround.
- User authorized public upload to this repository for expert discussion. This is not an independently verified content license, broad redistribution right or commercial authorization.
- Depth Anything V2 Small M1 probe completed on the clean plate and first video frame.
- Output is relative inverse depth only; no calibrated per-pixel confidence or metric scale is available. Depth uncertainty and static-background temporal consistency are not assessed.
- G-001 target-project ownership is provisional and will be decided at P3.
- A source-view render test-set template is pre-registered, but frame IDs, masks and pilot-derived metric thresholds are not yet frozen. M2 must not start before that gate is met.
- **Source-view render fidelity is a hard acceptance gate**, separate from editability/playability and novel-view quality.

## Next execution

1. Confirm the post-patch CI and verify Runner regression tests specifically.
2. Complete R-001 user visual review and independent SfM → Dense using a separate output directory and the aligned COLMAP model.
3. Start R-003 only after freezing held-out views and checking exact software/dependency licenses.
4. Check R-002 checkpoint rights before downloading or executing weights; do not claim hardware performance before actual local test.
5. Continue G-001 M1 with segmentation, plane fitting, camera assumptions, uncertainty proxy, temporal consistency and scale-source assessment; freeze the render test set before M2.
6. Build the G3 minimal Viewer / Vertical Slice after R-001 or R-003 yields stable assets.
7. Preserve C-001, H-001 and D-001 in P2; World Model / VLA remain long-term extensions.

## Workflow and evidence discipline

- Repository commits, static CI, real experiment runs and human acceptance are tracked separately.
- CI validation does not imply that skipped heavy geometry experiments were rerun.
- Runtime PASS on a depth probe does not mean a scene runtime exists.
- Record Run Manifest, code Commit, model snapshot, config hash, dataset rights and input hashes for each run.
- Human visual acceptance is reserved for the user; AI must not mark it accepted.
