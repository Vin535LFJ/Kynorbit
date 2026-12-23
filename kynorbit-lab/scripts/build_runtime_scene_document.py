#!/usr/bin/env python3
"""Create runtime-scene.json for an existing Scene Package.

Prefer an explicit `runtime_scene` block in the Scene Package Spec; the
Scene Package Builder then generates and validates the document in the same
build. This CLI remains available for packages built from legacy specs.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.runtime_scene import build_runtime_scene_document  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Defaults to runtime-scene.json beside scene.json.")
    parser.add_argument("--scale-status", choices=("METRIC_VERIFIED", "ARBITRARY", "UNKNOWN"), required=True)
    parser.add_argument("--scale-source", required=True, help="Evidence for the scale decision; not inferred from unit.")
    parser.add_argument("--created-at", help="Optional fixed ISO 8601 timestamp for reproducible rebuilds.")
    args = parser.parse_args()
    output = args.output or args.scene_manifest.resolve().parent / "runtime-scene.json"
    try:
        document = build_runtime_scene_document(
            args.scene_manifest,
            scale_status=args.scale_status,
            scale_source=args.scale_source,
            created_at=args.created_at,
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, "output": str(output), "scene_id": document["scene_id"], "object_count": len(document["objects"]), "scale_status": document["scale_status"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
