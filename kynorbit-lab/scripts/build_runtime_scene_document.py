#!/usr/bin/env python3
"""Create a versioned Runtime Scene Document for an existing Scene Package.

The scale status is an explicit caller decision; it is never inferred from a
unit label. Source coordinates are normalized to the Runtime Scene +Y-up frame.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.runtime_scene import validate_runtime_scene_document  # noqa: E402

BUILDER_VERSION = "0.1.0"
SCALE_UNITS = {
    "METRIC_VERIFIED": "m",
    "ARBITRARY": "arbitrary",
    "UNKNOWN": "unknown",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _source_to_runtime_quaternion(up_axis: str) -> list[float]:
    """Return WXYZ quaternion converting the source frame to right-handed +Y-up."""
    if up_axis == "+Y":
        return [1.0, 0.0, 0.0, 0.0]
    if up_axis == "+Z":
        half = math.sqrt(0.5)
        return [half, -half, 0.0, 0.0]  # rotate -90 degrees around X: +Z -> +Y
    raise ValueError(f"unsupported source up_axis {up_axis!r}; expected +Y or +Z")


def build_runtime_scene_document(
    scene_manifest_path: Path,
    *,
    scale_status: str,
    scale_source: str,
    created_at: str | None = None,
) -> dict[str, Any]:
    scene_path = Path(scene_manifest_path).expanduser().resolve()
    raw_bytes = scene_path.read_bytes()
    scene_manifest = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(scene_manifest, dict) or scene_manifest.get("kind") != "scene":
        raise ValueError("SCENE_MANIFEST_INVALID expected kind=scene")
    if scale_status not in SCALE_UNITS:
        raise ValueError(f"SCALE_STATUS_INVALID {scale_status!r}")
    if not isinstance(scale_source, str) or not scale_source.strip() or len(scale_source) > 256:
        raise ValueError("SCALE_SOURCE_INVALID expected 1..256 characters")
    coordinate = scene_manifest.get("coordinate_system")
    if not isinstance(coordinate, dict):
        raise ValueError("SCENE_COORDINATE_SYSTEM_MISSING")
    quaternion = _source_to_runtime_quaternion(coordinate.get("up_axis"))
    assets = scene_manifest.get("assets")
    if not isinstance(assets, list) or not assets:
        raise ValueError("SCENE_ASSETS_MISSING expected a non-empty assets list")

    scene_id = scene_manifest.get("scene_id")
    if not isinstance(scene_id, str) or not scene_id:
        raise ValueError("SCENE_ID_MISSING")
    objects: list[dict[str, Any]] = []
    seen_assets: set[str] = set()
    for asset in assets:
        if not isinstance(asset, dict):
            raise ValueError("SCENE_ASSET_REF_INVALID")
        asset_id = asset.get("asset_id")
        manifest_uri = asset.get("manifest_uri")
        if not isinstance(asset_id, str) or not isinstance(manifest_uri, str):
            raise ValueError("SCENE_ASSET_REF_INVALID asset_id and manifest_uri are required")
        if asset_id in seen_assets:
            raise ValueError(f"SCENE_ASSET_ID_DUPLICATE {asset_id}")
        seen_assets.add(asset_id)
        object_hash = hashlib.sha256(f"{scene_id}:{asset_id}".encode("utf-8")).hexdigest()[:32]
        objects.append({
            "object_id": f"obj_{object_hash}",
            "name": asset_id,
            "asset_ref": {"asset_id": asset_id, "manifest_uri": manifest_uri},
            "parent_object_id": None,
            "local_transform": {
                "translation": [0.0, 0.0, 0.0],
                "rotation": quaternion,
                "scale": [1.0, 1.0, 1.0],
            },
            "visible": True,
        })

    document: dict[str, Any] = {
        "schema_version": 1,
        "kind": "runtime_scene",
        "scene_id": scene_id,
        "name": f"{scene_manifest.get('name', scene_id)} — Runtime",
        "description": "Generated from the source Scene Manifest; transforms normalize the source up-axis to the Runtime Scene +Y-up frame.",
        "source": {
            "scene_manifest_uri": "scene.json",
            "scene_manifest_sha256": hashlib.sha256(raw_bytes).hexdigest(),
            "source_scene_id": scene_id,
            "notes": "The source Scene Manifest remains immutable; this document is the versioned runtime scene graph.",
        },
        "coordinate_system": {
            "frame_id": "kynorbit_runtime_y_up",
            "handedness": "right_handed",
            "up_axis": "+Y",
            "unit": SCALE_UNITS[scale_status],
        },
        "transform_convention": {
            "vector_convention": "column_vector",
            "matrix_layout": "row_major",
            "quaternion_order": "wxyz",
            "composition_order": "TRS",
        },
        "scale_status": scale_status,
        "scale_source": scale_source.strip(),
        "version": {
            "scene_version": "v0001",
            "parent_scene_version": None,
            "created_at": created_at or _utc_now(),
            "created_by": {"name": "kynorbit-runtime-scene-builder", "version": BUILDER_VERSION},
            "change_summary": "Initial Runtime Scene generated from Scene Manifest v1.",
        },
        "objects": objects,
    }
    issues = validate_runtime_scene_document(document, scene_manifest)
    if issues:
        details = "; ".join(f"{item.code} {item.path}: {item.message}" for item in issues)
        raise ValueError(f"RUNTIME_SCENE_INVALID {details}")
    return document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Defaults to runtime-scene.json beside scene.json.")
    parser.add_argument("--scale-status", choices=sorted(SCALE_UNITS), required=True)
    parser.add_argument("--scale-source", required=True, help="Evidence for the scale decision; not inferred from unit.")
    parser.add_argument("--created-at", help="Optional fixed ISO 8601 timestamp for deterministic rebuilds.")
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
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, "output": str(output), "scene_id": document["scene_id"], "object_count": len(document["objects"]), "scale_status": document["scale_status"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
