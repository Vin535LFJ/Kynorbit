# R-002 — VGGT-Omega Geometry Recovery

- Lifecycle: PLANNED
- Capability: B · Reconstruct
- Coordinator: KYN-LAB
- Target project: KYN-RECON (provisional until P3)
- Dataset: DS-ETH3D / courtyard (Stage 3 Dev; the initial 2026-12-16 registration referenced delivery_area, which remains an R-001 historical benchmark)
- Execution: NOT_RUN

## Research question

Can VGGT-Omega recover camera poses, depth, point maps and consistent scene geometry from multi-view images with useful geometric accuracy, scale behavior and practical cost compared with the classical R-001 baseline?

## Route

1. Rights and manual gate: pin repository commit, code license, model card, exact checkpoint, weight license, usage restrictions, download source and hashes. Public metadata for VGGT-Omega is preflighted, but the manual gate and checkpoint SHA-256 remain pending. Do not request, download or execute weights without explicit owner authorization. VGGT-1B is the reviewed non-commercial fallback and requires its own run_id and hashes.
2. Target-machine resource smoke: after authorization, run a 1–2-frame smoke within the 6656 MiB working ceiling. Record cameras, depth/point maps, output fields, wall time, peak allocated/reserved VRAM and OOM behavior. This smoke is a resource gate and does not replace the frozen evaluation.
3. Frozen window evaluation: for the 38-image courtyard Dev set, use the same 6-frame windows with stride 3 and append the final 6-frame window, preserving input order and the first-frame reference.
4. Window alignment: never concatenate independent window point clouds directly. Estimate and report Sim(3) alignment only from matched image cameras, retaining residuals and rejected matches; do not fit scale to the laser scan geometry.
5. Geometry evaluation: preserve native or relative-scale output, separately document the camera alignment transform and scale factor, then run the pinned ETH3D evaluator on the point-cloud output. Do not treat scan-fitted scale as evidence of native metric scale.
6. Decision: ADOPT / DEFER / REJECT based on geometry, scale, resource cost, rights and reproducibility.

## Separation from R-001

R-002 does not replace R-001. Report the VGGT-Omega result separately from:
- Independent COLMAP SfM sparse geometry.
- Known-Pose Dense MVS.
- Independent SfM-Dense (historical R-001 evidence; visual acceptance remains PARTIAL).
- ETH3D scan reference.

Do not compare an unaligned model to ground truth. Do not fit scale to ground truth and then claim the fitted result is native metric scale.

## Required evidence

- Model card / repository / commit / checkpoint version and hash.
- Separate code, weight and dataset rights records.
- Input image manifest and SHA-256.
- Raw outputs, aligned outputs and transformations.
- Run Manifest with hardware, software, configuration and seeds.
- ETH3D Accuracy / Completeness / F1 at 1 / 2 / 5 / 10 / 20 / 50 cm for the evaluated point-cloud output only; these are not Mesh quality metrics.
- Runtime, peak VRAM/RAM, throughput, failures and limitations.
- Quality Report and technical decision.

A successful forward pass is not acceptance. See ACCEPTANCE.md.
