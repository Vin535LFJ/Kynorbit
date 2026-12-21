from __future__ import annotations

import importlib.util
import json
import sqlite3
import struct
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "diagnose_eth3d_registration.py"
SPEC = importlib.util.spec_from_file_location("diagnose_eth3d_registration", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def make_jpeg(width: int, height: int, padding: int = 0) -> bytes:
    """Build a minimal byte string with JPEG SOF0 dimensions (stdlib only)."""
    sof = b"\xff\xc0" + struct.pack(">H", 17) + b"\x08" + struct.pack(">HH", height, width)
    sof += b"\x03" + b"\x00" * 9
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
    return b"\xff\xd8" + app0 + sof + b"\x00" * padding + b"\xff\xd9"


def create_synthetic_database(path: Path) -> None:
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute("CREATE TABLE images (image_id INTEGER PRIMARY KEY, name TEXT UNIQUE, camera_id INTEGER)")
    cur.execute("CREATE TABLE keypoints (image_id INTEGER PRIMARY KEY, rows INTEGER, cols INTEGER, data BLOB)")
    cur.execute("CREATE TABLE matches (pair_id INTEGER PRIMARY KEY, rows INTEGER, cols INTEGER, data BLOB)")
    cur.execute(
        "CREATE TABLE two_view_geometries ("
        "pair_id INTEGER PRIMARY KEY, rows INTEGER, cols INTEGER, data BLOB, config INTEGER)"
    )
    names = {1: "imgs/a.jpg", 2: "imgs/b.jpg", 3: "imgs/c.jpg", 4: "imgs/d.jpg"}
    for image_id, name in names.items():
        cur.execute("INSERT INTO images VALUES (?, ?, 1)", (image_id, name))
    for image_id, rows in {1: 100, 2: 200, 3: 300, 4: 400}.items():
        cur.execute("INSERT INTO keypoints VALUES (?, ?, 6, NULL)", (image_id, rows))
    base = 2147483647
    match_rows = [(1, 2, 50), (1, 3, 10), (3, 4, 40), (2, 4, 0)]
    for a, b, rows in match_rows:
        cur.execute("INSERT INTO matches VALUES (?, ?, 2, NULL)", (a * base + b, rows))
    tvg_rows = [(1, 2, 30, 2), (1, 3, 5, 3), (3, 4, 20, 6), (2, 4, 0, 0)]
    for a, b, rows, config in tvg_rows:
        cur.execute("INSERT INTO two_view_geometries VALUES (?, ?, 2, NULL, ?)", (a * base + b, rows, config))
    con.commit()
    con.close()


def write_synthetic_images_txt(path: Path, records: list[tuple[int, str]]) -> None:
    lines = ["# Image list with two lines of data per image:"]
    for image_id, name in records:
        lines.append(f"{image_id} 1 0 0 0 0 0 0 1 {name}")
        lines.append("10.5 20.5 -1 30.5 40.5 -1")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class DiagnoseEth3dRegistrationTests(unittest.TestCase):
    def test_decode_pair_id_splits_colmap_pair_ids(self) -> None:
        base = 2147483647
        self.assertEqual(MODULE.decode_pair_id(1 * base + 22), (1, 22))
        self.assertEqual(MODULE.decode_pair_id(19 * base + 6), (19, 6))

    def test_parse_colmap_images_txt_skips_points2d_and_empty_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# comment\n"
                "1 1 0 0 0 0 0 0 1 imgs/a.jpg\n"
                "10.5 20.5 -1 30.5 40.5 -1\n"
                "2 1 0 0 0 1 2 3 1 imgs/b.jpg\n"
                "\n"
                "3 1 0 0 0 0 0 0 1 imgs/c.jpg\n"
                "10.5 20.5 -1\n",
                encoding="utf-8",
            )
            records = MODULE.parse_colmap_images_txt(path)
        self.assertEqual([(r["image_id"], r["name"]) for r in records], [(1, "imgs/a.jpg"), (2, "imgs/b.jpg"), (3, "imgs/c.jpg")])

    def test_parse_colmap_images_txt_accepts_consecutive_pose_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text(
                "# comment\n"
                "1 1 0 0 0 0 0 0 1 imgs/a.jpg\n"
                "2 1 0 0 0 1 2 3 1 imgs/b.jpg\n"
                "3 1 0 0 0 0 0 0 1 imgs/c.jpg\n",
                encoding="utf-8",
            )
            records = MODULE.parse_colmap_images_txt(path)
        self.assertEqual(
            [(record["image_id"], record["name"]) for record in records],
            [(1, "imgs/a.jpg"), (2, "imgs/b.jpg"), (3, "imgs/c.jpg")],
        )

    def test_parse_colmap_images_txt_rejects_malformed_pose_row(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "images.txt"
            path.write_text("not a pose row\n\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.parse_colmap_images_txt(path)

    def test_load_sparse_models_reads_sorted_model_text_directories(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "0").mkdir()
            (root / "1").mkdir()
            write_synthetic_images_txt(root / "0" / "images.txt", [(1, "imgs/a.jpg"), (2, "imgs/b.jpg"), (3, "imgs/c.jpg")])
            write_synthetic_images_txt(root / "1" / "images.txt", [(4, "imgs/d.jpg")])
            models = MODULE.load_sparse_models(root)
        self.assertEqual([m["model_index"] for m in models], [0, 1])
        self.assertEqual(models[0]["registered_image_ids"], [1, 2, 3])
        self.assertEqual(models[0]["registered_names"], ["imgs/a.jpg", "imgs/b.jpg", "imgs/c.jpg"])
        self.assertEqual(models[1]["registered_names"], ["imgs/d.jpg"])

    def test_load_colmap_database_computes_per_image_match_stats(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "database.db"
            create_synthetic_database(db_path)
            db = MODULE.load_colmap_database(db_path)
        self.assertEqual(db["images"], {1: "imgs/a.jpg", 2: "imgs/b.jpg", 3: "imgs/c.jpg", 4: "imgs/d.jpg"})
        self.assertEqual(db["keypoints"], {1: 100, 2: 200, 3: 300, 4: 400})
        self.assertEqual(db["per_image"][1]["raw_matches_total"], 60)
        self.assertEqual(db["per_image"][1]["raw_match_pairs"], 2)
        self.assertEqual(db["per_image"][1]["verified_inlier_matches_total"], 35)
        self.assertEqual(db["per_image"][1]["verified_pair_count"], 2)
        self.assertEqual(db["per_image"][4]["raw_matches_total"], 40)
        self.assertEqual(db["per_image"][4]["verified_inlier_matches_total"], 20)
        self.assertEqual(db["per_image"][4]["verified_pair_count"], 1)
        self.assertEqual(db["summary"]["total_pairs"], 4)
        self.assertEqual(db["summary"]["pairs_with_raw_matches"], 3)
        self.assertEqual(db["summary"]["pairs_with_verified_inliers"], 3)
        self.assertEqual(db["summary"]["verified_config_counts"], {"2": 1, "3": 1, "6": 1})

    def test_summarize_registration_reports_models_unregistered_and_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "database.db"
            create_synthetic_database(db_path)
            db = MODULE.load_colmap_database(db_path)
        official_names = ["imgs/a.jpg", "imgs/b.jpg", "imgs/c.jpg", "imgs/d.jpg"]
        sparse_models = [
            {"model_index": 0, "path": "model_text/0", "registered_image_ids": [1, 2, 3], "registered_names": ["imgs/a.jpg", "imgs/b.jpg", "imgs/c.jpg"]},
            {"model_index": 1, "path": "model_text/1", "registered_image_ids": [4], "registered_names": ["imgs/d.jpg"]},
        ]
        summary = MODULE.summarize_registration(official_names, db, sparse_models)
        self.assertEqual(summary["best_model_index"], 0)
        self.assertEqual(summary["best_model_registered"], ["imgs/a.jpg", "imgs/b.jpg", "imgs/c.jpg"])
        self.assertEqual(summary["best_model_unregistered"], ["imgs/d.jpg"])
        self.assertEqual(summary["models"][1]["unregistered"], ["imgs/a.jpg", "imgs/b.jpg", "imgs/c.jpg"])
        self.assertEqual(summary["never_registered"], [])
        d = summary["per_image"]["imgs/d.jpg"]
        self.assertFalse(d["registered_in_best_model"])
        self.assertTrue(d["registered_in_any_model"])
        self.assertEqual(d["registered_in_models"], [1])
        self.assertEqual(d["keypoints"], 400)
        self.assertEqual(d["verified_neighbors_registered"], 1)
        self.assertEqual(d["verified_neighbors_unregistered"], 0)
        self.assertEqual(d["verified_inlier_matches_to_registered"], 20)
        self.assertEqual(d["max_verified_inliers_to_registered"], 20)
        graph = summary["graph"]
        self.assertEqual(graph["registered_registered"]["verified_pairs"], 2)
        self.assertEqual(graph["registered_unregistered"]["verified_pairs"], 1)
        self.assertEqual(graph["unregistered_unregistered"]["verified_pairs"], 0)
        self.assertEqual(graph["registered_unregistered"]["verified_inliers_total"], 20)

    def test_parse_mapper_log_extracts_initial_pairs_attempts_and_failures(self) -> None:
        log_text = "\n".join([
            "COMMAND: colmap mapper",
            "I20261217 19:06:50.406103 database_cache.cc:134] Loading matches...",
            "I20261217 19:06:50.409113 database_cache.cc:139]  150 in 0.003s",
            "I20261217 19:06:50.455000 database_cache.cc:155] Loading images...",
            "I20261217 19:06:50.458314 database_cache.cc:239]  26 in 0.049s (connected 26)",
            "I20261217 19:06:50.496466 incremental_pipeline.cc:335] Registering initial image pair #16 and #13",
            "I20261217 19:06:50.496948 incremental_pipeline.cc:349] Global bundle adjustment",
            "I20261217 19:06:51.780155 incremental_pipeline.cc:439] Registering image #12 (num_reg_frames=2)",
            "I20261217 19:06:51.780189 incremental_pipeline.cc:442] => Image sees 74 / 781 points",
            "I20261217 19:06:52.691873 incremental_pipeline.cc:439] Registering image #8 (num_reg_frames=6)",
            "I20261217 19:06:52.691911 incremental_pipeline.cc:442] => Image sees 33 / 400 points",
            "I20261217 19:06:57.521479 incremental_pipeline.cc:597] Keeping successful reconstruction",
            "I20261217 19:06:57.630863 incremental_pipeline.cc:315] => No good initial image pair found.",
            "I20261217 19:06:57.630885 incremental_pipeline.cc:559] Discarding reconstruction due to no initial pair",
            "I20261217 19:06:57.653434 incremental_pipeline.cc:335] Registering initial image pair #19 and #6",
            "I20261217 19:06:57.653623 incremental_pipeline.cc:349] Global bundle adjustment",
            "I20261217 19:06:59.254855 incremental_pipeline.cc:439] Registering image #10 (num_reg_frames=2)",
            "I20261217 19:06:59.254890 incremental_pipeline.cc:442] => Image sees 42 / 152 points",
            "I20261217 19:07:03.506711 incremental_pipeline.cc:439] Registering image #21 (num_reg_frames=7)",
            "I20261217 19:07:03.506746 incremental_pipeline.cc:442] => Image sees 34 / 696 points",
            "I20261217 19:07:03.506991 incremental_pipeline.cc:453] => Could not register, trying another image.",
            "W20261217 19:07:03.009248 levenberg_marquardt_strategy.cc:123] Linear solver failure. Failed to compute a step: Eigen failure.",
            "I20261217 19:07:03.540879 incremental_pipeline.cc:439] Registering image #23 (num_reg_frames=7)",
            "I20261217 19:07:03.540903 incremental_pipeline.cc:442] => Image sees 37 / 473 points",
            "I20261217 19:07:03.558433 incremental_pipeline.cc:43] Retriangulation and Global bundle adjustment",
            "I20261217 19:07:12.021681 incremental_pipeline.cc:597] Keeping successful reconstruction",
        ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mapper.log"
            path.write_text(log_text + "\n", encoding="utf-8")
            summary = MODULE.parse_mapper_log(path)
        self.assertEqual(summary["loaded_matches_pairs"], 150)
        self.assertEqual(summary["images_connected"], 26)
        self.assertEqual(summary["kept_reconstructions"], 2)
        self.assertEqual(summary["discarded_no_initial_pair"], 1)
        self.assertEqual(summary["linear_solver_failures"], 1)
        self.assertEqual(len(summary["reconstructions"]), 2)
        first, second = summary["reconstructions"]
        self.assertEqual(first["initial_pair"], [16, 13])
        self.assertEqual(first["registered_image_ids"], [16, 13, 12, 8])
        self.assertEqual(first["failed_image_ids"], [])
        self.assertTrue(first["kept"])
        self.assertEqual(second["initial_pair"], [19, 6])
        self.assertEqual(second["registered_image_ids"], [19, 6, 10, 23])
        self.assertEqual(second["failed_image_ids"], [21])
        self.assertEqual(second["attempts"][1]["image_id"], 21)
        self.assertFalse(second["attempts"][1]["registered"])
        self.assertEqual(second["attempts"][1]["sees_points"], 34)
        self.assertEqual(second["attempts"][1]["total_points"], 696)

    def test_read_jpeg_dimensions_parses_sof0_without_pil(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.jpg"
            path.write_bytes(make_jpeg(1920, 1080, padding=37))
            width, height = MODULE.read_jpeg_dimensions(path)
        self.assertEqual((width, height), (1920, 1080))

    def test_read_jpeg_dimensions_rejects_non_jpeg(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jpg"
            path.write_bytes(b"not a jpeg")
            with self.assertRaises(ValueError):
                MODULE.read_jpeg_dimensions(path)

    def test_collect_image_properties_reports_dimensions_bytes_and_density(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image_dir = root / "images" / "dslr_images_undistorted"
            image_dir.mkdir(parents=True)
            payload = make_jpeg(400, 300, padding=200)
            (image_dir / "a.jpg").write_bytes(payload)
            props = MODULE.collect_image_properties(root, ["dslr_images_undistorted/a.jpg"])
        record = props["images"]["dslr_images_undistorted/a.jpg"]
        self.assertEqual(record["width"], 400)
        self.assertEqual(record["height"], 300)
        self.assertEqual(record["bytes"], len(payload))
        self.assertAlmostEqual(record["megapixels"], 0.12, places=4)
        self.assertAlmostEqual(record["bytes_per_pixel"], len(payload) / 120000.0, places=4)

    def test_build_evidence_end_to_end_on_synthetic_run(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run_dir = root / "run"
            dataset_root = root / "dataset"
            (run_dir / "model_text" / "0").mkdir(parents=True)
            (run_dir / "model_text" / "1").mkdir(parents=True)
            (run_dir / "logs").mkdir()
            create_synthetic_database(run_dir / "database.db")
            write_synthetic_images_txt(run_dir / "model_text" / "0" / "images.txt", [(1, "imgs/a.jpg"), (2, "imgs/b.jpg"), (3, "imgs/c.jpg")])
            write_synthetic_images_txt(run_dir / "model_text" / "1" / "images.txt", [(4, "imgs/d.jpg")])
            (run_dir / "logs" / "mapper.log").write_text(
                "I20261217 19:06:50.458314 database_cache.cc:239]  4 in 0.049s (connected 4)\n"
                "I20261217 19:06:50.496466 incremental_pipeline.cc:335] Registering initial image pair #1 and #2\n"
                "I20261217 19:06:51.780155 incremental_pipeline.cc:439] Registering image #3 (num_reg_frames=2)\n"
                "I20261217 19:06:51.780189 incremental_pipeline.cc:442] => Image sees 10 / 20 points\n"
                "I20261217 19:06:57.521479 incremental_pipeline.cc:597] Keeping successful reconstruction\n"
                "I20261217 19:06:57.630863 incremental_pipeline.cc:315] => No good initial image pair found.\n"
                "I20261217 19:06:57.630885 incremental_pipeline.cc:559] Discarding reconstruction due to no initial pair\n",
                encoding="utf-8",
            )
            (run_dir / "colmap_manifest.json").write_text(
                json.dumps({
                    "pipeline": "COLMAP_CPU_INDEPENDENT_SPARSE_SFM",
                    "status": "TEST",
                    "registered_images": 3,
                    "best_model": "/run/model_text/0",
                    "models": [{"path": "/run/model_text/0", "registered_images": 3}],
                    "stages": {
                        "feature_extractor": {
                            "command": ["colmap", "feature_extractor", "--SiftExtraction.max_image_size", "1600"],
                            "exit_code": 0,
                            "seconds": 1.0,
                            "stderr_tail": "ignored",
                        },
                        "model_aligner_attempts": [
                            {
                                "command": ["colmap", "model_aligner", "--alignment_max_error", "0.5"],
                                "exit_code": 0,
                                "seconds": 0.1,
                                "max_error": 0.5,
                            }
                        ],
                    },
                }),
                encoding="utf-8",
            )
            (dataset_root / "dslr_calibration_undistorted").mkdir(parents=True)
            (dataset_root / "images" / "dslr_images_undistorted").mkdir(parents=True)
            # Synthetic run names do not have the dslr prefix; keep the calibration names identical to the DB.
            write_synthetic_images_txt(
                dataset_root / "dslr_calibration_undistorted" / "images.txt",
                [(1, "imgs/a.jpg"), (2, "imgs/b.jpg"), (3, "imgs/c.jpg"), (4, "imgs/d.jpg")],
            )
            (dataset_root / "images" / "imgs").mkdir(parents=True)
            for name in ("a.jpg", "b.jpg", "c.jpg", "d.jpg"):
                (dataset_root / "images" / "imgs" / name).write_bytes(make_jpeg(400, 300, padding=10))

            evidence = MODULE.build_evidence(run_dir, dataset_root)
            second = MODULE.build_evidence(run_dir, dataset_root)
            output_path = root / "evidence.json"
            exit_code = MODULE.main([
                "--run-dir", str(run_dir),
                "--dataset-root", str(dataset_root),
                "--output", str(output_path),
            ])
            written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(exit_code, 0)
        self.assertEqual(evidence, second)
        self.assertEqual(evidence, written)
        self.assertEqual(evidence["project_id"], "KYN-LAB")
        self.assertEqual(evidence["code_commit"], MODULE.DEFAULT_CODE_COMMIT)
        self.assertEqual(evidence["official_image_count"], 4)
        self.assertEqual(evidence["best_model_index"], 0)
        self.assertEqual(evidence["best_model_unregistered"], ["imgs/d.jpg"])
        self.assertEqual(evidence["sparse_models"][0]["registered_count"], 3)
        self.assertEqual(evidence["sparse_models"][1]["registered_count"], 1)
        self.assertEqual(evidence["mapper_log"]["kept_reconstructions"], 1)
        self.assertEqual(evidence["mapper_vs_models"][0]["model_only_ids"], [])
        self.assertEqual(evidence["mapper_vs_models"][0]["log_only_ids"], [])
        self.assertEqual(evidence["image_properties"]["images"]["imgs/d.jpg"]["width"], 400)
        self.assertIn("inputs_sha256", evidence)
        self.assertEqual(evidence["run_manifest"]["stages"]["feature_extractor"]["command_flags"]["SiftExtraction.max_image_size"], "1600")
        self.assertEqual(
            evidence["run_manifest"]["model_aligner_attempts"][0]["command_flags"]["alignment_max_error"],
            "0.5",
        )
        self.assertTrue(any("texture" in note.lower() for note in evidence["limitations"]))


if __name__ == "__main__":
    unittest.main()
