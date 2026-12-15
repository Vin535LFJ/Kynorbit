# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: `master`
- Last verified master evidence commit: `79a3dd760c8840986a6cee7d7a48091b8f8c21ac`
- Post-merge master CI: [49527859740](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49527859740) — PASS.
- P0: total-control baseline and validation workflow accepted.
- P1: `kynorbit-lab/` is a complete self-contained directory; independent repository creation remains deferred to the user.
- ETH3D non-commercial scope: user confirmed on 2026-12-15.

## R-001 verified evidence

- Real ETH3D download and data preflight: [Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511) — PASS on an ephemeral hosted runner.
- Corrected CPU sparse + aligned model + official evaluation: [Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651) — PASS.
- Evidence artifact: [r001-cpu-sparse-execution-evidence #16869314846](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651/artifacts/16869314846) (~40.9 MB).
- COLMAP 3.7, CPU-only. Independent SfM registered 44/44 images; 15,820 sparse points; aligned PLY 237,479 bytes.
- Camera alignment from reference image centers: mean 3.798 mm; median 3.559 mm.
- Official ETH3D evaluator built from pinned commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`; it evaluated both provided reference model and independent aligned SfM model separately.

### Independent aligned sparse result

| Tolerance | Completeness | Accuracy | F1 |
|---:|---:|---:|---:|
| 1 cm | 0.00219874 | 0.633409 | 0.00438226 |
| 2 cm | 0.0105507 | 0.785848 | 0.0208218 |
| 5 cm | 0.0543433 | 0.917110 | 0.102607 |
| 10 cm | 0.133298 | 0.958518 | 0.234048 |
| 20 cm | 0.273107 | 0.979531 | 0.427125 |
| 50 cm | 0.589067 | 0.990014 | 0.738638 |

The scores belong to the independently reconstructed, aligned sparse PLY. Low completeness at strict tolerances reflects sparse point coverage; these results are a sparse baseline, not a dense surface acceptance.

### Current gate state

| Gate | State |
|---|---|
| P0 total-control repository | PASS |
| P1 Lab directory | PASS |
| P2 official ETH3D download + real preflight | PASS |
| P2 independent CPU sparse SfM | PASS — 44/44 images |
| P2 reference camera alignment | PASS — mean 3.798 mm |
| P2 official sparse geometry evaluation | PASS |
| Dense MVS on user's RTX 4060 | NOT RUN |
| Dense fused point cloud / mesh | NOT RUN |
| Fixed-view previews | Preliminary sparse preview only |
| User visual acceptance | NOT RUN |
| P3 `kynorbit-recon` split | DEFERRED |

Raw ETH3D images and laser scans were only on an ephemeral GitHub runner and were not committed or retained locally. The workflow evidence artifact contains model, reports and logs, not source archives.

## Next execution

1. The local Windows AI agent reads [LOCAL-AI-HANDOFF.md](../kynorbit-lab/experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md), inventories actual GPU/CUDA/Docker/storage state, and verifies local archive hashes.
2. Run COLMAP PatchMatch Stereo + Stereo Fusion, optionally Poisson meshing, with conservative 8 GB VRAM settings.
3. Run the pinned official evaluator against the dense fused cloud, using the original `scan_alignment.mlp`.
4. Produce fixed-view previews and have the user inspect defects and decide whether visual acceptance is met.
5. Keep `kynorbit-recon` deferred until sparse + dense outputs are reproducible and user-reviewed.

## Workflow cost control

Heavy R-001 download / COLMAP / evaluator steps run only on a manual `workflow_dispatch` or a push commit whose message includes `[run-r001]`. Documentation-only commits run the regular repository validation without redownloading the dataset.
