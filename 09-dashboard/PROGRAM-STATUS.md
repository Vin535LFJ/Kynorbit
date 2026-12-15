# Kynorbit Program Status

- Program: ACTIVE
- Repository: [Vin535LFJ/Kynorbit](https://github.com/Vin535LFJ/Kynorbit)
- Default branch: `master`
- Latest verified code commit: `c32fb3a97f0f68fc186a25279dcf36323db37998`
- Post-merge GitHub Actions: [49484872709](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49484872709) — PASS.
- Local checkout: user confirmed that local follows the remote; assistant has not inspected the local filesystem.
- P1: `kynorbit-lab/` is a self-contained Lab project directory in the monorepo. Standalone repository creation is deferred to the user.
- P2: R-001 now has a three-input downloader and a synthetic-tested data preflight script. CI passed; no real ETH3D files have been downloaded or validated.
- Calibration archive candidate endpoint is documented but has not been verified by a real download.
- ETH3D use is gated on explicit confirmation that the intended use is within CC BY-NC-SA 4.0 non-commercial terms.
- P3: `kynorbit-recon` has not been created and remains gated on actual R-001 results.

## Latest CI evidence

The post-merge workflow passed:

- Program registries, required files and Markdown local links.
- Canonical dashboard regeneration and consistency.
- Lab Python compilation and JSON/TOML/package checks.
- Three downloader license/path safety tests.
- Five synthetic dataset preflight tests covering a valid fixture and malformed inputs.
- `git diff --check`.

Synthetic fixture success is not real dataset validation and does not represent a COLMAP run.

## Remaining blockers

1. Explicit non-commercial ETH3D use confirmation has not been received.
2. The exact calibration archive endpoint needs a real availability check before acquisition.
3. The user's hardware environment has not been inventoried in this session.
4. No real dataset preflight, COLMAP reconstruction, geometry score, GPU render, FPS or visual acceptance is claimed.

## Next gate

1. Run `kynorbit-lab/scripts/check_environment.py` on the target machine.
2. Confirm eligible non-commercial use and verify the three official input archives.
3. Run `kynorbit-lab/scripts/validate_r001_dataset.py` against the extracted data.
4. Run COLMAP sparse reconstruction and compare it with the independent scan_eval point cloud.
5. Use real R-001 evidence to decide whether `kynorbit-recon` should be split into a professional repository.
