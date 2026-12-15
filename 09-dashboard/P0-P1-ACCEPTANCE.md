# P0/P1 Acceptance Summary

## P0 — Total-control repository

- Status: ACCEPTED_REMOTE_BASELINE
- Repository: https://github.com/Vin535LFJ/Kynorbit
- Last accepted baseline: 0bbd13790b764ef83b3bb3069a1ee2198e85b55f
- CI: https://github.com/Vin535LFJ/Kynorbit/actions/runs/49485078158
- Scope: repository identity, start instructions, registries, generated dashboard, local Markdown links, Lab structure, tests and CI.
- Limit: this does not claim local workstation validation or real R-001 execution.

## P1 — Lab directory

- Status: DIRECTORY_ACCEPTED
- Directory: kynorbit-lab/
- PR that created directory: https://github.com/Vin535LFJ/Kynorbit/pull/5
- Required Lab files, Python package, environment inventory, license-gated downloader, R-001 configuration and tests are present.
- Standalone repository creation is intentionally deferred to the user; this is not blocking work inside the directory.

## P2 — R-001

- Status: REAL_DATA_ACQUISITION_PENDING
- User confirmed non-commercial experimentation on 2026-12-15.
- Acquisition runs on a GitHub Actions runner because this assistant's container cannot resolve www.eth3d.net.
- No raw data is committed to Git; workflow artifacts contain acquisition evidence only.
