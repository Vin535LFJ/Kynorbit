from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "validate_r001_dataset.py"


def make_fixture(
    root: Path,
    camera_model: str = "PINHOLE",
    scene_name: str = "delivery_area",
    image_count: int = 44,
) -> Path:
    scene = root / scene_name
    image_dir = scene / "images" / "dslr_images_undistorted"
    calibration_dir = scene / "dslr_calibration_undistorted"
    scan_dir = scene / "dslr_scan_eval"
    image_dir.mkdir(parents=True)
    calibration_dir.mkdir(parents=True)
    scan_dir.mkdir(parents=True)

    names = [f"image_{index:02d}.JPG" for index in range(image_count)]
    for name in names:
        (image_dir / name).write_bytes(bytes((0xFF, 0xD8, 0xFF)) + b"synthetic-image-placeholder")

    (calibration_dir / "cameras.txt").write_text(
        f"1 {camera_model} 1920 1080 1000 1000 960 540\n", encoding="utf-8"
    )
    rows = ["# synthetic COLMAP text model"]
    for index, name in enumerate(names, start=1):
        rows.append(
            f"{index} 1 0 0 0 0 0 0 1 dslr_images_undistorted/{name}"
        )
        rows.append("")
    (calibration_dir / "images.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    ply_bytes = (
        b"ply\nformat binary_little_endian 1.0\nelement vertex 3\n"
        b"property float x\nproperty float y\nproperty float z\nend_header\n" + bytes(36)
    )
    (scan_dir / "scan1.ply").write_bytes(ply_bytes)
    (scan_dir / "scan2.ply").write_bytes(ply_bytes)
    identity = "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"
    mlp = (
        "<!DOCTYPE MeshLabDocument>\n<MeshLabProject><MeshGroup>"
        f"<MLMesh label=\"scan1.ply\" filename=\"scan1.ply\"><MLMatrix44>{identity}</MLMatrix44></MLMesh>"
        f"<MLMesh label=\"scan2.ply\" filename=\"scan2.ply\"><MLMatrix44>{identity}</MLMatrix44></MLMesh>"
        "</MeshGroup></MeshLabProject>\n"
    )
    (scan_dir / "scan_alignment.mlp").write_text(mlp, encoding="utf-8")
    return scene


class R001DatasetPreflightTests(unittest.TestCase):
    def run_validator(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--data-root", str(root)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )

    def test_accepts_complete_44_image_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PREFLIGHT_PASS_NOT_RECONSTRUCTED", result.stdout)
        self.assertIn('"matched_image_count": 44', result.stdout)
        self.assertIn('"vertex_count": 3', result.stdout)
        self.assertIn('"reference_scan_alignment"', result.stdout)
        self.assertIn('"scan1.ply"', result.stdout)
        self.assertIn('"scan2.ply"', result.stdout)

    def test_validates_office_scene_using_manifest_image_count(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory), scene_name="office", image_count=26)
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"scene": "office"', result.stdout)
        self.assertIn('"matched_image_count": 26', result.stdout)

    def test_validates_courtyard_scene_using_manifest_image_count(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory), scene_name="courtyard", image_count=38)
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"scene": "courtyard"', result.stdout)
        self.assertIn('"matched_image_count": 38', result.stdout)

    def test_rejects_office_scene_with_wrong_image_count(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory), scene_name="office", image_count=25)
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Expected 26 undistorted images, found 25", result.stdout)

    def test_rejects_non_pinhole_undistorted_calibration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory), camera_model="THIN_PRISM_FISHEYE")
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("expected PINHOLE", result.stdout)

    def test_rejects_missing_image_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            image = root / "images" / "dslr_images_undistorted" / "image_43.JPG"
            image.unlink()
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Expected 44 undistorted images, found 43", result.stdout)


    def test_rejects_calibration_reference_to_missing_filename(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            pose_file = root / "dslr_calibration_undistorted" / "images.txt"
            content = pose_file.read_text(encoding="utf-8")
            pose_file.write_text(content.replace("image_43.JPG", "missing_43.JPG"), encoding="utf-8")
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("references image files that are not present", result.stdout)

    def test_rejects_alignment_missing_scan2_transform(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            mlp_path = root / "dslr_scan_eval" / "scan_alignment.mlp"
            content = mlp_path.read_text(encoding="utf-8")
            scan2_entry = (
                '<MLMesh label="scan2.ply" filename="scan2.ply">'
                '<MLMatrix44>1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</MLMatrix44>'
                '</MLMesh>'
            )
            mlp_path.write_text(content.replace(scan2_entry, ""), encoding="utf-8")
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must contain exactly one transform for scan1.ply and scan2.ply", result.stdout)

    def test_rejects_unexpected_third_scan_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            (root / "dslr_scan_eval" / "scan3.ply").write_bytes(b"unexpected")
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must contain exactly scan1.ply and scan2.ply", result.stdout)

    def test_rejects_missing_scan_alignment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            (root / "dslr_scan_eval" / "scan_alignment.mlp").unlink()
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing scan alignment file", result.stdout)

    def test_rejects_scan_alignment_with_missing_ply(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            (root / "dslr_scan_eval" / "scan1.ply").unlink()
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must contain exactly scan1.ply and scan2.ply", result.stdout)

    def test_refuses_dataset_inside_git_worktree(self) -> None:
        result = self.run_validator(PROJECT_ROOT)
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the Git worktree", result.stdout)


if __name__ == "__main__":
    unittest.main()
