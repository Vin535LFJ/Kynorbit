# R-002 — VGGT-Omega Geometry Recovery

- Lifecycle: PLANNED
- Capability: B · Reconstruct
- Coordinator: KYN-LAB
- Target project: KYN-RECON (provisional until P3)
- Dataset: DS-ETH3D / delivery_area
- Execution: NOT_RUN

## Research question

Can VGGT-Omega recover camera poses, depth, point maps and consistent scene geometry from calibrated multi-view images with useful geometric accuracy, metric-scale behavior and practical cost compared with the classical R-001 baseline?

## Route

1. Rights gate: pin repository commit, code license, model card, exact checkpoint, weight license, usage restrictions, download source and hashes. Do not execute or integrate weights whose rights are unclear.
2. Smoke test: begin with 4–6 overlapping views. Record cameras, depth/point maps, output completeness, runtime, VRAM/RAM and failures.
3. Sequence test: test the largest complete image sequence that fits the actual GPU. Use overlapping windows only when needed.
4. Window alignment: never concatenate independent window point clouds directly. Estimate and report Sim(3) alignment from overlapping cameras/geometry, retaining residuals and rejected matches.
5. Geometry evaluation: preserve native-scale output, separately document alignment and scale factor, then run the pinned ETH3D evaluator against the original scan alignment.
6. Decision: ADOPT / DEFER / REJECT based on geometry, scale, resource cost, rights and reproducibility.

## Separation from R-001

R-002 does not replace R-001. Report the VGGT-Omega result separately from:
- Independent COLMAP SfM sparse geometry.
- Known-Pose Dense MVS.
- Independent SfM-Dense (once completed).
- ETH3D scan reference.

Do not compare an unaligned model to ground truth. Do not fit scale to ground truth and then claim the fitted result is native metric scale.

## Required evidence

- Model card / repository / commit / checkpoint version and hash.
- Separate code, weight and dataset rights records.
- Input image manifest and SHA-256.
- Raw outputs, aligned outputs and transformations.
- Run Manifest with hardware, software, configuration and seeds.
- ETH3D Accuracy / Completeness / F1 at 1 / 2 / 5 / 10 / 20 / 50 cm.
- Runtime, peak VRAM/RAM, throughput, failures and limitations.
- Quality Report and technical decision.

A successful forward pass is not acceptance. See ACCEPTANCE.md.
