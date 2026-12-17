# R-003 — 3D Gaussian Splatting / Splatfacto

- Lifecycle: PLANNED
- Capability: B · Reconstruct / E · Experience
- Coordinator: KYN-LAB
- Target project: KYN-RECON (provisional until P3)
- Dataset: DS-ETH3D / delivery_area
- Execution: NOT_RUN (split frozen 2026-12-17; license audit and training environment not ready)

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

## Status update (2026-12-17, TR-003)

- **Split frozen:** `05-datasets/splits/eth3d-delivery-area-r003-v1.json` — 36 train / 4 validation / 4 held-out views (image-level disjoint, per-image SHA-256, content hash `fd850287...`). Deterministic every-11th-image rule; held-out = DSC_0685, DSC_0696, DSC_0707, DSC_0718.
- **License gate:** remains `REQUIRES_REVIEW` in `05-datasets/LICENSE-GATES.json`; exact Nerfstudio / Splatfacto / gsplat versions, dependency licenses and environment pinning have not been audited yet. No code or weights have been downloaded.
- **Controlled run:** NOT_RUN. The local WSL environments do not have `gsplat` or `nerfstudio` installed, and the license audit is incomplete. Training must not start until the license gate is updated and the environment is pinned.
- **Not done:** Gaussian export, held-out rendering, PSNR/SSIM/LPIPS, FPS/VRAM/asset-size measurements and ADOPT/DEFER/REJECT decision.
