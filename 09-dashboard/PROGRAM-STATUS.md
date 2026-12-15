# Kynorbit Program Status

- Program: ACTIVE
- Repository: [Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- Default branch: `master`
- Last verified baseline commit: `a53358214382ca4043567b767e389a492510bf69`
- Last baseline GitHub Actions run: [49282743898](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49282743898) — PASS.
- Local checkout: user confirmed that local follows the remote; assistant has not inspected the local filesystem.
- P1: `kynorbit-lab/` now holds a self-contained Lab project directory. It is not a separate GitHub repository; the user will create and push that repository later.
- P2: ETH3D `delivery_area` scope and CC BY-NC-SA 4.0 terms are documented. No data has been downloaded and R-001 has not run.
- P3: intentionally gated on R-001 evidence; `kynorbit-recon` has not been created.

## Evidence observed

- The previous remote baseline passed registry validation, dashboard regeneration consistency, Lab seed compilation and manifest parsing, and `git diff --check` in GitHub Actions.
- The current change set adds a self-contained Lab folder, a downloader license/path guard, unit tests for those guards, and updated CI paths. Its CI result must be checked before calling this revision verified.

## Remaining blockers

1. The user has not explicitly confirmed that ETH3D will be used only within the CC BY-NC-SA 4.0 non-commercial terms. No dataset download has been attempted for this revision.
2. Environment inventory has not been run on the user's local hardware.
3. R-001 has not run; no reconstruction, geometry score, render, FPS or visual acceptance is claimed.

## Next gate

1. Pass CI for the new `kynorbit-lab/` directory.
2. Run `kynorbit-lab/scripts/check_environment.py` on the target machine.
3. Confirm eligible non-commercial use before downloading the two approved ETH3D archives outside Git.
4. Run COLMAP sparse reconstruction and compare it with the independent scan_eval point cloud.
5. Use actual R-001 evidence to decide whether `kynorbit-recon` should be split into a professional repository.
