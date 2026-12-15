from __future__ import annotations

import tempfile
import unittest
import xml.etree.ElementTree as ET
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from prepare_r001_ground_truth_mlp import IDENTITY, prepare_mlp


class PrepareGroundTruthMlpTests(unittest.TestCase):
    def make_scan(self, root: Path, name: str) -> Path:
        folder = root / "ground_truth" / "delivery_area_scan_eval"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_bytes(
            b"ply\nformat binary_little_endian 1.0\nelement vertex 1\n"
            b"property float x\nproperty float y\nproperty float z\nend_header\n" + bytes(12)
        )
        return path

    def test_single_scan_without_alignment_uses_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_scan(root, "scan_eval_0.ply")
            output = root.parent / (root.name + "-identity.mlp")
            report = prepare_mlp(root, output)
            xml = ET.parse(output).getroot()
        mesh = xml.find("./MeshGroup/MLMesh")
        self.assertEqual(report["alignment_mode"], "single_scan_identity_no_alignment_file")
        self.assertEqual(mesh.get("filename"), "/data/ground_truth/delivery_area_scan_eval/scan_eval_0.ply")
        self.assertEqual(" ".join(mesh.findtext("MLMatrix44").split()), " ".join(IDENTITY.split()))

    def test_multiple_scans_without_alignment_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_scan(root, "scan_eval_0.ply")
            self.make_scan(root, "scan_eval_1.ply")
            with self.assertRaisesRegex(ValueError, "refusing to guess"):
                prepare_mlp(root, root.parent / (root.name + "-multiple.mlp"))

    def test_preserves_official_alignment_matrices_for_all_scans(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scan0 = self.make_scan(root, "scan_eval_0.ply")
            scan1 = self.make_scan(root, "scan_eval_1.ply")
            matrix0 = "1 0 0 1 0 1 0 2 0 0 1 3 0 0 0 1"
            matrix1 = "1 0 0 4 0 1 0 5 0 0 1 6 0 0 0 1"
            mlp = root / "scan_alignment.mlp"
            mlp.write_text(
                "<MeshLabProject><MeshGroup>"
                f'<MLMesh label="first" filename="{scan0.relative_to(root).as_posix()}"><MLMatrix44>{matrix0}</MLMatrix44></MLMesh>'
                f'<MLMesh label="second" filename="{scan1.relative_to(root).as_posix()}"><MLMatrix44>{matrix1}</MLMatrix44></MLMesh>'
                "</MeshGroup></MeshLabProject>",
                encoding="utf-8",
            )
            output = root.parent / (root.name + "-aligned.mlp")
            report = prepare_mlp(root, output)
            xml = ET.parse(output).getroot()
        meshes = xml.findall("./MeshGroup/MLMesh")
        self.assertEqual(report["alignment_mode"], "official_scan_alignment_mlp_preserved")
        self.assertEqual(len(meshes), 2)
        self.assertEqual(" ".join(meshes[0].findtext("MLMatrix44").split()), matrix0)
        self.assertEqual(" ".join(meshes[1].findtext("MLMatrix44").split()), matrix1)
        self.assertTrue(meshes[0].get("filename").startswith("/data/"))

    def test_rejects_alignment_missing_one_scan_transform(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scan0 = self.make_scan(root, "scan_eval_0.ply")
            self.make_scan(root, "scan_eval_1.ply")
            mlp = root / "scan_alignment.mlp"
            mlp.write_text(
                "<MeshLabProject><MeshGroup>"
                f'<MLMesh label="first" filename="{scan0.name}"><MLMatrix44>{IDENTITY}</MLMatrix44></MLMesh>'
                "</MeshGroup></MeshLabProject>",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "lacks transforms"):
                prepare_mlp(root, root.parent / (root.name + "-missing.mlp"))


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
            for name in (
                "delivery_area_dslr_undistorted.7z",
                "delivery_area_dslr_scan_eval.7z",
            ):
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
            for name in (
                "delivery_area_dslr_undistorted.7z",
                "delivery_area_dslr_scan_eval.7z",
            ):
                archive = archives_dir / name
                archive.write_bytes(b"before")
                records.append({
                    "path": str(archive),
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                })
            (archives_dir / "download_manifest.json").write_text(json.dumps({
                "dataset_id":"DS-ETH3D",
                "license":"CC BY-NC-SA 4.0",
                "license_acknowledgement":{"confirmed_by_user":True,"scope":"non-commercial experimentation only"},
                "required_files":records,
            }), encoding="utf-8")
            (archives_dir / "delivery_area_dslr_scan_eval.7z").write_bytes(b"after")
            with self.assertRaisesRegex(ValueError, "byte-size mismatch|SHA-256 mismatch"):
                load_license_manifest(data_root, archives_dir / "download_manifest.json")



if __name__ == "__main__":
    unittest.main()
