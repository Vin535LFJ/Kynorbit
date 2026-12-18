"""TR-007 / G-001 M4-A tests: Scene Manifest, runtime assets and browser evidence.

Pure stdlib checks over the committed runtime artifacts and browser check result.
"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUNTIME = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "runtime"
SCENE = RUNTIME / "scene.json"
CHECK = RUNTIME / "evidence" / "check-result.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class SceneManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scene = load_json(SCENE)

    def test_scene_identity_units_and_camera_presets(self) -> None:
        scene = self.scene
        self.assertEqual("scene", scene["kind"])
        self.assertEqual("g001-cat-living-room", scene["scene_id"])
        self.assertEqual("M4-A", scene["stage"])
        self.assertEqual("arbitrary_scene_units", scene["units"]["scale"])
        self.assertFalse(scene["units"]["metric_claim"])
        presets = {p["preset_id"]: p for p in scene["camera_presets"]}
        self.assertEqual({"source_camera", "overview"}, set(presets))
        self.assertEqual([1280, 720], presets["source_camera"]["resolution"])
        self.assertEqual(55.0, presets["source_camera"]["fov_x_deg"])
        self.assertEqual("ESTIMATED_ASSUMED_NOT_CALIBRATED", presets["source_camera"]["status"])

    def test_ten_editable_static_objects_with_real_texture_assets(self) -> None:
        objects = self.scene["objects"]
        self.assertEqual(10, len(objects))
        self.assertEqual(
            {"wall_back", "baseboard", "floor_wood", "rug", "cabinet_wood", "plant_basket", "plant_foliage", "sofa", "cushion", "blanket_knit"},
            {o["object_id"] for o in objects},
        )
        for obj in objects:
            self.assertTrue(obj["editable"], obj["object_id"])
            asset = RUNTIME / obj["asset_uri"]
            self.assertTrue(asset.is_file(), obj["asset_uri"])
            self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(), obj["asset_sha256"], obj["object_id"])
            x0, y0, x1, y1 = obj["source_crop_bbox_xyxy"]
            self.assertTrue(0 <= x0 < x1 <= 1280, obj["object_id"])
            self.assertTrue(0 <= y0 < y1 <= 720, obj["object_id"])
            self.assertTrue(obj["material"]["default_is_real_build_frame_pixels"], obj["object_id"])
            self.assertEqual(3, len(obj["transform"]["position"]), obj["object_id"])
            self.assertIn(obj["geometry_type"], {"plane_quad", "box", "cylinder"})
            self.assertTrue(obj["provenance"]["unobserved_parts"])

    def test_dynamic_cat_flipbooks_and_provenance(self) -> None:
        cat = self.scene["dynamic"]["cat"]
        self.assertEqual("cat_orange_white_kitten", cat["character_id"])
        self.assertEqual({"idle", "walk", "pet", "roll"}, set(cat["states"]))
        for state, info in cat["states"].items():
            self.assertEqual(6, info["frame_count"], state)
            self.assertEqual(6, len(info["frames"]), state)
            self.assertEqual("real_video_pixels_build_frame", info["texture_provenance"], state)
            self.assertIn(info["base_view"], {"front_sitting", "side_standing"})
            for frame in info["frames"]:
                path = RUNTIME / frame["uri"]
                self.assertTrue(path.is_file(), frame["uri"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), frame["sha256"], frame["uri"])
        self.assertIn("inferred_pose", cat["states"]["roll"]["pose_status"])
        for key in ("hand", "shadow"):
            asset = RUNTIME / cat[key]["asset_uri"]
            self.assertTrue(asset.is_file())
            self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(), cat[key]["asset_sha256"])
            self.assertIn("build_frame", cat[key]["texture_provenance"])
        self.assertGreaterEqual(len(cat["unobserved_or_inferred"]), 2)

    def test_adr0014_enforcement_and_honest_limitations(self) -> None:
        adr = self.scene["adr0014"]
        self.assertIn("real", adr["rule"])
        self.assertIn("NON_REAL", adr["runtime_enforcement"])
        self.assertIn("restore", adr["runtime_enforcement"])
        self.assertEqual(2, len(adr["audit_refs"]))
        text = " ".join(self.scene["limitations"]).lower()
        self.assertIn("not a three.js/webgl2", text)
        self.assertIn("no metric 3d accuracy claim", text)
        self.assertIn("not a 3d rigged mesh", self.scene["dynamic"]["cat"]["representation"].lower())
        not_done = " ".join(self.scene["not_done"]).lower()
        self.assertIn("m5", not_done)

    def test_runtime_source_declares_adr0014_and_edit_capabilities(self) -> None:
        js = (RUNTIME / "app.js").read_text(encoding="utf-8")
        for token in ("NON_REAL", "exportState", "importState", "identity OK", "adrBadge", "currentCatFrameUri", "setStatus"):
            self.assertIn(token, js, token)
        html = (RUNTIME / "index.html").read_text(encoding="utf-8")
        for token in ("objList", "btnExport", "btnImport", "btnRestoreReal", "stateBtn", "view", "status"):
            self.assertIn(token, html, token)


class BrowserEvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = load_json(CHECK)

    def test_browser_check_passed_all_assertions(self) -> None:
        self.assertEqual("g001_m4a_runtime_browser_check", self.result["kind"])
        self.assertEqual("PASS", self.result["status"])
        self.assertEqual([], self.result["errors"])
        self.assertEqual(self.result["passed"], self.result["total"])
        self.assertGreaterEqual(self.result["total"], 18)
        names = {c["name"] for c in self.result["checks"]}
        self.assertIn("11 selectable entries (10 objects + cat)", names)
        self.assertIn("ADR badge default real", names)
        self.assertIn("NON_REAL badge after colour override", names)
        self.assertIn("export edited_ids = [cabinet_wood]", names)
        self.assertIn("reload applied colour", names)
        self.assertIn("flipbook frames differ across states", names)
        self.assertIn("save/load round trip", names)
        self.assertIn("no console/page/request errors", names)

    def test_screenshots_present(self) -> None:
        evidence = RUNTIME / "evidence"
        expected = [
            "01-runtime-loaded.png",
            "02-cabinet-edited-adr-override.png",
            "03-restored-real-texture.png",
            "04-reload-identity-ok.png",
            "05-cat-roll-state.png",
            "06-overview-preset.png",
        ]
        for name in expected:
            self.assertGreater((evidence / name).stat().st_size, 1000, name)


if __name__ == "__main__":
    unittest.main()
