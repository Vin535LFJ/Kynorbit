from __future__ import annotations

import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from run_r001_mvs import (
    parse_evaluator_metrics,
    prepare_colmap_inputs,
    load_license_manifest,
    docker_mount_source,
    fusion_input_type_for_patch_match,
)


def make_inputs(root: Path) -> dict:
    image_dir = root / "images" / "dslr_images_undistorted"
    calibration_dir = root / "dslr_calibration_undistorted"
    image_dir.mkdir(parents=True)
    calibration_dir.mkdir(parents=True)
    names = [f"image_{index:02d}.JPG" for index in range(44)]
    for name in names:
        (image_dir / name).write_bytes(bytes((0xFF, 0xD8, 0xFF)) + b"fixture")
    (calibration_dir / "cameras.txt").write_text(
        "1 PINHOLE 1920 1080 1000 1000 960 540\n", encoding="utf-8"
    )
    rows = ["# synthetic COLMAP text model"]
    for index, name in enumerate(names, start=1):
        rows.append(f"{index} 1 0 0 0 0 0 0 1 {name}")
        rows.append("")
    (calibration_dir / "images.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return {
        "images": {"directory": str(image_dir)},
        "calibration": {"directory": str(calibration_dir)},
    }


class PrepareColmapInputsTests(unittest.TestCase):
    def test_prepares_44_named_images_and_three_file_model(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            validation = make_inputs(root)
            result = prepare_colmap_inputs(root / "workspace", validation)
            model = Path(result["model_directory"])
            images = Path(result["image_directory"])
            self.assertEqual(result["image_count"], 44)
            self.assertTrue((model / "cameras.txt").is_file())
            self.assertTrue((model / "images.txt").is_file())
            self.assertTrue((model / "points3D.txt").is_file())
            self.assertEqual(result["points3d_mode"], "empty_file_no_sparse_points_supplied")
            self.assertEqual(len(list(images.glob("*.JPG"))), 44)

    def test_accepts_user_supplied_aligned_text_model(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            validation = make_inputs(root)
            source_model = root / "aligned_model_text"
            source_model.mkdir()
            calibration = Path(validation["calibration"]["directory"])
            for name in ("cameras.txt", "images.txt"):
                (source_model / name).write_bytes((calibration / name).read_bytes())
            result = prepare_colmap_inputs(root / "workspace", validation, source_model)
            self.assertEqual(result["model_source_kind"], "USER_SUPPLIED_COLMAP_TEXT_MODEL")
            self.assertEqual(result["model_source_directory"], str(source_model.resolve()))
            self.assertEqual(result["image_count"], 44)
            self.assertTrue((Path(result["model_directory"]) / "points3D.txt").is_file())
            self.assertEqual(result["points3d_mode"], "empty_file_no_sparse_points_supplied")
            import hashlib
            expected_sha = hashlib.sha256((source_model / "cameras.txt").read_bytes()).hexdigest()
            self.assertEqual(result["model_source_files"]["cameras.txt"]["sha256"], expected_sha)

    def test_rejects_custom_model_without_text_camera_and_image_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            validation = make_inputs(root)
            empty_model = root / "empty_model"
            empty_model.mkdir()
            with self.assertRaisesRegex(ValueError, "cameras.txt and images.txt"):
                prepare_colmap_inputs(root / "workspace", validation, empty_model)

    def test_maps_patch_match_consistency_to_matching_fusion_input_type_for_patch_match(self) -> None:
        self.assertEqual(fusion_input_type_for_patch_match(True), "geometric")
        self.assertEqual(fusion_input_type_for_patch_match(False), "photometric")

    def test_parses_official_evaluator_metrics_by_tolerance(self) -> None:
        stdout = (
            "Tolerances: 0.01 0.02 0.05\n"
            "Completenesses: 0.80 0.70 0.50\n"
            "Accuracies: 0.90 0.85 0.75\n"
            "F1-scores: 0.8470588 0.7692308 0.6\n"
        )
        report = parse_evaluator_metrics(stdout)
        self.assertEqual(len(report["by_tolerance"]), 3)
        self.assertAlmostEqual(report["headline_2cm"]["f1_score"], 0.7692308)
        self.assertAlmostEqual(report["headline_2cm"]["tolerance_m"], 0.02)

    def test_rejects_unsafe_colmap_image_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            validation = make_inputs(root)
            poses = Path(validation["calibration"]["directory"]) / "images.txt"
            content = poses.read_text(encoding="utf-8")
            poses.write_text(content.replace("image_00.JPG", "../image_00.JPG"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unsafe image path"):
                prepare_colmap_inputs(root / "workspace", validation)


    def test_loads_current_two_archive_manifest_and_verifies_sha256(self) -> None:
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_root = root / "delivery_area"
            data_root.mkdir()
            archives_dir = root / "archives"
            archives_dir.mkdir()
            records = []
            for name in ("delivery_area_dslr_undistorted.7z", "delivery_area_dslr_scan_eval.7z"):
                archive = archives_dir / name
                archive.write_bytes(b"fixture-" + name.encode("ascii"))
                records.append({
                    "url": "https://www.eth3d.net/data/" + name,
                    "path": str(archive),
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "status": "downloaded",
                })
            manifest_path = archives_dir / "download_manifest.json"
            manifest_path.write_text(json.dumps({
                "dataset_id": "DS-ETH3D",
                "license": "CC BY-NC-SA 4.0",
                "license_acknowledgement": {
                    "confirmed_by_user": True,
                    "scope": "non-commercial experimentation only",
                },
                "downloaded_at_utc": "2026-12-15T00:00:00Z",
                "required_files": records,
            }), encoding="utf-8")
            report = load_license_manifest(data_root, manifest_path)
        self.assertEqual(report["license"], "CC BY-NC-SA 4.0")
        self.assertEqual(len(report["archives"]), 2)

    def test_rejects_modified_archive_against_manifest_sha256(self) -> None:
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_root = root / "delivery_area"
            data_root.mkdir()
            archives_dir = root / "archives"
            archives_dir.mkdir()
            records = []
            for name in ("delivery_area_dslr_undistorted.7z", "delivery_area_dslr_scan_eval.7z"):
                archive = archives_dir / name
                archive.write_bytes(b"before")
                records.append({
                    "path": str(archive),
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                })
            manifest_path = archives_dir / "download_manifest.json"
            manifest_path.write_text(json.dumps({
                "dataset_id": "DS-ETH3D",
                "license": "CC BY-NC-SA 4.0",
                "license_acknowledgement": {
                    "confirmed_by_user": True,
                    "scope": "non-commercial experimentation only",
                },
                "required_files": records,
            }), encoding="utf-8")
            (archives_dir / "delivery_area_dslr_scan_eval.7z").write_bytes(b"after-with-different-length")
            with self.assertRaisesRegex(ValueError, "byte-size mismatch|SHA-256 mismatch"):
                load_license_manifest(data_root, manifest_path)

    def test_loads_office_scene_manifest_and_reports_scene(self) -> None:
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_root = root / "office"
            data_root.mkdir()
            archives_dir = root / "archives"
            archives_dir.mkdir()
            records = []
            for name in ("office_dslr_undistorted.7z", "office_dslr_scan_eval.7z"):
                archive = archives_dir / name
                archive.write_bytes(b"fixture-" + name.encode("ascii"))
                records.append({
                    "url": "https://www.eth3d.net/data/" + name,
                    "path": str(archive),
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "status": "downloaded",
                })
            manifest_path = archives_dir / "download_manifest.json"
            manifest_path.write_text(json.dumps({
                "dataset_id": "DS-ETH3D",
                "scene": "office",
                "license": "CC BY-NC-SA 4.0",
                "license_acknowledgement": {
                    "confirmed_by_user": True,
                    "scope": "non-commercial experimentation only",
                },
                "required_files": records,
            }), encoding="utf-8")
            report = load_license_manifest(data_root, manifest_path)
        self.assertEqual(report["scene"], "office")
        self.assertEqual(len(report["archives"]), 2)

    def test_rejects_delivery_area_archives_for_office_scene(self) -> None:
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_root = root / "office"
            data_root.mkdir()
            archives_dir = root / "archives"
            archives_dir.mkdir()
            records = []
            for name in ("delivery_area_dslr_undistorted.7z", "delivery_area_dslr_scan_eval.7z"):
                archive = archives_dir / name
                archive.write_bytes(b"fixture-" + name.encode("ascii"))
                records.append({
                    "path": str(archive),
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                })
            manifest_path = archives_dir / "download_manifest.json"
            manifest_path.write_text(json.dumps({
                "dataset_id": "DS-ETH3D",
                "scene": "office",
                "license": "CC BY-NC-SA 4.0",
                "license_acknowledgement": {
                    "confirmed_by_user": True,
                    "scope": "non-commercial experimentation only",
                },
                "required_files": records,
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "office archives"):
                load_license_manifest(data_root, manifest_path)

    def test_docker_mount_source_can_format_windows_drive_paths(self) -> None:
        value = docker_mount_source(Path("C:/KynorbitData/ETH3D"), windows=True)
        self.assertNotIn("\\\\", value)
        self.assertRegex(value, r"^[A-Za-z]:/")


if __name__ == "__main__":
    unittest.main()
