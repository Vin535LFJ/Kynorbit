"""Design-stage tests for the PROPOSED Runtime Scene Document v0.1 (RT-002).

These tests validate the schema proposal, its valid/invalid fixtures and the
transform golden cases. They do NOT exercise runtime loading, editing or
persistence: ADR-0015 is accepted (2026-12-21), but production schema
registration, validators and runtime behavior belong to RT-004 and later.
Standard library only, so CI can run them without extra dependencies.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kynorbit_lab import contracts  # noqa: E402

FIXTURES = ROOT / "schemas" / "fixtures"
SCHEMA_PATH = ROOT / "schemas" / "runtime-scene-v0.1.schema.json"
GOLDEN_PATH = FIXTURES / "golden" / "runtime-transform.golden.json"
SOURCE_PACKAGE = ROOT / "viewer" / "fixtures" / "synthetic-package"
SOURCE_MANIFEST = SOURCE_PACKAGE / "scene.json"

OBJECT_ID_PATTERN = re.compile(r"^obj_[0-9a-f]{32}$")
QUATERNION_UNIT_TOLERANCE = 1e-6


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def derive_import_object_id(scene_id: str, asset_id: str, instance_index: int) -> str:
    key = f"kynorbit.object.v1\n{scene_id}\n{asset_id}\n{instance_index}"
    return "obj_" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:32]


def validate_runtime_scene_semantics(doc: dict, source_scene_manifest: dict | None = None) -> list[str]:
    """Reference semantics for the design proposal (not a production validator)."""
    errors: list[str] = []
    source = doc.get("source", {})
    if source.get("source_scene_id") and source.get("source_scene_id") != doc.get("scene_id"):
        errors.append("RT_SOURCE_SCENE_ID_MISMATCH $.source.source_scene_id")

    coordinate_system = doc.get("coordinate_system", {})
    unit = coordinate_system.get("unit")
    scale_status = doc.get("scale_status")
    if unit == "arbitrary" and scale_status == "METRIC_VERIFIED":
        errors.append("RT_SCALE_STATUS_UNIT_CONFLICT $.scale_status: arbitrary unit cannot claim METRIC_VERIFIED")
    if unit in {"m", "cm", "mm"} and scale_status == "ARBITRARY":
        errors.append("RT_SCALE_STATUS_UNIT_CONFLICT $.scale_status: metric unit cannot be declared ARBITRARY")

    version = doc.get("version", {})
    if version.get("parent_scene_version") == version.get("scene_version"):
        errors.append("RT_VERSION_SELF_PARENT $.version.parent_scene_version")

    assets = {}
    if source_scene_manifest is not None:
        assets = {item.get("asset_id"): item for item in source_scene_manifest.get("assets", [])}

    objects = doc.get("objects", [])
    ids: dict[str, int] = {}
    for index, obj in enumerate(objects):
        path = f"$.objects[{index}]"
        object_id = obj.get("object_id")
        if object_id in ids:
            errors.append(f"RT_OBJECT_ID_DUPLICATE {path}.object_id: duplicates $.objects[{ids[object_id]}]")
        else:
            ids[object_id] = index

        component_types = [component.get("component_type") for component in obj.get("components", [])]
        if len(component_types) != len(set(component_types)):
            errors.append(f"RT_COMPONENT_DUPLICATE_TYPE {path}.components")

        transform = obj.get("local_transform", {})
        for field in ("translation", "rotation", "scale"):
            for item_index, value in enumerate(transform.get(field, [])):
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                    errors.append(f"RT_TRANSFORM_NON_FINITE {path}.local_transform.{field}[{item_index}]")
        rotation = transform.get("rotation", [])
        if len(rotation) == 4 and all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in rotation):
            norm = math.sqrt(sum(value * value for value in rotation))
            if norm == 0.0 or abs(norm - 1.0) > QUATERNION_UNIT_TOLERANCE:
                errors.append(f"RT_QUATERNION_NOT_UNIT {path}.local_transform.rotation: norm={norm:.9f}")
        for item_index, value in enumerate(transform.get("scale", [])):
            if isinstance(value, (int, float)) and not isinstance(value, bool) and value <= 0:
                errors.append(f"RT_SCALE_NON_POSITIVE {path}.local_transform.scale[{item_index}]")

        if source_scene_manifest is not None:
            asset_ref = obj.get("asset_ref", {})
            asset_id = asset_ref.get("asset_id")
            if asset_id not in assets:
                errors.append(f"RT_ASSET_REF_UNKNOWN {path}.asset_ref.asset_id: {asset_id!r} not in source scene manifest")
            elif assets[asset_id].get("manifest_uri") != asset_ref.get("manifest_uri"):
                errors.append(f"RT_ASSET_REF_MANIFEST_MISMATCH {path}.asset_ref.manifest_uri")

    for index, obj in enumerate(objects):
        path = f"$.objects[{index}]"
        object_id = obj.get("object_id")
        parent_id = obj.get("parent_object_id")
        if parent_id is None:
            continue
        if parent_id == object_id:
            errors.append(f"RT_PARENT_SELF {path}.parent_object_id")
        elif parent_id not in ids:
            errors.append(f"RT_PARENT_DANGLING {path}.parent_object_id: {parent_id!r} not found")

    state: dict[str, int] = {}
    cycle_reported = False

    def visit(object_id: str) -> None:
        nonlocal cycle_reported
        if cycle_reported or object_id not in ids:
            return
        if state.get(object_id) == 1:
            errors.append(f"RT_GRAPH_CYCLE $.objects[{ids[object_id]}].parent_object_id")
            cycle_reported = True
            return
        if state.get(object_id) == 2:
            return
        state[object_id] = 1
        parent_id = objects[ids[object_id]].get("parent_object_id")
        if parent_id != object_id:
            visit(parent_id)
        state[object_id] = 2

    for object_id in ids:
        visit(object_id)
    return errors


def quaternion_multiply_wxyz(a: list[float], b: list[float]) -> list[float]:
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return [
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ]


def trs_matrix(translation: list[float], rotation_wxyz: list[float], scale: list[float]) -> list[list[float]]:
    rotation = contracts.quaternion_to_matrix(rotation_wxyz, "wxyz")
    matrix = [
        [rotation[row][col] * scale[col] for col in range(3)] + [float(translation[row])]
        for row in range(3)
    ]
    matrix.append([0.0, 0.0, 0.0, 1.0])
    return matrix


def matrix_multiply(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[row][k] * b[k][col] for k in range(4)) for col in range(4)] for row in range(4)]


def translation_matrix(translation: list[float]) -> list[list[float]]:
    return [
        [1.0, 0.0, 0.0, float(translation[0])],
        [0.0, 1.0, 0.0, float(translation[1])],
        [0.0, 0.0, 1.0, float(translation[2])],
        [0.0, 0.0, 0.0, 1.0],
    ]


def transform_point(matrix: list[list[float]], point: list[float]) -> list[float]:
    return [sum(matrix[row][col] * point[col] for col in range(3)) + matrix[row][3] for row in range(3)]


class RuntimeSceneSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = load_json(SCHEMA_PATH)
        cls.source_manifest = load_json(SOURCE_MANIFEST)

    def test_schema_is_not_registered_as_production_contract(self) -> None:
        self.assertNotIn("runtime_scene", contracts.SCHEMA_FILES)
        self.assertNotIn("runtime-scene-v0.1.schema.json", contracts.SCHEMA_FILES.values())

    def test_valid_fixtures_pass_schema_and_semantics(self) -> None:
        for relative in (
            "valid/runtime-scene.v0.1.valid.json",
            "valid/runtime-scene.v0.1.minimal.valid.json",
        ):
            with self.subTest(fixture=relative):
                doc = load_json(FIXTURES / relative)
                self.assertEqual(contracts.validate_schema(doc, self.schema), [])
                self.assertEqual(validate_runtime_scene_semantics(doc, self.source_manifest), [])

    def test_valid_fixture_source_manifest_hash_and_v1_manifest(self) -> None:
        doc = load_json(FIXTURES / "valid/runtime-scene.v0.1.valid.json")
        self.assertEqual(doc["source"]["scene_manifest_uri"], "scene.json")
        self.assertEqual(doc["source"]["scene_manifest_sha256"], sha256_file(SOURCE_MANIFEST))
        self.assertEqual(contracts.validate_manifest(self.source_manifest, "scene"), [])

    def test_valid_fixture_demonstrates_shared_asset_instances(self) -> None:
        doc = load_json(FIXTURES / "valid/runtime-scene.v0.1.valid.json")
        objects = doc["objects"]
        mesh_objects = [item for item in objects if item["asset_ref"]["asset_id"] == "synthetic-mesh"]
        self.assertEqual(len(mesh_objects), 2)
        self.assertNotEqual(mesh_objects[0]["object_id"], mesh_objects[1]["object_id"])
        self.assertEqual(mesh_objects[0]["asset_ref"], mesh_objects[1]["asset_ref"])
        self.assertNotEqual(mesh_objects[0]["local_transform"], mesh_objects[1]["local_transform"])

    def test_valid_fixture_object_ids_follow_import_rule(self) -> None:
        doc = load_json(FIXTURES / "valid/runtime-scene.v0.1.valid.json")
        expected = {
            derive_import_object_id("synthetic-viewer-fixture", "synthetic-mesh", 0),
            derive_import_object_id("synthetic-viewer-fixture", "synthetic-mesh", 1),
            derive_import_object_id("synthetic-viewer-fixture", "synthetic-point-cloud", 0),
        }
        self.assertEqual({item["object_id"] for item in doc["objects"]}, expected)
        for item in doc["objects"]:
            self.assertRegex(item["object_id"], OBJECT_ID_PATTERN)

    def test_runtime_document_is_rejected_as_scene_manifest_v1(self) -> None:
        doc = load_json(FIXTURES / "valid/runtime-scene.v0.1.valid.json")
        errors = contracts.validate_manifest(doc, "scene")
        self.assertTrue(errors, "Scene Manifest v1 must not accept a Runtime Scene Document")
        self.assertTrue(any(error.startswith("SCHEMA_CONST") or error.startswith("SCHEMA_ADDITIONAL_PROPERTY") for error in errors))

    def test_schema_exclusive_bounds_keywords(self) -> None:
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
        self.assertEqual(contracts.validate_schema({"value": 0.5}, schema), [])
        for value in (0, -1):
            errors = contracts.validate_schema({"value": value}, schema)
            self.assertTrue(any(error.startswith("SCHEMA_EXCLUSIVE_MINIMUM") for error in errors), errors)
        for value in (1, 2):
            errors = contracts.validate_schema({"value": value}, schema)
            self.assertTrue(any(error.startswith("SCHEMA_EXCLUSIVE_MAXIMUM") for error in errors), errors)

    def test_invalid_fixtures_fail_with_expected_code(self) -> None:
        cases = [
            ("runtime-scene.v0.1.duplicate-object-id.invalid.json", "RT_OBJECT_ID_DUPLICATE", "semantic"),
            ("runtime-scene.v0.1.dangling-parent.invalid.json", "RT_PARENT_DANGLING", "semantic"),
            ("runtime-scene.v0.1.cycle.invalid.json", "RT_GRAPH_CYCLE", "semantic"),
            ("runtime-scene.v0.1.self-parent.invalid.json", "RT_PARENT_SELF", "semantic"),
            ("runtime-scene.v0.1.unknown-asset.invalid.json", "RT_ASSET_REF_UNKNOWN", "semantic"),
            ("runtime-scene.v0.1.asset-manifest-mismatch.invalid.json", "RT_ASSET_REF_MANIFEST_MISMATCH", "semantic"),
            ("runtime-scene.v0.1.non-unit-quaternion.invalid.json", "RT_QUATERNION_NOT_UNIT", "semantic"),
            ("runtime-scene.v0.1.arbitrary-unit-metric-verified.invalid.json", "RT_SCALE_STATUS_UNIT_CONFLICT", "semantic"),
            ("runtime-scene.v0.1.parent-version-cycle.invalid.json", "RT_VERSION_SELF_PARENT", "semantic"),
            ("runtime-scene.v0.1.zero-scale.invalid.json", "SCHEMA_EXCLUSIVE_MINIMUM", "schema"),
            ("runtime-scene.v0.1.wrong-quaternion-length.invalid.json", "SCHEMA_MAX_ITEMS", "schema"),
            ("runtime-scene.v0.1.unknown-schema-version.invalid.json", "SCHEMA_CONST", "schema"),
            ("runtime-scene.v0.1.unknown-field.invalid.json", "SCHEMA_ADDITIONAL_PROPERTY", "schema"),
            ("runtime-scene.v0.1.absolute-source-uri.invalid.json", "SCHEMA_PATTERN", "schema"),
            ("runtime-scene.v0.1.missing-asset-ref.invalid.json", "SCHEMA_REQUIRED", "schema"),
            ("runtime-scene.v0.1.bad-timestamp.invalid.json", "SCHEMA_PATTERN", "schema"),
        ]
        for filename, expected_code, layer in cases:
            with self.subTest(fixture=filename):
                doc = load_json(FIXTURES / "invalid" / filename)
                schema_errors = contracts.validate_schema(doc, self.schema)
                semantic_errors = validate_runtime_scene_semantics(doc, self.source_manifest) if not schema_errors else []
                if layer == "schema":
                    self.assertTrue(schema_errors, f"{filename}: expected schema errors")
                else:
                    self.assertEqual(schema_errors, [], f"{filename}: fixture should be schema-valid")
                    self.assertTrue(semantic_errors, f"{filename}: expected semantic errors")
                self.assertTrue(
                    any(error.startswith(expected_code) for error in schema_errors + semantic_errors),
                    f"{filename}: expected {expected_code}, got {schema_errors + semantic_errors}",
                )


class RuntimeTransformGoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.golden = load_json(GOLDEN_PATH)
        cls.tolerance = cls.golden["tolerance"]

    def assertVectorAlmostEqual(self, actual: list[float], expected: list[float], tol: float) -> None:
        self.assertEqual(len(actual), len(expected))
        for got, want in zip(actual, expected):
            self.assertAlmostEqual(got, want, delta=tol)

    def assertMatrixAlmostEqual(self, actual: list[list[float]], expected: list[list[float]], tol: float) -> None:
        self.assertEqual(len(actual), len(expected))
        for actual_row, expected_row in zip(actual, expected):
            self.assertVectorAlmostEqual(actual_row, expected_row, tol)

    def test_trs_point_cases(self) -> None:
        for case in self.golden["trs_point_cases"]:
            with self.subTest(case=case["name"]):
                matrix = trs_matrix(case["translation"], case["rotation_wxyz"], case["scale"])
                self.assertMatrixAlmostEqual(matrix, case["expected_matrix_row_major"], self.tolerance["matrix_abs"])
                point = transform_point(matrix, case["local_point"])
                self.assertVectorAlmostEqual(point, case["expected_point"], self.tolerance["vector_abs"])

    def test_hierarchy_cases(self) -> None:
        for case in self.golden["hierarchy_cases"]:
            with self.subTest(case=case["name"]):
                if case["name"] == "three_level_translation_chain":
                    root = trs_matrix(case["root"]["translation"], case["root"]["rotation_wxyz"], case["root"]["scale"])
                    middle = trs_matrix(case["middle"]["translation"], case["middle"]["rotation_wxyz"], case["middle"]["scale"])
                    leaf = trs_matrix(case["leaf"]["translation"], case["leaf"]["rotation_wxyz"], case["leaf"]["scale"])
                    world = matrix_multiply(matrix_multiply(root, middle), leaf)
                    point = transform_point(world, case["leaf_local_point"])
                    self.assertVectorAlmostEqual(point, case["expected_world_point"], self.tolerance["vector_abs"])
                    continue
                parent = trs_matrix(case["parent"]["translation"], case["parent"]["rotation_wxyz"], case["parent"]["scale"])
                child = trs_matrix(case["child"]["translation"], case["child"]["rotation_wxyz"], case["child"]["scale"])
                world = matrix_multiply(parent, child)
                self.assertMatrixAlmostEqual(
                    world, case["expected_child_world_matrix_row_major"], self.tolerance["matrix_abs"]
                )
                point = transform_point(world, case["child_local_point"])
                self.assertVectorAlmostEqual(point, case["expected_world_point"], self.tolerance["vector_abs"])
                if "expected_child_world_rotation_wxyz" in case:
                    world_rotation = quaternion_multiply_wxyz(case["parent"]["rotation_wxyz"], case["child"]["rotation_wxyz"])
                    self.assertVectorAlmostEqual(
                        world_rotation, case["expected_child_world_rotation_wxyz"], self.tolerance["quaternion_abs"]
                    )

    def test_inverse_cases(self) -> None:
        for case in self.golden["inverse_cases"]:
            with self.subTest(case=case["name"]):
                matrix = trs_matrix(case["translation"], case["rotation_wxyz"], case["scale"])
                world_point = transform_point(matrix, case["local_point"])
                self.assertVectorAlmostEqual(world_point, case["expected_world_point"], self.tolerance["vector_abs"])
                inverse = contracts.invert_rigid(matrix)
                self.assertMatrixAlmostEqual(
                    inverse, case["expected_inverse_matrix_row_major"], self.tolerance["matrix_abs"]
                )
                roundtrip = transform_point(inverse, world_point)
                self.assertVectorAlmostEqual(roundtrip, case["local_point"], self.tolerance["vector_abs"])

    def test_world_delta_cases(self) -> None:
        for case in self.golden["world_delta_cases"]:
            with self.subTest(case=case["name"]):
                parent = trs_matrix(case["parent"]["translation"], case["parent"]["rotation_wxyz"], case["parent"]["scale"])
                child = trs_matrix(
                    case["child_local_transform"]["translation"],
                    case["child_local_transform"]["rotation_wxyz"],
                    case["child_local_transform"]["scale"],
                )
                world = matrix_multiply(parent, child)
                before = transform_point(world, [0.0, 0.0, 0.0])
                self.assertVectorAlmostEqual(
                    before, case["expected_child_world_origin_before"], self.tolerance["vector_abs"]
                )
                delta = translation_matrix(case["world_delta_translation"])
                world_after = matrix_multiply(delta, world)
                after = transform_point(world_after, [0.0, 0.0, 0.0])
                self.assertVectorAlmostEqual(
                    after, case["expected_child_world_origin_after"], self.tolerance["vector_abs"]
                )
                new_local = matrix_multiply(contracts.invert_rigid(parent), world_after)
                self.assertMatrixAlmostEqual(
                    new_local, case["expected_new_local_matrix_row_major"], self.tolerance["matrix_abs"]
                )
                new_translation = [new_local[row][3] for row in range(3)]
                self.assertVectorAlmostEqual(
                    new_translation, case["expected_new_local_translation"], self.tolerance["vector_abs"]
                )

    def test_quaternion_cases(self) -> None:
        for case in self.golden["quaternion_cases"]:
            with self.subTest(case=case["name"]):
                if case["name"] == "sign_equivalence_q_and_minus_q":
                    first = contracts.quaternion_to_matrix(case["quaternion_wxyz"], "wxyz")
                    second = contracts.quaternion_to_matrix(case["negated_quaternion_wxyz"], "wxyz")
                    self.assertMatrixAlmostEqual(first, case["expected_matrix_row_major_3x3"], self.tolerance["matrix_abs"])
                    self.assertMatrixAlmostEqual(second, case["expected_matrix_row_major_3x3"], self.tolerance["matrix_abs"])
                elif case["name"] == "gltf_xyzw_to_kynorbit_wxyz":
                    x, y, z, w = case["gltf_xyzw"]
                    converted = [w, x, y, z]
                    self.assertVectorAlmostEqual(converted, case["expected_kynorbit_wxyz"], self.tolerance["quaternion_abs"])
                    matrix = contracts.quaternion_to_matrix(converted, "wxyz")
                    point = [sum(matrix[row][col] * case["local_point"][col] for col in range(3)) for row in range(3)]
                    self.assertVectorAlmostEqual(point, case["expected_point"], self.tolerance["vector_abs"])
                elif case["name"] == "up_axis_z_no_implicit_swap":
                    matrix = contracts.quaternion_to_matrix(case["quaternion_wxyz"], "wxyz")
                    self.assertMatrixAlmostEqual(
                        matrix, case["expected_matrix_row_major_3x3"], self.tolerance["matrix_abs"]
                    )
                    point = [sum(matrix[row][col] * case["local_point"][col] for col in range(3)) for row in range(3)]
                    self.assertVectorAlmostEqual(point, case["expected_point"], self.tolerance["vector_abs"])

    def test_quaternion_unit_norm_tolerance(self) -> None:
        doc = load_json(FIXTURES / "valid/runtime-scene.v0.1.valid.json")
        for obj in doc["objects"]:
            rotation = obj["local_transform"]["rotation"]
            norm = math.sqrt(sum(value * value for value in rotation))
            self.assertAlmostEqual(norm, 1.0, delta=self.tolerance["quaternion_unit_norm_abs"])


if __name__ == "__main__":
    unittest.main()
