# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: `master`
- Last verified master commit: `d22c0c1a3a684dbab34976321f93e2c187fb8bbe`
- Master CI after P2 acquisition merge: [49512122837](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49512122837) — PASS.
- Local checkout: user confirmed that local follows the remote; assistant has not inspected the user's workstation.
- P0: total-control baseline and validation workflow accepted.
- P1: `kynorbit-lab/` is a complete self-contained directory; independent repository creation is deferred to the user.
- ETH3D non-commercial scope: explicitly confirmed by user on 2026-12-15.

## R-001 actual evidence

- Real download and extraction: [Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511) — PASS on an ephemeral hosted runner.
- Real preflight: 44 valid images; one PINHOLE camera; 44 COLMAP pose rows; 44/44 image-name matches; two scan_eval PLYs.
- Archive SHA-256 values and preflight report are in the Actions artifact. Raw data was not committed or retained as a user-local copy.
- Sparse workflow attempt [#49515758752](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49515758752) failed before a job was created (0 jobs, 0 artifacts). It did not execute COLMAP.
- Source code and synthetic tests are not runtime evidence.

## Current verification boundary

| Gate | State |
|---|---|
| P0 total-control repository | PASS |
| P1 Lab directory | PASS |
| P2 official ETH3D download | PASS, ephemeral runner |
| P2 real-data preflight | PASS |
| CPU COLMAP sparse SfM | PASS — 44/44 images registered; sparse PLY exported |
| ETH3D official geometry metrics | Reference model only; independent SfM waits for alignment |
| Dense MVS on user's RTX 4060 | NOT RUN |
| Mesh/preview generation | NOT RUN |
| User visual acceptance | NOT RUN |
| P3 `kynorbit-recon` split | DEFERRED |

The earlier draft attributed unverified COLMAP/F1 claims to a standard validation workflow. Those claims are withdrawn. Do not repeat them as facts.

## Next execution

1. Run the corrected CPU sparse workflow and keep the complete run manifest/logs/PLY outputs.
2. Have the local Windows agent verify GPU, RAM, CUDA/COLMAP and run dense MVS.
3. Run the pinned ETH3D evaluator with the original `scan_alignment.mlp`.
4. Produce fixed-view point-cloud/mesh previews for user inspection.
5. Decide on the `kynorbit-recon` split only after reproducible geometry and visual evidence.


## Sparse SfM run details

- [Actions #49520210034](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49520210034) completed the real CPU COLMAP pipeline on all 44 images. The artifact contains database, COLMAP binary/text model, independent sparse PLY and logs.
- Run manifest: `SPARSE_SFM_PASS_ALIGNMENT_FAILED`; the independent model registered 44/44, but coordinate alignment failed due to COLMAP 3.7's option name (`robust_alignment_max_error`).
- The evaluator output in that run scores only the ETH3D-provided sparse model. Do not label those metrics as independent SfM scores.
- Alignment-option detection is being fixed; the next run must require alignment PASS before evaluator execution.
