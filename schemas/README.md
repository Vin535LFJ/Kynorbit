# Kynorbit Schemas

Existing program registry schema:

- `project-registry.schema.json`
- `goal-baseline.schema.json` — G01–G12 status, maturity, dependency graph, overall phases, first-phase Backlog, workspace model and benchmark references; paired with [goal-baseline.json](../00-program/goal-baseline.json) and validated by `scripts/validate_goal_baseline.py`
- `evaluation-protocol.schema.json` — machine-readable representation-aware evaluation protocol; paired with [evaluation-protocol-v1.0.json](../06-quality/evaluation-protocol-v1.0.json)

DP0 minimal manifest contracts (v1, JSON Schema Draft 2020-12; see [ADR-0012](../07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)):

- `scene-manifest.schema.json`
- `asset-manifest.schema.json`
- `run-manifest.schema.json`
- `quality-report.schema.json`

Fixtures:

- `fixtures/valid/` — valid Scene / Asset / Run / Quality examples
- `fixtures/invalid/` — invalid examples (missing fields, absolute/traversal URI, bad SHA-256, unknown representation, derived without source, failed run without failure, point-cloud F1 on mesh)
- `fixtures/golden/coordinate-conversions.golden.json` — coordinate/unit/camera pose direction/pixel-center golden values

Runtime v0.1 production contract (RT-004 merged to `master`; ADR-0015 ACCEPTED). The same schema file is promoted in place; do not maintain a duplicate schema copy. Production registration and Python/TypeScript validators are present on `master` and covered by CI:

- `runtime-scene-v0.1.schema.json` — canonical Runtime Scene Document v0.1 schema (`kind = "runtime_scene"`, `schema_version = 1`; `$id` is stable and independent of the product version)
- `types/runtime-scene-v0.1.d.ts` — schema-aligned TypeScript declaration reference
- `fixtures/valid/runtime-scene.v0.1.valid.json` / `runtime-scene.v0.1.minimal.valid.json`
- `fixtures/invalid/runtime-scene.v0.1.*.invalid.json` — 21 negative fixtures (IDs, graph cycles, asset refs, transforms, schema version, runtime-state field, zero scene version `v0000`, invalid calendar timestamp value, etc.)
- `fixtures/golden/runtime-transform.golden.json` — Runtime TRS / hierarchy / inverse / world-delta / quaternion golden cases

Production contract regression tests (stdlib; they validate the document contract, not Viewer runtime functionality):

```bash
python -m unittest discover -s kynorbit-lab/tests -p 'test_runtime_scene_contract.py' -v
python kynorbit-lab/scripts/check_runtime_scene_parity.py
```

Validation (stdlib Python, run by CI):

```bash
python -m unittest discover -s kynorbit-lab/tests -p 'test_contracts.py' -v
python kynorbit-lab/scripts/validate_scene_package.py <scene-package-root>
```
