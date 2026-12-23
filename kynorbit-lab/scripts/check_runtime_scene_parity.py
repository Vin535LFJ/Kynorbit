"""Compare Python and TypeScript production validators on the same checked-in fixtures."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.runtime_scene import validate_runtime_scene_document  # noqa: E402

FIXTURES = ROOT / "schemas" / "fixtures"
SOURCE_MANIFEST = json.loads(
    (ROOT / "viewer" / "fixtures" / "synthetic-package" / "scene.json").read_text(encoding="utf-8")
)


def main() -> int:
    script = ROOT / "viewer" / "scripts" / "runtime-scene-parity.mjs"
    completed = subprocess.run(
        ["node", str(script)],
        cwd=ROOT / "viewer",
        check=True,
        capture_output=True,
        text=True,
    )
    typescript_results = {item["fixture"]: item["diagnostics"] for item in json.loads(completed.stdout)}
    python_results = {}
    for kind in ("valid", "invalid"):
        for path in sorted((FIXTURES / kind).glob("runtime-scene.v0.1.*.json")):
            issues = validate_runtime_scene_document(json.loads(path.read_text(encoding="utf-8")), SOURCE_MANIFEST)
            diagnostics = sorted(
                ({"code": issue.code, "path": issue.path} for issue in issues),
                key=lambda item: (item["code"], item["path"]),
            )
            python_results[path.name] = diagnostics

    # Adversarial probes cover source-manifest registry behavior and numeric tolerance
    # boundaries that cannot be expressed by a Runtime Scene document fixture alone.
    base_document = json.loads((FIXTURES / "valid" / "runtime-scene.v0.1.valid.json").read_text(encoding="utf-8"))
    duplicate_manifest = copy.deepcopy(SOURCE_MANIFEST)
    asset_id = base_document["objects"][0]["asset_ref"]["asset_id"]
    duplicate_manifest["assets"].append({"asset_id": asset_id, "manifest_uri": "assets/replacement.asset.json"})
    probe_cases = {
        "@duplicate-source-asset-id": (base_document, duplicate_manifest),
    }
    malformed_document = copy.deepcopy(base_document)
    asset_uri = malformed_document["objects"][0]["asset_ref"]["manifest_uri"]
    del malformed_document["objects"][0]["asset_ref"]["asset_id"]
    malformed_manifest = copy.deepcopy(SOURCE_MANIFEST)
    malformed_manifest["assets"] = [{"manifest_uri": asset_uri}]
    probe_cases["@missing-source-asset-id"] = (malformed_document, malformed_manifest)
    for label, delta in (("@quaternion-inside-tolerance", 0.5e-6), ("@quaternion-outside-tolerance", 1.5e-6)):
        probe_document = copy.deepcopy(base_document)
        probe_document["objects"][0]["local_transform"]["rotation"] = [1.0 + delta, 0.0, 0.0, 0.0]
        probe_cases[label] = (probe_document, SOURCE_MANIFEST)
    trailing_newline_document = copy.deepcopy(base_document)
    trailing_newline_document["scene_id"] += "\\n"
    probe_cases["@scene-id-trailing-line-feed"] = (trailing_newline_document, SOURCE_MANIFEST)
    for label, (document, manifest) in probe_cases.items():
        issues = validate_runtime_scene_document(document, manifest)
        python_results[label] = sorted(
            ({"code": issue.code, "path": issue.path} for issue in issues),
            key=lambda item: (item["code"], item["path"]),
        )

    if python_results.keys() != typescript_results.keys():
        missing_ts = sorted(python_results.keys() - typescript_results.keys())
        missing_py = sorted(typescript_results.keys() - python_results.keys())
        raise SystemExit(f"fixture set mismatch: missing TypeScript={missing_ts}; missing Python={missing_py}")

    mismatches = []
    for fixture in sorted(python_results):
        if python_results[fixture] != typescript_results[fixture]:
            mismatches.append(
                {
                    "fixture": fixture,
                    "python": python_results[fixture],
                    "typescript": typescript_results[fixture],
                }
            )
    if mismatches:
        raise SystemExit("Python/TypeScript Runtime Scene validator parity failed:\\n" + json.dumps(mismatches, indent=2))
    print(f"Runtime Scene Python/TypeScript parity: PASS ({len(python_results) - len(probe_cases)} fixtures + {len(probe_cases)} adversarial probes; codes and JSON paths match)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
