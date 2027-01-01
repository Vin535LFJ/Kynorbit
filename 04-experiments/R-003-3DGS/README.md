# R-003 — 3D Gaussian Splatting / Splatfacto

- Lifecycle: PLANNED — historical delivery_area fixed-Gaussian baseline only; corrected new run pending
- Capability: B · Reconstruct / E · Experience
- Coordinator: KYN-LAB
- Target project: KYN-RECON (provisional until P3)
- Dataset: DS-ETH3D / delivery_area
- Execution: PARTIAL — historical delivery_area controlled baseline completed; license audit complete; corrected new run pending

## Research question

Given consistent COLMAP cameras and a sparse point initialization, can Nerfstudio Splatfacto / gsplat produce a high-quality, fast Gaussian scene with strong held-out novel-view fidelity and practical runtime performance?

## Baseline and coordinate contract

- Begin with ETH3D delivery_area calibrated multi-view images.
- Use a COLMAP camera model and sparse point cloud from the same model and coordinate frame.
- For the first baseline, prefer ETH3D-provided poses with their corresponding provided sparse model, unless a separate run explicitly tests independent SfM poses.
- Record every coordinate conversion. Never mix an arbitrary SfM-frame point cloud with official camera poses.
- Keep Gaussian rendering metrics separate from R-001 MVS geometry scores. Gaussian image fidelity does not establish Mesh accuracy.

## Candidate route

1. Rights gate: pin Nerfstudio / Splatfacto / gsplat versions and review code, dependency, data and output restrictions.
2. Input preparation: convert the chosen COLMAP model to the required format; validate image names, sizes, intrinsics, poses, sparse point frame and transforms.
3. Split freeze: before training, freeze train / validation / held-out test images and hashes. Held-out test images must not be used in optimization, checkpoint selection or tuning.
4. Training: run Splatfacto with pinned config, seed and environment; record iterations, Gaussian count, pruning, resolution and peak VRAM/RAM.
5. Evaluation: render held-out views; report PSNR, SSIM, LPIPS and side-by-side review under matched resolution and color management.
6. Runtime: record load time, asset size, FPS, resolution, VRAM and interactive view quality.
7. Decision: evaluate Gaussian as a native representation for photographic scene playback; do not force Mesh conversion.

## Required evidence

- Input image/camera/model manifest and hashes.
- Frozen train/validation/test split and leakage guard.
- Software versions, config, seed, checkpoint and hashes.
- Gaussian output, scene config and preview renders.
- Held-out PSNR / SSIM / LPIPS, visual review, FPS, load time, asset size and VRAM.
- Limitations, failure cases and ADOPT / DEFER / REJECT decision.

See ACCEPTANCE.md.

## Status update (2026-12-17, TR-003 — historical evidence)

- **Split frozen:** `05-datasets/splits/eth3d-delivery-area-r003-v1.json` — 36 train / 4 validation / 4 held-out views (image-level disjoint, per-image SHA-256, content hash `fd850287...`). Deterministic every-11th-image rule; held-out = DSC_0685, DSC_0696, DSC_0707, DSC_0718.
- **License gate:** code dependency audit completed 2026-12-17 (`LICENSE-AUDIT.md`): gsplat 1.5.3 (Apache-2.0), torch 2.5.1+cu121 (BSD-3-Clause), triton (MIT), numpy (BSD-3), pillow (MIT-CMU), ninja (Apache-2.0); NVIDIA CUDA runtime components are proprietary (EULA, no standalone redistribution); no pretrained weights used. `LICENSE-GATES.json#R-003-3DGS` = `ALLOWED_RESEARCH_ONLY` (code ALLOWED, model_weights NOT_APPLICABLE, derivatives REQUIRES_REVIEW, redistribution/commercial_use BLOCKED because outputs derive from ETH3D CC BY-NC-SA 4.0).
- **Controlled run (delivery_area):** DONE on 2026-12-17 with `kynorbit-lab/scripts/run_r003_3dgs.py` (fixed 27,440 gaussians from points3D, no densification, 800×533, 3000 iterations, seed 0, checkpoint by validation PSNR). Held-out evaluated once: PSNR 18.363 / SSIM 0.6968 (val 19.311 / 0.6966; train 20.755 / 0.7037). Train 34.3 s, peak VRAM 119 MiB, render 1,095 FPS @800×533, gaussian.ply 1,866,335 B. Held-out previews are recognisable but heavily blurred — fixed-gaussian baseline only. A validation-only tuning run (init scale 0.25) gave val PSNR 19.571 without touching held-out. Details: `TR-003-3DGS-CONTROLLED-RUN.md`; artifacts: `artifacts/r003-delivery-area-v1/`, `artifacts/r003-tune-sf025/`.
- **LPIPS (2026-12-17 17:30–17:35, frozen config unchanged):** `lpips 0.1.4` + `torchvision 0.20.1` (AlexNet) installed; re-rendered the saved checkpoint: train LPIPS 0.7114, validation 0.7272, held-out 0.7099 (PSNR/SSIM reproduced exactly). Held-out was re-evaluated a second time at the user's explicit request only to add the LPIPS metric; disclosed in `TR-003-3DGS-CONTROLLED-RUN.md`; no further held-out re-evaluation until a new frozen configuration. Evidence: `artifacts/r003-delivery-area-v1/lpips-eval-all-splits.json`; `run_r003_3dgs.py` now records LPIPS natively for future runs.
- **Not done:** Dev-scene (office/courtyard) run (blocked by BM-003 data), densification/higher-quality configuration, multi-seed variance, ADOPT/DEFER/REJECT decision, user visual acceptance.

## PR-16 Review Fixes (2026-12-21)

The R-003 training entry point now enforces split isolation at both geometry initialization stages:

- Scene normalization center/radius are computed from the frozen `dev/train` camera centers only. Training/checkpoint selection loads only train and validation pixels; held-out pixels and normalized view matrices are materialized only after the best checkpoint is frozen. Held-out camera poses are transformed using the fixed train-only parameters; they cannot affect them.
- Sparse COLMAP points are admitted to Gaussian initialization only when their complete observation track is non-empty and contains training image IDs exclusively. Points observed by validation or held-out images are excluded, avoiding leakage through the all-image COLMAP sparse model's triangulation/color initialization.
- The run manifest records the normalization source split and the number/source of admitted initialization points.
- CPU unit tests cover invariance to arbitrary validation/held-out camera changes, degenerate training cameras, and train-only sparse point tracks.

**Historical evidence boundary:** the 2026-12-17 `r003-delivery-area-v1` metrics and checkpoint remain historical evidence generated before this correction. They have not been rewritten or re-evaluated. A new run with a new run_id and frozen evaluation protocol is required to measure the corrected pipeline; the already-consumed held-out split must not be reused for tuning.

## Current status (2027-01-01)

- **License audit:** complete. `LICENSE-AUDIT.md` and `LICENSE-GATES.json#R-003-3DGS` record the reviewed code/dependency terms and keep derivatives, redistribution and commercial use under explicit review; ETH3D remains non-commercial research only.
- **Corrected new run:** pending. The 2026-12-17 delivery_area fixed-Gaussian results are historical baseline evidence only and do not measure the leakage-corrected pipeline.
- **Next-run prerequisites:** new `run_id`, frozen courtyard 30/4/4 Dev split, fixed-Gaussian control arm plus densification/pruning arm, CPU/manifest tests and explicit Stage 3 execution authorization. Stage 3 remains `PLANNED`; no new GPU experiment or weight download was started.
