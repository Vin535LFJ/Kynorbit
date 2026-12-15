# Kynorbit Program Status

- Program: ACTIVE
- Repository: [Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- Default branch: `master`
- Latest verified master commit: `4186dd1e41c32b09dc22315ba78d45643bd5fb61`
- Post-merge GitHub Actions: [49483027867](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49483027867) — PASS.
- Local checkout: user confirmed that local follows the remote; assistant has not inspected the local filesystem.
- P1: `kynorbit-lab/` is a self-contained Lab project directory in the monorepo. Its structure, manifests, Python compilation and offline safety tests passed CI. It is not a separate GitHub repository; the user will create and push that repository later.
- P2: ETH3D `delivery_area` scope and CC BY-NC-SA 4.0 terms are documented. No data has been downloaded and R-001 has not run.
- P3: intentionally gated on R-001 evidence; `kynorbit-recon` has not been created.

## Evidence observed

The post-merge workflow passed all steps:

- Registry validation, required files and Markdown local links.
- Canonical dashboard regeneration and consistency check.
- Compile Lab scripts, package and tests.
- Validate Lab JSON, TOML and package layout.
- Run all three offline ETH3D downloader safety tests.
- `git diff --check`.

## Remaining blockers

1. The user has not explicitly confirmed that ETH3D will be used only within the CC BY-NC-SA 4.0 non-commercial terms. No dataset download has been attempted.
2. Environment inventory has not been run on the user's local hardware.
3. R-001 has not run; no reconstruction, geometry score, render, FPS or visual acceptance is claimed.

## Next gate

1. Run `kynorbit-lab/scripts/check_environment.py` on the target machine.
2. Confirm eligible non-commercial use before downloading the two approved ETH3D archives outside Git.
3. Run COLMAP sparse reconstruction and compare it with the independent scan_eval point cloud.
4. Use actual R-001 evidence to decide whether `kynorbit-recon` should be split into a professional repository.
