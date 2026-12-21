from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from kynorbit_lab.datasets import (  # noqa: E402
    DatasetError,
    DatasetIntegrityError,
    DatasetLicenseError,
    DatasetNotAcquiredError,
    DatasetResolver,
    find_7z,
)


class FakeResponse:
    def __init__(
        self,
        payload: bytes,
        content_length: int | None = None,
        final_url: str = "https://www.eth3d.net/data/tiny.7z",
        status: int = 200,
    ) -> None:
        self._stream = BytesIO(payload)
        self.status = status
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


def write_manifest(
    project: Path,
    *,
    preflight: str = "NOT_RUN",
    url: str = "https://www.eth3d.net/data/tiny.7z",
    expected_bytes: int | None = None,
    sha256: str | None = None,
    archives: list[dict] | None = None,
    subset_id: str = "tiny",
) -> dict:
    manifest_dir = project / "05-datasets" / "manifests" / "DS-TEST"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    payload = b"tiny-test-archive"
    records = archives or [
        {
            "file": "tiny.7z",
            "url": url,
            "bytes": expected_bytes if expected_bytes is not None else len(payload),
            "sha256": sha256,
            "checksum_source": "LOCAL_HASH_PINNED" if sha256 else "PENDING_FIRST_ACQUISITION",
            "official_checksum": False,
        }
    ]
    manifest = {
        "schema_version": 1,
        "kind": "dataset_subset",
        "dataset_id": "DS-TEST",
        "subset_id": subset_id,
        "dataset_version": "test-v1",
        "title": "Tiny synthetic test subset",
        "collection_mode": "OTHER",
        "tier_assignments": ["SMOKE"],
        "role": "SMOKE",
        "source": {"official_dataset_url": "https://www.eth3d.net/datasets"},
        "rights": {
            "license": "CC BY-NC-SA 4.0",
            "status": "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION",
            "commercial_use_allowed": False,
            "redistribution_allowed": False,
        },
        "archives": records,
        "storage": {
            "managed_relative_path": "datasets/DS-TEST/test-v1",
            "archive_directory": "archives",
            "extracted_directory": "extracted/tiny",
            "legacy_root_relative_path": "legacy/DS-TEST",
            "legacy_archive_directory": "archives",
            "legacy_extracted_directory": "extracted/tiny",
        },
        "integrity": {"status": "UNVERIFIED", "official_sha256_published": False},
        "preflight": {"status": preflight, "required_semantic_content": ["synthetic payload"]},
        "split": {"role": "SMOKE", "split_file": None, "split_sha256": None, "frozen": False},
        "license_gates": {
            "data": "USER_CONFIRMED_RESEARCH_ONLY",
            "code": "NOT_APPLICABLE",
            "model_weights": "NOT_APPLICABLE",
            "annotations": "NOT_APPLICABLE",
            "derivatives": "REQUIRES_REVIEW",
            "redistribution": "BLOCKED",
            "commercial_use": "BLOCKED",
        },
        "known_limitations": ["Synthetic payload only."],
    }
    (manifest_dir / f"{subset_id}.manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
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

    def test_manifest_must_be_v1(self) -> None:
        path = self.project / "05-datasets" / "manifests" / "DS-TEST" / "tiny.manifest.json"
        legacy = json.loads(path.read_text(encoding="utf-8"))
        legacy.pop("schema_version")
        legacy["manifest_schema_version"] = "0.1.0"
        path.write_text(json.dumps(legacy), encoding="utf-8")
        with self.assertRaisesRegex(DatasetError, "schema_version=1"):
            self.resolver.load_subset("DS-TEST", "tiny")

    def test_fetch_requires_explicit_acknowledgement(self) -> None:
        with self.assertRaises(DatasetLicenseError):
            self.resolver.fetch_archives(self.subset, accept_noncommercial=False)

    def test_fetch_rejects_non_https_or_unapproved_host(self) -> None:
        write_manifest(self.project, url="https://example.com/tiny.7z")
        bad_subset = self.resolver.load_subset("DS-TEST", "tiny")
        with self.assertRaisesRegex(DatasetError, "approved HTTPS"):
            self.resolver.fetch_archives(bad_subset, accept_noncommercial=True)

    def test_fetch_rejects_redirect_to_unapproved_host(self) -> None:
        payload = b"tiny-test-archive"
        with self.assertRaisesRegex(DatasetError, "redirected"):
            self.resolver.fetch_archives(
                self.subset,
                accept_noncommercial=True,
                urlopen=lambda *_args, **_kwargs: FakeResponse(
                    payload, final_url="https://example.com/tiny.7z"
                ),
            )

    def test_fetch_writes_atomic_file_and_sidecar(self) -> None:
        payload = b"tiny-test-archive"
        records = self.resolver.fetch_archives(
            self.subset, accept_noncommercial=True, urlopen=lambda *_a, **_k: FakeResponse(payload)
        )
        self.assertEqual(1, len(records))
        destination = self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives" / "tiny.7z"
        self.assertTrue(destination.is_file())
        self.assertFalse(Path(str(destination) + ".partial").exists())
        sidecar = Path(str(destination) + ".sha256")
        self.assertTrue(sidecar.is_file())
        self.assertEqual(records[0].sha256, sidecar.read_text(encoding="utf-8").split()[0])
        self.assertEqual("LOCAL_HASH_PINNED_FIRST_ACQUISITION", records[0].checksum_source)

    def test_fetch_rejects_content_length_mismatch(self) -> None:
        with self.assertRaisesRegex(DatasetIntegrityError, "Content-Length"):
            self.resolver.fetch_archives(
                self.subset,
                accept_noncommercial=True,
                urlopen=lambda *_a, **_k: FakeResponse(b"tiny-test-archive", content_length=5),
            )
        destination = self.data_root / "datasets" / "DS-TEST" / "test-v1" / "archives" / "tiny.7z"
        self.assertFalse(destination.exists())

    def test_fetch_rejects_pinned_sha_mismatch(self) -> None:
        write_manifest(self.project, sha256="a" * 64)
        subset = self.resolver.load_subset("DS-TEST", "tiny")
        with self.assertRaisesRegex(DatasetIntegrityError, "SHA-256 mismatch"):
            self.resolver.fetch_archives(
                subset, accept_noncommercial=True, urlopen=lambda *_a, **_k: FakeResponse(b"tiny-test-archive")
            )

    def test_verify_requires_pinned_hash(self) -> None:
        archive_dir = self.data_root / "legacy" / "DS-TEST" / "archives"
        archive_dir.mkdir(parents=True)
        (archive_dir / "tiny.7z").write_bytes(b"tiny-test-archive")
        with self.assertRaisesRegex(DatasetIntegrityError, "No pinned SHA-256"):
            self.resolver.verify_archives(self.subset)

    def test_resolve_blocked_until_preflight_passed(self) -> None:
        with self.assertRaisesRegex(DatasetError, "semantic preflight"):
            self.resolver.resolve(self.subset, verify_archives=False)

    def test_resolve_uses_legacy_extracted_directory(self) -> None:
        write_manifest(self.project, preflight="PREFLIGHT_PASSED")
        path = self.project / "05-datasets" / "manifests" / "DS-TEST" / "tiny.manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["integrity"]["status"] = "PREFLIGHT_PASSED"
        manifest["archives"][0]["sha256"] = "a" * 64
        manifest["archives"][0]["checksum_source"] = "LOCAL_HASH_PINNED"
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        subset = self.resolver.load_subset("DS-TEST", "tiny")
        extracted = self.data_root / "legacy" / "DS-TEST" / "extracted" / "tiny"
        extracted.mkdir(parents=True)
        resolved = self.resolver.resolve(subset, verify_archives=False)
        self.assertEqual(extracted.resolve(), resolved)

    def _ready_subset_with_integrity_uri(self, report_uri: str) -> tuple[object, Path]:
        write_manifest(self.project, preflight="PREFLIGHT_PASSED")
        manifest_path = self.project / "05-datasets" / "manifests" / "DS-TEST" / "tiny.manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["integrity"]["status"] = "PREFLIGHT_PASSED"
        manifest["integrity"]["integrity_manifest_uri"] = report_uri
        manifest["archives"][0]["sha256"] = "a" * 64
        manifest["archives"][0]["checksum_source"] = "LOCAL_HASH_PINNED"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        subset = self.resolver.load_subset("DS-TEST", "tiny")
        extracted = self.data_root / "legacy" / "DS-TEST" / "extracted" / "tiny"
        extracted.mkdir(parents=True, exist_ok=True)
        return subset, extracted

    def test_resolve_fails_closed_when_declared_integrity_report_is_missing(self) -> None:
        subset, _ = self._ready_subset_with_integrity_uri("05-datasets/reports/DS-TEST/missing.integrity.json")
        with self.assertRaisesRegex(DatasetIntegrityError, "Integrity Manifest is missing"):
            self.resolver.resolve(subset, verify_archives=False)

    def test_resolve_fails_closed_when_declared_integrity_report_is_invalid_json(self) -> None:
        report_uri = "05-datasets/reports/DS-TEST/tiny.integrity.json"
        subset, _ = self._ready_subset_with_integrity_uri(report_uri)
        report_path = self.project / report_uri
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text("{not-json", encoding="utf-8")
        with self.assertRaisesRegex(DatasetIntegrityError, "cannot be read"):
            self.resolver.resolve(subset, verify_archives=False)

    def test_resolve_rejects_integrity_report_symlink_escape(self) -> None:
        report_uri = "05-datasets/reports/DS-TEST/escape.integrity.json"
        subset, _ = self._ready_subset_with_integrity_uri(report_uri)
        report_path = self.project / report_uri
        report_path.parent.mkdir(parents=True, exist_ok=True)
        outside = self.project.parent / f"{self.project.name}-outside.integrity.json"
        outside.write_text("{}", encoding="utf-8")
        try:
            try:
                report_path.symlink_to(outside)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks are unavailable: {exc}")
            with self.assertRaisesRegex(DatasetIntegrityError, "escapes the project root"):
                self.resolver.resolve(subset, verify_archives=False)
        finally:
            outside.unlink(missing_ok=True)

    def test_status_reports_missing_archives(self) -> None:
        status = self.resolver.status(self.subset)
        self.assertFalse(status["archives"][0]["present"])
        self.assertFalse(status["extracted_present"])
        self.assertIn(str(self.data_root), status["data_roots"])


class RealArchivePipelineTests(unittest.TestCase):
    """End-to-end integrity pipeline on a synthetic 7z archive (skipped without 7-Zip)."""

    @classmethod
    def setUpClass(cls) -> None:
        try:
            cls.seven_zip = find_7z()
        except DatasetError:
            cls.seven_zip = None

    def setUp(self) -> None:
        if not self.seven_zip:
            self.skipTest("7-Zip executable not available")
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name)
        self.data_root = self.project / "data"
        self.source = self.project / "source" / "tiny"
        (self.source / "images" / "dslr_images_undistorted").mkdir(parents=True)
        (self.source / "dslr_scan_eval").mkdir(parents=True)
        (self.source / "images" / "dslr_images_undistorted" / "DSC_0001.JPG").write_bytes(b"fake-jpeg-1")
        (self.source / "images" / "dslr_images_undistorted" / "DSC_0002.JPG").write_bytes(b"fake-jpeg-2")
        (self.source / "dslr_scan_eval" / "scan1.ply").write_bytes(b"ply-1")
        (self.source / "dslr_scan_eval" / "scan2.ply").write_bytes(b"ply-2")
        (self.source / "dslr_scan_eval" / "scan_alignment.mlp").write_bytes(b"mlp")
        (self.source / "dslr_calibration_undistorted").mkdir(parents=True)
        (self.source / "dslr_calibration_undistorted" / "cameras.txt").write_text(
            "# comment\n1 PINHOLE 6000 4000 3000 3000 3000 2000\n", encoding="utf-8"
        )
        poses = []
        for index, name in enumerate(["DSC_0001.JPG", "DSC_0002.JPG"], start=1):
            poses.append(f"{index} 1 0 0 0 0 0 0 1 {name}")
            poses.append("1.0 2.0 3.0")
        (self.source / "dslr_calibration_undistorted" / "images.txt").write_text(
            "# comment\n" + "\n".join(poses) + "\n", encoding="utf-8"
        )
        self.archive_path = self.project / "tiny.7z"
        completed = subprocess.run(
            [self.seven_zip, "a", "-y", str(self.archive_path), "tiny"],
            cwd=str(self.source.parent),
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            self.skipTest(f"could not create test archive: {completed.stderr[-300:]}")
        import hashlib

        digest = hashlib.sha256(self.archive_path.read_bytes()).hexdigest()
        manifest = write_manifest(
            self.project,
            expected_bytes=self.archive_path.stat().st_size,
            sha256=digest,
            subset_id="tiny",
        )
        manifest["collection_mode"] = "HIGH_RES_DSLR_MULTI_VIEW"
        manifest["scene"] = {"image_count": 2, "scene_type": "indoor"}
        manifest["role"] = "DEV"
        manifest["split"]["role"] = "DEV"
        path = self.project / "05-datasets" / "manifests" / "DS-TEST" / "tiny.manifest.json"
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        self.resolver = DatasetResolver(project_root=self.project, data_root=self.data_root)
        self.subset = self.resolver.load_subset("DS-TEST", "tiny")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _place_archive(self) -> None:
        archive_dir = self.data_root / "legacy" / "DS-TEST" / "archives"
        archive_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.archive_path, archive_dir / "tiny.7z")

    def test_archive_test_and_member_inventory(self) -> None:
        self._place_archive()
        inventory = self.resolver.test_archives(self.subset)
        self.assertEqual(1, len(inventory))
        members = inventory[0]["members"]
        self.assertTrue(any(item["path"].endswith("DSC_0001.JPG") for item in members))
        self.assertTrue(all("\\" not in item["path"] for item in members))

    def test_safe_extract_then_preflight_reaches_resolvable(self) -> None:
        self._place_archive()
        extracted = self.resolver.safe_extract(self.subset)
        self.assertTrue(extracted.is_dir())
        result = self.resolver.preflight(self.subset)
        self.assertTrue(result["ok"], result["checks"])
        self.assertEqual("RESOLVABLE", result["lifecycle_state"])
        self.assertEqual(2, result["summary"]["image_count"])
        self.assertEqual(2, result["summary"]["pose_count"])
        self.assertEqual(3, result["summary"]["scan_file_count"])
        refreshed = self.resolver.load_subset("DS-TEST", "tiny")
        self.assertEqual("PREFLIGHT_PASSED", refreshed.manifest["preflight"]["status"])
        resolved = self.resolver.resolve(refreshed)
        self.assertEqual(extracted.resolve(), resolved)

    def test_preflight_detects_wrong_image_count(self) -> None:
        self._place_archive()
        self.resolver.safe_extract(self.subset)
        path = self.project / "05-datasets" / "manifests" / "DS-TEST" / "tiny.manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["scene"]["image_count"] = 5
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        subset = self.resolver.load_subset("DS-TEST", "tiny")
        result = self.resolver.preflight(subset, write_reports=False, update_manifest=False)
        self.assertFalse(result["ok"])
        self.assertEqual("FAILED", result["lifecycle_state"])

    def test_safe_extract_refuses_to_overwrite_existing_directory(self) -> None:
        self._place_archive()
        self.resolver.safe_extract(self.subset)
        with self.assertRaisesRegex(DatasetError, "already exists"):
            self.resolver.safe_extract(self.subset)


if __name__ == "__main__":
    unittest.main()
