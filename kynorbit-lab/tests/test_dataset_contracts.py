"""KF-002 contract tests: dataset / subset / split / benchmark / integrity schemas and semantics."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402

FIXTURES = PROJECT_ROOT / "schemas" / "fixtures"
VALIDATORS = {
    "dataset": contracts.validate_dataset_semantics,
    "dataset_subset": contracts.validate_dataset_subset_semantics,
    "split": contracts.validate_split_semantics,
    "benchmark_definition": contracts.validate_benchmark_semantics,
    "dataset_integrity": contracts.validate_integrity_semantics,
}
NEW_KINDS = set(VALIDATORS)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class NewContractFixturesTests(unittest.TestCase):
    def test_valid_fixtures_validate(self) -> None:
        checked = 0
        for path in sorted((FIXTURES / "valid").glob("*.json")):
            data = load(path)
            kind = data.get("kind")
            if kind not in NEW_KINDS:
                continue
            errors = contracts.validate_manifest(data, kind) + VALIDATORS[kind](data)
            self.assertEqual([], errors, f"{path.name}: {errors}")
            checked += 1
        self.assertGreaterEqual(checked, 5)

    def test_invalid_fixtures_are_rejected(self) -> None:
        checked = 0
        for path in sorted((FIXTURES / "invalid").glob("*.json")):
            data = load(path)
            kind = data.get("kind")
            if kind not in NEW_KINDS:
                continue
            errors = contracts.validate_manifest(data, kind) + VALIDATORS[kind](data)
            self.assertTrue(errors, f"{path.name} must be rejected")
            checked += 1
        self.assertGreaterEqual(checked, 9)


class RepositoryManifestTests(unittest.TestCase):
    def test_all_tracked_subset_manifests_are_v1_valid(self) -> None:
        manifests = sorted((PROJECT_ROOT / "05-datasets" / "manifests").glob("*/*.manifest.json"))
        subsets = [path for path in manifests if load(path).get("kind") == "dataset_subset"]
        datasets = [path for path in manifests if load(path).get("kind") == "dataset"]
        self.assertGreaterEqual(len(subsets), 4)
        self.assertGreaterEqual(len(datasets), 1)
        for path in subsets:
            data = load(path)
            errors = contracts.validate_manifest(data, "dataset_subset") + contracts.validate_dataset_subset_semantics(data)
            self.assertEqual([], errors, f"{path}: {errors}")
        for path in datasets:
            data = load(path)
            errors = contracts.validate_manifest(data, "dataset") + contracts.validate_dataset_semantics(data)
            self.assertEqual([], errors, f"{path}: {errors}")
            for ref in data["subsets"]:
                self.assertTrue((PROJECT_ROOT / ref["manifest_uri"]).is_file(), ref["manifest_uri"])

    def test_held_out_facade_manifest_is_not_marked_preflighted(self) -> None:
        data = load(PROJECT_ROOT / "05-datasets" / "manifests" / "DS-ETH3D" / "facade.manifest.json")
        self.assertEqual("HELD_OUT_FINAL_VALIDATION", data["role"])
        self.assertEqual("NOT_RUN", data["preflight"]["status"])
        self.assertFalse(data["split"]["frozen"])


class SplitAndIntegrityHelperTests(unittest.TestCase):
    def test_split_content_hash_is_deterministic_and_order_independent(self) -> None:
        split = load(FIXTURES / "valid" / "split.valid.json")
        reordered = json.loads(json.dumps(split))
        reordered["groups"]["dev"] = list(reversed(reordered["groups"]["dev"]))
        self.assertEqual(
            contracts.compute_split_content_sha256(split),
            contracts.compute_split_content_sha256(reordered),
        )

    def test_integrity_tree_verification_detects_hash_and_size_mismatch(self) -> None:
        import tempfile

        integrity = load(FIXTURES / "valid" / "dataset-integrity.valid.json")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "images" / "dslr_images_undistorted"
            target.mkdir(parents=True)
            (target / "DSC_0001.JPG").write_bytes(b"x" * 100)
            record = dict(integrity["extracted_files"][0])
            record["sha256"] = contracts.sha256_file(target / "DSC_0001.JPG")
            integrity["extracted_files"] = [record]
            integrity["summary"] = {"file_count": 1, "total_bytes": 100}
            self.assertEqual([], contracts.validate_integrity_tree(root, integrity))
            (target / "DSC_0001.JPG").write_bytes(b"y" * 100)
            errors = contracts.validate_integrity_tree(root, integrity)
            self.assertTrue(any(error.startswith("INTEGRITY_TREE_HASH_MISMATCH") for error in errors))
            (target / "DSC_0001.JPG").write_bytes(b"y" * 50)
            errors = contracts.validate_integrity_tree(root, integrity)
            self.assertTrue(any(error.startswith("INTEGRITY_TREE_SIZE_MISMATCH") for error in errors))

    def test_unsafe_member_paths_are_rejected(self) -> None:
        from kynorbit_lab import datasets

        errors = datasets.validate_archive_members(
            [
                {"path": "../escape.txt", "bytes": 1},
                {"path": "/abs.txt", "bytes": 1},
                {"path": "C:/abs.txt", "bytes": 1},
                {"path": "ok/file.txt", "bytes": 1},
                {"path": "ok/file.txt", "bytes": 1},
                {"path": "ok/link", "bytes": 0, "is_symlink": True},
            ]
        )
        codes = {error.split(" ")[0] for error in errors}
        self.assertIn("ARCHIVE_PATH_TRAVERSAL", codes)
        self.assertIn("ARCHIVE_UNSAFE_PATH", codes)
        self.assertIn("ARCHIVE_DUPLICATE_MEMBER", codes)
        self.assertIn("ARCHIVE_SYMLINK_MEMBER", codes)

    def test_parse_7z_listing_normalizes_and_flags_directories(self) -> None:
        from kynorbit_lab import datasets

        sample = "\n".join(
            [
                "7-Zip 24.09 (x64)",
                "Listing archive: x.7z",
                "",
                "----------",
                "Path = scene\\images\\a.JPG",
                "Size = 12",
                "Folder = -",
                "Attributes = A -rw-r--r--",
                "",
                "Path = scene\\images",
                "Size = 0",
                "Folder = +",
                "Attributes = D drwxr-xr-x",
                "",
            ]
        )
        members = datasets.parse_7z_listing(sample)
        self.assertEqual(["scene/images/a.JPG", "scene/images"], [item["path"] for item in members])
        self.assertEqual(12, members[0]["bytes"])
        self.assertFalse(members[0]["is_dir"])
        self.assertTrue(members[1]["is_dir"])


if __name__ == "__main__":
    unittest.main()
