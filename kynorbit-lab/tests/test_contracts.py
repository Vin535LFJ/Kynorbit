from __future__ import annotations

import copy
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kynorbit_lab import contracts  # noqa: E402

FIXTURES = ROOT / "schemas" / "fixtures"


class SchemaFixtureTests(unittest.TestCase):
    def test_valid_fixtures_pass(self) -> None:
        cases = [
            ("valid/scene-manifest.valid.json", "scene"),
            ("valid/asset-manifest.pointcloud.valid.json", "asset"),
            ("valid/asset-manifest.mesh.valid.json", "asset"),
            ("valid/run-manifest.valid.json", "run"),
            ("valid/quality-report.pointcloud.valid.json", "quality"),
            ("valid/quality-report.mesh.valid.json", "quality"),
        ]
        for relative, kind in cases:
            with self.subTest(fixture=relative):
                manifest = contracts.load_json(FIXTURES / relative)
                self.assertEqual(contracts.validate_manifest(manifest, kind), [])

    def test_invalid_fixtures_fail(self) -> None:
        cases = [
            ("invalid/scene-manifest.missing-coordinate-system.invalid.json", "scene", "SCHEMA_REQUIRED"),
            ("invalid/scene-manifest.absolute-uri.invalid.json", "scene", "SCHEMA_PATTERN"),
            ("invalid/scene-manifest.path-traversal.invalid.json", "scene", "SCHEMA_PATTERN"),
            ("invalid/asset-manifest.bad-sha256.invalid.json", "asset", "SCHEMA_PATTERN"),
            ("invalid/asset-manifest.unknown-representation.invalid.json", "asset", "SCHEMA_ENUM"),
            ("invalid/asset-manifest.derived-missing-source.invalid.json", "asset", "SCHEMA_REQUIRED"),
            ("invalid/run-manifest.failed-without-failure.invalid.json", "run", "SCHEMA_REQUIRED"),
            ("invalid/quality-report.pointcloud-f1-on-mesh.invalid.json", "quality", "SCHEMA_ENUM"),
        ]
        for relative, kind, expected_code in cases:
            with self.subTest(fixture=relative):
                manifest = contracts.load_json(FIXTURES / relative)
                errors = contracts.validate_manifest(manifest, kind)
                self.assertTrue(errors, f"expected invalid fixture to fail: {relative}")
                self.assertTrue(
                    any(error.startswith(expected_code) for error in errors),
                    f"{relative}: expected {expected_code}, got {errors}",
                )

    def test_unknown_schema_version_is_rejected(self) -> None:
        scene = contracts.load_json(FIXTURES / "valid/scene-manifest.valid.json")
        scene["schema_version"] = 2
        errors = contracts.validate_manifest(scene, "scene")
        self.assertTrue(any(error.startswith("SCHEMA_CONST") for error in errors))

    def test_unknown_field_is_rejected(self) -> None:
        scene = contracts.load_json(FIXTURES / "valid/scene-manifest.valid.json")
        scene["future_field"] = "not part of v1"
        errors = contracts.validate_manifest(scene, "scene")
        self.assertTrue(any(error.startswith("SCHEMA_ADDITIONAL_PROPERTY") for error in errors))


