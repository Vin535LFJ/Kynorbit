"""TR-008-C tests: C-001 fixed-camera/lighting visual render evidence.

CI has no Chrome/three, so these tests only read the committed
``renders/render-meta.json`` and PNG files plus the committed pilot packages.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import c001_render_evidence_check as check  # noqa: E402

SUITE_DIR = PROJECT_ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_DIR = SUITE_DIR / "pilot-runs"
RENDERS_DIR = PILOT_DIR / "renders"
META_PATH = RENDERS_DIR / "render-meta.json"

TASKS = ("C001-T01", "C001-T04", "C001-T05")
VIEWS = ("camera_main", "overview")
EXPECTED_OBJECTS = {"C001-T01": 13, "C001-T04": 13, "C001-T05": 16}
EXPECTED_PRESETS = {"C001-T01": "camera_main", "C001-T04": "camera_main", "C001-T05": "camera_delivery"}


def _meta() -> dict:
    return json.loads(META_PATH.read_text(encoding="utf-8"))


def _task_result(task_id: str) -> dict:
    return json.loads((PILOT_DIR / task_id / "task_result.json").read_text(encoding="utf-8"))


def _renders_by_key(meta: dict) -> dict:
    return {(item["task_id"], item["view_id"]): item for item in meta["renders"]}


class PureHelperTests(unittest.TestCase):
    def test_sha256_text_lf_normalizes_crlf(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            lf = Path(directory) / "lf.json"
            crlf = Path(directory) / "crlf.json"
            lf.write_bytes(b'{"a": 1}\n')
            crlf.write_bytes(b'{"a": 1}\r\n')
            self.assertEqual(check.sha256_text_lf(lf), check.sha256_text_lf(crlf))
            self.assertEqual(hashlib.sha256(b'{"a": 1}\n').hexdigest(), check.sha256_text_lf(crlf))
            # raw hashes differ, which is why the meta declares the hash mode
            self.assertNotEqual(check.sha256_file_raw(lf), check.sha256_file_raw(crlf))

    def test_png_dimensions_reads_ihdr_and_rejects_non_png(self) -> None:
        png = RENDERS_DIR / "T01_camera_main.png"
        self.assertEqual((1280, 720), check.png_dimensions(png))
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "bad.png"
            bad.write_bytes(b"not a png")
            with self.assertRaises(ValueError):
                check.png_dimensions(bad)
            truncated = Path(directory) / "truncated.png"
            truncated.write_bytes(png.read_bytes()[:12])
            with self.assertRaises(ValueError):
                check.png_dimensions(truncated)

    def test_aabb_from_objects_uses_center_and_size(self) -> None:
        objects = [
            {"object_id": "a", "center": [1.0, 2.0, 3.0], "size": [2.0, 4.0, 1.0]},
            {"object_id": "b", "center": [5.0, 1.0, -1.0], "size": [2.0, 2.0, 2.0]},
        ]
        bounds = check.aabb_from_objects(objects)
        self.assertEqual([0.0, 0.0, -2.0], bounds["min"])
        self.assertEqual([6.0, 4.0, 3.5], bounds["max"])
        self.assertEqual([3.0, 2.0, 0.75], bounds["center"])
        self.assertEqual([6.0, 4.0, 5.5], bounds["size"])
        self.assertEqual(6.0, bounds["max_dim"])

    def test_overview_camera_properties_from_synthetic_objects(self) -> None:
        objects = [{"object_id": "box", "center": [1.0, 2.0, 3.0], "size": [2.0, 2.0, 2.0]}]
        camera = check.overview_camera_from_objects(objects)
        self.assertEqual([1.0, 2.0, 3.0], camera["target"])
        self.assertEqual(50.0, camera["fov_deg"])
        offset = [camera["position"][i] - camera["target"][i] for i in range(3)]
        length = math.sqrt(sum(v * v for v in offset))
        # direction is the normalized isometric diagonal [1, 1, 1]
        for component in offset:
            self.assertAlmostEqual(1.0 / math.sqrt(3.0), component / length, places=9)
        # distance = (max_dim / 2) / tan(fov / 2) * 1.35
        expected_distance = (2.0 / 2.0) / math.tan(math.radians(50.0) / 2.0) * 1.35
        self.assertAlmostEqual(expected_distance, length, places=9)

    def test_close_numbers_tolerance(self) -> None:
        self.assertTrue(check.close_numbers([1.0, 2.0], [1.0 + 1e-9, 2.0], 1e-6))
        self.assertFalse(check.close_numbers([1.0, 2.0], [1.0 + 1e-3, 2.0], 1e-6))
        self.assertFalse(check.close_numbers([1.0], [1.0, 2.0], 1e-6))


class CommittedRenderMetaTests(unittest.TestCase):
    def test_meta_identity_and_determinism_fields(self) -> None:
        meta = _meta()
        self.assertEqual(1, meta["schema_version"])
        self.assertEqual("c001_visual_render_meta", meta["kind"])
        self.assertEqual("KYN-LAB", meta["project_id"])
        self.assertEqual("C-001", meta["experiment_id"])
        self.assertEqual(["TR-008", "BM-010"], meta["task_ids"])
        self.assertEqual("v0.1", meta["source"]["suite_version"])
        expected_commit = json.loads((PILOT_DIR / "C001-T01" / "run_report.json").read_text(encoding="utf-8"))["code_commit"]
        self.assertEqual(expected_commit, meta["source"]["generator_code_commit"])
        self.assertEqual("pilot-runs/C001-T0{1,4,5}/run_report.json#code_commit", meta["source"]["generator_code_commit_source"])
        # deterministic meta: no timestamps anywhere in the document
        text = META_PATH.read_text(encoding="utf-8")
        self.assertNotIn("generated_at", text)
        self.assertNotIn("rendered_at", text)
        self.assertNotIn("timestamp", text)
        self.assertNotIn("checked_at", text)
        # relative paths only (no drive letters or absolute roots)
        for render in meta["renders"]:
            self.assertFalse(Path(render["file"]).is_absolute(), render["file"])
            self.assertFalse(render["inputs"]["glb"]["path"].startswith(("/", "C:", "E:")), render["inputs"]["glb"]["path"])
            self.assertFalse(render["inputs"]["task_result"]["path"].startswith(("/", "C:", "E:")))
        self.assertEqual(
            {"viewport", "pixel_ratio", "antialias", "preserve_drawing_buffer", "output_color_space",
             "tone_mapping", "background", "material_side", "camera_near", "camera_far", "ambient",
             "hemisphere", "point_lights", "views", "render_once"},
            set(meta["fixed_settings"].keys()),
        )
        self.assertEqual({"width": 1280, "height": 720}, meta["fixed_settings"]["viewport"])
        self.assertEqual(1, meta["fixed_settings"]["pixel_ratio"])
        self.assertTrue(meta["fixed_settings"]["antialias"])
        self.assertTrue(meta["fixed_settings"]["render_once"])
        self.assertEqual("srgb", meta["fixed_settings"]["output_color_space"])
        self.assertEqual("none", meta["fixed_settings"]["tone_mapping"])
        self.assertEqual(0.05, meta["fixed_settings"]["camera_near"])
        self.assertEqual(200.0, meta["fixed_settings"]["camera_far"])
        self.assertEqual("double", meta["fixed_settings"]["material_side"])

    def test_six_renders_exist_with_png_signature_dimensions_and_hashes(self) -> None:
        meta = _meta()
        self.assertEqual(6, len(meta["renders"]))
        by_key = _renders_by_key(meta)
        self.assertEqual({(t, v) for t in TASKS for v in VIEWS}, set(by_key.keys()))
        for task_id in TASKS:
            short = task_id.split("-", 1)[1]
            for view_id in VIEWS:
                with self.subTest(task_id=task_id, view_id=view_id):
                    render = by_key[(task_id, view_id)]
                    expected_name = f"{short}_{view_id}.png"
                    self.assertEqual(f"renders/{expected_name}", render["file"])
                    png = RENDERS_DIR / expected_name
                    self.assertTrue(png.is_file(), str(png))
                    data = png.read_bytes()
                    self.assertEqual(b"\x89PNG\r\n\x1a\n", data[:8])
                    self.assertEqual((1280, 720), check.png_dimensions(png))
                    self.assertGreater(len(data), 4096, f"{expected_name} is suspiciously small")
                    self.assertEqual(len(data), render["png_bytes"])
                    self.assertEqual(hashlib.sha256(data).hexdigest(), render["png_sha256"])
                    self.assertEqual({"width": 1280, "height": 720}, render["viewport"])

    def test_input_hashes_match_committed_pilot_packages(self) -> None:
        meta = _meta()
        for render in meta["renders"]:
            task_id = render["task_id"]
            task_result = _task_result(task_id)
            with self.subTest(task_id=task_id, view_id=render["view_id"]):
                glb_rel = f"{task_id}/{task_result['outputs']['asset_glb']}"
                tr_rel = f"{task_id}/task_result.json"
                self.assertEqual(f"pilot-runs/{glb_rel}", render["inputs"]["glb"]["path"])
                self.assertEqual(f"pilot-runs/{tr_rel}", render["inputs"]["task_result"]["path"])
                glb_path = PILOT_DIR / glb_rel
                tr_path = PILOT_DIR / tr_rel
                glb_sha = hashlib.sha256(glb_path.read_bytes()).hexdigest()
                self.assertEqual(glb_sha, render["inputs"]["glb"]["sha256"])
                self.assertEqual(task_result["outputs"]["asset_glb_sha256"], glb_sha)
                self.assertEqual("sha256-raw", render["inputs"]["glb"]["hash"])
                self.assertEqual(check.sha256_text_lf(tr_path), render["inputs"]["task_result"]["sha256"])
                self.assertEqual("sha256-utf8-lf", render["inputs"]["task_result"]["hash"])

    def test_camera_main_matches_task_result_preset(self) -> None:
        meta = _meta()
        by_key = _renders_by_key(meta)
        for task_id in TASKS:
            spec_camera = _task_result(task_id)["camera"]
            with self.subTest(task_id=task_id):
                render = by_key[(task_id, "camera_main")]
                camera = render["camera"]
                self.assertEqual("camera_main", camera["view_id"])
                self.assertEqual(EXPECTED_PRESETS[task_id], camera["preset_id"])
                self.assertEqual(spec_camera["preset_id"], camera["preset_id"])
                self.assertTrue(check.close_numbers(camera["position"], spec_camera["position"]))
                self.assertTrue(check.close_numbers(camera["target"], spec_camera["target"]))
                self.assertAlmostEqual(spec_camera["fov_deg"], camera["fov_deg"], places=9)
                self.assertEqual(0.05, camera["near"])
                self.assertEqual(200.0, camera["far"])
                self.assertAlmostEqual(1280 / 720, camera["aspect"], places=9)
                # the page state reports the same camera that the meta records
                self.assertEqual(camera, render["render_state"]["camera"])

    def test_lights_match_task_result_and_fixed_rig(self) -> None:
        meta = _meta()
        fixed = meta["fixed_settings"]
        self.assertEqual({"type": "AmbientLight", "color": "#ffffff", "intensity": 0.35}, fixed["ambient"])
        self.assertEqual(
            {"type": "HemisphereLight", "sky_color": "#ffffff", "ground_color": "#404652", "intensity": 0.35},
            fixed["hemisphere"],
        )
        self.assertEqual("PointLight", fixed["point_lights"]["type"])
        self.assertEqual(0, fixed["point_lights"]["decay"])
        self.assertEqual(0, fixed["point_lights"]["distance"])
        by_key = _renders_by_key(meta)
        for task_id in TASKS:
            spec_lights = _task_result(task_id)["lights"]
            with self.subTest(task_id=task_id):
                for view_id in VIEWS:
                    lights = by_key[(task_id, view_id)]["lights"]
                    self.assertEqual(len(spec_lights), len(lights["spec"]))
                    for spec_light, used in zip(spec_lights, lights["spec"]):
                        self.assertEqual(spec_light["light_id"], used["light_id"])
                        self.assertTrue(check.close_numbers(used["position"], spec_light["position"]))
                        self.assertAlmostEqual(spec_light["intensity"], used["intensity"], places=9)
                        self.assertEqual("PointLight", used["type"])
                        self.assertEqual("#ffffff", used["color"])
                        self.assertEqual(0, used["decay"])
                        self.assertEqual(0, used["distance"])
                    self.assertEqual(fixed["ambient"], lights["ambient"])
                    self.assertEqual(fixed["hemisphere"], lights["hemisphere"])
                    self.assertEqual(lights, by_key[(task_id, view_id)]["render_state"]["lights"])
        self.assertEqual(2, len(by_key[("C001-T05", "camera_main")]["lights"]["spec"]))
        self.assertEqual(1, len(by_key[("C001-T01", "camera_main")]["lights"]["spec"]))

    def test_overview_matches_aabb_formula(self) -> None:
        meta = _meta()
        by_key = _renders_by_key(meta)
        overview_settings = meta["fixed_settings"]["views"]["overview"]
        self.assertEqual(50.0, overview_settings["fov_deg"])
        self.assertEqual([1.0, 1.0, 1.0], overview_settings["direction"])
        self.assertEqual(1.35, overview_settings["distance_factor"])
        for task_id in TASKS:
            objects = _task_result(task_id)["objects"]
            expected = check.overview_camera_from_objects(
                objects,
                fov_deg=overview_settings["fov_deg"],
                direction=overview_settings["direction"],
                distance_factor=overview_settings["distance_factor"],
            )
            with self.subTest(task_id=task_id):
                camera = by_key[(task_id, "overview")]["camera"]
                self.assertEqual("overview", camera["view_id"])
                self.assertIsNone(camera["preset_id"])
                self.assertAlmostEqual(50.0, camera["fov_deg"], places=9)
                self.assertTrue(check.close_numbers(camera["position"], expected["position"], 1e-4))
                self.assertTrue(check.close_numbers(camera["target"], expected["target"], 1e-6))
                bounds = by_key[(task_id, "overview")]["render_state"]["bounds"]
                self.assertTrue(check.close_numbers(bounds["min"], check.aabb_from_objects(objects)["min"], 1e-4))
                self.assertTrue(check.close_numbers(bounds["max"], check.aabb_from_objects(objects)["max"], 1e-4))

    def test_render_state_counts_and_renderer_info(self) -> None:
        meta = _meta()
        for render in meta["renders"]:
            task_id = render["task_id"]
            expected_objects = EXPECTED_OBJECTS[task_id]
            with self.subTest(task_id=task_id, view_id=render["view_id"]):
                state = render["render_state"]
                self.assertEqual("ready", state["status"])
                self.assertEqual(task_id, state["task_id"])
                self.assertEqual(expected_objects, state["object_count"])
                self.assertEqual(expected_objects, state["mesh_count"])
                self.assertEqual(expected_objects * 12, state["triangle_count"])
                self.assertEqual(expected_objects, len(state["object_names"]))
                renderer = state["renderer"]
                self.assertTrue(renderer["webgl_version"])
                self.assertTrue(renderer["vendor"])
                self.assertTrue(renderer["renderer"])
                self.assertTrue(renderer["antialias"])
                self.assertEqual(1, renderer["pixel_ratio"])
                self.assertEqual("srgb", renderer["output_color_space"])
                self.assertEqual("none", renderer["tone_mapping"])
                self.assertEqual("#0f1218", renderer["background"])
                self.assertTrue(renderer["preserve_drawing_buffer"])

    def test_zero_console_page_request_errors(self) -> None:
        meta = _meta()
        self.assertEqual([], meta["errors"])
        for render in meta["renders"]:
            with self.subTest(task_id=render["task_id"], view_id=render["view_id"]):
                self.assertEqual([], render["console_errors"])
                self.assertEqual([], render["page_errors"])
                self.assertEqual([], render["request_failures"])
        self.assertEqual(3, meta["summary"]["tasks"])
        self.assertEqual(2, meta["summary"]["views_per_task"])
        self.assertEqual(6, meta["summary"]["renders"])
        self.assertEqual(6, meta["summary"]["renders_ok"])
        self.assertEqual(0, meta["summary"]["console_errors"])
        self.assertEqual(0, meta["summary"]["page_errors"])
        self.assertEqual(0, meta["summary"]["request_failures"])
        self.assertTrue(meta["tool_versions"]["node"])
        self.assertTrue(meta["tool_versions"]["chrome"])
        self.assertTrue(meta["tool_versions"]["three"])
        self.assertTrue(meta["tool_versions"]["playwright_core"])

    def test_check_script_passes_on_committed_meta(self) -> None:
        report = check.verify_render_evidence(SUITE_DIR)
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual([], report["errors"])
        self.assertEqual(6, report["summary"]["renders_checked"])
        self.assertEqual(6, report["summary"]["renders_passed"])
        self.assertEqual(3, report["summary"]["tasks_checked"])


if __name__ == "__main__":
    unittest.main()
