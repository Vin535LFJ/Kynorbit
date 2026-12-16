# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: master
- Reference baseline: [v1.2](../00-program/REFERENCE-BASELINE-v1.2.md)
- Long-term capability map: A–E; see [VISION.md](../00-program/VISION.md).
- Program roadmap: P0–P5; execution gates: G0–G6. These numbering systems are separate.
- Latest R-001 public artifact commit: [5d7de65](https://github.com/Vin535LFJ/Kynorbit/commit/5d7de65fed1d515cb9090c3774534daf7d9ea0d8).
- G-001 registration: [5d9bd40](https://github.com/Vin535LFJ/Kynorbit/commit/5d9bd40c45d983fc10c9d919ad68b37b0aafc8b4).
- G-001 reference images: [68fd535](https://github.com/Vin535LFJ/Kynorbit/commit/68fd53519119354058db3757110537e237406284).
- G-001 M1 depth probe: [fd587bceb](https://github.com/Vin535LFJ/Kynorbit/commit/fd587bceb77409673f62a7339ecf1a6f1ee586c4).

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
- Runner geom_consistency default/config behavior requires a fix and regression test.

## G-001 current evidence

- Registered as Single Video / Reference Image to Editable Playable Scene.
- Video: 15.04 s, 1280×720, 24 FPS, fixed camera; source is AIGC.
- References: 2731×1536 clean room background plate and 2944×1472 cat turnaround.
- Video and reference assets have SHA-256 records and user-confirmed public-upload permission for this experiment.
- Depth Anything V2 Small M1 probe completed on the clean plate and first video frame.
- Output is relative inverse depth only, not metric depth. Rug/floor separation is not solved by depth alone.
- Next: instance segmentation, plane fitting, camera FOV/intrinsics and scale anchors.
- **Source-view render fidelity is a hard acceptance gate**, separate from editability/playability and novel-view quality.

## Next execution

1. Complete R-001 user visual acceptance and independent SfM → Dense.
2. Start R-003 from a consistent COLMAP camera + sparse-point model; pre-register held-out test views.
3. Independently conduct R-002 weight/license checks and a small local Smoke Test.
4. Continue G-001 M1, then M2–M5; do not claim metric geometry from relative depth.
5. Build the G3 minimal Viewer / Vertical Slice after R-001 or R-003 yields stable assets; do not wait for R-002.
6. Preserve C-001, H-001 and D-001 in P2; World Model / VLA remain long-term extensions.

## Workflow and evidence discipline

- Heavy jobs run only via explicit dispatch or designated run labels.
- CI validation does not imply heavy geometry experiments were rerun.
- Record Run Manifest, code Commit, model snapshot, config hash, dataset and license for each run.
- Human visual acceptance is reserved for the user; AI must not mark it accepted.
