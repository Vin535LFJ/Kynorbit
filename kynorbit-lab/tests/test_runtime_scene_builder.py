from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "scripts"))
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from build_runtime_scene_document import build_runtime_scene_document  # noqa: E402
from kynorbit_lab.runtime_scene import validate_runtime_scene_document  # noqa: E402


class RuntimeSceneBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = ROOT / "viewer" / "fixtures" / "synthetic-package" / "scene.json"

    def test_builds_valid_runtime_scene_and_binds_exact_source_manifest_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scene_path = Path(tmp) / "scene.json"
            scene_path.write_bytes(self.fixture.read_bytes())
            document = build_runtime_scene_document(
                scene_path,
                scale_status="UNKNOWN",
                scale_source="Synthetic fixture has no independent metric scale.",
                created_at="2026-12-23T00:00:00Z",
            )
            import hashlib
            self.assertEqual(hashlib.sha256(scene_path.read_bytes()).hexdigest(), document["source"]["scene_manifest_sha256"])
            source = json.loads(scene_path.read_text(encoding="utf-8"))
            self.assertEqual([], validate_runtime_scene_document(document, source))
            self.assertEqual(source["scene_id"], document["scene_id"])
            self.assertEqual(len(source["assets"]), len(document["objects"]))

    def test_normalizes_z_up_source_to_y_up_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scene_path = Path(tmp) / "scene.json"
            source = json.loads(self.fixture.read_text(encoding="utf-8"))
            source["coordinate_system"]["up_axis"] = "+Z"
            scene_path.write_text(json.dumps(source), encoding="utf-8")
            document = build_runtime_scene_document(
                scene_path,
                scale_status="METRIC_VERIFIED",
                scale_source="ETH3D delivery_area laser-scan alignment and metric reference.",
                created_at="2026-12-23T00:00:00Z",
            )
            rotation = document["objects"][0]["local_transform"]["rotation"]
            self.assertAlmostEqual(2 ** -0.5, rotation[0])
            self.assertAlmostEqual(-(2 ** -0.5), rotation[1])
            self.assertEqual("+Y", document["coordinate_system"]["up_axis"])
            self.assertEqual("m", document["coordinate_system"]["unit"])

    def test_does_not_infer_metric_scale_from_source_unit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scene_path = Path(tmp) / "scene.json"
            scene_path.write_bytes(self.fixture.read_bytes())
            document = build_runtime_scene_document(
                scene_path,
                scale_status="UNKNOWN",
                scale_source="No independent scale evidence supplied.",
                created_at="2026-12-23T00:00:00Z",
            )
            self.assertEqual("UNKNOWN", document["scale_status"])
            self.assertEqual("unknown", document["coordinate_system"]["unit"])

    def test_requires_canonical_scene_json_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            path.write_bytes(self.fixture.read_bytes())
            with self.assertRaisesRegex(ValueError, "SCENE_MANIFEST_FILENAME_INVALID"):
                build_runtime_scene_document(path, scale_status="UNKNOWN", scale_source="fixture")

    def test_rejects_unsupported_up_axis_and_duplicate_asset_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scene_path = Path(tmp) / "scene.json"
            source = json.loads(self.fixture.read_text(encoding="utf-8"))
            source["coordinate_system"]["up_axis"] = "+X"
            scene_path.write_text(json.dumps(source), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported source up_axis"):
                build_runtime_scene_document(scene_path, scale_status="UNKNOWN", scale_source="fixture")
            source["coordinate_system"]["up_axis"] = "+Y"
            source["assets"].append(dict(source["assets"][0]))
            scene_path.write_text(json.dumps(source), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SCENE_ASSET_ID_DUPLICATE"):
                build_runtime_scene_document(scene_path, scale_status="UNKNOWN", scale_source="fixture")


if __name__ == "__main__":
    unittest.main()
