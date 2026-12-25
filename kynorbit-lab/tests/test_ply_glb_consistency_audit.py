"""Tests for the read-only PLY / GLB geometric consistency audit."""
from __future__ import annotations

import hashlib
import json
import math
import struct
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import audit_ply_glb_consistency as audit  # noqa: E402

MINUS_90_X_WXYZ = [math.sqrt(0.5), -math.sqrt(0.5), 0.0, 0.0]


def write_ply(path: Path, vertices, faces=None) -> None:
    header = [
        "ply",
        "format binary_little_endian 1.0",
        f"element vertex {len(vertices)}",
        "property float x",
        "property float y",
        "property float z",
        "property float nx",
        "property float ny",
        "property float nz",
        "property uchar red",
        "property uchar green",
        "property uchar blue",
    ]
    if faces:
        header += [f"element face {len(faces)}", "property list uchar int vertex_indices"]
    header.append("end_header")
    with open(path, "wb") as handle:
        handle.write(("\n".join(header) + "\n").encode("ascii"))
        for x, y, z in vertices:
            handle.write(struct.pack("<ffffffBBB", x, y, z, 0.0, 0.0, 1.0, 255, 255, 255))
        for face in faces or []:
            handle.write(struct.pack("<B3i", 3, *face))


def pad4(data: bytes, pad: bytes = b"\x00") -> bytes:
    return data + pad * ((4 - len(data) % 4) % 4)


