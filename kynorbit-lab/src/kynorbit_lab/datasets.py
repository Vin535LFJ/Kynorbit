"""Manifest-driven dataset discovery, acquisition, integrity pipeline and resolution.

The pipeline lifecycle is::

    SOURCE_LINKED -> FETCHED -> ARCHIVE_VERIFIED -> EXTRACTED
                  -> TREE_VERIFIED -> PREFLIGHTED -> RESOLVABLE

This module never downloads data implicitly. ``fetch_archives`` requires an
explicit non-commercial acknowledgement and a manifest that records the user's
confirmed research scope. Resolution is blocked until semantic preflight has
passed and the extracted tree matches the recorded Integrity Manifest.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path, PureWindowsPath
from typing import Any, Callable
from urllib.parse import urlparse

try:  # package import (tests / installed package)
    from . import contracts
except ImportError:  # pragma: no cover - direct script execution fallback
    from kynorbit_lab import contracts  # type: ignore


class DatasetError(RuntimeError):
    """Base error for dataset registry, acquisition and resolution failures."""


class DatasetNotAcquiredError(DatasetError):
    """Raised when a requested subset has not been downloaded or extracted."""


class DatasetIntegrityError(DatasetError):
    """Raised when a local dataset archive or tree is incomplete or corrupt."""


class DatasetLicenseError(DatasetError):
    """Raised when the manifest rights/gates do not permit the requested use."""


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


def _utc_now() -> str:
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def find_7z() -> str:
    """Locate a 7-Zip compatible executable without assuming one machine layout."""
    env = os.environ.get("KYNORBIT_7Z")
    if env and Path(env).is_file():
        return env
    for name in ("7z", "7za", "7zz"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        Path("D:/Program Files/7-Zip/7z.exe"),
        Path("C:/Program Files/7-Zip/7z.exe"),
        Path("C:/Program Files (x86)/7-Zip/7z.exe"),
        Path("/usr/bin/7z"),
        Path("/usr/bin/7za"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    raise DatasetError("7-Zip executable not found; set KYNORBIT_7Z or install 7-Zip/p7zip")


def _normalize_member_path(raw: str) -> str:
    return raw.replace("\\", "/")


def validate_archive_members(members: list[dict[str, Any]]) -> list[str]:
    """Validate parsed archive members: relative, no traversal, no symlinks, no duplicates."""
    errors: list[str] = []
    seen: set[str] = set()
    for member in members:
        path = member.get("path", "")
        if not path or path.startswith("/") or re.match(r"^[A-Za-z]:", path):
            errors.append(f"ARCHIVE_UNSAFE_PATH {path!r}: absolute or empty member path")
            continue
        parts = path.split("/")
        if any(part in {"", ".", ".."} for part in parts):
            errors.append(f"ARCHIVE_PATH_TRAVERSAL {path!r}: dot or empty segment")
            continue
        if member.get("is_symlink"):
            errors.append(f"ARCHIVE_SYMLINK_MEMBER {path!r}: symbolic links are not allowed")
        if path in seen:
            errors.append(f"ARCHIVE_DUPLICATE_MEMBER {path!r}")
        seen.add(path)
    return errors


def parse_7z_listing(output: str) -> list[dict[str, Any]]:
    """Parse ``7z l -slt`` output into normalized member records."""
    members: list[dict[str, Any]] = []
    current: dict[str, str] = {}
    started = False

    def flush() -> None:
        nonlocal current
        if current.get("Path") and started:
            raw_path = current["Path"]
            attributes = current.get("Attributes", "")
            is_dir = current.get("Folder") == "+" or attributes.startswith("D")
            is_symlink = "Symbolic Link" in current or attributes[:1].lower() == "l"
            try:
                size = int(current.get("Size", "0") or 0)
            except ValueError:
                size = 0
            members.append(
                {
                    "path": _normalize_member_path(raw_path),
                    "bytes": 0 if is_dir else size,
                    "is_dir": is_dir,
                    "is_symlink": is_symlink,
                }
            )
        current = {}

    for line in output.splitlines():
        if line.startswith("----------"):
            started = True
            flush()
            continue
        if not started:
            continue
        if not line.strip():
            flush()
            continue
        if " = " in line:
            key, value = line.split(" = ", 1)
            current[key.strip()] = value.strip()
    flush()
    return members


class DatasetResolver:
    """Resolve data by Dataset ID / subset / version, never by user-specific paths."""

    ALLOWED_DOWNLOAD_HOSTS = {"www.eth3d.net"}

    def __init__(
        self,
        project_root: Path | str | None = None,
        data_root: Path | str | None = None,
        extra_roots: list[Path | str] | None = None,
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
        roots: list[Path] = [self.data_root]
        env_roots = os.environ.get("KYNORBIT_DATA_ROOTS")
        if env_roots:
            roots.extend(Path(item).expanduser().resolve() for item in env_roots.split(os.pathsep) if item.strip())
        if extra_roots:
            roots.extend(Path(item).expanduser().resolve() for item in extra_roots)
        deduped: list[Path] = []
        for root in roots:
            if root not in deduped:
                deduped.append(root)
        self.roots = deduped
        self.manifest_root = self.project_root / "05-datasets" / "manifests"
        self.reports_root = self.project_root / "05-datasets" / "reports"

    # ------------------------------------------------------------------
    # Manifest loading and listing
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_id(value: str, label: str) -> str:
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value):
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
        if manifest.get("schema_version") != 1 or manifest.get("kind") != "dataset_subset":
            raise DatasetError(
                f"Manifest {path} must use schema_version=1 and kind='dataset_subset' (see ADR-0012/KF-002)"
            )
        errors = contracts.validate_manifest(manifest, "dataset_subset")
        errors.extend(contracts.validate_dataset_subset_semantics(manifest))
        if errors:
            raise DatasetError(f"Invalid dataset manifest {path}: {'; '.join(errors)}")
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

    def list_subsets(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        if not self.manifest_root.is_dir():
            return records
        for path in sorted(self.manifest_root.glob("*/*.manifest.json")):
            try:
                item = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if item.get("kind") != "dataset_subset":
                continue
            records.append(
                {
                    "dataset_id": str(item.get("dataset_id", "")),
                    "subset_id": str(item.get("subset_id", "")),
                    "version": str(item.get("dataset_version", "")),
                    "role": str(item.get("role", "")),
                    "tiers": item.get("tier_assignments", []),
                    "acquisition_status": str(
                        item.get("acquisition", {}).get(
                            "status", item.get("integrity", {}).get("status", "UNKNOWN")
                        )
                    ),
                    "integrity_status": str(item.get("integrity", {}).get("status", "UNKNOWN")),
                    "preflight_status": str(item.get("preflight", {}).get("status", "NOT_RUN")),
                    "manifest": path.relative_to(self.project_root).as_posix(),
                }
            )
        return records

    # ------------------------------------------------------------------
    # Storage path helpers
    # ------------------------------------------------------------------

    def _managed_root(self, subset: DatasetSubset, root: Path | None = None) -> Path:
        base = root or self.data_root
        relative = subset.manifest.get("storage", {}).get("managed_relative_path")
        if not relative:
            raise DatasetError(f"Manifest has no storage.managed_relative_path: {subset.manifest_path}")
        return self._safe_child(base, relative, "managed dataset directory")

    def _archive_directories(self, subset: DatasetSubset) -> list[Path]:
        storage = subset.manifest.get("storage", {})
        directories: list[Path] = []
        for root in self.roots:
            legacy_root = storage.get("legacy_root_relative_path")
            if legacy_root:
                base = self._safe_child(root, legacy_root, "legacy dataset root")
                directories.append(
                    self._safe_child(
                        base, storage.get("legacy_archive_directory", "archives"), "legacy archive directory"
                    )
                )
            managed_root = self._managed_root(subset, root)
            directories.append(
                self._safe_child(managed_root, storage.get("archive_directory", "archives"), "archive directory")
            )
        return directories

    def _extracted_candidates(self, subset: DatasetSubset) -> list[Path]:
        storage = subset.manifest.get("storage", {})
        candidates: list[Path] = []
        for root in self.roots:
            legacy_root = storage.get("legacy_root_relative_path")
            if legacy_root:
                legacy = self._safe_child(root, legacy_root, "legacy dataset root")
                candidates.append(
                    self._safe_child(
                        legacy,
                        storage.get("legacy_extracted_directory", f"extracted/{subset.subset_id}"),
                        "legacy extracted dataset",
                    )
                )
            managed_root = self._managed_root(subset, root)
            candidates.append(
                self._safe_child(
                    managed_root,
                    storage.get("extracted_directory", f"extracted/{subset.subset_id}"),
                    "extracted dataset",
                )
            )
        return candidates

    def find_extracted(self, subset: DatasetSubset) -> Path | None:
        for candidate in self._extracted_candidates(subset):
            if candidate.is_dir():
                return candidate
        return None

    # ------------------------------------------------------------------
    # License gates
    # ------------------------------------------------------------------

    def check_license(self, subset: DatasetSubset, purpose: str, *, accept_noncommercial: bool = False) -> None:
        rights = subset.manifest.get("rights", {})
        gates = subset.manifest.get("license_gates", {})
        status = rights.get("status")
        if purpose == "fetch":
            if status not in {"USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION", "RESEARCH_ONLY", "COMMERCIAL_READY"}:
                raise DatasetLicenseError(f"Download blocked: rights.status is {status!r}")
            if status != "COMMERCIAL_READY" and not accept_noncommercial:
                raise DatasetLicenseError(
                    "Download blocked: explicit --accept-noncommercial-terms is required and the "
                    "manifest must record the user's non-commercial research authorization."
                )
            return
        if purpose == "experiment":
            if gates.get("data") not in {"ALLOWED", "USER_CONFIRMED_RESEARCH_ONLY"}:
                raise DatasetLicenseError(f"Experiment blocked: license_gates.data is {gates.get('data')!r}")
            return
        if purpose == "commercial":
            if not rights.get("commercial_use_allowed") or gates.get("commercial_use") != "ALLOWED":
                raise DatasetLicenseError(
                    "Commercial use blocked: rights do not permit commercial use and license_gates.commercial_use is not ALLOWED"
                )
            return
        raise DatasetError(f"Unknown license purpose: {purpose}")

    # ------------------------------------------------------------------
    # Archive verification and explicit fetch
    # ------------------------------------------------------------------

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
        with Path(path).open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def verify_archives(self, subset: DatasetSubset) -> list[VerifiedArchive]:
        directories = self._archive_directories(subset)
        results: list[VerifiedArchive] = []
        archive_records = subset.manifest.get("archives", [])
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

            if archive.get("sha256"):
                checksum_source = str(archive.get("checksum_source") or "LOCAL_HASH_PINNED")
            else:
                checksum_source = "LOCAL_HASH_PINNED_SIDE_CAR"
            results.append(VerifiedArchive(filename, found.resolve(), actual_size, actual_sha, checksum_source))
        return results

    def fetch_archives(
        self,
        subset: DatasetSubset,
        *,
        accept_noncommercial: bool = False,
        timeout_seconds: int = 60,
        resume: bool = False,
        urlopen: Callable[..., Any] | None = None,
    ) -> list[VerifiedArchive]:
        self.check_license(subset, "fetch", accept_noncommercial=accept_noncommercial)
        managed_root = self._managed_root(subset)
        storage = subset.manifest.get("storage", {})
        archive_directory = self._safe_child(
            managed_root, storage.get("archive_directory", "archives"), "archive directory"
        )
        archive_directory.mkdir(parents=True, exist_ok=True)
        opener = urlopen or urllib.request.urlopen

        results: list[VerifiedArchive] = []
        for archive in subset.manifest.get("archives", []):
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
            offset = partial.stat().st_size if resume and partial.is_file() else 0
            if offset and expected_size is not None and offset >= int(expected_size):
                partial.unlink(missing_ok=True)
                offset = 0
            if not resume:
                partial.unlink(missing_ok=True)
            digest = hashlib.sha256()
            if offset:
                with partial.open("rb") as existing:
                    for chunk in iter(lambda: existing.read(1024 * 1024), b""):
                        digest.update(chunk)
            total = offset
            headers = {"User-Agent": "Kynorbit-DatasetManager/0.1"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            request = urllib.request.Request(str(url), headers=headers)
            try:
                with opener(request, timeout=timeout_seconds) as response:
                    status = getattr(response, "status", 200)
                    if offset and int(status) == 206:
                        pass
                    elif int(status) == 200 and offset:
                        # server ignored Range: restart from scratch
                        partial.unlink(missing_ok=True)
                        digest = hashlib.sha256()
                        total = 0
                        offset = 0
                    elif not 200 <= int(status) < 300:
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
                        raise DatasetError(f"Download redirected to an unapproved source: {final_url}")
                    content_length = response.headers.get("Content-Length")
                    if (
                        content_length is not None
                        and expected_size is not None
                        and not offset
                        and int(content_length) != int(expected_size)
                    ):
                        raise DatasetIntegrityError(
                            f"HTTP Content-Length mismatch for {filename}: "
                            f"expected {expected_size}, received {content_length}"
                        )
                    with partial.open("ab" if offset else "wb") as output:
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
                sidecar_partial.write_text(f"{actual_sha}  {filename}\n", encoding="utf-8")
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
                # keep .partial only when resumable; otherwise remove to avoid being mistaken for complete data
                if not resume:
                    partial.unlink(missing_ok=True)
                raise

        state = {
            "dataset_id": subset.dataset_id,
            "subset_id": subset.subset_id,
            "dataset_version": subset.version,
            "acquisition_state": "FETCHED_PREFLIGHT_PENDING",
            "fetched_at": _utc_now(),
            "official_checksum_published": any(
                bool(item.get("official_checksum")) for item in subset.manifest.get("archives", [])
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

    # ------------------------------------------------------------------
    # Archive test, safe extraction and tree inventory
    # ------------------------------------------------------------------

    def _run_7z(self, args: list[str], timeout: int = 3600) -> str:
        executable = find_7z()
        completed = subprocess.run(
            [executable, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if completed.returncode != 0:
            tail = (completed.stderr or completed.stdout or "")[-1500:]
            raise DatasetIntegrityError(f"7z command failed ({completed.returncode}): {' '.join(args)} :: {tail}")
        return completed.stdout

    def test_archive(self, path: Path) -> list[dict[str, Any]]:
        self._run_7z(["t", "-y", str(path)])
        listing = self._run_7z(["l", "-slt", str(path)])
        members = parse_7z_listing(listing)
        errors = validate_archive_members(members)
        if errors:
            raise DatasetIntegrityError(f"Unsafe archive members in {path.name}: {'; '.join(errors)}")
        return members

    def test_archives(self, subset: DatasetSubset) -> list[dict[str, Any]]:
        verified = self.verify_archives(subset)
        inventory = []
        for archive in verified:
            members = self.test_archive(archive.path)
            inventory.append(
                {
                    "file": archive.file_name,
                    "path": archive.path,
                    "bytes": archive.size_bytes,
                    "sha256": archive.sha256,
                    "checksum_source": archive.checksum_source,
                    "members": members,
                }
            )
        return inventory

    def build_tree_manifest(self, extracted_root: Path) -> list[dict[str, Any]]:
        root = Path(extracted_root).resolve()
        if not root.is_dir():
            raise DatasetNotAcquiredError(f"Extracted directory not found: {root}")
        records: list[dict[str, Any]] = []
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise DatasetIntegrityError(f"Extracted tree contains symbolic link: {path}")
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            if not contracts._is_safe_member_path(relative):
                raise DatasetIntegrityError(f"Unsafe extracted path: {relative!r}")
            records.append({"path": relative, "bytes": path.stat().st_size, "sha256": self.sha256_file(path)})
        return records

    def safe_extract(self, subset: DatasetSubset, *, force: bool = False) -> Path:
        inventory = self.test_archives(subset)
        managed_root = self._managed_root(subset)
        storage = subset.manifest.get("storage", {})
        target = self._safe_child(
            managed_root, storage.get("extracted_directory", f"extracted/{subset.subset_id}"), "extracted directory"
        )
        if target.exists() and not force:
            raise DatasetError(
                f"Extracted directory already exists: {target}. Reuse it via preflight/resolve or remove it explicitly."
            )
        temp_parent = managed_root / "extracted"
        temp_parent.mkdir(parents=True, exist_ok=True)
        temp_dir = Path(tempfile.mkdtemp(prefix=f".tmp-{subset.subset_id}-", dir=temp_parent))
        try:
            for item in inventory:
                self._run_7z(["x", "-y", f"-o{temp_dir}", str(item["path"])])
            # reject symlinks and reparse points in the extracted tree
            for path in temp_dir.rglob("*"):
                if path.is_symlink():
                    raise DatasetIntegrityError(f"Extraction produced a symbolic link: {path}")
            top_level = [item for item in temp_dir.iterdir()]
            if len(top_level) == 1 and top_level[0].is_dir():
                content_root = top_level[0]
            else:
                content_root = temp_dir
            if target.exists() and force:
                backup = target.with_name(f"{target.name}.bak-{uuid.uuid4().hex[:8]}")
                target.rename(backup)
            target.parent.mkdir(parents=True, exist_ok=True)
            content_root.rename(target)
            return target
        finally:
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # Semantic preflight and Integrity Manifest
    # ------------------------------------------------------------------

    def _parse_colmap_cameras(self, path: Path) -> list[str]:
        cameras: list[str] = []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            cameras.append(stripped)
        return cameras

    def _parse_colmap_images(self, path: Path) -> list[dict[str, Any]]:
        poses: list[dict[str, Any]] = []
        lines = [
            line.strip()
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        for line in lines[0::2]:
            fields = line.split()
            if len(fields) >= 10 and fields[0].isdigit():
                poses.append({"image_id": int(fields[0]), "name": Path(fields[9]).name})
        return poses

    def _semantic_checks(self, subset: DatasetSubset, extracted_root: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        checks: list[dict[str, Any]] = []
        summary: dict[str, Any] = {}
        mode = subset.manifest.get("collection_mode")
        scene = subset.manifest.get("scene", {})
        role = subset.manifest.get("role")
        selection_names = subset.manifest.get("selection", {}).get("selected_image_names")
        if selection_names or role == "SMOKE":
            selected = selection_names or []
            found = {path.name: path for path in extracted_root.rglob("*") if path.is_file()}
            missing = [name for name in selected if name not in found]
            summary["image_count"] = len(selected) - len(missing)
            if selected and missing:
                checks.append({"check_id": "smoke_selected_images", "status": "FAILED", "detail": f"missing selected images: {missing}"})
            elif selected:
                checks.append({"check_id": "smoke_selected_images", "status": "PASSED", "detail": f"{len(selected)} selected images present"})
            else:
                checks.append({"check_id": "smoke_selected_images", "status": "FAILED", "detail": "Smoke subset has no curated selection"})
            camera_files = sorted(extracted_root.rglob("cameras.txt"))
            image_files = sorted(extracted_root.rglob("images.txt"))
            if camera_files and image_files:
                cameras = self._parse_colmap_cameras(camera_files[0])
                poses = self._parse_colmap_images(image_files[0])
                summary["camera_count"] = len(cameras)
                summary["pose_count"] = len(poses)
                pose_names = {pose["name"] for pose in poses}
                if cameras and pose_names == set(selected):
                    checks.append({"check_id": "smoke_camera_poses", "status": "PASSED", "detail": f"{len(poses)} pose rows exactly match the selected images"})
                else:
                    checks.append({"check_id": "smoke_camera_poses", "status": "FAILED", "detail": f"cameras={len(cameras)} poses={len(poses)} selected={len(selected)}"})
            else:
                checks.append({"check_id": "smoke_camera_poses", "status": "FAILED", "detail": "cameras.txt/images.txt not found"})
            checks.append({"check_id": "smoke_ground_truth_absent_by_design", "status": "PASSED", "detail": "Smoke subset carries no scan_eval ground truth and must not be used for quality metrics."})
        elif mode == "HIGH_RES_DSLR_MULTI_VIEW":
            image_extensions = {".jpg", ".jpeg", ".png"}
            images = sorted(
                path for path in extracted_root.rglob("*") if path.is_file() and path.suffix.lower() in image_extensions
            )
            expected_images = scene.get("image_count")
            summary["image_count"] = len(images)
            if expected_images is None:
                checks.append({"check_id": "image_count", "status": "FAILED", "detail": "manifest scene.image_count is null"})
            elif len(images) == int(expected_images):
                checks.append({"check_id": "image_count", "status": "PASSED", "detail": f"{len(images)} images match expected {expected_images}"})
            else:
                checks.append({"check_id": "image_count", "status": "FAILED", "detail": f"expected {expected_images}, found {len(images)}"})

            camera_files = sorted(extracted_root.rglob("cameras.txt"))
            image_files = sorted(extracted_root.rglob("images.txt"))
            if camera_files and image_files:
                cameras = self._parse_colmap_cameras(camera_files[0])
                poses = self._parse_colmap_images(image_files[0])
                summary["camera_count"] = len(cameras)
                summary["pose_count"] = len(poses)
                if cameras:
                    checks.append({"check_id": "camera_calibration", "status": "PASSED", "detail": f"{len(cameras)} camera model(s) parsed from {camera_files[0].name}"})
                else:
                    checks.append({"check_id": "camera_calibration", "status": "FAILED", "detail": "cameras.txt has no camera entries"})
                image_names = {path.name for path in images}
                pose_names = {pose["name"] for pose in poses}
                if poses and pose_names.issubset(image_names) and (expected_images is None or len(poses) == int(expected_images)):
                    checks.append({"check_id": "camera_poses", "status": "PASSED", "detail": f"{len(poses)} pose rows match image names"})
                else:
                    missing = sorted(pose_names - image_names)[:5]
                    checks.append({"check_id": "camera_poses", "status": "FAILED", "detail": f"poses={len(poses)} expected={expected_images} unmatched={missing}"})
            else:
                checks.append({"check_id": "camera_calibration", "status": "FAILED", "detail": "cameras.txt/images.txt not found"})
                checks.append({"check_id": "camera_poses", "status": "FAILED", "detail": "cameras.txt/images.txt not found"})

            scan_dir = next((path for path in extracted_root.rglob("dslr_scan_eval") if path.is_dir()), None)
            scan_files = ["scan1.ply", "scan2.ply", "scan_alignment.mlp"]
            if scan_dir is None:
                checks.append({"check_id": "scan_eval_ground_truth", "status": "FAILED", "detail": "dslr_scan_eval directory not found"})
                summary["scan_file_count"] = 0
            else:
                missing = [name for name in scan_files if not (scan_dir / name).is_file() or (scan_dir / name).stat().st_size == 0]
                summary["scan_file_count"] = len(scan_files) - len(missing)
                if missing:
                    checks.append({"check_id": "scan_eval_ground_truth", "status": "FAILED", "detail": f"missing/empty: {missing}"})
                else:
                    checks.append({"check_id": "scan_eval_ground_truth", "status": "PASSED", "detail": "scan1.ply, scan2.ply, scan_alignment.mlp present and non-empty"})
        else:
            checks.append({"check_id": "generic_tree_present", "status": "PASSED", "detail": f"{len(list(extracted_root.rglob('*')))} entries present"})
        return checks, summary

    def preflight(
        self,
        subset: DatasetSubset,
        *,
        extracted_root: Path | None = None,
        write_reports: bool = True,
        update_manifest: bool = True,
        skip_archive_test: bool = False,
    ) -> dict[str, Any]:
        self.check_license(subset, "experiment")
        archives_declared = subset.manifest.get("archives", [])
        derived_from: dict[str, Any] | None = None
        if archives_declared:
            verified = self.verify_archives(subset)
        else:
            verified = []
            source_subset = subset.manifest.get("source", {}).get("source_subset")
            if not source_subset:
                raise DatasetError("Subset has no archives and no source.source_subset provenance")
            derived_from = {
                "dataset_id": subset.dataset_id,
                "subset_id": source_subset,
                "dataset_version": subset.manifest.get("dataset_version", subset.version),
                "note": "Derived subset materialized from an already verified source subset; no new download.",
            }
            try:
                source = self.load_subset(subset.dataset_id, source_subset)
            except DatasetError:
                source = None
            if source is not None:
                derived_from["dataset_version"] = source.version
                uri = source.manifest.get("integrity", {}).get("integrity_manifest_uri")
                if uri:
                    derived_from["integrity_manifest_uri"] = uri
        inventory: list[dict[str, Any]] = []
        if not skip_archive_test and archives_declared:
            for archive in verified:
                members = self.test_archive(archive.path)
                inventory.append(
                    {
                        "file": archive.file_name,
                        "bytes": archive.size_bytes,
                        "sha256": archive.sha256,
                        "checksum_source": archive.checksum_source,
                        "archive_test": "PASSED",
                        "member_count": len(members),
                        "members": [
                            {"path": item["path"], "bytes": item["bytes"], "is_dir": bool(item.get("is_dir"))}
                            for item in members
                        ],
                    }
                )
        else:
            for archive in verified:
                inventory.append(
                    {
                        "file": archive.file_name,
                        "bytes": archive.size_bytes,
                        "sha256": archive.sha256,
                        "checksum_source": archive.checksum_source,
                        "archive_test": "NOT_RUN",
                        "member_count": 0,
                        "members": [],
                    }
                )
        root = Path(extracted_root).resolve() if extracted_root else self.find_extracted(subset)
        if root is None:
            raise DatasetNotAcquiredError(
                f"Extracted data for {subset.dataset_id}/{subset.subset_id} not found; run safe extraction first."
            )
        tree = self.build_tree_manifest(root)
        checks, summary = self._semantic_checks(subset, root)
        passed = all(check["status"] == "PASSED" for check in checks)
        errors: list[str] = []
        if not skip_archive_test and not passed:
            errors.extend(check["detail"] for check in checks if check["status"] != "PASSED")
        summary["file_count"] = len(tree)
        summary["total_bytes"] = sum(record["bytes"] for record in tree)
        official_published = any(bool(item.get("official_checksum")) for item in subset.manifest.get("archives", []))
        local_pinned = any(
            item["checksum_source"].startswith("LOCAL_HASH_PINNED") or item["checksum_source"] == "MANIFEST_PIN"
            for item in inventory
        )
        lifecycle = "RESOLVABLE" if passed and not errors else ("FAILED" if errors else "TREE_VERIFIED")
        if skip_archive_test:
            lifecycle = "TREE_VERIFIED" if passed else "FAILED"
        integrity: dict[str, Any] = {
            "schema_version": 1,
            "kind": "dataset_integrity",
            "dataset_id": subset.dataset_id,
            "subset_id": subset.subset_id,
            "dataset_version": subset.version,
            "lifecycle_state": lifecycle,
            "generated_at": _utc_now(),
            "tool": {"name": "kynorbit-dataset-manager", "version": "0.2.0"},
            "official_checksum_published": official_published,
            "local_hash_pinned": bool(local_pinned and not official_published),
            "archives": inventory,
            "extracted_files": tree,
            "summary": summary,
            "preflight_checks": checks,
        }
        if derived_from is not None:
            integrity["derived_from"] = derived_from
        if errors:
            integrity["errors"] = errors
        integrity_errors = contracts.validate_manifest(integrity, "dataset_integrity") + contracts.validate_integrity_semantics(integrity)
        if integrity_errors:
            raise DatasetIntegrityError(f"Generated Integrity Manifest is invalid: {'; '.join(integrity_errors)}")

        preflight_report = {
            "schema_version": 1,
            "kind": "dataset_preflight_report",
            "dataset_id": subset.dataset_id,
            "subset_id": subset.subset_id,
            "dataset_version": subset.version,
            "generated_at": _utc_now(),
            "status": "PREFLIGHT_PASSED" if passed else "FAILED",
            "checks": checks,
            "summary": summary,
            "extracted_root": str(root),
        }

        if write_reports:
            report_dir = self.reports_root / subset.dataset_id
            report_dir.mkdir(parents=True, exist_ok=True)
            integrity_path = report_dir / f"{subset.subset_id}.integrity.json"
            preflight_path = report_dir / f"{subset.subset_id}.preflight.json"
            integrity_path.write_text(json.dumps(integrity, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            preflight_path.write_text(json.dumps(preflight_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        if update_manifest and write_reports and not skip_archive_test:
            manifest = json.loads(subset.manifest_path.read_text(encoding="utf-8"))
            for archive in manifest.get("archives", []):
                match = next((item for item in inventory if item["file"] == archive["file"]), None)
                if match and not archive.get("sha256"):
                    archive["sha256"] = match["sha256"]
                    if not archive.get("official_checksum"):
                        archive["checksum_source"] = "LOCAL_HASH_PINNED_FIRST_ACQUISITION"
            manifest["integrity"] = {
                "status": "PREFLIGHT_PASSED" if passed else "FAILED",
                "checksum_source": "LOCAL_HASH_PINNED (upstream does not publish SHA-256)" if not official_published else "PUBLISHED_BY_UPSTREAM",
                "official_sha256_published": official_published,
                "archive_test": "PASSED (7z t + member inventory)",
                "tree_manifest_uri": f"05-datasets/reports/{subset.dataset_id}/{subset.subset_id}.integrity.json",
                "integrity_manifest_uri": f"05-datasets/reports/{subset.dataset_id}/{subset.subset_id}.integrity.json",
                "last_verified": _utc_now(),
            }
            if passed:
                manifest["preflight"]["status"] = "PREFLIGHT_PASSED"
                manifest["preflight"]["report_uri"] = f"05-datasets/reports/{subset.dataset_id}/{subset.subset_id}.preflight.json"
                manifest["preflight"]["last_verified"] = _utc_now()
                for check in checks:
                    if check["check_id"] == "image_count":
                        manifest["preflight"]["image_count_check"] = check["detail"]
                    elif check["check_id"] in {"camera_calibration", "camera_poses"}:
                        existing = manifest["preflight"].get("camera_calibration_and_poses", "")
                        manifest["preflight"]["camera_calibration_and_poses"] = (existing + " | " if existing else "") + check["detail"]
                    elif check["check_id"] == "scan_eval_ground_truth":
                        manifest["preflight"]["scan_eval_ground_truth"] = check["detail"]
            else:
                manifest["preflight"]["status"] = "FAILED"
            manifest_errors = contracts.validate_manifest(manifest, "dataset_subset") + contracts.validate_dataset_subset_semantics(manifest)
            if manifest_errors:
                raise DatasetIntegrityError(f"Manifest update would be invalid: {'; '.join(manifest_errors)}")
            subset.manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        return {
            "ok": passed,
            "lifecycle_state": lifecycle,
            "checks": checks,
            "summary": summary,
            "extracted_root": str(root),
            "integrity": integrity,
            "preflight_report": preflight_report,
        }

    # ------------------------------------------------------------------
    # Resolution and status
    # ------------------------------------------------------------------

    def resolve(self, subset: DatasetSubset, *, verify_archives: bool = True) -> Path:
        preflight_status = str(subset.manifest.get("preflight", {}).get("status", "NOT_RUN"))
        if preflight_status != "PREFLIGHT_PASSED":
            raise DatasetError(
                f"Dataset {subset.dataset_id}/{subset.subset_id} has not passed semantic preflight "
                f"(status: {preflight_status}); refusing to load it."
            )
        if verify_archives and subset.manifest.get("archives"):
            self.verify_archives(subset)
        extracted = self.find_extracted(subset)
        if extracted is None:
            raise DatasetNotAcquiredError(
                f"Extracted data is missing for {subset.dataset_id}/{subset.subset_id}; run safe extraction and preflight."
            )
        report_uri = subset.manifest.get("integrity", {}).get("integrity_manifest_uri") or subset.manifest.get(
            "preflight", {}
        ).get("report_uri")
        if report_uri:
            if not isinstance(report_uri, str) or not report_uri.strip():
                raise DatasetIntegrityError("Declared Integrity Manifest URI is invalid")
            relative_report = Path(report_uri)
            if (
                relative_report.is_absolute()
                or PureWindowsPath(report_uri).is_absolute()
                or "\\" in report_uri
                or ".." in relative_report.parts
            ):
                raise DatasetIntegrityError("Declared Integrity Manifest URI must be a safe project-relative path")
            project_root = self.project_root.resolve()
            try:
                report_path = (project_root / relative_report).resolve()
                report_path.relative_to(project_root)
            except (OSError, RuntimeError, ValueError) as exc:
                raise DatasetIntegrityError("Declared Integrity Manifest URI escapes the project root") from exc
            if not report_path.is_file():
                raise DatasetIntegrityError(f"Declared Integrity Manifest is missing: {report_uri}")
            try:
                integrity = json.loads(report_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                raise DatasetIntegrityError(f"Declared Integrity Manifest cannot be read: {report_uri}") from exc
            errors = contracts.validate_integrity_tree(extracted, integrity, allow_extra=True)
            if errors:
                raise DatasetIntegrityError(
                    f"Extracted tree does not match Integrity Manifest: {'; '.join(errors[:10])}"
                )
        return extracted

    def status(self, subset: DatasetSubset) -> dict[str, Any]:
        archive_dirs = self._archive_directories(subset)
        extracted_candidates = self._extracted_candidates(subset)
        archives = []
        for archive in subset.manifest.get("archives", []):
            filename = archive.get("file")
            found = next((directory / filename for directory in archive_dirs if (directory / filename).is_file()), None)
            archives.append(
                {
                    "file": filename,
                    "present": found is not None,
                    "path": str(found) if found else None,
                    "expected_bytes": archive.get("bytes"),
                    "pinned_sha256": archive.get("sha256"),
                }
            )
        extracted = next((candidate for candidate in extracted_candidates if candidate.is_dir()), None)
        return {
            "dataset_id": subset.dataset_id,
            "subset_id": subset.subset_id,
            "version": subset.version,
            "role": subset.manifest.get("role"),
            "rights_status": subset.manifest.get("rights", {}).get("status"),
            "integrity_status": subset.manifest.get("integrity", {}).get("status"),
            "preflight_status": subset.manifest.get("preflight", {}).get("status"),
            "archives": archives,
            "extracted_present": extracted is not None,
            "extracted_path": str(extracted) if extracted else None,
            "data_roots": [str(root) for root in self.roots],
        }
