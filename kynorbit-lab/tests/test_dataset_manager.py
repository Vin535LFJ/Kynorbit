from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from kynorbit_lab.datasets import (  # noqa: E402
    DatasetError,
    DatasetIntegrityError,
    DatasetNotAcquiredError,
    DatasetResolver,
)


class FakeResponse:
    def __init__(
        self,
        payload: bytes,
        content_length: int | None = None,
        final_url: str = "https://www.eth3d.net/data/tiny.7z",
    ) -> None:
        self._stream = BytesIO(payload)
        self.status = 200
        self.headers = {"Content-Length": str(content_length if content_length is not None else len(payload))}
        self.final_url = final_url

    def geturl(self) -> str:
        return self.final_url

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args) -> None:
        return None

    def read(self, size: int = -1) -> bytes:
        return self._stream.read(size)


def write_manifest(project: Path, *, preflight: str = "NOT_RUN", url: str = "https://www.eth3d.net/data/tiny.7z") -> dict:
    manifest_dir = project / "05-datasets" / "manifests" / "DS-TEST"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    payload = b"tiny-test-archive"
    manifest = {
        "manifest_schema_version": "0.1.0",
        "manifest_type": "dataset-subset",
        "dataset_id": "DS-TEST",
        "subset_id": "tiny",
        "dataset_version": "test-v1",
        "rights": {
            "license": "CC BY-NC-SA 4.0",
            "project_scope_status": "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION",
        },
        "acquisition": {
            "status": "SOURCE_LINKED",
            "archives": [
                {
                    "file": "tiny.7z",
                    "url": url,
                    "expected_bytes": len(payload),
                    "sha256": None,
                }
            ],
            "local_storage": {
                "managed_relative_path": "datasets/DS-TEST/test-v1",
                "archive_directory": "archives",
                "extracted_directory": "extracted/tiny",
                "legacy_root_relative_path": "legacy/DS-TEST",
                "legacy_archive_directory": "archives",
                "legacy_extracted_directory": "extracted/tiny",
            },
        },
        "integrity": {"status": "SOURCE_METADATA_CHECKED"},
        "preflight": {"status": preflight},
    }
    (manifest_dir / "tiny.manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest


class DatasetResolverTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name)
        write_manifest(self.project)
        self.data_root = self.project / "data"
        self.resolver = DatasetResolver(project_root=self.project, data_root=self.data_root)
        self.subset = self.resolver.load_subset("DS-TEST", "tiny")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_list_subsets_reads_tracked_manifests(self) -> None:
        rows = self.resolver.list_subsets()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["dataset_id"], "DS-TEST")
        self.assertEqual(rows[0]["subset_id"], "tiny")
        self.assertEqual(rows[0]["preflight_status"], "NOT_RUN")

    def test_fetch_requires_explicit_acknowledgement(self) -> None:
        with self.assertRaisesRegex(DatasetError, "explicit"):
            self.resolver.fetch_archives(self.subset, accept_noncommercial=False)

    def test_fetch_rejects_non_https_or_unapproved_host(self) -> None:
        write_manifest(self.project, url="https://example.com/tiny.7z")
        bad_subset = self.resolver.load_subset("DS-TEST", "tiny")
        with self.assertRaisesRegex(DatasetError, "approved HTTPS"):
            self.resolver.fetch_archives(bad_subset, accept_noncommercial=True)

    def test_fetch_rejects_redirect_to_unapproved_host(self) -> None:
        payload = b"tiny-test-archive"
        with patch(
            "kynorbit_lab.datasets.urllib.request.urlopen",
            return_value=FakeResponse(
                payload, final_url="https://example.com/tiny.7z"
            ),
        ):
            with self.assertRaisesRegex(DatasetError, "redirected to an unapproved source"):
                self.resolver.fetch_archives(self.subset, accept_noncommercial=True)
        archive = self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives" / "tiny.7z"
        self.assertFalse(archive.exists())
        self.assertFalse(Path(str(archive) + ".partial").exists())

    def test_fetch_downloads_atomically_and_pins_sha256(self) -> None:
        payload = b"tiny-test-archive"
        with patch(
            "kynorbit_lab.datasets.urllib.request.urlopen",
            return_value=FakeResponse(payload),
        ):
            rows = self.resolver.fetch_archives(self.subset, accept_noncommercial=True)

        archive = self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives" / "tiny.7z"
        digest = hashlib.sha256(payload).hexdigest()
        self.assertTrue(archive.is_file())
        self.assertEqual(archive.read_bytes(), payload)
        self.assertFalse(Path(str(archive) + ".partial").exists())
        self.assertEqual(Path(str(archive) + ".sha256").read_text().split()[0], digest)
        self.assertEqual(rows[0].sha256, digest)
        state = json.loads((archive.parents[1] / "acquisition-state.json").read_text())
        self.assertEqual(state["acquisition_state"], "ARCHIVES_DOWNLOADED_HASHED_PREFLIGHT_PENDING")

    def test_fetch_rejects_content_length_mismatch(self) -> None:
        payload = b"tiny-test-archive"
        with patch(
            "kynorbit_lab.datasets.urllib.request.urlopen",
            return_value=FakeResponse(payload, content_length=len(payload) + 5),
        ):
            with self.assertRaises(DatasetIntegrityError):
                self.resolver.fetch_archives(self.subset, accept_noncommercial=True)
        archive = self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives" / "tiny.7z"
        self.assertFalse(archive.exists())
        self.assertFalse(Path(str(archive) + ".partial").exists())

    def test_verify_checks_size_and_sidecar_hash(self) -> None:
        payload = b"tiny-test-archive"
        archive_dir = (
            self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives"
        )
        archive_dir.mkdir(parents=True)
        archive = archive_dir / "tiny.7z"
        archive.write_bytes(payload)
        digest = hashlib.sha256(payload).hexdigest()
        Path(str(archive) + ".sha256").write_text(f"{digest}  tiny.7z\n")

        verified = self.resolver.verify_archives(self.subset)
        self.assertEqual(verified[0].sha256, digest)
        self.assertEqual(verified[0].size_bytes, len(payload))

    def test_verify_rejects_corrupted_archive(self) -> None:
        archive_dir = (
            self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives"
        )
        archive_dir.mkdir(parents=True)
        archive = archive_dir / "tiny.7z"
        archive.write_bytes(b"corrupt")
        Path(str(archive) + ".sha256").write_text("0" * 64 + "  tiny.7z\n")
        with self.assertRaises(DatasetIntegrityError):
            self.resolver.verify_archives(self.subset)

    def test_resolve_refuses_data_without_semantic_preflight(self) -> None:
        with self.assertRaisesRegex(DatasetError, "has not passed semantic preflight"):
            self.resolver.resolve(self.subset)

    def test_resolve_supports_legacy_data_root_after_preflight(self) -> None:
        manifest_path = self.subset.manifest_path
        manifest = json.loads(manifest_path.read_text())
        manifest["preflight"]["status"] = "PREFLIGHT_PASSED_TEST_FIXTURE"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        legacy = self.data_root / "legacy" / "DS-TEST"
        archives = legacy / "archives"
        extracted = legacy / "extracted" / "tiny"
        archives.mkdir(parents=True)
        extracted.mkdir(parents=True)
        payload = b"tiny-test-archive"
        archive = archives / "tiny.7z"
        archive.write_bytes(payload)
        Path(str(archive) + ".sha256").write_text(
            f"{hashlib.sha256(payload).hexdigest()}  tiny.7z\n"
        )

        subset = self.resolver.load_subset("DS-TEST", "tiny")
        self.assertEqual(self.resolver.resolve(subset), extracted.resolve())

    def test_rejects_manifest_path_traversal(self) -> None:
        manifest_path = self.subset.manifest_path
        manifest = json.loads(manifest_path.read_text())
        manifest["acquisition"]["local_storage"]["managed_relative_path"] = "../outside"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        subset = self.resolver.load_subset("DS-TEST", "tiny")
        with self.assertRaisesRegex(DatasetError, "Path traversal"):
            self.resolver.fetch_archives(subset, accept_noncommercial=True)


if __name__ == "__main__":
    unittest.main()
