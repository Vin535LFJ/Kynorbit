# Kynorbit Program Status

- Program: ACTIVE
- Repository: [Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- Default branch: `master`
- Last verified stable master baseline: `0bbd13790b764ef83b3bb3069a1ee2198e85b55f`; current R-001 archive-layout correction is being validated on a PR branch.
- P0: Total-control repository baseline and CI accepted.
- P1: `kynorbit-lab/` self-contained project directory accepted; the user will later push it as an independent repository.
- ETH3D licence: user confirmed non-commercial experiment/research use on 2026-12-15.
- P2: GitHub-hosted Runner actually downloaded and listed the two official per-scene archives. The image archive includes calibration; scan_eval includes the MLP transform and two PLY scans. The previous standalone calibration URL was a 404 and has been removed.
- P2: current PR updates downloader/docs/preflight to match the verified official archive layout and runs extraction plus real-data validation.
- No user-workstation environment check, COLMAP reconstruction, official geometry evaluation or visual acceptance has been claimed.
- P3: `kynorbit-recon` remains gated on actual reconstruction and geometry/visual evidence.

## Archive evidence

Temporary GitHub Actions run [49493928266](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49493928266) downloaded the two official archives, computed SHA-256 and inspected archive contents:

- Images + calibration SHA-256: `9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3`.
- Scan_eval SHA-256: `8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2`.
- This was an ephemeral Runner; files are not in the user's workstation or repository.

## Remaining gates

1. Complete current PR real-data extraction and validation, including `scan_alignment.mlp` matrix references.
2. Inventory the target workstation's Python/COLMAP/7-Zip/GPU environment.
3. Run COLMAP sparse/dense reconstruction where feasible and save real outputs/logs.
4. Use `scan_alignment.mlp` with the ETH3D official evaluation tool for accuracy/completeness/F-score; Chamfer is supplemental.
5. Inspect actual views and only then decide P3 project split.