class SchemaKeywordTests(unittest.TestCase):
    """Generic Draft 2020-12 keyword coverage for the shared validator increment."""

    def test_exclusive_minimum_and_maximum_follow_draft_2020_12_numeric_semantics(self) -> None:
        schema = {
            "type": "object",
            "required": ["value"],
            "additionalProperties": False,
            "properties": {
                "value": {
                    "type": "number",
                    "exclusiveMinimum": 0,
                    "exclusiveMaximum": 1,
                }
            },
        }
        for value in (0.5, 1e-9, 0.999999):
            with self.subTest(valid=value):
                self.assertEqual(contracts.validate_schema({"value": value}, schema), [])
        for value in (0, 0.0, -1):
            with self.subTest(below_or_at_minimum=value):
                errors = contracts.validate_schema({"value": value}, schema)
                self.assertTrue(any(error.startswith("SCHEMA_EXCLUSIVE_MINIMUM") for error in errors), errors)
                self.assertFalse(any(error.startswith("SCHEMA_EXCLUSIVE_MAXIMUM") for error in errors), errors)
        for value in (1, 1.0, 2):
            with self.subTest(above_or_at_maximum=value):
                errors = contracts.validate_schema({"value": value}, schema)
                self.assertTrue(any(error.startswith("SCHEMA_EXCLUSIVE_MAXIMUM") for error in errors), errors)
                self.assertFalse(any(error.startswith("SCHEMA_EXCLUSIVE_MINIMUM") for error in errors), errors)
        for value in (True, False):
            with self.subTest(bool_value=value):
                errors = contracts.validate_schema({"value": value}, schema)
                self.assertTrue(any(error.startswith("SCHEMA_TYPE") for error in errors), errors)
                self.assertFalse(any(error.startswith("SCHEMA_EXCLUSIVE_") for error in errors), errors)
        errors = contracts.validate_schema({"value": "0.5"}, schema)
        self.assertTrue(any(error.startswith("SCHEMA_TYPE") for error in errors), errors)
        self.assertFalse(any(error.startswith("SCHEMA_EXCLUSIVE_") for error in errors), errors)

    def test_exclusive_bounds_work_for_integer_type_and_runtime_scene_is_registered(self) -> None:
        schema = {
            "type": "object",
            "properties": {"value": {"type": "integer", "exclusiveMinimum": 0, "exclusiveMaximum": 2}},
        }
        self.assertEqual(contracts.validate_schema({"value": 1}, schema), [])
        self.assertEqual(contracts.validate_schema({"value": 1.0}, schema), [])
        self.assertTrue(
            any(error.startswith("SCHEMA_EXCLUSIVE_MINIMUM") for error in contracts.validate_schema({"value": 0}, schema))
        )
        self.assertTrue(
            any(error.startswith("SCHEMA_EXCLUSIVE_MAXIMUM") for error in contracts.validate_schema({"value": 2}, schema))
        )
        self.assertEqual(contracts.SCHEMA_FILES["runtime_scene"], "runtime-scene-v0.1.schema.json")
        self.assertEqual(contracts.SCHEMA_FILES["scene"], "scene-manifest.schema.json")


class QualityBindingTests(unittest.TestCase):
    def test_pointcloud_report_and_mesh_report_are_separate(self) -> None:
        point_cloud = contracts.load_json(FIXTURES / "valid/quality-report.pointcloud.valid.json")
        mesh = contracts.load_json(FIXTURES / "valid/quality-report.mesh.valid.json")
        self.assertEqual(contracts.validate_quality_report_binding(point_cloud), [])
        self.assertEqual(contracts.validate_quality_report_binding(mesh), [])

    def test_pointcloud_f1_on_mesh_is_rejected_by_schema_and_semantics(self) -> None:
        invalid = contracts.load_json(FIXTURES / "invalid/quality-report.pointcloud-f1-on-mesh.invalid.json")
        schema_errors = contracts.validate_manifest(invalid, "quality")
        self.assertTrue(schema_errors)
        semantic_errors = contracts.validate_quality_report_binding(invalid)
        self.assertTrue(any(error.startswith("QUALITY_REPRESENTATION_MISMATCH") for error in semantic_errors))
        self.assertTrue(any(error.startswith("QUALITY_POINTCLOUD_METRIC_ON_MESH") for error in semantic_errors))

    def test_mesh_metric_on_pointcloud_report_is_rejected_semantically(self) -> None:
        report = contracts.load_json(FIXTURES / "valid/quality-report.pointcloud.valid.json")
        report["metrics"].append(
            {
                "name": "boundary_edges",
                "value": 10,
                "metric_family": "mesh_topology",
                "representation_type": "point_cloud",
            }
        )
        errors = contracts.validate_quality_report_binding(report)
        self.assertTrue(any(error.startswith("QUALITY_MESH_METRIC_ON_POINTCLOUD") for error in errors))


class CoordinateGoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.golden = contracts.load_json(FIXTURES / "golden/coordinate-conversions.golden.json")

    def test_quaternion_rotation_golden(self) -> None:
        for case in self.golden["quaternion_rotation"]:
            with self.subTest(case=case["name"]):
                matrix = contracts.quaternion_to_matrix(case["quaternion"], case["order"])
                point = case["point"]
                actual = [sum(matrix[row][col] * point[col] for col in range(3)) for row in range(3)]
                for got, expected in zip(actual, case["expected_point"]):
                    self.assertAlmostEqual(got, expected, places=9)

    def test_rigid_pose_direction_golden(self) -> None:
        case = self.golden["rigid_pose_direction"]
        matrix = contracts.rigid_matrix(case["quaternion"], case["translation"])
        self.assertEqual(contracts.flatten_matrix(matrix, "row_major"), case["T_cw_row_major"])
        self.assertEqual(contracts.flatten_matrix(matrix, "column_major"), case["T_cw_column_major"])
        camera_point = contracts.transform_point(matrix, case["point_world"])
        for got, expected in zip(camera_point, case["expected_point_camera_T_cw"]):
            self.assertAlmostEqual(got, expected, places=9)
        world_matrix = contracts.convert_pose_direction(matrix, "T_cw", "T_wc")
        self.assertEqual(contracts.flatten_matrix(world_matrix, "row_major"), case["T_wc_row_major"])
        round_trip = contracts.convert_pose_direction(world_matrix, "T_wc", "T_cw")
        for row_a, row_b in zip(round_trip, matrix):
            for got, expected in zip(row_a, row_b):
                self.assertAlmostEqual(got, expected, places=9)
        world_point = contracts.transform_point(world_matrix, camera_point)
        for got, expected in zip(world_point, case["expected_point_world_T_wc"]):
            self.assertAlmostEqual(got, expected, places=9)

    def test_matrix_layout_conversion_golden(self) -> None:
        case = self.golden["rigid_pose_direction"]
        converted = contracts.convert_matrix_layout(case["T_cw_row_major"], "row_major", "column_major")
        self.assertEqual(converted, case["T_cw_column_major"])
        self.assertEqual(
            contracts.convert_matrix_layout(converted, "column_major", "row_major"),
            case["T_cw_row_major"],
        )

    def test_unit_conversion_golden(self) -> None:
        for case in self.golden["unit_conversion"]:
            with self.subTest(from_unit=case["from"], to_unit=case["to"]):
                actual = contracts.convert_length(case["value"], case["from"], case["to"])
                self.assertTrue(math.isclose(actual, case["expected"], rel_tol=1e-12))
        with self.assertRaises(ValueError):
            contracts.convert_length(1.0, "arbitrary", "m")

    def test_pixel_center_and_projection_golden(self) -> None:
        for case in self.golden["pixel_center_conversion"]:
            actual = contracts.convert_principal_point(case["cx"], case["cy"], case["from"], case["to"])
            for got, expected in zip(actual, case["expected"]):
                self.assertAlmostEqual(got, expected, places=9)
        for case in self.golden["pinhole_projection"]:
            uv = contracts.project_pinhole(
                case["point_camera"],
                case["fx"],
                case["fy"],
                case["cx"],
                case["cy"],
                principal_point_center=case["principal_point_pixel_center"],
                target_pixel_center=case["target_pixel_center"],
            )
            for got, expected in zip(uv, case["expected_uv"]):
                self.assertAlmostEqual(got, expected, places=9)


