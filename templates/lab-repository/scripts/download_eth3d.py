#!/usr/bin/env python3
"""Download R-001 ETH3D archives and write SHA-256 manifests.

ETH3D is CC BY-NC-SA 4.0. This script requires --accept-license.
Downloaded data must be stored outside the Git working tree.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

FILES = {
    "delivery_area_dslr_undistorted.7z": "https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z",
    "delivery_area_dslr_scan_eval.7z": "https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z",
}

def download(url: str, destination: Path) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    total = 0
    request = urllib.request.Request(url, headers={"User-Agent": "Kynorbit-R001/0.1"})
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
                digest.update(chunk)
                total += len(chunk)
        sha = digest.hexdigest()
        destination.with_suffix(destination.suffix + ".sha256").write_text(
            f"{sha}  {destination.name}\n", encoding="utf-8"
        )
        return {"url": url, "path": str(destination.resolve()), "bytes": total,
                "sha256": sha, "seconds": round(time.time() - started, 2), "status": "downloaded"}
    except Exception:
        destination.unlink(missing_ok=True)
        raise

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path, help="Directory outside the Git repository")
    parser.add_argument("--accept-license", action="store_true", help="Confirm non-commercial CC BY-NC-SA 4.0 use")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not args.accept_license:
        parser.error("ETH3D is CC BY-NC-SA 4.0. Confirm non-commercial research use with --accept-license.")
    if args.output.exists() and args.output.is_file():
        parser.error("--output must be a directory")
    if args.dry_run:
        print(json.dumps({"license": "CC BY-NC-SA 4.0", "files": FILES}, indent=2))
        return 0
    results = []
    for filename, url in FILES.items():
        target = args.output / filename
        if target.exists():
            parser.error(f"{target} already exists; choose a new output directory")
        print(f"Downloading {filename} ...", flush=True)
        results.append(download(url, target))
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {"dataset_id":"DS-ETH3D","scene":"delivery_area","license":"CC BY-NC-SA 4.0",
                "license_url":"https://creativecommons.org/licenses/by-nc-sa/4.0/",
                "downloaded_at_unix":int(time.time()),"files":results}
    (args.output / "download_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
