# Kynorbit Viewer — Technical Readiness v0.1

Minimal TypeScript + Three.js WebGL2 technical validation for DP0 / G3 readiness. It is **not** a complete G3 product Viewer and does not claim visual acceptance.

## Scope

- Load a v1 Scene Manifest and its relative Asset Manifest / Quality Report URIs.
- Render a PLY point cloud (`representation_type = point_cloud`, `native_format = ply`).
- Render a GLB mesh (`representation_type = mesh`, `native_format = glb`).
- Orbit / zoom / pan (Three.js `OrbitControls`), fit view and reset camera.
- Optional Reference Grid (`Reference grid` checkbox in the top bar): hidden by default so it never obscures reconstruction assets. When enabled it shows a 1 m-cell grid at the lowest scene bound, sized to the scene footprint. It is display-only and **not a Scene Asset**: it is not listed in Layers and is excluded from `visibleObjectCount`, Runtime Scene object count and quality statistics.
- Display-only world-axis orientation gizmo with X/Y/Z labels that rotates with the camera. A filled endpoint points toward the camera, a solid hollow ring is in-plane (screen plane), and a dashed hollow ring points away. It reports the active Scene or Runtime coordinate frame and is excluded from Scene Assets, Layers and all object/quality counts.
- Per-layer display controls for renderable point clouds and GLB meshes: opacity (0–100%), display-color override and Reset display. These controls change only in-memory materials, preserve each material's Viewer-loaded baseline by default, and Reset restores the Viewer's initial loaded appearance. They never change the Scene Package, Runtime Scene, transforms or asset hashes.
- Show scene metadata, asset metadata (representation, manifest version, URI, bytes, SHA-256, coordinate/unit, rights, provenance), asset load progress, and separate point-cloud vs mesh quality reports.
- Show clear errors for missing files, size/hash mismatch, invalid manifests, unsupported representations and unsafe relative URIs.

Out of scope: persistent object/material editing, saving display overrides, undo/redo, physics, Gaussian/NeRF renderers, full UI, auth, cloud APIs, databases, microservices.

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
node scripts/browser-check.mjs --real-package D:/KynorbitScenes/vs001-delivery-area-runtime --scale-status METRIC_VERIFIED --out-dir evidence/vs001-runtime-scene
node scripts/review-packet.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime --out-dir evidence/vs001-runtime-scene/review-packet
python kynorbit-lab/scripts/audit_ply_glb_consistency.py --package-root D:/KynorbitScenes/vs001-delivery-area-runtime --out evidence/vs001-runtime-scene/review-packet/ply-glb-consistency-audit.json
```

- `scripts/review-packet.mjs` captures the read-only VS2-04 multi-view review packet (overview, point-cloud-only, GLB-only and both-layer views, Reference Grid off/on comparison pairs at identical cameras, plus coordinate/scale and quality panels) into `<out-dir>`. The Viewer exposes read-only camera presets via `window.__KYNORBIT_VIEW__.setView(name)` (`iso`, `front`, `back`, `left`, `right`, `top`, `bottom`) and `window.__KYNORBIT_VIEW__.setGrid(enabled)` for reproducible captures; this does not change data, transforms or editing capabilities. The script asserts the grid is off by default, that enabling it does not change `visibleObjectCount`, Runtime Scene object count, quality report count or layer cards, and that quality report tables fit inside their card (no clipped Family column). Passing `--candidate` additionally captures a both-layer `back` view (to show the dashed `away` axis marker) and a tall `08-candidate-layers.png` panel with both layer-control cards visible.
- `scripts/browser-check.mjs` verifies the Reference Grid defaults (off, not a Scene Asset, excluded from object/quality counts) on both the synthetic fixture and `--real-package`.
- The same browser check verifies camera-coupled XYZ projection, per-layer opacity/color/reset controls, simultaneous styling of both renderable layers with independent reset, changed rendered-pixel hashes, unchanged Runtime Scene/object/quality counts, and Reset restoration to the Viewer's initial loaded appearance. `--dist-dir <dir>` can point the test server at an isolated build directory.
- `kynorbit-lab/scripts/audit_ply_glb_consistency.py` is a read-only stdlib-only audit of the fused PLY, source Poisson PLY and derived preview GLB: bounding boxes, centers and axis extents in source and Runtime frames, Runtime transform / rotation / scale checks, GLB node transforms, quantiles and voxel coverage. It never modifies transforms or scale.
- `--real-package` requires the package's `runtime-scene.json` to load and validate (use `--allow-legacy-real` only for old packages that intentionally fall back to Scene Manifest v1; the expected optional-file 404 is recorded separately from unexpected console errors).
- `--scale-status <STATUS>` asserts the real package's Runtime Scene `scale_status` (for example `METRIC_VERIFIED`); without it the status is recorded but not asserted.
- Each valid-package run asserts the Runtime Scene object list and metadata panel, toggles a renderable layer to check visibility state, and records cold load, FPS, JS heap memory, package size and per-asset sizes.
- Error fixtures cover missing asset, asset hash mismatch, unsupported scene schema, Runtime Scene source-manifest hash mismatch and invalid Runtime Scene schema.
- The full summary is written to `<out-dir>/summary.json`.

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

## Runtime Scene v0.1

If a package contains `runtime-scene.json`, the Viewer validates it against the shared production schema and the exact SHA-256 of `scene.json`, then instantiates its object hierarchy, transforms, and visibility. Packages without this file remain readable in legacy Scene Manifest v1 mode. Unsupported asset representations remain visible in the scene graph as non-rendered nodes; they are not silently converted.

Preferred path: add an explicit `runtime_scene` block to the Scene Package Spec. The Scene Package Builder then writes and validates `runtime-scene.json` in the same package build. For legacy packages without that block, the one-off CLI remains available (the scale decision must be explicit):

```bash
python kynorbit-lab/scripts/build_runtime_scene_document.py \\
  --scene-manifest <package-root>/scene.json \\
  --scale-status METRIC_VERIFIED \\
  --scale-source "<independent metric reference and alignment evidence>"
```

Use `ARBITRARY` or `UNKNOWN` unless independent metric-scale evidence supports `METRIC_VERIFIED`. The generated file is `runtime-scene.json` beside `scene.json`.