def write_glb(path: Path, positions, indices) -> None:
    position_bytes = pad4(b"".join(struct.pack("<fff", *p) for p in positions))
    index_bytes = pad4(b"".join(struct.pack("<I", i) for i in indices))
    minimum = [min(p[i] for p in positions) for i in range(3)]
    maximum = [max(p[i] for p in positions) for i in range(3)]
    gltf = {
        "asset": {"version": "2.0", "generator": "audit-test"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "preview"}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "mode": 4}]}],
        "buffers": [{"byteLength": len(position_bytes) + len(index_bytes)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(position_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": len(position_bytes), "byteLength": len(index_bytes), "target": 34963},
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": len(positions),
                "type": "VEC3",
                "min": minimum,
                "max": maximum,
            },
            {"bufferView": 1, "componentType": 5125, "count": len(indices), "type": "SCALAR"},
        ],
    }
    json_bytes = pad4(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
    bin_bytes = position_bytes + index_bytes
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
    path.write_bytes(
        b"".join(
            [
                struct.pack("<4sII", b"glTF", 2, total),
                struct.pack("<I4s", len(json_bytes), b"JSON"),
                json_bytes,
                struct.pack("<I4s", len(bin_bytes), b"BIN\x00"),
                bin_bytes,
            ]
        )
    )


class MathTests(unittest.TestCase):
    def test_minus_90_about_x_maps_source_z_to_runtime_y(self) -> None:
        matrix = audit.quaternion_to_matrix(MINUS_90_X_WXYZ)
        self.assertEqual([0.0, 1.0, 0.0], [round(v, 9) for v in audit.mat_vec(matrix, [0.0, 0.0, 1.0])])
        self.assertEqual([0.0, 0.0, -1.0], [round(v, 9) for v in audit.mat_vec(matrix, [0.0, 1.0, 0.0])])
        self.assertEqual([1.0, 0.0, 0.0], [round(v, 9) for v in audit.mat_vec(matrix, [1.0, 0.0, 0.0])])
        self.assertAlmostEqual(1.0, audit.determinant3(matrix), places=9)
        identity = audit.mat_mul(audit.transpose(matrix), matrix)
        for row in range(3):
            for col in range(3):
                self.assertAlmostEqual(1.0 if row == col else 0.0, identity[row][col], places=9)

    def test_transform_point_applies_scale_then_rotation_then_translation(self) -> None:
        transform = audit.make_transform([1.0, 2.0, 3.0], MINUS_90_X_WXYZ, [2.0, 2.0, 2.0])
        # (1, 2, 3) * 2 = (2, 4, 6) -> rotate (x, z, -y) = (2, 6, -4) -> + T = (3, 8, -1)
        result = audit.transform_point((1.0, 2.0, 3.0), transform)
        self.assertEqual((3.0, 8.0, -1.0), tuple(round(v, 9) for v in result))

    def test_axis_vector(self) -> None:
        self.assertEqual([0.0, 1.0, 0.0], audit.axis_vector("+Y"))
        self.assertEqual([0.0, 0.0, -1.0], audit.axis_vector("-Z"))


class BoundsAndCoverageTests(unittest.TestCase):
    def test_bounds_of_and_compare_bounds(self) -> None:
        reference = audit.bounds_of([(0, 0, 0), (2, 4, 6)])
        candidate = audit.bounds_of([(1, 0, 0), (3, 4, 6)])
        self.assertEqual([1.0, 2.0, 3.0], reference["center"])
        self.assertEqual([2.0, 4.0, 6.0], reference["size"])
        comparison = audit.compare_bounds(reference, candidate)
        self.assertEqual([1.0, 0.0, 0.0], comparison["min_delta"])
        self.assertEqual([1.0, 0.0, 0.0], comparison["max_delta"])
        self.assertEqual(1.0, comparison["center_delta"][0])
        self.assertEqual(0.0, comparison["max_abs_size_delta"])
        self.assertAlmostEqual(24.0 / 72.0, comparison["aabb_iou"], places=6)

    def test_voxel_coverage(self) -> None:
        glb = [(0.1, 0.1, 0.1), (1.1, 0.1, 0.1)]
        fused = [(0.2, 0.2, 0.2), (0.3, 0.2, 0.2), (1.2, 0.1, 0.1), (9.0, 9.0, 9.0)]
        result = audit.voxel_coverage(iter(fused), glb, 1.0)
        self.assertEqual(4, result["fused_points"])
        self.assertEqual(3, result["fused_points_in_glb_occupied_voxels"])
        self.assertAlmostEqual(0.75, result["fraction_fused_points_in_glb_occupied_voxels"])
        self.assertEqual(2, result["glb_occupied_voxels"])
        self.assertEqual(2, result["shared_occupied_voxels"])
        self.assertEqual(1.0, result["fraction_glb_voxels_inside_fused_voxels"])

    def test_distribution_stats_reports_outliers_and_quantiles(self) -> None:
        points = [(float(i), 0.0, 0.0) for i in range(100)] + [(-100.0, 0.0, 0.0)]
        reference = {"min": [0.0, -1.0, -1.0], "max": [99.0, 1.0, 1.0], "center": [49.5, 0.0, 0.0], "size": [99.0, 2.0, 2.0]}
        stats = audit.distribution_stats(lambda: iter(points), reference, bin_width=0.5)
        self.assertEqual(101, stats["total_points"])
        self.assertEqual(100, stats["points_inside_reference_aabb"])
        self.assertEqual(1, stats["points_outside_reference_aabb"])
        self.assertEqual([-100.0, 0.0, 0.0], stats["outside_points_bounds"]["min"])
        self.assertAlmostEqual(49.25, stats["quantiles"]["x"]["0.5"], delta=0.5)
        self.assertAlmostEqual(4.25, stats["quantiles"]["x"]["0.05"], delta=0.5)


class BinaryReaderTests(unittest.TestCase):
    def test_iter_ply_xyz_and_glb_positions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ply_path = root / "mesh.ply"
            glb_path = root / "mesh.glb"
            write_ply(ply_path, [(1.0, 2.0, 3.0), (-1.0, 0.5, 4.0)], faces=[(0, 1, 0)])
            write_glb(glb_path, [(1.0, 2.0, 3.0), (-1.0, 0.5, 4.0), (0.0, 0.0, 0.0)], [0, 1, 2])
            self.assertEqual([(1.0, 2.0, 3.0), (-1.0, 0.5, 4.0)], list(audit.iter_ply_xyz(ply_path)))
            glb = audit.read_glb_positions(glb_path)
            self.assertEqual(3, glb["vertex_count"])
            self.assertEqual(1, glb["triangle_count"])
            self.assertEqual([], glb["node_transforms"])
            self.assertEqual("audit-test", glb["generator"])


class EndToEndAuditTests(unittest.TestCase):
    def _build_package(self, root: Path) -> Path:
        package = root / "pkg"
        assets = package / "assets"
        assets.mkdir(parents=True)
        box = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 1.0, 0.0),
               (0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (0.0, 1.0, 1.0), (1.0, 1.0, 1.0)]
        fused = box * 25 + [(10.0, 0.0, 0.0), (-10.0, 0.0, 0.0)]
        poisson = box
        write_ply(assets / "fused.ply", fused)
        write_ply(assets / "poisson.ply", poisson, faces=[(0, 1, 2), (1, 3, 2)])
        write_glb(assets / "preview.glb", box, [0, 1, 2, 1, 3, 2, 4, 5, 6, 5, 7, 6])

        def sha(path: Path) -> str:
            return hashlib.sha256(path.read_bytes()).hexdigest()

        coordinate_system = {"frame_id": "src", "handedness": "right_handed", "up_axis": "+Z", "unit": "m"}
        manifests = {
            "fused": {
                "schema_version": 1, "kind": "asset", "asset_id": "fused",
                "representation_type": "point_cloud", "native_format": "ply",
                "uri": "assets/fused.ply", "bytes": (assets / "fused.ply").stat().st_size,
                "sha256": sha(assets / "fused.ply"), "coordinate_system": coordinate_system,
            },
            "poisson": {
                "schema_version": 1, "kind": "asset", "asset_id": "poisson",
                "representation_type": "mesh", "native_format": "ply",
                "uri": "assets/poisson.ply", "bytes": (assets / "poisson.ply").stat().st_size,
                "sha256": sha(assets / "poisson.ply"), "coordinate_system": coordinate_system,
            },
            "preview": {
                "schema_version": 1, "kind": "asset", "asset_id": "preview",
                "representation_type": "mesh", "native_format": "glb",
                "uri": "assets/preview.glb", "bytes": (assets / "preview.glb").stat().st_size,
                "sha256": sha(assets / "preview.glb"), "coordinate_system": coordinate_system,
                "is_derived": True,
                "derived_from": {"source_uri": "assets/poisson.ply", "source_sha256": sha(assets / "poisson.ply")},
            },
        }
        for name, manifest in manifests.items():
            (assets / f"{name}.asset.json").write_text(json.dumps(manifest), encoding="utf-8")
        scene = {
            "schema_version": 1, "kind": "scene", "scene_id": "test-scene", "name": "test",
            "coordinate_system": coordinate_system,
            "assets": [{"asset_id": name, "manifest_uri": f"assets/{name}.asset.json"} for name in manifests],
        }
        scene_path = package / "scene.json"
        scene_path.write_text(json.dumps(scene), encoding="utf-8")
        runtime = {
            "schema_version": 1, "kind": "runtime_scene", "scene_id": "test-scene",
            "source": {"scene_manifest_uri": "scene.json", "scene_manifest_sha256": sha(scene_path)},
            "coordinate_system": {"frame_id": "rt", "handedness": "right_handed", "up_axis": "+Y", "unit": "m"},
            "scale_status": "METRIC_VERIFIED", "scale_source": "test",
            "transform_convention": {"quaternion_order": "wxyz", "composition_order": "TRS"},
            "objects": [
                {
                    "object_id": f"obj_{name}", "name": name,
                    "asset_ref": {"asset_id": name, "manifest_uri": f"assets/{name}.asset.json"},
                    "parent_object_id": None,
                    "local_transform": {"translation": [0.0, 0.0, 0.0], "rotation": MINUS_90_X_WXYZ, "scale": [1.0, 1.0, 1.0]},
                    "visible": True,
                }
                for name in manifests
            ],
        }
        (package / "runtime-scene.json").write_text(json.dumps(runtime), encoding="utf-8")
        return package

    def test_build_audit_on_synthetic_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            package = self._build_package(Path(directory))
            before = {path.name: path.read_bytes() for path in package.rglob("*") if path.is_file()}
            result = audit.build_audit(package)
            after = {path.name: path.read_bytes() for path in package.rglob("*") if path.is_file()}
        self.assertEqual(before, after, "audit must be read-only")
        self.assertTrue(result["read_only"])
        self.assertFalse(result["transforms_modified"])
        self.assertTrue(all(result["hash_binding"].values()), result["hash_binding"])
        self.assertTrue(result["conclusion"]["runtime_transform_consistent"])
        self.assertTrue(result["conclusion"]["glb_preview_preserves_main_body"])
        self.assertFalse(result["conclusion"]["glb_preview_generation_lost_main_body"])
        self.assertTrue(result["conclusion"]["actual_reconstruction_limitation"])
        runtime_fused = result["bounds"]["runtime_frame"]["fused_ply"]
        source_fused = result["bounds"]["source_frame"]["fused_ply"]
        # Runtime Y extent equals source Z extent (up-axis mapping +Z -> +Y).
        self.assertAlmostEqual(source_fused["size"][2], runtime_fused["size"][1], places=5)
        self.assertEqual(3, result["runtime_transform_audit"]["object_count"])
        self.assertEqual(1, result["runtime_transform_audit"]["unique_transform_count"])
        self.assertEqual(2, result["fused_ply_distribution_runtime"]["points_outside_reference_aabb"])


if __name__ == "__main__":
    unittest.main()
