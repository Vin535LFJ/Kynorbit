#!/usr/bin/env python3
"""Build the fixed ETH3D delivery_area Smoke subset (BM-001) from already acquired data.

The subset is derived from the verified ``delivery_area`` subset: no download, no copy of
archives. Selected images are hardlinked (or copied when hardlinks are unavailable),
``cameras.txt`` is reused and ``images.txt`` is filtered to the selected rows. The subset
manifest, a frozen split manifest and the Integrity Manifest are written and validated.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402
from kynorbit_lab.datasets import DatasetResolver  # noqa: E402


def now() -> str:
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def quaternion_to_rotation(q: list[float]) -> list[list[float]]:
    w, x, y, z = q
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def camera_center(pose_line: str) -> tuple[int, str, list[float]]:
    fields = pose_line.split()
    image_id = int(fields[0])
    q = [float(value) for value in fields[1:5]]
    t = [float(value) for value in fields[5:8]]
    name = Path(fields[9]).name
    rotation = quaternion_to_rotation(q)
    # COLMAP stores T_cw: x_cam = R x_world + t  =>  center = -R^T t
    center = [-sum(rotation[row][col] * t[row] for row in range(3)) for col in range(3)]
    return image_id, name, center


def distance(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def parse_images_file(path: Path) -> tuple[list[str], list[tuple[str, str]]]:
    header: list[str] = []
    pairs: list[tuple[str, str]] = []
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("#") or not line.strip():
            header.append(line)
            index += 1
            continue
        pose_line = line
        points_line = lines[index + 1] if index + 1 < len(lines) else ""
        pairs.append((pose_line, points_line))
        index += 2
    return header, pairs


def link_or_copy(source: Path, destination: Path) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return "existing"
    try:
        os.link(source, destination)
        return "hardlink"
    except OSError:
        shutil.copy2(source, destination)
        return "copy"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default="DS-ETH3D")
    parser.add_argument("--source-subset", default="delivery_area")
    parser.add_argument("--subset", default="delivery_area-smoke-4to6")
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--data-root", type=Path, default=None)
    parser.add_argument("--curated-by", default="execution-plan-v0.3/BM-001")
    args = parser.parse_args()

    if not 4 <= args.count <= 6:
        raise SystemExit("Smoke subset must contain 4-6 images")

    resolver = DatasetResolver(project_root=PROJECT_ROOT, data_root=args.data_root)
    source_subset = resolver.load_subset(args.dataset_id, args.source_subset)
    subset = resolver.load_subset(args.dataset_id, args.subset)
    source_root = resolver.resolve(source_subset)
    images_txt = next(iter(sorted(source_root.rglob("images.txt"))), None)
    cameras_txt = next(iter(sorted(source_root.rglob("cameras.txt"))), None)
    if images_txt is None or cameras_txt is None:
        raise SystemExit("source subset does not contain cameras.txt/images.txt")
    image_dir = next(iter(sorted(source_root.rglob("dslr_images_undistorted"))), None)
    if image_dir is None:
        raise SystemExit("source subset does not contain dslr_images_undistorted")

    header, pairs = parse_images_file(images_txt)
    centers = [camera_center(pose) for pose, _ in pairs]
    names = {item[1] for item in centers}
    available = {path.name for path in image_dir.glob("*") if path.is_file()}
    missing = sorted(names - available)
    if missing:
        raise SystemExit(f"pose rows reference missing image files: {missing[:5]}")

    # Deterministic selection: the most compact cluster of `count` camera centres.
    best: tuple[float, int, list[int]] | None = None
    for index, (image_id, _name, center) in enumerate(centers):
        ranked = sorted(
            (
                (distance(center, other[2]), other[0], other_index)
                for other_index, other in enumerate(centers)
                if other_index != index
            ),
            key=lambda item: (item[0], item[1]),
        )
        chosen = [index] + [item[2] for item in ranked[: args.count - 1]]
        max_distance = max(distance(center, centers[item][2]) for item in chosen)
        candidate = (round(max_distance, 9), image_id, sorted(chosen))
        if best is None or candidate < best:
            best = candidate
    assert best is not None
    selected_indices = best[2]
    selected_records = [centers[index] for index in selected_indices]
    selected_names = sorted(record[1] for record in selected_records)
    selected_ids = sorted(record[0] for record in selected_records)

    managed_root = resolver._managed_root(subset)
    storage = subset.manifest.get("storage", {})
    target = resolver._safe_child(
        managed_root, storage.get("extracted_directory", f"extracted/{subset.subset_id}"), "smoke extracted directory"
    )
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)

    link_methods: dict[str, str] = {}
    for name in selected_names:
        link_methods[name] = link_or_copy(image_dir / name, target / "images" / "dslr_images_undistorted" / name)
    (target / "dslr_calibration_undistorted").mkdir(parents=True, exist_ok=True)
    shutil.copy2(cameras_txt, target / "dslr_calibration_undistorted" / "cameras.txt")
    filtered_lines: list[str] = list(header)
    for pose_line, points_line in pairs:
        if camera_center(pose_line)[0] in selected_ids:
            filtered_lines.append(pose_line)
            filtered_lines.append(points_line)
    (target / "dslr_calibration_undistorted" / "images.txt").write_text(
        "\n".join(filtered_lines) + "\n", encoding="utf-8", newline="\n"
    )

    selection_payload = {
        "dataset_id": subset.dataset_id,
        "subset_id": subset.subset_id,
        "dataset_version": subset.version,
        "selected_image_names": selected_names,
        "selected_image_ids": selected_ids,
        "camera_centres": {record[1]: [round(value, 6) for value in record[2]] for record in selected_records},
    }
    selection_sha = hashlib.sha256(
        json.dumps(selection_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    manifest = json.loads(subset.manifest_path.read_text(encoding="utf-8"))
    manifest["scene"]["image_count"] = len(selected_names)
    manifest["selection"] = {
        "method": (
            "Deterministic most-compact camera-centre cluster: for every image, take its "
            f"{args.count - 1} nearest camera centres (from COLMAP images.txt poses) and keep the cluster with the "
            "smallest maximum pairwise distance; ties are broken by image id."
        ),
        "selected_image_names": selected_names,
        "selected_image_count": len(selected_names),
        "subset_manifest_sha256": selection_sha,
        "curated_by": args.curated_by,
        "curated_at": now(),
    }
    manifest["dataset_version"] = subset.version

    split = {
        "schema_version": 1,
        "kind": "split",
        "split_id": "eth3d-delivery-area-smoke-v1",
        "dataset_id": subset.dataset_id,
        "subset_id": subset.subset_id,
        "dataset_version": subset.version,
        "created_at": now(),
        "frozen": True,
        "frozen_at": now(),
        "frozen_by": args.curated_by,
        "content_sha256": None,
        "leakage_rule": "Smoke images are a strict subset of delivery_area dev data and must never be reported as benchmark quality.",
        "groups": {
            "dev": [{"item_id": name, "kind": "image"} for name in selected_names],
            "validation": [],
            "held_out": [],
            "test": [],
        },
        "notes": "Smoke-only split; no held-out data.",
    }
    split["content_sha256"] = contracts.compute_split_content_sha256(split)
    split_errors = contracts.validate_manifest(split, "split") + contracts.validate_split_semantics(split)
    if split_errors:
        raise SystemExit(f"generated split manifest is invalid: {split_errors}")
    split_path = PROJECT_ROOT / "05-datasets" / "splits" / "eth3d-delivery-area-smoke-v1.json"
    split_path.parent.mkdir(parents=True, exist_ok=True)
    split_path.write_text(json.dumps(split, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    split_sha = hashlib.sha256(split_path.read_bytes()).hexdigest()

    manifest["split"] = {
        "role": "SMOKE",
        "split_file": "05-datasets/splits/eth3d-delivery-area-smoke-v1.json",
        "split_sha256": split_sha,
        "frozen": True,
        "leakage_rule": split["leakage_rule"],
    }
    errors = contracts.validate_manifest(manifest, "dataset_subset") + contracts.validate_dataset_subset_semantics(manifest)
    if errors:
        raise SystemExit(f"updated subset manifest is invalid: {errors}")
    subset.manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    refreshed = resolver.load_subset(args.dataset_id, args.subset)
    result = resolver.preflight(refreshed)
    resolved = resolver.resolve(resolver.load_subset(args.dataset_id, args.subset))

    print(
        json.dumps(
            {
                "selected_image_names": selected_names,
                "selected_image_ids": selected_ids,
                "selection_sha256": selection_sha,
                "cluster_max_distance_m": best[0],
                "link_methods": link_methods,
                "extracted_root": str(target),
                "preflight_ok": result["ok"],
                "lifecycle_state": result["lifecycle_state"],
                "checks": result["checks"],
                "split_file": "05-datasets/splits/eth3d-delivery-area-smoke-v1.json",
                "split_sha256": split_sha,
                "resolved_path": str(resolved),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if result["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
