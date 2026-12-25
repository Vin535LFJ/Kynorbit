#!/usr/bin/env python3
"""Generate small synthetic scene packages used by viewer unit/browser tests.

Pure standard library; outputs are committed under viewer/fixtures/.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
COORD = {
    "frame_id": "synthetic_fixture_frame",
    "handedness": "right_handed",
    "up_axis": "+Y",
    "unit": "m",
}
CONVENTIONS = {
    "transform_layout": "row_major",
    "pose_direction": "T_cw",
    "quaternion_order": "wxyz",
    "pixel_center": "half_integer",
}
RIGHTS = {"status": "RESEARCH_ONLY", "license": "CC BY-NC-SA 4.0", "notes": "Synthetic fixture only."}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def make_ply(path: Path) -> None:
    points = []
    for i in range(16):
        for j in range(16):
            u = (i / 15.0) * 2 - 1
            v = (j / 15.0) * 2 - 1
            x = u * 1.2
            y = 0.35 * math.sin(u * 3.0) * math.cos(v * 2.0) + 0.2
            z = v * 0.9
            r = int((u + 1) * 127.5)
            g = int((v + 1) * 127.5)
            b = 180
            points.append((x, y, z, r, g, b))
    header = (
        "ply\nformat binary_little_endian 1.0\n"
        f"element vertex {len(points)}\n"
        "property float x\nproperty float y\nproperty float z\n"
        "property uchar red\nproperty uchar green\nproperty uchar blue\n"
        "end_header\n"
    ).encode("ascii")
    payload = bytearray(header)
    for x, y, z, r, g, b in points:
        payload += struct.pack("<fffBBB", x, y, z, r, g, b)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(payload))


def make_glb(path: Path) -> None:
    # Simple tetrahedron with vertex colors.
    vertices = [
        (0.0, 1.0, 0.0),
        (-0.8, -0.6, 0.8),
        (0.8, -0.6, 0.8),
        (0.0, -0.6, -1.0),
    ]
    colors = [(0.9, 0.3, 0.2), (0.2, 0.8, 0.3), (0.2, 0.4, 0.9), (0.9, 0.8, 0.2)]
    indices = [0, 1, 2, 0, 2, 3, 0, 3, 1, 1, 3, 2]
    pos = b"".join(struct.pack("<fff", *v) for v in vertices)
    col = b"".join(struct.pack("<fff", *c) for c in colors)
    idx = b"".join(struct.pack("<I", i) for i in indices)
    while len(pos) % 4:
        pos += b"\x00"
    while len(col) % 4:
        col += b"\x00"
    while len(idx) % 4:
        idx += b"\x00"
    pos_off, col_off, idx_off = 0, len(pos), len(pos) + len(col)
    bin_blob = pos + col + idx
    gltf = {
        "asset": {"version": "2.0", "generator": "Kynorbit synthetic fixture generator"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "synthetic-tetra"}],
        "meshes": [
            {
                "name": "synthetic-tetra",
                "primitives": [
                    {
                        "attributes": {"POSITION": 0, "COLOR_0": 1},
                        "indices": 2,
                        "mode": 4,
                    }
                ],
            }
        ],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos), "target": 34962},
            {"buffer": 0, "byteOffset": col_off, "byteLength": len(col), "target": 34962},
            {"buffer": 0, "byteOffset": idx_off, "byteLength": len(idx), "target": 34963},
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": len(vertices),
                "type": "VEC3",
                "min": [-0.8, -0.6, -1.0],
                "max": [0.8, 1.0, 0.8],
            },
            {"bufferView": 1, "componentType": 5126, "count": len(colors), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(indices), "type": "SCALAR"},
        ],
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    glb = (
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(json_bytes), b"JSON")
        + json_bytes
        + struct.pack("<I4s", len(bin_blob), b"BIN\x00")
        + bin_blob
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(glb)


def runtime_scene_document(scene_sha256: str) -> dict:
    """Valid synthetic Runtime Scene v0.1 bound to the exact synthetic scene.json bytes."""
    return {
        "schema_version": 1,
        "kind": "runtime_scene",
        "scene_id": "synthetic-viewer-fixture",
        "name": "Synthetic Viewer Fixture — Runtime Scene v0001",
        "description": "Production Runtime Scene valid fixture. It references the committed synthetic viewer package without duplicating its asset registry.",
        "source": {
            "scene_manifest_uri": "scene.json",
            "scene_manifest_sha256": scene_sha256,
            "source_scene_id": "synthetic-viewer-fixture",
            "notes": "Source package: viewer/fixtures/synthetic-package/.",
        },
        "coordinate_system": {
            "frame_id": "synthetic_fixture_frame",
            "handedness": "right_handed",
            "up_axis": "+Y",
            "unit": "unknown",
        },
        "transform_convention": {
            "vector_convention": "column_vector",
            "matrix_layout": "row_major",
            "quaternion_order": "wxyz",
            "composition_order": "TRS",
        },
        "scale_status": "UNKNOWN",
        "scale_source": "Synthetic fixture; metric scale is not an independent measurement.",
        "version": {
            "scene_version": "v0001",
            "parent_scene_version": None,
            "created_at": "2026-12-21T12:00:00Z",
            "created_by": {"name": "kynorbit-runtime-design", "version": "0.1.0-proposal"},
            "change_summary": "Initial runtime scene imported from Scene Manifest v1.",
        },
        "objects": [
            {
                "object_id": "obj_c10d4a73d63cee8ee40d3e94c6353e89",
                "name": "Synthetic mesh A",
                "asset_ref": {"asset_id": "synthetic-mesh", "manifest_uri": "assets/synthetic-mesh.asset.json"},
                "parent_object_id": None,
                "local_transform": {
                    "translation": [0, 0, 0],
                    "rotation": [1, 0, 0, 0],
                    "scale": [1, 1, 1],
                },
                "visible": True,
                "components": [
                    {
                        "component_type": "kynorbit.metadata.tags",
                        "version": 1,
                        "data": {"tags": ["fixture", "parent"]},
                    }
                ],
            },
            {
                "object_id": "obj_411f6751dde24b9fd3098ef00116ad91",
                "name": "Synthetic mesh B (child instance)",
                "asset_ref": {"asset_id": "synthetic-mesh", "manifest_uri": "assets/synthetic-mesh.asset.json"},
                "parent_object_id": "obj_c10d4a73d63cee8ee40d3e94c6353e89",
                "local_transform": {
                    "translation": [2, 0, 0],
                    "rotation": [0.7071067811865476, 0, 0.7071067811865476, 0],
                    "scale": [1, 1, 1],
                },
                "visible": True,
            },
            {
                "object_id": "obj_0bceef067048ad751744d16845c33c17",
                "name": "Synthetic point cloud",
                "asset_ref": {"asset_id": "synthetic-point-cloud", "manifest_uri": "assets/synthetic-point-cloud.asset.json"},
                "parent_object_id": None,
                "local_transform": {
                    "translation": [-2, 0, 0],
                    "rotation": [1, 0, 0, 0],
                    "scale": [1, 1, 1],
                },
                "visible": True,
                "renderer_hint": "point_cloud_read_only",
            },
        ],
        "extensions": {
            "org.kynorbit.test": {
                "version": 1,
                "data": {"note": "Preserved unknown extension fixture."},
            }
        },
    }


def build_package(root: Path, *, include_runtime_scene: bool = True) -> None:
    if root.exists():
        shutil.rmtree(root)
    (root / "assets").mkdir(parents=True)
    (root / "reports").mkdir(parents=True)
    make_ply(root / "assets" / "synthetic-point-cloud.ply")
    make_glb(root / "assets" / "synthetic-mesh.glb")

    ply_sha = sha256(root / "assets" / "synthetic-point-cloud.ply")
    glb_sha = sha256(root / "assets" / "synthetic-mesh.glb")
    ply_bytes = (root / "assets" / "synthetic-point-cloud.ply").stat().st_size
    glb_bytes = (root / "assets" / "synthetic-mesh.glb").stat().st_size

    write_json(
        root / "assets" / "synthetic-point-cloud.asset.json",
        {
            "schema_version": 1,
            "kind": "asset",
            "asset_id": "synthetic-point-cloud",
            "name": "Synthetic fixture point cloud",
            "representation_type": "point_cloud",
            "native_format": "ply",
            "uri": "assets/synthetic-point-cloud.ply",
            "bytes": ply_bytes,
            "sha256": ply_sha,
            "coordinate_system": COORD,
            "rights": RIGHTS,
            "provenance": {
                "source_dataset_id": "SYNTHETIC-FIXTURE",
                "source_run_id": "synthetic-fixture-run",
                "pipeline": "fixture.point-cloud",
                "tool": "build_fixtures.py",
                "tool_version": "0.1.0",
            },
        },
    )
    write_json(
        root / "assets" / "synthetic-mesh.asset.json",
        {
            "schema_version": 1,
            "kind": "asset",
            "asset_id": "synthetic-mesh",
            "name": "Synthetic fixture tetrahedron mesh",
            "representation_type": "mesh",
            "native_format": "glb",
            "uri": "assets/synthetic-mesh.glb",
            "bytes": glb_bytes,
            "sha256": glb_sha,
            "coordinate_system": COORD,
            "rights": RIGHTS,
            "provenance": {
                "source_dataset_id": "SYNTHETIC-FIXTURE",
                "source_run_id": "synthetic-fixture-run",
                "pipeline": "fixture.mesh",
                "tool": "build_fixtures.py",
                "tool_version": "0.1.0",
            },
        },
    )
    write_json(
        root / "reports" / "quality-point-cloud.json",
        {
            "schema_version": 1,
            "kind": "quality",
            "report_id": "synthetic-point-cloud-report",
            "subject_asset_id": "synthetic-point-cloud",
            "evaluated_representation": "point_cloud",
            "evaluation_method": {"name": "synthetic-fixture", "version": "0.1.0"},
            "reference": {"type": "diagnostic_only", "description": "Synthetic fixture values."},
            "metrics": [
                {
                    "name": "f1",
                    "value": 0.5,
                    "metric_family": "point_cloud_geometry",
                    "representation_type": "point_cloud",
                    "unit": "ratio",
                    "tolerance": {"value": 0.05, "unit": "m"},
                    "higher_is_better": True,
                }
            ],
            "known_limitations": ["Synthetic fixture only; not a real measurement."],
            "automated_visual_review": "NOT_RUN",
            "human_acceptance": "PENDING",
        },
    )
    write_json(
        root / "reports" / "quality-mesh.json",
        {
            "schema_version": 1,
            "kind": "quality",
            "report_id": "synthetic-mesh-report",
            "subject_asset_id": "synthetic-mesh",
            "evaluated_representation": "mesh",
            "evaluation_method": {"name": "synthetic-fixture", "version": "0.1.0"},
            "reference": {"type": "diagnostic_only", "description": "Synthetic fixture values."},
            "metrics": [
                {
                    "name": "is_watertight",
                    "value": True,
                    "metric_family": "mesh_topology",
                    "representation_type": "mesh",
                },
                {
                    "name": "triangles",
                    "value": 4,
                    "metric_family": "mesh_topology",
                    "representation_type": "mesh",
                    "unit": "count",
                },
            ],
            "known_limitations": ["Synthetic fixture only; point-cloud F1 does not apply to mesh."],
            "automated_visual_review": "NOT_RUN",
            "human_acceptance": "PENDING",
        },
    )
    write_json(
        root / "scene.json",
        {
            "schema_version": 1,
            "kind": "scene",
            "scene_id": "synthetic-viewer-fixture",
            "name": "Synthetic Viewer Fixture",
            "description": "Small synthetic package for automated viewer tests; not real experiment data.",
            "coordinate_system": COORD,
            "conventions": CONVENTIONS,
            "assets": [
                {"asset_id": "synthetic-point-cloud", "manifest_uri": "assets/synthetic-point-cloud.asset.json"},
                {"asset_id": "synthetic-mesh", "manifest_uri": "assets/synthetic-mesh.asset.json"},
            ],
            "quality_report_uris": ["reports/quality-point-cloud.json", "reports/quality-mesh.json"],
            "source": {
                "dataset_id": "SYNTHETIC-FIXTURE",
                "rights": RIGHTS,
                "source_run_id": "synthetic-fixture-run",
            },
        },
    )
    if include_runtime_scene:
        write_json(root / "runtime-scene.json", runtime_scene_document(sha256(root / "scene.json")))


def build_error_packages(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    base = root / "_base"
    build_package(base, include_runtime_scene=False)

    # Missing binary file.
    missing = root / "missing-asset"
    shutil.copytree(base, missing)
    (missing / "assets" / "synthetic-point-cloud.ply").unlink()

    # Hash mismatch.
    mismatch = root / "hash-mismatch"
    shutil.copytree(base, mismatch)
    asset_path = mismatch / "assets" / "synthetic-point-cloud.asset.json"
    asset = json.loads(asset_path.read_text(encoding="utf-8"))
    asset["sha256"] = "0" * 64
    asset_path.write_text(json.dumps(asset, indent=2) + "\n", encoding="utf-8")

    # Invalid manifest (unsupported schema version).
    invalid = root / "invalid-manifest"
    shutil.copytree(base, invalid)
    scene_path = invalid / "scene.json"
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    scene["schema_version"] = 2
    scene_path.write_text(json.dumps(scene, indent=2) + "\n", encoding="utf-8")

    # Runtime Scene source-manifest hash mismatch (valid schema, wrong scene.json hash).
    runtime_mismatch = root / "runtime-source-mismatch"
    shutil.copytree(base, runtime_mismatch)
    runtime_document = runtime_scene_document(sha256(runtime_mismatch / "scene.json"))
    runtime_document["source"]["scene_manifest_sha256"] = "0" * 64
    write_json(runtime_mismatch / "runtime-scene.json", runtime_document)

    # Runtime Scene schema invalid (required scale_status field is missing).
    runtime_invalid = root / "runtime-invalid-schema"
    shutil.copytree(base, runtime_invalid)
    runtime_document = runtime_scene_document(sha256(runtime_invalid / "scene.json"))
    del runtime_document["scale_status"]
    write_json(runtime_invalid / "runtime-scene.json", runtime_document)

    shutil.rmtree(base)


def main() -> None:
    build_package(HERE / "synthetic-package")
    build_error_packages(HERE / "error-packages")
    print("generated synthetic viewer fixtures")


if __name__ == "__main__":
    main()
