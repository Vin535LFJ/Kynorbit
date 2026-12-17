# Kynorbit Schemas

Existing program registry schema:

- `project-registry.schema.json`

DP0 minimal manifest contracts (v1, JSON Schema Draft 2020-12; see [ADR-0012](../07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)):

- `scene-manifest.schema.json`
- `asset-manifest.schema.json`
- `run-manifest.schema.json`
- `quality-report.schema.json`

Fixtures:

- `fixtures/valid/` — valid Scene / Asset / Run / Quality examples
- `fixtures/invalid/` — invalid examples (missing fields, absolute/traversal URI, bad SHA-256, unknown representation, derived without source, failed run without failure, point-cloud F1 on mesh)
- `fixtures/golden/coordinate-conversions.golden.json` — coordinate/unit/camera pose direction/pixel-center golden values

Validation (stdlib Python, run by CI):

```bash
python -m unittest kynorbit-lab/tests/test_contracts.py -v
python kynorbit-lab/scripts/validate_scene_package.py <scene-package-root>
```
