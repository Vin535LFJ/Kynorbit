# Kynorbit Viewer — Technical Readiness v0.1

Minimal TypeScript + Three.js WebGL2 technical validation for DP0 / G3 readiness. It is **not** a complete G3 product Viewer and does not claim visual acceptance.

## Scope

- Load a v1 Scene Manifest and its relative Asset Manifest / Quality Report URIs.
- Render a PLY point cloud (`representation_type = point_cloud`, `native_format = ply`).
- Render a GLB mesh (`representation_type = mesh`, `native_format = glb`).
- Orbit / zoom / pan (Three.js `OrbitControls`), fit view and reset camera.
- Show scene metadata, asset metadata (representation, manifest version, URI, bytes, SHA-256, coordinate/unit, rights, provenance), asset load progress, and separate point-cloud vs mesh quality reports.
- Show clear errors for missing files, size/hash mismatch, invalid manifests, unsupported representations and unsafe relative URIs.

Out of scope: object/material editing, undo/redo, physics, Gaussian/NeRF renderers, full UI, auth, cloud APIs, databases, microservices.

## Commands

```bash
cd viewer
npm ci
npm test                 # Vitest unit tests (manifest validation, URI safety, PLY parser)
npm run test:server      # Node built-in test runner for local server security
npm run build            # tsc --noEmit && vite build
node server/serve.mjs --package-root <scene-package-dir> --dist-dir dist --port 4173
```

Then open `http://127.0.0.1:4173/?package=/package/`.

Synthetic fixture package (committed for automated tests):

```bash
python fixtures/build_fixtures.py
node server/serve.mjs --package-root fixtures/synthetic-package --dist-dir dist --port 4173
```

Browser automation (uses local Chrome/Edge via `playwright-core`, no browser download):

```bash
node scripts/browser-check.mjs --out-dir evidence
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/r001-delivery-area-independent-2400 --out-dir evidence
```

## Local asset access boundary

`server/serve.mjs` is a minimal stdlib-only HTTP server:

- serves only the built viewer `dist/` and **one configured package root** at `/package/`;
- allows only `GET` / `HEAD`;
- decodes the URL path once and rejects NUL, backslashes, `.` / `..` segments, percent-encoded traversal, absolute paths and symlink escapes via `realpath`;
- returns explicit JSON errors (`ASSET_FILE_MISSING`, `URI_TRAVERSAL`, `URI_OUTSIDE_ROOT`, ...);
- sends `X-Content-Type-Options: nosniff` and `Cache-Control: no-store`; no directory listing.

The client independently validates relative URIs with a conservative grammar and verifies each asset's byte size and SHA-256 before rendering. No cloud API, auth, database or microservice is involved.

## Evidence

`evidence/` contains actual browser-run screenshots and state JSON from the local readiness run (synthetic fixture + real R-001 Independent SfM-Dense 2400 px package). Synthetic fixture passing is **not** real asset acceptance; the real package screenshot is technical validation only, not user visual acceptance (which remains `PENDING`).
