"""Production Runtime Scene Document contract and regression tests."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kynorbit_lab import contracts
from kynorbit_lab.runtime_scene import migrate_runtime_scene_document, validate_runtime_scene_document

FIXTURES = ROOT / "schemas" / "fixtures"
SOURCE_MANIFEST = json.loads(
    (ROOT / "viewer" / "fixtures" / "synthetic-package" / "scene.json").read_text(encoding="utf-8")
)


def read_fixture(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class RuntimeSceneProductionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.valid_dir = FIXTURES / "valid"
        cls.invalid_dir = FIXTURES / "invalid"

    def valid_document(self) -> dict:
        return read_fixture(self.valid_dir / "runtime-scene.v0.1.valid.json")

    def test_runtime_scene_is_registered_without_changing_v1_schema_paths(self) -> None:
        self.assertEqual(contracts.SCHEMA_FILES["runtime_scene"], "runtime-scene-v0.1.schema.json")
        self.assertEqual(contracts.SCHEMA_FILES["scene"], "scene-manifest.schema.json")
        self.assertEqual(contracts.SCHEMA_FILES["asset"], "asset-manifest.schema.json")
        self.assertEqual(contracts.SCHEMA_FILES["run"], "run-manifest.schema.json")
        self.assertEqual(contracts.SCHEMA_FILES["quality"], "quality-report.schema.json")

    def test_all_shared_runtime_valid_fixtures_pass_production_validator(self) -> None:
        paths = sorted(self.valid_dir.glob("runtime-scene.v0.1*.valid.json"))
        self.assertGreaterEqual(len(paths), 2)
        for path in paths:
            with self.subTest(fixture=path.name):
                issues = validate_runtime_scene_document(read_fixture(path), SOURCE_MANIFEST)
                self.assertEqual([], [issue.to_dict() for issue in issues])

    def test_all_shared_runtime_invalid_fixtures_are_rejected(self) -> None:
        paths = sorted(self.invalid_dir.glob("runtime-scene.v0.1.*.invalid.json"))
        self.assertGreaterEqual(len(paths), 21)
        for path in paths:
            with self.subTest(fixture=path.name):
                issues = validate_runtime_scene_document(read_fixture(path), SOURCE_MANIFEST)
                self.assertTrue(issues, f"{path.name} unexpectedly passed production validation")

    def test_schema_pattern_end_anchor_rejects_a_trailing_line_feed(self) -> None:
        self.assertTrue(contracts.validate_schema("valid-id\\n", {"type": "string", "pattern": "^[A-Za-z0-9._-]+$"}))
        doc = self.valid_document()
        doc["scene_id"] += "\\n"
        self.assertIn("SCHEMA_PATTERN", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_boolean_schema_version_is_not_integer_one(self) -> None:
        doc = read_fixture(self.invalid_dir / "runtime-scene.v0.1.boolean-schema-version.invalid.json")
        issues = validate_runtime_scene_document(doc, SOURCE_MANIFEST)
        self.assertIn("SCHEMA_CONST", {issue.code for issue in issues})

    def test_scene_manifest_v1_is_unchanged_and_rejects_runtime_scene_document(self) -> None:
        scene = SOURCE_MANIFEST
        self.assertEqual([], contracts.validate_manifest(scene, "scene"))
        runtime_doc = self.valid_document()
        errors = contracts.validate_manifest(runtime_doc, "scene")
        self.assertTrue(errors)
        self.assertTrue(any(error.startswith(("SCHEMA_CONST", "SCHEMA_ADDITIONAL_PROPERTY")) for error in errors))

    def test_asset_run_and_quality_v1_valid_fixtures_still_pass(self) -> None:
        for kind, filename in (
            ("asset", "asset-manifest.mesh.valid.json"),
            ("run", "run-manifest.valid.json"),
            ("quality", "quality-report.mesh.valid.json"),
        ):
            with self.subTest(kind=kind):
                doc = read_fixture(self.valid_dir / filename)
                self.assertEqual([], contracts.validate_manifest(doc, kind))

    def test_scene_versions_reject_zero_and_accept_positive_versions(self) -> None:
        for field in ("scene_version", "parent_scene_version"):
            doc = self.valid_document()
            doc["version"][field] = "v0000"
            codes = {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
            self.assertIn("RT_SCENE_VERSION_ZERO", codes)
        for version in ("v0001", "v0002", "v10000"):
            doc = self.valid_document()
            doc["version"]["scene_version"] = version
            doc["version"]["parent_scene_version"] = None
            self.assertEqual([], validate_runtime_scene_document(doc, SOURCE_MANIFEST))

    def test_scene_version_validation_handles_more_than_python_int_digit_limit(self) -> None:
        doc = self.valid_document()
        doc["version"]["scene_version"] = "v" + "1" * 5000
        doc["version"]["parent_scene_version"] = None
        self.assertNotIn("RT_SCENE_VERSION_ZERO", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})
        doc["version"]["scene_version"] = "v" + "0" * 5000
        self.assertIn("RT_SCENE_VERSION_ZERO", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_timestamp_parser_checks_calendar_clock_and_timezone(self) -> None:
        valid = (
            "2026-12-21T12:00:00Z",
            "2026-12-21T20:00:00+08:00",
            "2026-12-21T07:00:00-05:30",
            "2026-12-21T12:00:00.123456Z",
            "2024-02-29T23:59:59+14:00",
        )
        invalid = (
            "2026-99-99T12:00:00Z",
            "2026-13-01T12:00:00Z",
            "2026-02-30T12:00:00Z",
            "2025-02-29T12:00:00Z",
            "2026-12-21T24:00:00Z",
            "2026-12-21T25:00:00Z",
            "2026-12-21T12:60:00Z",
            "2026-12-21T12:00:60Z",
            "2026-12-21T12:00:00+14:01",
            "2026-12-21T12:00:00+15:00",
            "2026-12-21T12:00:00+08:60",
        )
        for value in valid:
            with self.subTest(valid=value):
                doc = self.valid_document()
                doc["version"]["created_at"] = value
                self.assertNotIn("RT_TIMESTAMP_INVALID", {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})
        for value in invalid:
            with self.subTest(invalid=value):
                doc = self.valid_document()
                doc["version"]["created_at"] = value
                self.assertIn("RT_TIMESTAMP_INVALID", {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_scale_status_and_unit_are_a_consistent_pair(self) -> None:
        cases = (
            ("METRIC_VERIFIED", "m", True),
            ("ARBITRARY", "arbitrary", True),
            ("UNKNOWN", "unknown", True),
            ("UNKNOWN", "m", False),
            ("ARBITRARY", "m", False),
            ("METRIC_VERIFIED", "arbitrary", False),
        )
        for status, unit, accepted in cases:
            with self.subTest(status=status, unit=unit):
                doc = self.valid_document()
                doc["scale_status"] = status
                doc["coordinate_system"]["unit"] = unit
                codes = {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
                self.assertEqual("RT_SCALE_STATUS_UNIT_CONFLICT" not in codes, accepted)

    def test_prototype_named_scale_status_does_not_create_semantic_conflict(self) -> None:
        doc = self.valid_document()
        doc["scale_status"] = "toString"
        doc["coordinate_system"]["unit"] = "m"
        codes = {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
        self.assertNotIn("RT_SCALE_STATUS_UNIT_CONFLICT", codes)

    def test_asset_reference_must_resolve_against_source_manifest(self) -> None:
        doc = self.valid_document()
        doc["objects"][0]["asset_ref"]["asset_id"] = "not-registered"
        codes = {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
        self.assertIn("RT_ASSET_REF_UNKNOWN", codes)

    def test_duplicate_source_asset_ids_are_rejected_once(self) -> None:
        doc = self.valid_document()
        source_manifest = copy.deepcopy(SOURCE_MANIFEST)
        asset_id = doc["objects"][0]["asset_ref"]["asset_id"]
        source_manifest["assets"].append({
            "asset_id": asset_id,
            "manifest_uri": "assets/replacement.asset.json",
        })
        doc["objects"].append(copy.deepcopy(doc["objects"][0]))
        issues = validate_runtime_scene_document(doc, source_manifest)
        codes = {issue.code for issue in issues}
        self.assertIn("RT_SOURCE_ASSET_ID_DUPLICATE", codes)
        self.assertEqual(1, sum(issue.code == "RT_SOURCE_ASSET_ID_DUPLICATE" for issue in issues))
        self.assertIn("RT_ASSET_REF_MANIFEST_MISMATCH", codes)

    def test_source_assets_without_string_ids_do_not_match_missing_asset_refs(self) -> None:
        doc = self.valid_document()
        del doc["objects"][0]["asset_ref"]["asset_id"]
        source_manifest = copy.deepcopy(SOURCE_MANIFEST)
        source_manifest["assets"] = [{"manifest_uri": doc["objects"][0]["asset_ref"]["manifest_uri"]}]
        codes = {issue.code for issue in validate_runtime_scene_document(doc, source_manifest)}
        self.assertIn("RT_ASSET_REF_UNKNOWN", codes)

    def test_transform_rejects_non_unit_quaternion_and_non_finite_values(self) -> None:
        doc = self.valid_document()
        doc["objects"][0]["local_transform"]["rotation"] = [2.0, 0.0, 0.0, 0.0]
        self.assertIn("RT_QUATERNION_NOT_UNIT", {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})
        doc = self.valid_document()
        doc["objects"][0]["local_transform"]["translation"][0] = float("inf")
        codes = {i.code for i in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
        self.assertTrue({"RT_TRANSFORM_NON_FINITE", "SCHEMA_TYPE"} & codes)

    def test_quaternion_unit_tolerance_boundary(self) -> None:
        for delta, invalid in ((0.5e-6, False), (1.5e-6, True)):
            with self.subTest(delta=delta):
                doc = self.valid_document()
                doc["objects"][0]["local_transform"]["rotation"] = [1.0 + delta, 0.0, 0.0, 0.0]
                codes = {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
                self.assertEqual("RT_QUATERNION_NOT_UNIT" in codes, invalid)

    def test_missing_required_parent_id_does_not_emit_dangling_parent(self) -> None:
        doc = self.valid_document()
        del doc["objects"][0]["parent_object_id"]
        codes = {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)}
        self.assertIn("SCHEMA_REQUIRED", codes)
        self.assertNotIn("RT_PARENT_DANGLING", codes)

    def test_deep_parent_chain_is_validated_without_recursion(self) -> None:
        doc = self.valid_document()
        template = doc["objects"][0]
        objects = []
        for index in range(2500):
            item = copy.deepcopy(template)
            item["object_id"] = f"obj_{index:032x}"
            item["parent_object_id"] = None if index == 0 else f"obj_{index - 1:032x}"
            objects.append(item)
        doc["objects"] = objects
        self.assertEqual([], validate_runtime_scene_document(doc, SOURCE_MANIFEST))
        objects[0]["parent_object_id"] = f"obj_{len(objects) - 1:032x}"
        self.assertIn("RT_GRAPH_CYCLE", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_schema_string_limits_count_unicode_code_points(self) -> None:
        doc = self.valid_document()
        doc["name"] = "😀" * 200
        doc["objects"][0]["name"] = "😀" * 200
        self.assertEqual([], validate_runtime_scene_document(doc, SOURCE_MANIFEST))
        doc["name"] = "😀" * 257
        self.assertIn("SCHEMA_MAX_LENGTH", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_oversized_json_integer_is_rejected_without_overflow(self) -> None:
        errors = contracts.validate_schema(10 ** 309, {"type": "integer"})
        self.assertTrue(any(error.startswith("SCHEMA_TYPE") for error in errors))
        doc = self.valid_document()
        doc["objects"][0]["components"] = [
            {"component_type": "test.large_integer", "version": 10 ** 309, "data": {}}
        ]
        self.assertIn("SCHEMA_TYPE", {issue.code for issue in validate_runtime_scene_document(doc, SOURCE_MANIFEST)})

    def test_oversized_transform_scale_returns_validation_issue(self) -> None:
        doc = self.valid_document()
        doc["objects"][0]["local_transform"]["scale"] = [10 ** 309, 1, 1]
        issues = validate_runtime_scene_document(doc, SOURCE_MANIFEST)
        self.assertTrue(issues)
        self.assertIn("SCHEMA_TYPE", {issue.code for issue in issues})

    def test_migration_rejects_boolean_schema_and_argument_versions(self) -> None:
        doc = self.valid_document()
        doc["schema_version"] = True
        with self.assertRaises(contracts.ContractError) as caught:
            migrate_runtime_scene_document(doc, 1, 1)
        self.assertEqual("RT_MIGRATION_SOURCE_INVALID", caught.exception.code)
        doc["schema_version"] = 1
        with self.assertRaises(contracts.ContractError) as caught:
            migrate_runtime_scene_document(doc, True, 1)
        self.assertEqual("RT_MIGRATION_UNSUPPORTED", caught.exception.code)

    def test_migration_extension_point_fails_closed(self) -> None:
        doc = self.valid_document()
        self.assertIs(migrate_runtime_scene_document(doc, 1, 1), doc)
        with self.assertRaises(contracts.ContractError) as caught:
            migrate_runtime_scene_document(doc, 0, 1)
        self.assertEqual("RT_MIGRATION_UNSUPPORTED", caught.exception.code)


if __name__ == "__main__":
    unittest.main()
