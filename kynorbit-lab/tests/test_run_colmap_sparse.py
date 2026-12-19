from __future__ import annotations

import importlib.util
import sqlite3
import struct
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


FOUR_CAMERA_TEXT = (
    "# cameras\n"
    "3 PINHOLE 6208 4134 3408.35 3408.8 3114.7 2070.92\n"
    "2 PINHOLE 6200 4134 3407.41 3408.08 3112.83 2065.6\n"
    "1 PINHOLE 6205 4135 3409.58 3409.44 3115.16 2064.73\n"
    "0 PINHOLE 6198 4129 3411.42 3410.02 3116.72 2062.52\n"
)

FOUR_CAMERA_IMAGES_TEXT = (
    "# images\n"
    "1 1 0 0 0 0 0 0 0 dslr_images_undistorted/a.JPG\n"
    "100.0 200.0 -1\n"
    "2 1 0 0 0 1 2 3 1 dslr_images_undistorted/b.JPG\n"
    "\n"
    "3 1 0 0 0 2 3 4 2 dslr_images_undistorted/c.JPG\n"
    "150.0 250.0 -1\n"
    "4 1 0 0 0 3 4 5 3 dslr_images_undistorted/d.JPG\n"
    "\n"
    "5 1 0 0 0 4 5 6 0 dslr_images_undistorted/e.JPG\n"
    "\n"
)


def write_four_camera_inputs(directory: Path) -> tuple[Path, Path]:
    cameras_path = directory / "cameras.txt"
    images_path = directory / "images.txt"
    cameras_path.write_text(FOUR_CAMERA_TEXT, encoding="utf-8")
    images_path.write_text(FOUR_CAMERA_IMAGES_TEXT, encoding="utf-8")
    return cameras_path, images_path


def create_colmap_schema_database(
    path: Path,
    cameras: list[tuple[int, int, int, int, bytes, int]],
    images: list[tuple[int, str, int]],
    include_rigs: bool = False,
) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.executescript(
            """
            CREATE TABLE cameras (
                camera_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                model INTEGER NOT NULL,
                width INTEGER NOT NULL,
                height INTEGER NOT NULL,
                params BLOB,
                prior_focal_length INTEGER NOT NULL
            );
            CREATE TABLE images (
                image_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                name TEXT NOT NULL UNIQUE,
                camera_id INTEGER NOT NULL,
                CONSTRAINT image_id_check CHECK(image_id >= 0 and image_id < 2147483647),
                FOREIGN KEY(camera_id) REFERENCES cameras(camera_id)
            );
            """
        )
        if include_rigs:
            connection.executescript(
                """
                CREATE TABLE rigs (
                    rig_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                    ref_sensor_id INTEGER NOT NULL,
                    ref_sensor_type INTEGER NOT NULL
                );
                CREATE TABLE rig_sensors (
                    rig_id INTEGER NOT NULL,
                    sensor_id INTEGER NOT NULL,
                    sensor_type INTEGER NOT NULL,
                    sensor_from_rig BLOB,
                    FOREIGN KEY(rig_id) REFERENCES rigs(rig_id) ON DELETE CASCADE
                );
                CREATE TABLE frames (
                    frame_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                    rig_id INTEGER NOT NULL,
                    FOREIGN KEY(rig_id) REFERENCES rigs(rig_id) ON DELETE CASCADE
                );
                CREATE TABLE frame_data (
                    frame_id INTEGER NOT NULL,
                    data_id INTEGER NOT NULL,
                    sensor_id INTEGER NOT NULL,
                    sensor_type INTEGER NOT NULL,
                    FOREIGN KEY(frame_id) REFERENCES frames(frame_id) ON DELETE CASCADE
                );
                """
            )
        connection.executemany(
            "INSERT INTO cameras (camera_id, model, width, height, params, prior_focal_length) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            cameras,
        )
        connection.executemany(
            "INSERT INTO images (image_id, name, camera_id) VALUES (?, ?, ?)",
            images,
        )
        if include_rigs:
            for image_id, _, camera_id in images:
                connection.execute(
                    "INSERT INTO rigs (rig_id, ref_sensor_id, ref_sensor_type) "
                    "VALUES (?, ?, 0)",
                    (image_id, camera_id),
                )
                connection.execute(
                    "INSERT INTO frames (frame_id, rig_id) VALUES (?, ?)",
                    (image_id, image_id),
                )
                connection.execute(
                    "INSERT INTO frame_data (frame_id, data_id, sensor_id, sensor_type) "
                    "VALUES (?, ?, ?, 0)",
                    (image_id, image_id, camera_id),
                )
        connection.commit()
    finally:
        connection.close()


