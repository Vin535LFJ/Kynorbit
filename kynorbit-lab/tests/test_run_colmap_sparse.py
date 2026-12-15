from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "run_colmap_sparse.py"
SPEC = importlib.util.spec_from_file_location("run_colmap_sparse", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ColmapSparseRunnerTests(unittest.TestCase):
    def test_parses_single_pinhole_camera(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text("# camera list\n1 PINHOLE 1920 1080 1000 1000 960 540\n", encoding="utf-8")
            camera = MODULE.parse_single_pinhole_camera(path)
        self.assertEqual(camera["camera_id"], 1)
        self.assertEqual(camera["params"], [1000.0, 1000.0, 960.0, 540.0])

    def test_converts_colmap_world_to_camera_pose_to_camera_center(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n1 1 0 0 0 -1 -2 -3 1 image_a.jpg\n\n"
                "2 1 0 0 0 2 3 4 1 image_b.jpg\n\n"
                "3 1 0 0 0 0 0 0 1 image_c.jpg\n\n",
                encoding="utf-8",
            )
            centers = MODULE.camera_centers_from_images_txt(path)
        self.assertEqual(len(centers), 3)
        self.assertEqual(centers[0][0], "image_a.jpg")
        self.assertEqual(centers[0][1:], (1.0, 2.0, 3.0))
        self.assertEqual(centers[1][1:], (-2.0, -3.0, -4.0))

    def test_counts_pose_rows_and_skips_points2d_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 1 0 0 0 0 0 0 1 image_a.jpg\n"
                "100.25 200.5 -1 300.75 400.25 -1\n"
                "2 1 0 0 0 1 2 3 1 image_b.jpg\n"
                "\n",
                encoding="utf-8",
            )
            count = MODULE.count_colmap_pose_records(path)
        self.assertEqual(count, 2)

    def test_converts_quarter_turn_world_to_camera_pose(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 0.7071067811865476 0 0 0.7071067811865476 1 0 0 1 rotated.jpg\n"
                "\n",
                encoding="utf-8",
            )
            centers = MODULE.camera_centers_from_images_txt(path)
        self.assertEqual(len(centers), 1)
        self.assertAlmostEqual(centers[0][1], 0.0, places=6)
        self.assertAlmostEqual(centers[0][2], 1.0, places=6)
        self.assertAlmostEqual(centers[0][3], 0.0, places=6)

    def test_resolves_parent_images_directory_preserving_calibration_subfolder(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image_dir = root / "images" / "dslr_images_undistorted"
            image_dir.mkdir(parents=True)
            (image_dir / "image_a.jpg").write_bytes(b"img")
            centers = [("dslr_images_undistorted/image_a.jpg", 0.0, 0.0, 0.0)]
            resolved = MODULE.resolve_image_root(root, centers)
        self.assertEqual(resolved, root / "images")

    def test_resolves_direct_image_directory_for_bare_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image_dir = root / "images" / "dslr_images_undistorted"
            image_dir.mkdir(parents=True)
            (image_dir / "image_a.jpg").write_bytes(b"img")
            centers = [("image_a.jpg", 0.0, 0.0, 0.0)]
            resolved = MODULE.resolve_image_root(root, centers)
        self.assertEqual(resolved, image_dir)

    def test_rejects_multiple_cameras_in_shared_camera_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text(
                "1 PINHOLE 1920 1080 1000 1000 960 540\n"
                "2 PINHOLE 1920 1080 1000 1000 960 540\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                MODULE.parse_single_pinhole_camera(path)


    def test_reads_complete_help_log_without_truncation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "colmap-help.log"
            content = ("option entry\\n" * 1500) + "FeatureExtraction.use_gpu\\n"
            path.write_text(content, encoding="utf-8")
            actual = MODULE.read_help_log(path)
        self.assertEqual(actual, content)
        self.assertIn("FeatureExtraction.use_gpu", actual)

    def test_detects_robust_alignment_flag_before_its_substring(self) -> None:
        help_text = """
        --min_common_images arg (=3)
        --estimate_scale arg (=1)
        --robust_alignment arg (=1)
        --robust_alignment_max_error arg (=0)
        """
        self.assertEqual(
            MODULE.detect_model_aligner_error_flag(help_text),
            "robust_alignment_max_error",
        )

    def test_detects_legacy_alignment_flag(self) -> None:
        self.assertEqual(
            MODULE.detect_model_aligner_error_flag("--alignment_max_error arg (=0)"),
            "alignment_max_error",
        )

    def test_returns_none_when_aligner_has_no_threshold_flag(self) -> None:
        self.assertIsNone(MODULE.detect_model_aligner_error_flag("--min_common_images arg (=3)"))

if __name__ == "__main__":
    unittest.main()
