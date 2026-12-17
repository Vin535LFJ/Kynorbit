"""Manifest-driven dataset discovery, integrity checking and explicit downloads.

This module never downloads data implicitly. A caller must invoke fetch_archives()
with an explicit non-commercial license acknowledgement. Resolution is blocked
until the tracked subset manifest says that semantic preflight has passed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from typing import Any
from urllib.parse import urlparse


class DatasetError(RuntimeError):
    """Base error for dataset registry, acquisition and resolution failures."""


class DatasetNotAcquiredError(DatasetError):
    """Raised when a requested subset has not been downloaded."""


class DatasetIntegrityError(DatasetError):
    """Raised when a local dataset archive is incomplete or corrupt."""


@dataclass(frozen=True)
class DatasetSubset:
    dataset_id: str
    subset_id: str
    version: str
    manifest_path: Path
    manifest: dict[str, Any]


@dataclass(frozen=True)
class VerifiedArchive:
    file_name: str
    path: Path
    size_bytes: int
    sha256: str
    checksum_source: str


class DatasetResolver:
    """Resolve data by Dataset ID / subset / version, never by user-specific paths."""

    ALLOWED_DOWNLOAD_HOSTS = {"www.eth3d.net"}

    def __init__(
        self,
        project_root: Path | str | None = None,
        data_root: Path | str | None = None,
    ) -> None:
        self.project_root = (
            Path(project_root).expanduser().resolve()
            if project_root is not None
            else Path(__file__).resolve().parents[3]
        )
        configured_root = data_root or os.environ.get("KYNORBIT_DATA_ROOT")
        self.data_root = (
            Path(configured_root).expanduser().resolve()
            if configured_root
            else (self.project_root / "data").resolve()
        )
        self.manifest_root = self.project_root / "05-datasets" / "manifests"

    @staticmethod
    def _validate_id(value: str, label: str) -> str:
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            raise DatasetError(f"Invalid {label}: {value!r}")
        return value

    @staticmethod
    def _safe_child(root: Path, relative: str, label: str) -> Path:
        if not isinstance(relative, str) or not relative.strip():
            raise DatasetError(f"Missing relative path for {label}")
        windows_path = PureWindowsPath(relative)
        rel_path = Path(relative)
        if rel_path.is_absolute() or windows_path.is_absolute() or windows_path.drive:
            raise DatasetError(f"Absolute path is forbidden for {label}: {relative}")
        if ".." in rel_path.parts or ".." in windows_path.parts:
            raise DatasetError(f"Path traversal is forbidden for {label}: {relative}")
        resolved_root = root.resolve()
        resolved = (resolved_root / rel_path).resolve()
        try:
            resolved.relative_to(resolved_root)
        except ValueError as exc:
            raise DatasetError(f"Path escapes configured data root for {label}: {relative}") from exc
        return resolved

    def load_subset(self, dataset_id: str, subset_id: str, version: str | None = None) -> DatasetSubset:
        dataset_id = self._validate_id(dataset_id, "dataset ID")
        subset_id = self._validate_id(subset_id, "subset ID")
        path = self.manifest_root / dataset_id / f"{subset_id}.manifest.json"
        if not path.is_file():
            raise DatasetError(f"Dataset subset manifest not found: {path}")
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DatasetError(f"Cannot read dataset manifest {path}: {exc}") from exc

        if manifest.get("dataset_id") != dataset_id or manifest.get("subset_id") != subset_id:
            raise DatasetError(f"Manifest identity does not match requested {dataset_id}/{subset_id}")
        declared_version = manifest.get("dataset_version")
        if not declared_version:
            raise DatasetError(f"Manifest has no dataset_version: {path}")
        if version is not None and version != declared_version:
            raise DatasetError(
                f"Requested version {version!r} does not match pinned version {declared_version!r}"
            )
        return DatasetSubset(dataset_id, subset_id, declared_version, path, manifest)

    def list_subsets(self) -> list[dict[str, str]]:
        records: list[dict[str, str]] = []
        if not self.manifest_root.is_dir():
            return records
        for path in sorted(self.manifest_root.glob("*/*.manifest.json")):
            try:
                item = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            acquisition = item.get("acquisition", {})
            preflight = item.get("preflight", {})
            records.append(
                {
                    "dataset_id": str(item.get("dataset_id", "")),
                    "subset_id": str(item.get("subset_id", "")),
                    "version": str(item.get("dataset_version", "")),
                    "acquisition_status": str(acquisition.get("status", "UNKNOWN")),
                    "integrity_status": str(item.get("integrity", {}).get("status", "UNKNOWN")),
                    "preflight_status": str(preflight.get("status", "UNKNOWN")),
                    "manifest": path.relative_to(self.project_root).as_posix(),
                }
            )
        return records

    def _managed_root(self, subset: DatasetSubset) -> Path:
        local = subset.manifest.get("acquisition", {}).get("local_storage", {})
        relative = local.get("managed_relative_path")
        if not relative:
            raise DatasetError(f"Manifest has no managed_relative_path: {subset.manifest_path}")
        return self._safe_child(self.data_root, relative, "managed dataset directory")

    def _archive_directories(self, subset: DatasetSubset) -> list[Path]:
        local = subset.manifest.get("acquisition", {}).get("local_storage", {})
        directories: list[Path] = []
        legacy_root = local.get("legacy_root_relative_path")
        if legacy_root:
            root = self._safe_child(self.data_root, legacy_root, "legacy dataset root")
            legacy_archives = local.get("legacy_archive_directory", "archives")
            directories.append(self._safe_child(root, legacy_archives, "legacy archive directory"))
        managed_root = self._managed_root(subset)
        directories.append(
            self._safe_child(managed_root, local.get("archive_directory", "archives"), "archive directory")
        )
        return directories

    @staticmethod
    def _read_sidecar(path: Path) -> str | None:
        sidecar = Path(str(path) + ".sha256")
        if not sidecar.is_file():
            return None
        fields = sidecar.read_text(encoding="utf-8").strip().split()
        if not fields or not re.fullmatch(r"[0-9a-fA-F]{64}", fields[0]):
            raise DatasetIntegrityError(f"Invalid SHA-256 sidecar: {sidecar}")
        return fields[0].lower()

    @staticmethod
    def sha256_file(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def verify_archives(self, subset: DatasetSubset) -> list[VerifiedArchive]:
        directories = self._archive_directories(subset)
        results: list[VerifiedArchive] = []
        archive_records = subset.manifest.get("acquisition", {}).get("archives", [])
        if not archive_records:
            raise DatasetError(f"No archives declared in {subset.manifest_path}")

        for archive in archive_records:
            filename = archive.get("file")
            if not filename or Path(filename).name != filename:
                raise DatasetError(f"Unsafe or missing archive filename in {subset.manifest_path}")
            found = next((directory / filename for directory in directories if (directory / filename).is_file()), None)
            if found is None:
                raise DatasetNotAcquiredError(
                    f"Missing archive {filename} for {subset.dataset_id}/{subset.subset_id}. "
                    f"Use the explicit fetch command with the required license acknowledgement."
                )

            expected_size = archive.get("bytes", archive.get("expected_bytes"))
            actual_size = found.stat().st_size
            if expected_size is not None and actual_size != int(expected_size):
                raise DatasetIntegrityError(
                    f"Byte-size mismatch for {found}: expected {expected_size}, got {actual_size}"
                )

            pinned_sha = archive.get("sha256") or self._read_sidecar(found)
            if not pinned_sha:
                raise DatasetIntegrityError(
                    f"No pinned SHA-256 for {found}; acquire it through Dataset Manager or record a reviewed local pin"
                )
            actual_sha = self.sha256_file(found)
            if actual_sha.lower() != str(pinned_sha).lower():
                raise DatasetIntegrityError(f"SHA-256 mismatch for {found}")

            checksum_source = (
                str(archive.get("checksum_source"))
                if archive.get("sha256")
                else "LOCAL_HASH_PINNED_SIDE_CAR"
            )
            results.append(
                VerifiedArchive(filename, found.resolve(), actual_size, actual_sha, checksum_source)
            )
        return results

    def fetch_archives(
        self,
        subset: DatasetSubset,
        *,
        accept_noncommercial: bool = False,
        timeout_seconds: int = 60,
    ) -> list[VerifiedArchive]:
        rights = subset.manifest.get("rights", {})
        scope = rights.get("project_scope_status")
        if scope != "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION" or not accept_noncommercial:
            raise DatasetError(
                "Download blocked: explicit --accept-noncommercial-terms is required and the "
                "manifest must record the user's non-commercial research authorization."
            )

        managed_root = self._managed_root(subset)
        local = subset.manifest.get("acquisition", {}).get("local_storage", {})
        archive_directory = self._safe_child(
            managed_root, local.get("archive_directory", "archives"), "archive directory"
        )
        archive_directory.mkdir(parents=True, exist_ok=True)

        results: list[VerifiedArchive] = []
        for archive in subset.manifest.get("acquisition", {}).get("archives", []):
            filename = archive.get("file")
            windows_name = PureWindowsPath(str(filename))
            if (
                not filename
                or Path(filename).name != filename
                or windows_name.name != filename
                or windows_name.drive
                or windows_name.is_absolute()
                or filename in {".", ".."}
            ):
                raise DatasetError(f"Unsafe or missing archive filename: {filename!r}")
            url = archive.get("url")
            parsed = urlparse(str(url))
            if (
                parsed.scheme != "https"
                or parsed.hostname not in self.ALLOWED_DOWNLOAD_HOSTS
                or parsed.username
                or parsed.password
                or parsed.port not in (None, 443)
            ):
                raise DatasetError(f"Download URL is not an approved HTTPS source: {url}")

            destination = archive_directory / filename
            expected_size = archive.get("bytes", archive.get("expected_bytes"))
            expected_sha = archive.get("sha256")

            if destination.is_file():
                resolved_destination = destination.resolve()
                try:
                    resolved_destination.relative_to(archive_directory.resolve())
                except ValueError as exc:
                    raise DatasetIntegrityError(
                        f"Existing archive symlink escapes dataset directory: {destination}"
                    ) from exc
                actual_size = destination.stat().st_size
                if expected_size is not None and actual_size != int(expected_size):
                    raise DatasetIntegrityError(
                        f"Existing file byte-size mismatch for {destination}: expected {expected_size}, got {actual_size}"
                    )
                pinned = expected_sha or self._read_sidecar(destination)
                if not pinned:
                    raise DatasetIntegrityError(
                        f"Existing file has no pinned SHA-256: {destination}; refusing to overwrite or trust it"
                    )
                actual_sha = self.sha256_file(destination)
                if actual_sha.lower() != str(pinned).lower():
                    raise DatasetIntegrityError(f"Existing file SHA-256 mismatch: {destination}")
                results.append(
                    VerifiedArchive(
                        filename,
                        destination.resolve(),
                        actual_size,
                        actual_sha,
                        "MANIFEST_PIN" if expected_sha else "LOCAL_HASH_PINNED_SIDE_CAR",
                    )
                )
                continue

            partial = Path(str(destination) + ".partial")
            partial.unlink(missing_ok=True)
            digest = hashlib.sha256()
            total = 0
            request = urllib.request.Request(
                str(url), headers={"User-Agent": "Kynorbit-DatasetManager/0.1"}
            )
            try:
                with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
                    status = getattr(response, "status", 200)
                    if not 200 <= int(status) < 300:
                        raise DatasetError(f"Unexpected HTTP status {status} for {url}")
                    final_url = response.geturl()
                    final_parsed = urlparse(final_url)
                    if (
                        final_parsed.scheme != "https"
                        or final_parsed.hostname not in self.ALLOWED_DOWNLOAD_HOSTS
                        or final_parsed.username
                        or final_parsed.password
                        or final_parsed.port not in (None, 443)
                    ):
                        raise DatasetError(
                            f"Download redirected to an unapproved source: {final_url}"
                        )
                    content_length = response.headers.get("Content-Length")
                    if (
                        content_length is not None
                        and expected_size is not None
                        and int(content_length) != int(expected_size)
                    ):
                        raise DatasetIntegrityError(
                            f"HTTP Content-Length mismatch for {filename}: "
                            f"expected {expected_size}, received {content_length}"
                        )
                    with partial.open("wb") as output:
                        while True:
                            chunk = response.read(1024 * 1024)
                            if not chunk:
                                break
                            output.write(chunk)
                            digest.update(chunk)
                            total += len(chunk)

                if total == 0:
                    raise DatasetIntegrityError(f"Downloaded empty archive: {url}")
                if expected_size is not None and total != int(expected_size):
                    raise DatasetIntegrityError(
                        f"Downloaded byte-size mismatch for {filename}: expected {expected_size}, got {total}"
                    )
                actual_sha = digest.hexdigest()
                if expected_sha and actual_sha.lower() != str(expected_sha).lower():
                    raise DatasetIntegrityError(f"Downloaded SHA-256 mismatch for {filename}")

                partial.replace(destination)
                sidecar = Path(str(destination) + ".sha256")
                sidecar_partial = Path(str(sidecar) + ".partial")
                sidecar_partial.write_text(
                    f"{actual_sha}  {filename}\n", encoding="utf-8"
                )
                sidecar_partial.replace(sidecar)
                results.append(
                    VerifiedArchive(
                        filename,
                        destination.resolve(),
                        total,
                        actual_sha,
                        "MANIFEST_PIN" if expected_sha else "LOCAL_HASH_PINNED_FIRST_ACQUISITION",
                    )
                )
            except Exception:
                partial.unlink(missing_ok=True)
                raise

        state = {
            "dataset_id": subset.dataset_id,
            "subset_id": subset.subset_id,
            "dataset_version": subset.version,
            "acquisition_state": "ARCHIVES_DOWNLOADED_HASHED_PREFLIGHT_PENDING",
            "official_checksum_published": any(
                bool(item.get("official_checksum")) for item in subset.manifest["acquisition"]["archives"]
            ),
            "archives": [
                {
                    "file": item.file_name,
                    "path": item.path.name,
                    "bytes": item.size_bytes,
                    "sha256": item.sha256,
                    "checksum_source": item.checksum_source,
                }
                for item in results
            ],
            "note": "Archive acquisition is not dataset preflight. Run archive test, safe extraction and semantic preflight before resolve/load.",
        }
        state_path = managed_root / "acquisition-state.json"
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        return results

    def resolve(self, subset: DatasetSubset, *, verify_archives: bool = True) -> Path:
        preflight_status = str(subset.manifest.get("preflight", {}).get("status", "NOT_RUN"))
        if not preflight_status.startswith("PREFLIGHT_PASSED"):
            raise DatasetError(
                f"Dataset {subset.dataset_id}/{subset.subset_id} has not passed semantic preflight "
                f"(status: {preflight_status}); refusing to load it."
            )
        if verify_archives:
            self.verify_archives(subset)

        local = subset.manifest.get("acquisition", {}).get("local_storage", {})
        candidates: list[Path] = []
        legacy_root = local.get("legacy_root_relative_path")
        if legacy_root:
            legacy = self._safe_child(self.data_root, legacy_root, "legacy dataset root")
            candidates.append(
                self._safe_child(
                    legacy,
                    local.get("legacy_extracted_directory", f"extracted/{subset.subset_id}"),
                    "legacy extracted dataset",
                )
            )
        managed_root = self._managed_root(subset)
        candidates.append(
            self._safe_child(
                managed_root,
                local.get("extracted_directory", f"extracted/{subset.subset_id}"),
                "extracted dataset",
            )
        )
        for candidate in candidates:
            if candidate.is_dir():
                return candidate
        expected = " or ".join(str(path) for path in candidates)
        raise DatasetNotAcquiredError(
            f"Archives are verified but extracted data is missing. Expected one of: {expected}"
        )
