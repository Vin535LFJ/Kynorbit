from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "download_eth3d.py"
EXPECTED_ARCHIVES = {
    "delivery_area_dslr_undistorted.7z",
    "delivery_area_dslr_scan_eval.7z",
}


class DownloadEth3DGuardTests(unittest.TestCase):
    def run_downloader(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )

    def test_requires_explicit_license_acknowledgement(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_downloader("--output", str(Path(directory) / "data"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("--accept-license", result.stderr)

    def test_dry_run_lists_two_archives_and_embedded_calibration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_downloader(
                "--output", str(Path(directory) / "data"), "--accept-license", "--dry-run"
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["license"], "CC BY-NC-SA 4.0")
        self.assertEqual(set(payload["files"]), EXPECTED_ARCHIVES)
        self.assertIn("calibration_layout_reference", payload)
        self.assertEqual(payload["archive_layout"]["calibration_included_in"], "delivery_area_dslr_undistorted.7z")
        self.assertEqual(payload["archive_layout"]["reference_scans"], ["scan1.ply", "scan2.ply"])

    def test_refuses_output_inside_git_worktree(self) -> None:
        destination = PROJECT_ROOT / "data" / "must-not-be-created"
        result = self.run_downloader(
            "--output", str(destination), "--accept-license", "--dry-run"
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the Git working tree", result.stderr)
        self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
