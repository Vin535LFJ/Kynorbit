#!/usr/bin/env python3
"""Acquire the minimal ETH3D R-001 subset with explicit non-commercial acknowledgement."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REQUIRED_FILES = {
    "delivery_area_dslr_undistorted.7z": "https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z",
    "delivery_area_dslr_scan_eval.7z": "https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z",
}
OPTIONAL_CALIBRATION = {
    "delivery_area_dslr_calibration_undistorted.7z":
        "https://www.eth3d.net/data/delivery_area_dslr_calibration_undistorted.7z"
}
ALL_FILES = {**REQUIRED_FILES, **OPTIONAL_CALIBRATION}
LICENSE = "CC BY-NC-SA 4.0"
LICENSE_CONFIRMATION_DATE = "2026-12-15"
CALIBRATION_LAYOUT_REFERENCE = "https://posdk.readthedocs.io/en/latest/coords_and_poses/datasets/eth3d.html"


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
                capture_output=True, text=True, timeout=10, check=False,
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
        raise ValueError(f"Output directory must be outside the Git working tree ({git_root}); got {resolved}")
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
        raise RuntimeError(f"Existing archive or checksum is incomplete: {destination}; inspect it manually")
    fields = sidecar.read_text(encoding="utf-8").strip().split()
    if not fields:
        raise RuntimeError(f"Empty SHA-256 sidecar: {sidecar}")
    actual = sha256_file(destination)
    if actual.lower() != fields[0].lower():
        raise RuntimeError(f"SHA-256 mismatch for existing archive: {destination}")
    return {
        "url": ALL_FILES[destination.name],
        "path": str(destination.resolve()),
        "bytes": destination.stat().st_size,
        "sha256": actual,
        "status": "already_present_verified",
    }


def probe_archive(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "Kynorbit-R001/0.4"}, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return {
                "available": 200 <= response.status < 300,
                "http_status": response.status,
                "content_length": response.headers.get("Content-Length"),
                "probe_method": "HEAD",
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"available": False, "http_status": 404, "content_length": None, "probe_method": "HEAD"}
        if exc.code not in {405, 501}:
            raise
    request = urllib.request.Request(
        url, headers={"User-Agent": "Kynorbit-R001/0.4", "Range": "bytes=0-0"}, method="GET"
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            response.read(1)
            return {
                "available": response.status in {200, 206},
                "http_status": response.status,
                "content_length": response.headers.get("Content-Length"),
                "probe_method": "RANGE_GET",
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"available": False, "http_status": 404, "content_length": None, "probe_method": "RANGE_GET"}
        raise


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
    request = urllib.request.Request(url, headers={"User-Agent": "Kynorbit-R001/0.4"})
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
            raise RuntimeError(f"Incomplete download: expected {expected_bytes} bytes, received {total}")
        if total == 0:
            raise RuntimeError(f"Downloaded empty archive: {url}")
        sha = digest.hexdigest()
        partial.replace(destination)
        sidecar = Path(str(destination) + ".sha256")
        sidecar_temp = Path(str(sidecar) + ".partial")
        sidecar_temp.write_text(f"{sha}  {destination.name}\n", encoding="utf-8")
        sidecar_temp.replace(sidecar)
        return {
            "url": url, "path": str(destination.resolve()), "bytes": total,
            "sha256": sha, "seconds": round(time.time() - started, 2), "status": "downloaded",
        }
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def write_manifest(output: Path, required: list[dict], optional: list[dict]) -> Path:
    manifest = {
        "dataset_id": "DS-ETH3D",
        "scene": "delivery_area",
        "license": LICENSE,
        "license_url": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "license_acknowledgement": {
            "confirmed_by_user": True,
            "confirmation_date": LICENSE_CONFIRMATION_DATE,
            "scope": "non-commercial experimentation only",
        },
        "official_dataset_page": "https://www.eth3d.net/datasets",
        "official_format_documentation": "https://www.eth3d.net/documentation",
        "calibration_layout_reference": CALIBRATION_LAYOUT_REFERENCE,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "required_files": required,
        "optional_calibration_archive": optional,
        "note": "After extraction, verify cameras.txt and images.txt. Do not infer calibration presence from archive download success alone.",
    }
    destination = output / "download_manifest.json"
    temporary = Path(str(destination) + ".partial")
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(destination)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="Directory outside the Git working tree")
    parser.add_argument("--accept-license", action="store_true", help="Acknowledge CC BY-NC-SA 4.0 non-commercial research terms")
    parser.add_argument("--dry-run", action="store_true", help="Print the allowlist without downloading")
    parser.add_argument("--skip-optional-calibration", action="store_true", help="Do not probe the separate calibration archive")
    args = parser.parse_args()
    if not args.accept_license:
        parser.error(f"ETH3D is {LICENSE}. Confirm eligible non-commercial research use with --accept-license.")
    try:
        output = validate_output_directory(args.output)
    except ValueError as exc:
        parser.error(str(exc))
    if args.dry_run:
        print(json.dumps({
            "license": LICENSE,
            "required_files": REQUIRED_FILES,
            "optional_calibration_archive": OPTIONAL_CALIBRATION,
            "calibration_is_validated_after_extraction": True,
        }, ensure_ascii=False, indent=2))
        return 0

    output.mkdir(parents=True, exist_ok=True)
    required_results = []
    for filename, url in REQUIRED_FILES.items():
        print(f"Checking/downloading required archive {filename} ...", flush=True)
        required_results.append(download(url, output / filename))

    optional_results = []
    if not args.skip_optional_calibration:
        for filename, url in OPTIONAL_CALIBRATION.items():
            print(f"Probing optional calibration archive {filename} ...", flush=True)
            probe = probe_archive(url)
            if probe["available"]:
                record = download(url, output / filename)
                record["availability_probe"] = probe
                optional_results.append(record)
            else:
                optional_results.append({
                    "url": url,
                    "status": "not_available_at_candidate_endpoint",
                    "availability_probe": probe,
                })

    manifest_path = write_manifest(output, required_results, optional_results)
    print(f"Manifest: {manifest_path}")
    print(json.dumps({
        "required_files": required_results,
        "optional_calibration_archive": optional_results,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
