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


if __name__ == "__main__":
    unittest.main()