class UriAndHashTests(unittest.TestCase):
    def test_relative_uri_resolution_accepts_nested_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "assets" / "mesh.glb"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"glb")
            self.assertEqual(contracts.resolve_asset_uri(root, "assets/mesh.glb"), target.resolve())

    def test_relative_uri_rejects_unsafe_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "assets").mkdir()
            (root / "outside.txt").write_text("secret", encoding="utf-8")
            unsafe = [
                "/etc/passwd",
                "C:/Windows/win.ini",
                "file:///etc/passwd",
                "assets\\mesh.glb",
                "../outside.txt",
                "assets/../../outside.txt",
                "assets/%2e%2e/outside.txt",
                "assets//mesh.glb",
                "",
            ]
            for uri in unsafe:
                with self.subTest(uri=uri):
                    with self.assertRaises(contracts.ContractError):
                        contracts.resolve_asset_uri(root, uri)

    def test_relative_uri_rejects_symlink_escape_when_available(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "package"
            root.mkdir()
            outside = Path(directory) / "outside.txt"
            outside.write_text("secret", encoding="utf-8")
            link = root / "leak.txt"
            try:
                link.symlink_to(outside)
            except OSError:
                self.skipTest("symlink creation is not permitted on this platform")
            with self.assertRaises(contracts.ContractError) as context:
                contracts.resolve_asset_uri(root, "leak.txt")
            self.assertEqual(context.exception.code, "URI_OUTSIDE_ROOT")

    def test_artifact_hash_and_size_verification(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = b"kynorbit fixture payload"
            (root / "data.bin").write_bytes(payload)
            ref = {
                "uri": "data.bin",
                "bytes": len(payload),
                "sha256": contracts.sha256_file(root / "data.bin"),
            }
            self.assertEqual(contracts.verify_artifact(root, ref), [])

            wrong_hash = dict(ref, sha256="0" * 64)
            errors = contracts.verify_artifact(root, wrong_hash)
            self.assertTrue(any(error.startswith("ASSET_HASH_MISMATCH") for error in errors))

            wrong_size = dict(ref, bytes=len(payload) + 1)
            errors = contracts.verify_artifact(root, wrong_size)
            self.assertTrue(any(error.startswith("ASSET_SIZE_MISMATCH") for error in errors))

            missing = dict(ref, uri="missing.bin")
            errors = contracts.verify_artifact(root, missing)
            self.assertTrue(any(error.startswith("ASSET_FILE_MISSING") for error in errors))


class ScenePackageTests(unittest.TestCase):
    def _build_package(self, root: Path) -> dict:
        (root / "assets").mkdir(parents=True)
        (root / "reports").mkdir(parents=True)
        ply_bytes = b"ply\nformat ascii 1.0\nend_header\n"
        glb_bytes = b"glTF" + b"\x02\x00\x00\x00" + b"\x00" * 12
        source_ply_bytes = b"ply\nformat ascii 1.0\n# source\nend_header\n"
        (root / "assets" / "fixture-point-cloud.ply").write_bytes(ply_bytes)
        (root / "assets" / "fixture-source-mesh.ply").write_bytes(source_ply_bytes)
        (root / "assets" / "fixture-mesh.glb").write_bytes(glb_bytes)
        (root / "logs").mkdir()
        (root / "logs" / "run.log").write_text("ok\n", encoding="utf-8")

        coordinate_system = {
            "frame_id": "eth3d_delivery_area_world",
            "handedness": "right_handed",
            "up_axis": "+Y",
            "unit": "m",
        }
        scene = contracts.load_json(FIXTURES / "valid/scene-manifest.valid.json")
        (root / "scene.json").write_text(json.dumps(scene, indent=2), encoding="utf-8")

        point_cloud = contracts.load_json(FIXTURES / "valid/asset-manifest.pointcloud.valid.json")
        point_cloud["bytes"] = len(ply_bytes)
        point_cloud["sha256"] = contracts.sha256_file(root / "assets" / "fixture-point-cloud.ply")
        (root / "assets" / "point-cloud.asset.json").write_text(json.dumps(point_cloud, indent=2), encoding="utf-8")

        mesh = contracts.load_json(FIXTURES / "valid/asset-manifest.mesh.valid.json")
        mesh["bytes"] = len(glb_bytes)
        mesh["sha256"] = contracts.sha256_file(root / "assets" / "fixture-mesh.glb")
        mesh["derived_from"]["source_sha256"] = contracts.sha256_file(root / "assets" / "fixture-source-mesh.ply")
        (root / "assets" / "mesh.asset.json").write_text(json.dumps(mesh, indent=2), encoding="utf-8")

        point_report = contracts.load_json(FIXTURES / "valid/quality-report.pointcloud.valid.json")
        (root / "reports" / "quality-point-cloud.json").write_text(
            json.dumps(point_report, indent=2), encoding="utf-8"
        )
        mesh_report = contracts.load_json(FIXTURES / "valid/quality-report.mesh.valid.json")
        (root / "reports" / "quality-mesh.json").write_text(
            json.dumps(mesh_report, indent=2), encoding="utf-8"
        )
        return {"coordinate_system": coordinate_system}

    def test_valid_synthetic_package_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._build_package(root)
            result = contracts.validate_scene_package(root)
            self.assertTrue(result["ok"], result["errors"])
            self.assertEqual(len(result["assets"]), 2)
            self.assertEqual(len(result["quality_reports"]), 2)

    def test_package_detects_corrupted_asset_hash(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._build_package(root)
            (root / "assets" / "fixture-point-cloud.ply").write_bytes(b"corrupted")
            result = contracts.validate_scene_package(root)
            self.assertFalse(result["ok"])
            self.assertTrue(any(error.startswith("ASSET_HASH_MISMATCH") for error in result["errors"]))

    def test_package_detects_missing_asset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._build_package(root)
            (root / "assets" / "fixture-mesh.glb").unlink()
            result = contracts.validate_scene_package(root)
            self.assertFalse(result["ok"])
            self.assertTrue(any(error.startswith("ASSET_FILE_MISSING") for error in result["errors"]))

    def test_package_detects_quality_report_subject_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._build_package(root)
            report_path = root / "reports" / "quality-point-cloud.json"
            report = json.loads(report_path.read_text(encoding="utf-8"))
            report["subject_asset_id"] = "fixture-mesh"
            report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
            result = contracts.validate_scene_package(root)
            self.assertFalse(result["ok"])
            self.assertTrue(
                any(error.startswith("QUALITY_SUBJECT_REPRESENTATION_MISMATCH") for error in result["errors"])
            )


if __name__ == "__main__":
    unittest.main()
