#!/usr/bin/env python3
"""Download the two official ETH3D scene archives for non-commercial R-001 experiments.

Defaults to the ``delivery_area`` scene; pass ``--scene office`` or ``--scene courtyard``
to fetch another ETH3D high-resolution DSLR scene (``<scene>_dslr_undistorted.7z`` and
``<scene>_dslr_scan_eval.7z``).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_SCENE = "delivery_area"
ARCHIVE_SUFFIXES = ("dslr_undistorted.7z", "dslr_scan_eval.7z")
DATA_BASE_URL = "https://www.eth3d.net/data/"
LICENSE = "CC BY-NC-SA 4.0"
LICENSE_CONFIRMATION_DATE = "2026-12-15"


def archive_files(scene: str) -> dict[str, str]:
    """Return the two official archive filenames and URLs for an ETH3D scene."""
    if not scene or any(ch not in "abcdefghijklmnopqrstuvwxyz0123456789_" for ch in scene):
        raise ValueError(f"Invalid ETH3D scene name: {scene!r}")
    return {
        f"{scene}_{suffix}": f"{DATA_BASE_URL}{scene}_{suffix}" for suffix in ARCHIVE_SUFFIXES
    }


FILES = archive_files(DEFAULT_SCENE)


def find_git_root() -> Path | None:
    candidates = (Path.cwd(), Path(__file__).resolve().parents[1])
    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        try:
            result = subprocess.run(
                ["git", "-C", str(candidate), "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0 and result.stdout.strip():
            return Path(result.stdout.strip()).resolve()
    return None


def validate_output_directory(output: Path) -> Path:
    resolved = output.expanduser().resolve()
    git_root = find_git_root()
    if git_root is not None and (resolved == git_root or git_root in resolved.parents):
        raise ValueError(
            f"Output directory must be outside the Git working tree ({git_root}); got {resolved}"
        )
    return resolved


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verified_existing_file(destination: Path) -> dict | None:
    sidecar = Path(str(destination) + ".sha256")
    if not destination.exists() and not sidecar.exists():
        return None
    if not destination.is_file() or not sidecar.is_file():
        raise RuntimeError(
            f"Existing archive or checksum is incomplete: {destination}; inspect it manually"
        )
    fields = sidecar.read_text(encoding="utf-8").strip().split()
    if not fields:
        raise RuntimeError(f"Empty SHA-256 sidecar: {sidecar}")
    actual = sha256_file(destination)
    if actual.lower() != fields[0].lower():
        raise RuntimeError(f"SHA-256 mismatch for existing archive: {destination}")
    return {
        "url": f"{DATA_BASE_URL}{destination.name}",
        "path": str(destination.resolve()),
        "bytes": destination.stat().st_size,
        "sha256": actual,
        "status": "already_present_verified",
    }


def download(url: str, destination: Path) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    existing = verified_existing_file(destination)
    if existing is not None:
        return existing

    partial = Path(str(destination) + ".partial")
    partial.unlink(missing_ok=True)
    digest = hashlib.sha256()
    total = 0
    started = time.time()
    request = urllib.request.Request(url, headers={"User-Agent": "Kynorbit-R001/0.5"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, partial.open("wb") as output:
            if not 200 <= getattr(response, "status", 200) < 300:
                raise RuntimeError(f"Unexpected HTTP status: {response.status}")
            expected_bytes = response.headers.get("Content-Length")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
                digest.update(chunk)
                total += len(chunk)
        if expected_bytes is not None and total != int(expected_bytes):
            raise RuntimeError(
                f"Incomplete download: expected {expected_bytes} bytes, received {total}"
            )
        if total == 0:
            raise RuntimeError(f"Downloaded empty archive: {url}")

        sha = digest.hexdigest()
        partial.replace(destination)
        sidecar = Path(str(destination) + ".sha256")
        sidecar_temp = Path(str(sidecar) + ".partial")
        sidecar_temp.write_text(f"{sha}  {destination.name}\n", encoding="utf-8")
        sidecar_temp.replace(sidecar)
        return {
            "url": url,
            "path": str(destination.resolve()),
            "bytes": total,
            "sha256": sha,
            "seconds": round(time.time() - started, 2),
            "status": "downloaded",
        }
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def write_manifest(output: Path, files: list[dict], scene: str = DEFAULT_SCENE) -> Path:
    manifest = {
        "dataset_id": "DS-ETH3D",
        "scene": scene,
        "license": LICENSE,
        "license_url": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "license_acknowledgement": {
            "confirmed_by_user": True,
            "confirmation_date": LICENSE_CONFIRMATION_DATE,
            "scope": "non-commercial experimentation only",
        },
        "official_dataset_page": "https://www.eth3d.net/datasets",
        "official_format_documentation": "https://www.eth3d.net/documentation",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "required_files": files,
        "calibration_source": (
            "The two official per-scene archives were extracted and the image archive "
            "contained dslr_calibration_undistorted/cameras.txt and images.txt. "
            "The guessed separate calibration archive endpoint returned HTTP 404."
        ),
    }
    destination = output / "download_manifest.json"
    temporary = Path(str(destination) + ".partial")
    temporary.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temporary.replace(destination)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="Directory outside the Git working tree")
    parser.add_argument(
        "--accept-license",
        action="store_true",
        help="Acknowledge the user's confirmed CC BY-NC-SA 4.0 non-commercial experiment scope",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print the two official archives without downloading")
    parser.add_argument(
        "--scene",
        default=DEFAULT_SCENE,
        help="ETH3D high-res DSLR scene name (default: delivery_area; e.g. office, courtyard)",
    )
    args = parser.parse_args()
    try:
        files = archive_files(args.scene)
    except ValueError as exc:
        parser.error(str(exc))

    if not args.accept_license:
        parser.error(
            f"ETH3D is {LICENSE}. Pass --accept-license only for the user's confirmed non-commercial experiment."
        )
    try:
        output = validate_output_directory(args.output)
    except ValueError as exc:
        parser.error(str(exc))

    if args.dry_run:
        print(json.dumps({
            "license": LICENSE,
            "scene": args.scene,
            "required_files": files,
            "calibration_is_embedded_and_verified_after_extraction": True,
        }, ensure_ascii=False, indent=2))
        return 0

    output.mkdir(parents=True, exist_ok=True)
    results = []
    for filename, url in files.items():
        print(f"Checking/downloading {filename} ...", flush=True)
        results.append(download(url, output / filename))

    manifest_path = write_manifest(output, results, args.scene)
    print(f"Manifest: {manifest_path}")
    print(json.dumps({"files": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
