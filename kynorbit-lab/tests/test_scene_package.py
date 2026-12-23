"""PD-002 tests: Scene Package Spec / Run Spec contracts and the reusable builder."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts, scene_package  # noqa: E402

FIXTURES = PROJECT_ROOT / "schemas" / "fixtures"
SPEC_KIND = "scene_package_spec"
RUN_SPEC_KIND = "run_spec"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class SpecContractTests(unittest.TestCase):
    def test_valid_fixtures_validate(self) -> None:
        checked = 0
        for path in sorted((FIXTURES / "valid").glob("*.json")):
            data = load(path)
            kind = data.get("kind")
            if kind == SPEC_KIND:
                errors = contracts.validate_manifest(data, SPEC_KIND)
                errors += contracts.validate_scene_package_spec_semantics(data)
            elif kind == RUN_SPEC_KIND:
                errors = contracts.validate_manifest(data, RUN_SPEC_KIND)
                errors += contracts.validate_run_spec_semantics(data)
            else:
                continue
            self.assertEqual([], errors, f"{path.name}: {errors}")
            checked += 1
        self.assertEqual(2, checked)

    def test_invalid_fixtures_are_rejected(self) -> None:
        checked = 0
        for path in sorted((FIXTURES / "invalid").glob("*.json")):
            data = load(path)
            kind = data.get("kind")
            if kind == SPEC_KIND:
                errors = contracts.validate_manifest(data, SPEC_KIND)
                errors += contracts.validate_scene_package_spec_semantics(data)
            elif kind == RUN_SPEC_KIND:
                errors = contracts.validate_manifest(data, RUN_SPEC_KIND)
                errors += contracts.validate_run_spec_semantics(data)
            else:
                continue
            self.assertTrue(errors, f"{path.name} must be rejected")
            checked += 1
        self.assertEqual(4, checked)

    def test_real_r001_spec_validates(self) -> None:
        spec_path = PROJECT_ROOT / "04-experiments" / "R-001-ETH3D" / "scene-packages" / "independent-2400.spec.json"
        spec = load(spec_path)
        self.assertEqual([], contracts.validate_manifest(spec, SPEC_KIND))
        self.assertEqual([], contracts.validate_scene_package_spec_semantics(spec))

    def test_spec_rejects_unknown_fields(self) -> None:
        spec = load(FIXTURES / "valid" / "scene-package-spec.valid.json")
        spec["unexpected"] = True
        self.assertTrue(contracts.validate_manifest(spec, SPEC_KIND))

    def test_spec_rejects_duplicate_package_uri(self) -> None:
        spec = load(FIXTURES / "valid" / "scene-package-spec.valid.json")
        spec["assets"][1]["package_uri"] = spec["assets"][0]["package_uri"]
        errors = contracts.validate_scene_package_spec_semantics(spec)
        self.assertTrue(any("SPEC_PACKAGE_URI_DUPLICATE" in item for item in errors), errors)

    def test_spec_rejects_unknown_derived_source(self) -> None:
        spec = load(FIXTURES / "valid" / "scene-package-spec.valid.json")
        spec["assets"][1]["derived_from"]["source_uri"] = "assets/not-declared.ply"
        errors = contracts.validate_scene_package_spec_semantics(spec)
        self.assertTrue(any("SPEC_DERIVED_SOURCE_UNKNOWN" in item for item in errors), errors)

    def test_spec_requires_evidence_for_automated_review(self) -> None:
        spec = load(FIXTURES / "valid" / "scene-package-spec.valid.json")
        spec["quality_reports"][0]["automated_visual_review"] = "PASS"
        errors = contracts.validate_scene_package_spec_semantics(spec)
        self.assertTrue(any("SPEC_AUTOMATED_REVIEW_EVIDENCE_REQUIRED" in item for item in errors), errors)

    def test_run_spec_rejects_bad_source_root_name(self) -> None:
        spec = load(FIXTURES / "valid" / "run-spec.valid.json")
        spec["source_roots"] = {"r001_run": "D:/x"}
        errors = contracts.validate_run_spec_semantics(spec)
        self.assertTrue(any("RUN_SPEC_SOURCE_ROOT_NAME" in item for item in errors), errors)


class BuilderTests(unittest.TestCase):
    def _make_sources(self, root: Path) -> None:
        (root / "input").mkdir(parents=True, exist_ok=True)
        (root / "dense").mkdir(parents=True, exist_ok=True)
        (root / "preview").mkdir(parents=True, exist_ok=True)
        (root / "evidence").mkdir(parents=True, exist_ok=True)
        (root / "input" / "cameras.txt").write_text("1 PINHOLE 100 100 50 50 50 50\n", encoding="utf-8")
        (root / "dense" / "meshed.ply").write_bytes(b"ply\nformat ascii 1.0\nend_header\n")
        (root / "preview" / "mesh-preview.glb").write_bytes(b"glTF\x02\x00\x00\x00preview")
        (root / "evidence" / "results.json").write_text(json.dumps({"metrics": {}}), encoding="utf-8")

    def _spec(self) -> dict:
        return load(FIXTURES / "valid" / "scene-package-spec.valid.json")

    def test_build_produces_valid_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._make_sources(source_root)
            package_root = tmp_path / "package"
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(self._spec()), encoding="utf-8")

            result = scene_package.build_scene_package(
                spec_path,
                package_root,
                source_roots={"FIXTURE_RUN": str(source_root)},
                code_commit="abc1234",
            )
            self.assertTrue(result["ok"], result)
            self.assertTrue((package_root / "scene.json").is_file())
            self.assertTrue((package_root / "runtime-scene.json").is_file())
            runtime_scene = load(package_root / "runtime-scene.json")
            self.assertEqual("UNKNOWN", runtime_scene["scale_status"])
            self.assertEqual("runtime-scene.json", result["runtime_scene"]["uri"])
            self.assertEqual(2, result["runtime_scene"]["object_count"])
            self.assertEqual(2, len(result["assets"]))
            self.assertEqual(1, len(result["quality_reports"]))

            scene = load(package_root / "scene.json")
            self.assertEqual("fixture-scene", scene["scene_id"])
            preview = load(package_root / "assets" / "mesh-preview.glb.asset.json")
            source_mesh = load(package_root / "assets" / "mesh.ply.asset.json")
            self.assertTrue(preview["is_derived"])
            self.assertEqual(source_mesh["sha256"], preview["derived_from"]["source_sha256"])
            report = load(package_root / "reports" / "quality-mesh.json")
            self.assertEqual("PENDING", report["human_acceptance"])

    def test_build_without_runtime_scene_config_keeps_legacy_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._make_sources(source_root)
            package_root = tmp_path / "package"
            spec = self._spec()
            spec.pop("runtime_scene", None)
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            result = scene_package.build_scene_package(spec_path, package_root, source_roots={"FIXTURE_RUN": str(source_root)}, code_commit="abc1234")
            self.assertTrue(result["ok"], result)
            self.assertIsNone(result["runtime_scene"])
            self.assertFalse((package_root / "runtime-scene.json").exists())

    def test_package_validator_rejects_runtime_scene_source_hash_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._make_sources(source_root)
            package_root = tmp_path / "package"
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(self._spec()), encoding="utf-8")
            result = scene_package.build_scene_package(spec_path, package_root, source_roots={"FIXTURE_RUN": str(source_root)}, code_commit="abc1234")
            self.assertTrue(result["ok"], result)
            runtime_path = package_root / "runtime-scene.json"
            runtime_document = load(runtime_path)
            runtime_document["source"]["scene_manifest_sha256"] = "0" * 64
            runtime_path.write_text(json.dumps(runtime_document), encoding="utf-8")
            validation = contracts.validate_scene_package(package_root)
            self.assertFalse(validation["ok"])
            self.assertTrue(any("RUNTIME_SCENE_SOURCE_HASH_MISMATCH" in item for item in validation["errors"]))

    def test_build_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._make_sources(source_root)
            package_root = tmp_path / "package"
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(self._spec()), encoding="utf-8")
            kwargs = dict(source_roots={"FIXTURE_RUN": str(source_root)}, code_commit="abc1234")
            first = scene_package.build_scene_package(spec_path, package_root, **kwargs)
            second = scene_package.build_scene_package(spec_path, package_root, **kwargs)
            self.assertTrue(first["ok"] and second["ok"])
            self.assertEqual(
                [item["sha256"] for item in first["assets"]],
                [item["sha256"] for item in second["assets"]],
            )
            self.assertTrue(all(item["reused_existing"] for item in second["copied"]))

    def test_missing_source_root_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(self._spec()), encoding="utf-8")
            with self.assertRaises(scene_package.ScenePackageError) as ctx:
                scene_package.build_scene_package(
                    spec_path, tmp_path / "package", source_roots={}, code_commit="abc1234", environ={}
                )
            self.assertIn("SOURCE_ROOT_UNRESOLVED", str(ctx.exception))

    def test_source_root_from_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._make_sources(source_root)
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(self._spec()), encoding="utf-8")
            result = scene_package.build_scene_package(
                spec_path,
                tmp_path / "package",
                code_commit="abc1234",
                environ={"KYNORBIT_SOURCE_ROOT_FIXTURE_RUN": str(source_root)},
            )
            self.assertTrue(result["ok"], result)

    def test_unsafe_source_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec = self._spec()
            spec["assets"][0]["source"]["path"] = "../escape.ply"
            spec_path = tmp_path / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            with self.assertRaises(scene_package.ScenePackageError):
                scene_package.build_scene_package(
                    spec_path,
                    tmp_path / "package",
                    source_roots={"FIXTURE_RUN": str(tmp_path)},
                    code_commit="abc1234",
                )

    def test_eth3d_adapter_maps_tolerances(self) -> None:
        evidence = {
            "metrics": {
                "0.05": {"accuracy": 0.9, "completeness": 0.8, "f1": 0.85},
                "0.01": {"accuracy": 0.5, "completeness": 0.2, "f1": 0.3},
            }
        }
        metrics = scene_package._eth3d_fused_point_cloud(evidence)
        self.assertEqual(6, len(metrics))
        self.assertEqual(0.01, metrics[0]["tolerance"]["value"])
        self.assertTrue(all(item["representation_type"] == "point_cloud" for item in metrics))
        self.assertTrue(all(item["metric_family"] == "point_cloud_geometry" for item in metrics))

    def test_mesh_adapter_requires_run_key(self) -> None:
        with self.assertRaises(scene_package.ScenePackageError):
            scene_package._mesh_diagnostics({"runs": {}}, "missing", False)


class DatasetRootTests(unittest.TestCase):
    """PD-003: the reserved DATASET source root resolves through the Dataset Resolver."""

    def test_dataset_root_requires_subset_id(self) -> None:
        spec = load(FIXTURES / "valid" / "scene-package-spec.valid.json")
        spec["source"]["dataset_id"] = "DS-ETH3D"
        from kynorbit_lab.datasets import DatasetResolver

        resolver = DatasetResolver(project_root=PROJECT_ROOT)
        with self.assertRaises(scene_package.ScenePackageError) as ctx:
            scene_package.resolve_dataset_root(spec, resolver)
        self.assertIn("DATASET_ROOT_REQUIRES_SUBSET", str(ctx.exception))

    def test_dataset_root_resolves_real_delivery_area(self) -> None:
        if not Path("D:/KynorbitData").is_dir():
            self.skipTest("real ETH3D data root is not available on this machine")
        spec = {
            "source": {
                "dataset_id": "DS-ETH3D",
                "subset_id": "delivery_area",
                "dataset_version": "archive-pair-acquired-2026-12-16",
            }
        }
        from kynorbit_lab.datasets import DatasetResolver

        resolver = DatasetResolver(project_root=PROJECT_ROOT, data_root="D:/KynorbitData")
        root = scene_package.resolve_dataset_root(spec, resolver)
        self.assertTrue(root.is_dir())
        self.assertTrue((root / "dslr_calibration_undistorted" / "cameras.txt").is_file())

    def test_dataset_root_blocks_unknown_subset(self) -> None:
        from kynorbit_lab.datasets import DatasetResolver

        spec = {"source": {"dataset_id": "DS-ETH3D", "subset_id": "no-such-scene"}}
        resolver = DatasetResolver(project_root=PROJECT_ROOT)
        with self.assertRaises(scene_package.ScenePackageError) as ctx:
            scene_package.resolve_dataset_root(spec, resolver)
        self.assertIn("DATASET_ROOT_UNRESOLVED", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
