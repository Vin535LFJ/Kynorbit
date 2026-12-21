"""TR-005-D tests: R-001 scene preview helpers and committed preview/mesh evidence."""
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

import r001_scene_previews as previews  # noqa: E402

R001_DIR = PROJECT_ROOT / "04-experiments" / "R-001-ETH3D"
ARTIFACTS = R001_DIR / "artifacts"
SCENES = ("office", "courtyard")


class ColmapParsingTests(unittest.TestCase):
    def test_parse_cameras_txt_supports_multiple_pinhole_cameras(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text(
                "# cameras\n"
                "3 PINHOLE 6208 4134 3408.35 3408.8 3114.7 2070.92\n"
                "2 PINHOLE 6200 4134 3407.41 3408.08 3112.83 2065.6\n",
                encoding="utf-8",
            )
            cameras = previews.parse_cameras_txt(path)
        self.assertEqual([2, 3], sorted(cameras))
        self.assertEqual([3408.35, 3408.8, 3114.7, 2070.92], cameras[3]["params"])
        self.assertEqual(6208, cameras[3]["width"])

    def test_parse_cameras_txt_rejects_non_pinhole(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text("1 SIMPLE_RADIAL 640 480 500 320 240 0.1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                previews.parse_cameras_txt(path)

    def test_parse_images_txt_reads_pose_rows_and_skips_points2d(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 1 0 0 0 0 0 0 0 dslr_images_undistorted/a.JPG\n"
                "100.0 200.0 -1 300.0 400.0 12\n"
                "2 1 0 0 0 1 2 3 1 dslr_images_undistorted/b.JPG\n"
                "\n",
                encoding="utf-8",
            )
            records = previews.parse_images_txt(path)
        self.assertEqual(2, len(records))
        self.assertEqual("dslr_images_undistorted/a.JPG", records[0]["name"])
        self.assertEqual(0, records[0]["camera_id"])
        self.assertEqual([1.0, 2.0, 3.0], records[1]["tvec"])
        self.assertEqual(1, records[1]["camera_id"])


class PoseToViewTests(unittest.TestCase):
    def test_identity_rotation_gives_camera_center_minus_t(self) -> None:
        record = {"image_id": 1, "name": "a.jpg", "camera_id": 0, "qvec": [1, 0, 0, 0], "tvec": [1, 2, 3]}
        view = previews.colmap_pose_to_view(record)
        self.assertEqual([-1.0, -2.0, -3.0], view["eye"])
        self.assertEqual([-1.0, -2.0, -2.0], view["target"])  # forward = +Z
        self.assertEqual([0.0, -1.0, 0.0], view["up"])  # COLMAP camera Y is down, so world up = -Y

    def test_quarter_turn_rotation_is_applied(self) -> None:
        # q = (cos 45, 0, 0, sin 45) rotates 90 deg about Z.
        s = math.sqrt(0.5)
        record = {"image_id": 1, "name": "a.jpg", "camera_id": 0, "qvec": [s, 0, 0, s], "tvec": [1, 0, 0]}
        view = previews.colmap_pose_to_view(record)
        # R = [[0,-1,0],[1,0,0],[0,0,1]]; C = -R^T t = (0, 1, 0)
        self.assertAlmostEqual(0.0, view["eye"][0], places=6)
        self.assertAlmostEqual(1.0, view["eye"][1], places=6)
        self.assertAlmostEqual(0.0, view["eye"][2], places=6)
        # forward = R^T [0,0,1] = [0,0,1]
        self.assertAlmostEqual(view["eye"][2] + 1.0, view["target"][2], places=6)

    def test_fov_from_pinhole_intrinsics(self) -> None:
        camera = {"camera_id": 0, "model": "PINHOLE", "width": 1280, "height": 720, "params": [1000.0, 1000.0, 640.0, 360.0]}
        self.assertAlmostEqual(39.6, previews.vertical_fov_deg(camera), places=1)
        self.assertAlmostEqual(65.2, previews.horizontal_fov_deg(camera), places=1)


class NovelViewTests(unittest.TestCase):
    def test_novel_views_are_deterministic_and_centered(self) -> None:
        views_a = previews.novel_views([-1.0, -2.0, -3.0], [3.0, 4.0, 5.0])
        views_b = previews.novel_views([-1.0, -2.0, -3.0], [3.0, 4.0, 5.0])
        self.assertEqual(views_a, views_b)
        self.assertEqual({"overview", "top", "front"}, set(views_a))
        for view in views_a.values():
            self.assertEqual([1.0, 1.0, 1.0], view["target"])
            self.assertNotEqual(view["eye"], view["target"])
            self.assertEqual(45.0, view["fov_deg"])

    def test_degenerate_aabb_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            previews.aabb_center_diagonal([0, 0, 0], [0, 0, 0])


class CommittedEvidenceTests(unittest.TestCase):
    def test_preview_meta_and_files_match_hashes(self) -> None:
        for scene in SCENES:
            with self.subTest(scene=scene):
                scene_dir = ARTIFACTS / f"{scene}-independent-dense-1200"
                meta = json.loads((scene_dir / "previews" / "preview-meta.json").read_text(encoding="utf-8"))
                self.assertEqual("r001_scene_previews", meta["kind"])
                self.assertEqual("KYN-LAB", meta["project_id"])
                self.assertEqual("R-001", meta["experiment_id"])
                self.assertEqual(scene, meta["scene"])
                expected_views = {
                    "fixed_view_fused",
                    "fixed_view_mesh",
                    "novel_view_overview_fused",
                    "novel_view_overview_mesh",
                    "novel_view_top_fused",
                    "novel_view_front_fused",
                }
                self.assertEqual(expected_views, set(meta["views"]))
                for name, item in meta["views"].items():
                    path = scene_dir / "previews" / item["file"]
                    self.assertTrue(path.is_file(), str(path))
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["sha256"], name)
                    self.assertGreater(path.stat().st_size, 10_000, name)
                fixed = meta["views"]["fixed_view_fused"]["view"]
                expected_image = {"office": "dslr_images_undistorted/DSC_0255.JPG", "courtyard": "dslr_images_undistorted/DSC_0323.JPG"}[scene]
                self.assertEqual(expected_image, meta["fixed_view_source"]["image_name"])
                self.assertEqual("PINHOLE", fixed["camera_model"])
                self.assertGreater(fixed["fov_deg"], 0.0)
                self.assertLess(fixed["fov_deg"], 180.0)
                self.assertGreater(meta["point_cloud_stats"]["points"], 0)

    def test_mesh_diagnostics_are_present_and_consistent(self) -> None:
        for scene in SCENES:
            with self.subTest(scene=scene):
                diag = json.loads((ARTIFACTS / f"{scene}-independent-dense-1200" / "mesh-diagnostics.json").read_text(encoding="utf-8"))
                self.assertEqual("r001_mesh_diagnostics", diag["kind"])
                self.assertEqual("KYN-LAB", diag["project_id"])
                self.assertEqual("R-001", diag["experiment_id"])
                self.assertEqual(64, len(diag["input"]["sha256"]))
                self.assertTrue(diag["tool"]["code_commit"])
                metrics = diag["metrics"]
                self.assertGreater(metrics["vertices"], 1000)
                self.assertGreater(metrics["faces"], 1000)
                self.assertGreaterEqual(metrics["connected_components"], 1)
                self.assertGreater(metrics["edges_total"], metrics["faces"])
                self.assertEqual(metrics["edges_total"], metrics["manifold_edges"] + metrics["boundary_edges"] + metrics["non_manifold_edges"])
                self.assertIsInstance(metrics["watertight_edge_manifold"], bool)
                self.assertGreaterEqual(metrics["degenerate_faces"], 0)
                self.assertLessEqual(metrics["largest_component_faces"], metrics["faces"])
                self.assertTrue(any("official ETH3D evaluator scores fused.ply point cloud, not this mesh" in note for note in diag["notes"]))
                self.assertEqual(0, diag["invocation"]["exit_code"])
                self.assertTrue(diag["invocation"]["argv"])

    def test_unified_report_lists_three_scenes_and_required_statements(self) -> None:
        report = (R001_DIR / "TR-005-MULTI-SCENE-REPORT.md").read_text(encoding="utf-8")
        for scene in ("delivery_area", "office", "courtyard"):
            self.assertIn(scene, report)
        self.assertIn("Known-Pose", report)
        self.assertIn("Independent", report)
        self.assertIn("不混合", report)
        self.assertIn("0.292", report)
        self.assertIn("0.736094", report)
        self.assertIn("TR-006", report)


if __name__ == "__main__":
    unittest.main()
