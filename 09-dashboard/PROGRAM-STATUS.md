# Kynorbit Program Status

- Program: ACTIVE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Default branch: master
- Latest verified master baseline: 0bbd13790b764ef83b3bb3069a1ee2198e85b55f
- Last successful master CI: 49485078158 — PASS.
- Local checkout: user confirmed that local follows the remote; assistant has not inspected the local filesystem.
- P0: total-control registry, generated dashboard, required files and CI baseline accepted.
- P1: kynorbit-lab/ exists as a complete self-contained directory in the monorepo. Its independent remote is deferred to the user.
- P2: downloader, real data preflight, COLMAP MVS runner, MLP transform preparation and pinned ETH3D official evaluator are being integrated. The previous synthetic preflight suite passed; this new runner change is pending PR CI. No real ETH3D data or reconstruction is claimed.
- ETH3D license: user explicitly confirmed on 2026-12-15 that this R-001 run is non-commercial research only. Commercial use is not authorized.
- P3: kynorbit-recon remains uncreated until R-001 has real reconstruction, geometry and visual evidence.

## P0 / P1 acceptance

The prior master baseline and Lab directory passed GitHub Actions registry validation, required-file checks, dashboard regeneration consistency, Python compilation, JSON/TOML checks, downloader safety tests, synthetic dataset preflight tests and whitespace validation.

## P2 deliverables in the current change

- Three-archive ETH3D download manifest and SHA-256 guards.
- Real-data preflight for 44 images, PINHOLE calibration, image poses/references and scan_eval PLY files.
- COLMAP MVS runner with an 8 GB VRAM conservative starting profile.
- Ground-truth MLP generator that preserves scan_alignment transforms and rejects ambiguous multi-scan identity guesses.
- Dockerfile pinned to ETH3D evaluator source commit 0daa4f4de036d47d37a6ba054c51fd66642ef896.
- Per-stage stdout/stderr logs, run manifest and machine-readable official Accuracy/Completeness/F1 results.

## Remaining execution blockers

1. The assistant execution container cannot resolve www.eth3d.net. This is a limitation of that container, not proof that the ETH3D host is down.
2. No real archives have been downloaded or preflighted.
3. The target Windows GPU/COLMAP/Docker environment has not been inspected by the assistant.
4. No real COLMAP reconstruction, official geometry scores or visual acceptance are available.

## Next gate

1. Pass CI for the current MVS/evaluator PR.
2. Run the environment probe on the target workstation.
3. Download and extract the three official archives outside Git.
4. Run the real dataset preflight.
5. Run COLMAP MVS and the official ETH3D evaluator; inspect rendered previews and metric outputs.
6. Use the actual R-001 results to decide whether P3 should split kynorbit-recon.
