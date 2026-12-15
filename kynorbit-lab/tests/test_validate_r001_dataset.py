from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "validate_r001_dataset.py"


def make_fixture(root: Path, camera_model: str = "PINHOLE") -> Path:
    scene = root / "delivery_area"
    image_dir = scene / "images" / "dslr_images_undistorted"
    calibration_dir = scene / "dslr_calibration_undistorted"
    scan_dir = scene / "ground_truth" / "delivery_area_dslr_scan_eval"
    image_dir.mkdir(parents=True)
    calibration_dir.mkdir(parents=True)
    scan_dir.mkdir(parents=True)

    names = [f"image_{index:02d}.JPG" for index in range(44)]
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
    (scan_dir / "delivery_area_scan_eval.ply").write_bytes(
        b"ply\nformat binary_little_endian 1.0\nelement vertex 3\n"
        b"property float x\nproperty float y\nproperty float z\nend_header\n"
    )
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

    def test_rejects_non_pinhole_undistorted_calibration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory), camera_model="THIN_PRISM_FISHEYE")
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("expected PINHOLE", result.stdout)

    def test_rejects_missing_image_pose_match(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = make_fixture(Path(directory))
            image = root / "images" / "dslr_images_undistorted" / "image_43.JPG"
            image.unlink()
            result = self.run_validator(root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Expected 44 undistorted images, found 43", result.stdout)


if __name__ == "__main__":
    unittest.main()