class MultiCameraParsingTests(unittest.TestCase):
    def test_parses_all_four_pinhole_cameras_sorted_by_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path, _ = write_four_camera_inputs(Path(directory))
            cameras = MODULE.parse_pinhole_cameras(cameras_path)
        self.assertEqual([camera["camera_id"] for camera in cameras], [0, 1, 2, 3])
        self.assertEqual(cameras[0]["params"], [3411.42, 3410.02, 3116.72, 2062.52])
        self.assertEqual(cameras[3]["width"], 6208)
        self.assertEqual(cameras[3]["height"], 4134)
        self.assertEqual(len({tuple(camera["params"]) for camera in cameras}), 4)

    def test_rejects_duplicate_camera_ids(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text(
                "1 PINHOLE 1920 1080 1000 1000 960 540\n"
                "1 PINHOLE 1920 1080 900 900 960 540\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                MODULE.parse_pinhole_cameras(path)

    def test_rejects_non_pinhole_camera_in_multi_camera_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cameras.txt"
            path.write_text("0 SIMPLE_RADIAL 640 480 500 320 240 0.1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.parse_pinhole_cameras(path)

    def test_parses_image_camera_mapping_and_skips_points2d_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            _, images_path = write_four_camera_inputs(Path(directory))
            images = MODULE.parse_image_cameras(images_path)
        self.assertEqual(
            [(image["name"], image["camera_id"]) for image in images],
            [
                ("dslr_images_undistorted/a.JPG", 0),
                ("dslr_images_undistorted/b.JPG", 1),
                ("dslr_images_undistorted/c.JPG", 2),
                ("dslr_images_undistorted/d.JPG", 3),
                ("dslr_images_undistorted/e.JPG", 0),
            ],
        )

    def test_rejects_duplicate_image_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "1 1 0 0 0 0 0 0 0 same.JPG\n\n"
                "2 1 0 0 0 1 2 3 1 same.JPG\n\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                MODULE.parse_image_cameras(path)

    def test_rejects_image_referencing_missing_camera_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path, images_path = write_four_camera_inputs(Path(directory))
            images_path.write_text(
                "1 1 0 0 0 0 0 0 9 dslr_images_undistorted/a.JPG\n\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                MODULE.build_camera_configuration(cameras_path, images_path, "multi")

    def test_parses_canonical_images_txt_with_points2d_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 1 0 0 0 0 0 0 0 image_a.JPG\n"
                "10.5 20.5 -1 30.5 40.5 7\n"
                "2 1 0 0 0 1 2 3 1 image_b.JPG\n"
                "12.0 22.0 -1\n",
                encoding="utf-8",
            )
            images = MODULE.parse_image_cameras(path)
            count = MODULE.count_colmap_pose_records(path)
            centers = MODULE.camera_centers_from_images_txt(path)
        self.assertEqual(
            [(image["name"], image["camera_id"]) for image in images],
            [("image_a.JPG", 0), ("image_b.JPG", 1)],
        )
        self.assertEqual(count, 2)
        self.assertEqual([center[0] for center in centers], ["image_a.JPG", "image_b.JPG"])

    def test_parses_images_txt_with_empty_points2d_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 1 0 0 0 0 0 0 0 image_a.JPG\n"
                "\n"
                "2 1 0 0 0 1 2 3 1 image_b.JPG\n"
                "\n",
                encoding="utf-8",
            )
            images = MODULE.parse_image_cameras(path)
            count = MODULE.count_colmap_pose_records(path)
            centers = MODULE.camera_centers_from_images_txt(path)
        self.assertEqual(
            [(image["name"], image["camera_id"]) for image in images],
            [("image_a.JPG", 0), ("image_b.JPG", 1)],
        )
        self.assertEqual(count, 2)
        self.assertEqual([center[0] for center in centers], ["image_a.JPG", "image_b.JPG"])

    def test_parses_consecutive_pose_rows_without_points2d_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# images\n"
                "1 1 0 0 0 0 0 0 0 image_a.JPG\n"
                "2 1 0 0 0 1 2 3 1 image_b.JPG\n"
                "3 1 0 0 0 2 3 4 2 image_c.JPG\n",
                encoding="utf-8",
            )
            images = MODULE.parse_image_cameras(path)
            count = MODULE.count_colmap_pose_records(path)
            centers = MODULE.camera_centers_from_images_txt(path)
        self.assertEqual(
            [(image["name"], image["camera_id"]) for image in images],
            [("image_a.JPG", 0), ("image_b.JPG", 1), ("image_c.JPG", 2)],
        )
        self.assertEqual(count, 3)
        self.assertEqual(
            [center[0] for center in centers],
            ["image_a.JPG", "image_b.JPG", "image_c.JPG"],
        )


class CameraConfigurationTests(unittest.TestCase):
    def test_auto_selects_shared_for_single_camera_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path = Path(directory) / "cameras.txt"
            images_path = Path(directory) / "images.txt"
            cameras_path.write_text(
                "0 PINHOLE 1920 1080 1000 1000 960 540\n", encoding="utf-8"
            )
            images_path.write_text(
                "1 1 0 0 0 0 0 0 0 image_a.jpg\n\n"
                "2 1 0 0 0 1 2 3 0 image_b.jpg\n\n",
                encoding="utf-8",
            )
            config = MODULE.build_camera_configuration(cameras_path, images_path, "auto")
        self.assertEqual(config["mode"], "shared")
        self.assertEqual(config["camera"]["camera_id"], 0)
        self.assertEqual(config["camera_image_counts"], {"0": 2})

    def test_auto_selects_multi_for_four_camera_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path, images_path = write_four_camera_inputs(Path(directory))
            config = MODULE.build_camera_configuration(cameras_path, images_path, "auto")
        self.assertEqual(config["mode"], "multi")
        self.assertIsNone(config["camera"])
        self.assertEqual(len(config["cameras"]), 4)
        self.assertEqual(
            config["camera_image_counts"], {"0": 2, "1": 1, "2": 1, "3": 1}
        )

    def test_shared_configuration_rejects_multi_camera_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path, images_path = write_four_camera_inputs(Path(directory))
            with self.assertRaises(ValueError):
                MODULE.build_camera_configuration(cameras_path, images_path, "shared")

    def test_multi_configuration_accepts_multi_camera_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cameras_path, images_path = write_four_camera_inputs(Path(directory))
            config = MODULE.build_camera_configuration(cameras_path, images_path, "multi")
        self.assertEqual(config["mode"], "multi")
        self.assertEqual(config["requested"], "multi")


class DatabaseCameraPatchTests(unittest.TestCase):
    def test_patch_preserves_four_distinct_official_cameras_without_merging(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cameras_path, images_path = write_four_camera_inputs(root)
            config = MODULE.build_camera_configuration(cameras_path, images_path, "multi")
            database = root / "database.db"
            fallback_params = struct.pack("<4d", 500.0, 500.0, 3100.0, 2060.0)
            # Simulate feature_extractor with a single fallback camera per image.
            create_colmap_schema_database(
                database,
                cameras=[
                    (image_id, 1, 6200, 4134, fallback_params, 1)
                    for image_id in range(1, 6)
                ],
                images=[
                    (index, image["name"], index)
                    for index, image in enumerate(config["images"], start=1)
                ],
            )
            verification = MODULE.patch_database_cameras(
                database, config["cameras"], config["images"]
            )

            connection = sqlite3.connect(database)
            try:
                camera_rows = connection.execute(
                    "SELECT camera_id, model, width, height, params, prior_focal_length "
                    "FROM cameras ORDER BY camera_id"
                ).fetchall()
                image_rows = connection.execute(
                    "SELECT name, camera_id FROM images ORDER BY image_id"
                ).fetchall()
            finally:
                connection.close()

        self.assertTrue(verification["applied"])
        self.assertTrue(verification["verified"])
        self.assertTrue(verification["cameras_match_official"])
        self.assertTrue(verification["image_camera_mapping_match_official"])
        self.assertEqual(verification["pre_patch_camera_count"], 5)
        self.assertEqual(verification["post_patch_camera_count"], 4)

        self.assertEqual([row[0] for row in camera_rows], [0, 1, 2, 3])
        self.assertEqual([row[1] for row in camera_rows], [1, 1, 1, 1])
        decoded = [list(struct.unpack("<4d", row[4])) for row in camera_rows]
        self.assertEqual(
            decoded,
            [
                [3411.42, 3410.02, 3116.72, 2062.52],
                [3409.58, 3409.44, 3115.16, 2064.73],
                [3407.41, 3408.08, 3112.83, 2065.6],
                [3408.35, 3408.8, 3114.7, 2070.92],
            ],
        )
        self.assertEqual(len({tuple(params) for params in decoded}), 4)
        self.assertEqual(
            [(row[2], row[3]) for row in camera_rows],
            [(6198, 4129), (6205, 4135), (6200, 4134), (6208, 4134)],
        )
        self.assertEqual([row[5] for row in camera_rows], [1, 1, 1, 1])
        self.assertEqual(
            image_rows,
            [
                ("dslr_images_undistorted/a.JPG", 0),
                ("dslr_images_undistorted/b.JPG", 1),
                ("dslr_images_undistorted/c.JPG", 2),
                ("dslr_images_undistorted/d.JPG", 3),
                ("dslr_images_undistorted/e.JPG", 0),
            ],
        )
        self.assertEqual(verification["camera_image_counts"], {"0": 2, "1": 1, "2": 1, "3": 1})
        self.assertEqual(
            verification["post_patch_image_camera_map"],
            {
                "dslr_images_undistorted/a.JPG": 0,
                "dslr_images_undistorted/b.JPG": 1,
                "dslr_images_undistorted/c.JPG": 2,
                "dslr_images_undistorted/d.JPG": 3,
                "dslr_images_undistorted/e.JPG": 0,
            },
        )

    def test_patch_refuses_database_missing_official_image(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cameras_path, images_path = write_four_camera_inputs(root)
            config = MODULE.build_camera_configuration(cameras_path, images_path, "multi")
            database = root / "database.db"
            fallback_params = struct.pack("<4d", 500.0, 500.0, 3100.0, 2060.0)
            create_colmap_schema_database(
                database,
                cameras=[(1, 1, 6200, 4134, fallback_params, 1)],
                images=[
                    (index, image["name"], 1)
                    for index, image in enumerate(config["images"][:-1], start=1)
                ],
            )
            with self.assertRaises(ValueError):
                MODULE.patch_database_cameras(database, config["cameras"], config["images"])
            connection = sqlite3.connect(database)
            try:
                camera_count = connection.execute("SELECT COUNT(*) FROM cameras").fetchone()[0]
                image_count = connection.execute("SELECT COUNT(*) FROM images").fetchone()[0]
            finally:
                connection.close()
        self.assertEqual(camera_count, 1)
        self.assertEqual(image_count, 4)

    def test_patch_refuses_unexpected_database_image(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cameras_path, images_path = write_four_camera_inputs(root)
            config = MODULE.build_camera_configuration(cameras_path, images_path, "multi")
            database = root / "database.db"
            fallback_params = struct.pack("<4d", 500.0, 500.0, 3100.0, 2060.0)
            images = [
                (index, image["name"], 1)
                for index, image in enumerate(config["images"], start=1)
            ]
            images.append((6, "dslr_images_undistorted/extra.JPG", 1))
            create_colmap_schema_database(
                database,
                cameras=[(1, 1, 6200, 4134, fallback_params, 1)],
                images=images,
            )
            with self.assertRaises(ValueError):
                MODULE.patch_database_cameras(database, config["cameras"], config["images"])

    def test_patch_updates_colmap_3_13_rigs_and_frames_for_mapper(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cameras_path, images_path = write_four_camera_inputs(root)
            config = MODULE.build_camera_configuration(cameras_path, images_path, "multi")
            database = root / "database.db"
            fallback_params = struct.pack("<4d", 500.0, 500.0, 3100.0, 2060.0)
            # COLMAP 3.13 feature_extractor creates one camera/rig/frame per image.
            create_colmap_schema_database(
                database,
                cameras=[
                    (image_id, 1, 6200, 4134, fallback_params, 1)
                    for image_id in range(1, 6)
                ],
                images=[
                    (index, image["name"], index)
                    for index, image in enumerate(config["images"], start=1)
                ],
                include_rigs=True,
            )
            verification = MODULE.patch_database_cameras(
                database, config["cameras"], config["images"]
            )
            connection = sqlite3.connect(database)
            try:
                rig_rows = connection.execute(
                    "SELECT rig_id, ref_sensor_id, ref_sensor_type FROM rigs ORDER BY rig_id"
                ).fetchall()
                frame_rows = connection.execute(
                    "SELECT frame_id, rig_id FROM frames ORDER BY frame_id"
                ).fetchall()
                frame_data_rows = connection.execute(
                    "SELECT frame_id, data_id, sensor_id, sensor_type "
                    "FROM frame_data ORDER BY frame_id"
                ).fetchall()
                rig_sensor_count = connection.execute(
                    "SELECT COUNT(*) FROM rig_sensors"
                ).fetchone()[0]
            finally:
                connection.close()

        official_mapping = {
            image["name"]: image["camera_id"] for image in config["images"]
        }
        expected_camera_ids = sorted(set(official_mapping.values()))
        self.assertTrue(verification["rig_frame_patch"]["applied"])
        self.assertTrue(verification["rig_frame_patch"]["verified"])
        self.assertEqual(verification["rig_frame_patch"]["pre_patch_rig_count"], 5)
        self.assertEqual(verification["rig_frame_patch"]["post_patch_rig_count"], 4)
        self.assertEqual(rig_sensor_count, 0)
        self.assertEqual(
            [(row[0], row[1], row[2]) for row in rig_rows],
            [(index, camera_id, 0) for index, camera_id in enumerate(expected_camera_ids, start=1)],
        )
        rig_to_camera = {rig_id: camera_id for rig_id, camera_id, _ in rig_rows}
        self.assertEqual(len(frame_rows), 5)
        self.assertEqual(len(frame_data_rows), 5)
        for image_index, image in enumerate(config["images"], start=1):
            frame_id = frame_rows[image_index - 1][0]
            rig_id = frame_rows[image_index - 1][1]
            self.assertEqual(rig_to_camera[rig_id], image["camera_id"])
            self.assertEqual(frame_data_rows[image_index - 1], (frame_id, image_index, image["camera_id"], 0))


if __name__ == "__main__":
    unittest.main()
