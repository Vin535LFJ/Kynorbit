#!/usr/bin/env python3
"""Create a derived preview GLB from a PLY triangle mesh.

Requires Open3D + NumPy (run in the WSL ``kynorbit-preview`` environment or any
environment with those packages). The GLB writer itself is pure Python and
produces a minimal glTF 2.0 binary with POSITION, optional NORMAL/COLOR_0 and
UNSIGNED_INT indices. Source files are never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import time
from pathlib import Path

import numpy as np


def _pad4(data: bytes, pad_byte: bytes = b"\x00") -> bytes:
    remainder = len(data) % 4
    if remainder == 0:
        return data
    return data + pad_byte * (4 - remainder)


def write_glb(
    positions: np.ndarray,
    normals: np.ndarray,
    colors: np.ndarray | None,
    indices: np.ndarray,
    *,
    name: str,
    generator: str,
) -> bytes:
    positions = np.ascontiguousarray(positions, dtype=np.float32).reshape(-1, 3)
    normals = np.ascontiguousarray(normals, dtype=np.float32).reshape(-1, 3)
    indices = np.ascontiguousarray(indices, dtype=np.uint32).reshape(-1)
    if colors is not None:
        colors = np.ascontiguousarray(colors, dtype=np.float32).reshape(-1, 3)
        if colors.max(initial=0.0) > 1.0:
            colors = colors / 255.0
        colors = np.clip(colors, 0.0, 1.0)

    chunks: list[bytes] = []
    buffer_views: list[dict] = []
    accessors: list[dict] = []
    offset = 0

    def add_view(data: bytes, target: int) -> int:
        nonlocal offset
        padded = _pad4(data)
        view_index = len(buffer_views)
        buffer_views.append(
            {
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": len(data),
                "target": target,
            }
        )
        chunks.append(padded)
        offset += len(padded)
        return view_index

    position_view = add_view(positions.tobytes(order="C"), 34962)
    accessors.append(
        {
            "bufferView": position_view,
            "componentType": 5126,
            "count": int(positions.shape[0]),
            "type": "VEC3",
            "min": [float(value) for value in positions.min(axis=0)],
            "max": [float(value) for value in positions.max(axis=0)],
        }
    )
    attributes = {"POSITION": 0}

    if normals.shape[0] == positions.shape[0]:
        normal_view = add_view(normals.tobytes(order="C"), 34962)
        accessors.append(
            {
                "bufferView": normal_view,
                "componentType": 5126,
                "count": int(normals.shape[0]),
                "type": "VEC3",
            }
        )
        attributes["NORMAL"] = len(accessors) - 1

    if colors is not None and colors.shape[0] == positions.shape[0]:
        color_view = add_view(colors.tobytes(order="C"), 34962)
        accessors.append(
            {
                "bufferView": color_view,
                "componentType": 5126,
                "count": int(colors.shape[0]),
                "type": "VEC3",
            }
        )
        attributes["COLOR_0"] = len(accessors) - 1

    index_view = add_view(indices.tobytes(order="C"), 34963)
    accessors.append(
        {
            "bufferView": index_view,
            "componentType": 5125,
            "count": int(indices.shape[0]),
            "type": "SCALAR",
        }
    )

    gltf = {
        "asset": {"version": "2.0", "generator": generator},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": name}],
        "meshes": [
            {
                "name": name,
                "primitives": [
                    {
                        "attributes": attributes,
                        "indices": len(accessors) - 1,
                        "mode": 4,
                    }
                ],
            }
        ],
        "buffers": [{"byteLength": offset}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }
    json_bytes = _pad4(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
    bin_bytes = b"".join(chunks)
    total_length = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
    return b"".join(
        [
            struct.pack("<4sII", b"glTF", 2, total_length),
            struct.pack("<I4s", len(json_bytes), b"JSON"),
            json_bytes,
            struct.pack("<I4s", len(bin_bytes), b"BIN\x00"),
            bin_bytes,
        ]
    )


def convert(source: Path, output: Path, target_triangles: int, name: str, generator: str) -> dict:
    import open3d as o3d  # imported lazily so the module can be inspected without Open3D

    started = time.time()
    mesh = o3d.io.read_triangle_mesh(str(source))
    if mesh.is_empty():
        raise RuntimeError(f"Open3D could not read a triangle mesh from {source}")
    source_vertices = len(mesh.vertices)
    source_triangles = len(mesh.triangles)
    if source_triangles > target_triangles:
        mesh = mesh.simplify_quadric_decimation(target_number_of_triangles=target_triangles)
        mesh.remove_unreferenced_vertices()
    if not mesh.has_vertex_normals():
        mesh.compute_vertex_normals()

    positions = np.asarray(mesh.vertices, dtype=np.float32)
    triangles = np.asarray(mesh.triangles, dtype=np.uint32).reshape(-1, 3)
    normals = np.asarray(mesh.vertex_normals, dtype=np.float32)
    colors = np.asarray(mesh.vertex_colors, dtype=np.float32) if mesh.has_vertex_colors() else None
    glb = write_glb(positions, normals, colors, triangles, name=name, generator=generator)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(glb)
    digest = hashlib.sha256(glb).hexdigest()
    return {
        "source_path": str(source),
        "source_bytes": source.stat().st_size,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_vertices": source_vertices,
        "source_triangles": source_triangles,
        "output_path": str(output),
        "output_bytes": len(glb),
        "output_sha256": digest,
        "output_vertices": int(positions.shape[0]),
        "output_triangles": int(triangles.shape[0]),
        "target_triangles": target_triangles,
        "has_colors": colors is not None,
        "open3d_version": o3d.__version__,
        "generator": generator,
        "seconds": round(time.time() - started, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--target-triangles", type=int, default=120000)
    parser.add_argument("--name", default="preview-mesh")
    parser.add_argument("--generator", default="Kynorbit preview GLB writer 0.1")
    parser.add_argument("--stats-json", type=Path)
    args = parser.parse_args()
    stats = convert(args.source, args.output, args.target_triangles, args.name, args.generator)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.stats_json:
        args.stats_json.parent.mkdir(parents=True, exist_ok=True)
        args.stats_json.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
