#!/usr/bin/env python3
"""CPU-only, stdlib-only diagnosis of an ETH3D COLMAP registration run.

Reads a COLMAP run directory (sqlite ``database.db``, ``model_text/``,
``logs/``, optional ``colmap_manifest.json``) and the ETH3D dataset
calibration/images tree, and emits a deterministic JSON evidence file.

Diagnosis only: this script never runs COLMAP, never changes parameters,
and never touches thresholds or acceptance states.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import struct
from collections import defaultdict
from pathlib import Path

COLMAP_PAIR_ID_BASE = 2147483647
DEFAULT_CODE_COMMIT = "3ea3ea0516a85063c9384744034672b03786b1fa"

JPEG_SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


def decode_pair_id(pair_id: int) -> tuple[int, int]:
    """Decode a COLMAP database pair_id into two image ids."""
    image_id1, image_id2 = divmod(int(pair_id), COLMAP_PAIR_ID_BASE)
    return image_id1, image_id2


def _looks_like_pose_row(fields: list[str]) -> bool:
    if len(fields) < 10:
        return False
    try:
        int(fields[0])
        float(fields[1])
        float(fields[8])
    except ValueError:
        return False
    return True


def _looks_like_points2d_row(row: str) -> bool:
    """Return True for a COLMAP images.txt POINTS2D observation row."""
    fields = row.split()
    if len(fields) < 3 or len(fields) % 3 != 0:
        return False
    if _looks_like_pose_row(fields):
        return False
    try:
        for value in fields:
            float(value)
    except ValueError:
        return False
    return True


def _skip_points2d_row(lines: list[str], index: int) -> int:
    """Skip the next non-comment line only if it is a POINTS2D row."""
    probe = index
    while probe < len(lines):
        candidate = lines[probe].strip()
        if candidate and not candidate.startswith("#"):
            break
        probe += 1
    if probe < len(lines) and _looks_like_points2d_row(lines[probe]):
        return probe + 1
    return index


def parse_colmap_images_txt(path: Path) -> list[dict]:
    """Parse COLMAP text model ``images.txt`` pose records.

    A POINTS2D row may follow each pose record; it is skipped only when its
    content looks like a POINTS2D observation row (a multiple of three numeric
    tokens), so coordinate rows are never mistaken for poses while missing
    POINTS2D rows do not drop the next pose.
    """
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    records: list[dict] = []
    index = 0
    while index < len(lines):
        raw = lines[index].strip()
        index += 1
        if not raw or raw.startswith("#"):
            continue
        fields = raw.split()
        if len(fields) < 10:
            raise ValueError(f"{path}:{index}: malformed COLMAP image pose row")
        try:
            image_id = int(fields[0])
            camera_id = int(fields[8])
            qvec = [float(value) for value in fields[1:5]]
            tvec = [float(value) for value in fields[5:8]]
        except ValueError as exc:
            raise ValueError(f"{path}:{index}: invalid COLMAP pose values") from exc
        name = " ".join(fields[9:])
        records.append(
            {
                "image_id": image_id,
                "name": name,
                "camera_id": camera_id,
                "qvec": qvec,
                "tvec": tvec,
            }
        )
        # Skip a following POINTS2D row only when it actually looks like one.
        index = _skip_points2d_row(lines, index)
    return records


def load_sparse_models(model_text_dir: Path) -> list[dict]:
    """Load registered image lists from ``model_text/<n>/images.txt`` models."""
    model_text_dir = Path(model_text_dir)
    if not model_text_dir.is_dir():
        raise FileNotFoundError(f"model_text directory not found: {model_text_dir}")
    model_dirs = sorted(
        (path for path in model_text_dir.iterdir() if path.is_dir() and (path / "images.txt").is_file()),
        key=lambda path: (0, int(path.name)) if path.name.isdigit() else (1, path.name),
    )
    models: list[dict] = []
    for position, model_dir in enumerate(model_dirs):
        records = parse_colmap_images_txt(model_dir / "images.txt")
        model_index = int(model_dir.name) if model_dir.name.isdigit() else position
        models.append(
            {
                "model_index": model_index,
                "path": model_dir.as_posix(),
                "registered_image_ids": [record["image_id"] for record in records],
                "registered_names": [record["name"] for record in records],
            }
        )
    return models


def load_colmap_database(db_path: Path) -> dict:
    """Load per-image and per-pair matching statistics from COLMAP database.db."""
    db_path = Path(db_path)
    if not db_path.is_file():
        raise FileNotFoundError(f"COLMAP database not found: {db_path}")
    connection = sqlite3.connect(str(db_path))
    try:
        cursor = connection.cursor()
        images = {
            int(image_id): str(name)
            for image_id, name in cursor.execute("SELECT image_id, name FROM images ORDER BY image_id")
        }
        keypoints = {
            int(image_id): int(rows)
            for image_id, rows in cursor.execute("SELECT image_id, rows FROM keypoints")
        }
        total_pairs = int(cursor.execute("SELECT COUNT(*) FROM matches").fetchone()[0])
        total_two_view = int(cursor.execute("SELECT COUNT(*) FROM two_view_geometries").fetchone()[0])
        per_image: dict[int, dict] = {
            image_id: {
                "name": name,
                "keypoints": keypoints.get(image_id, 0),
                "raw_matches_total": 0,
                "raw_match_pairs": 0,
                "verified_inlier_matches_total": 0,
                "verified_pair_count": 0,
                "verified_config_counts": {},
            }
            for image_id, name in images.items()
        }
        raw_pairs: list[dict] = []
        for pair_id, rows in cursor.execute("SELECT pair_id, rows FROM matches ORDER BY pair_id"):
            rows = int(rows)
            if rows <= 0:
                continue
            image_id1, image_id2 = decode_pair_id(pair_id)
            raw_pairs.append({"image_id1": image_id1, "image_id2": image_id2, "rows": rows})
            for image_id in (image_id1, image_id2):
                if image_id in per_image:
                    per_image[image_id]["raw_matches_total"] += rows
                    per_image[image_id]["raw_match_pairs"] += 1
        verified_pairs: list[dict] = []
        verified_config_counts: dict[str, int] = {}
        for pair_id, rows, config in cursor.execute(
            "SELECT pair_id, rows, config FROM two_view_geometries ORDER BY pair_id"
        ):
            rows = int(rows)
            if rows <= 0:
                continue
            image_id1, image_id2 = decode_pair_id(pair_id)
            config_key = str(int(config))
            verified_pairs.append(
                {
                    "image_id1": image_id1,
                    "image_id2": image_id2,
                    "rows": rows,
                    "config": int(config),
                }
            )
            verified_config_counts[config_key] = verified_config_counts.get(config_key, 0) + 1
            for image_id in (image_id1, image_id2):
                if image_id in per_image:
                    per_image[image_id]["verified_inlier_matches_total"] += rows
                    per_image[image_id]["verified_pair_count"] += 1
                    counts = per_image[image_id]["verified_config_counts"]
                    counts[config_key] = counts.get(config_key, 0) + 1
        raw_pairs.sort(key=lambda item: (item["image_id1"], item["image_id2"]))
        verified_pairs.sort(key=lambda item: (item["image_id1"], item["image_id2"]))
    finally:
        connection.close()
    return {
        "images": images,
        "keypoints": keypoints,
        "per_image": per_image,
        "raw_pairs": raw_pairs,
        "verified_pairs": verified_pairs,
        "summary": {
            "total_pairs": total_pairs,
            "total_two_view_geometries": total_two_view,
            "pairs_with_raw_matches": len(raw_pairs),
            "total_raw_matches": sum(item["rows"] for item in raw_pairs),
            "pairs_with_verified_inliers": len(verified_pairs),
            "total_verified_inliers": sum(item["rows"] for item in verified_pairs),
            "verified_config_counts": dict(sorted(verified_config_counts.items())),
        },
    }


def _empty_pair_class() -> dict:
    return {
        "raw_pairs": 0,
        "raw_matches_total": 0,
        "verified_pairs": 0,
        "verified_inliers_total": 0,
        "verified_config_counts": {},
    }


def summarize_registration(official_names: list[str], db: dict, sparse_models: list[dict]) -> dict:
    """Summarize registered/unregistered images, overlap and pair graph classes."""
    official_names = list(official_names)
    official_set = set(official_names)
    db_images = db["images"]
    db_names = set(db_images.values())
    name_to_id = {name: image_id for image_id, name in db_images.items()}

    missing_from_database = sorted(official_set - db_names)
    missing_from_official = sorted(db_names - official_set)

    adjacency: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    for pair in db["verified_pairs"]:
        adjacency[pair["image_id1"]].append((pair["image_id2"], pair["rows"], pair["config"]))
        adjacency[pair["image_id2"]].append((pair["image_id1"], pair["rows"], pair["config"]))

    models: list[dict] = []
    for model in sparse_models:
        registered_names = list(model["registered_names"])
        registered_set = set(registered_names)
        models.append(
            {
                "model_index": int(model["model_index"]),
                "path": model.get("path"),
                "registered_count": len(registered_names),
                "registered_images": registered_names,
                "registered_image_ids": list(model["registered_image_ids"]),
                "unregistered": [name for name in official_names if name not in registered_set],
                "registered_outside_official": sorted(registered_set - official_set),
            }
        )

    if models:
        best_model = max(models, key=lambda item: (item["registered_count"], -item["model_index"]))
        best_model_index = best_model["model_index"]
        best_registered_set = set(best_model["registered_images"])
    else:
        best_model = None
        best_model_index = None
        best_registered_set = set()

    best_registered = [name for name in official_names if name in best_registered_set]
    best_unregistered = [name for name in official_names if name not in best_registered_set]

    registered_any: set[str] = set()
    for model in models:
        registered_any.update(model["registered_images"])
    never_registered = [name for name in official_names if name not in registered_any]

    per_image: dict[str, dict] = {}
    for name in official_names:
        image_id = name_to_id.get(name)
        registered_in_models = [
            model["model_index"] for model in models if name in set(model["registered_images"])
        ]
        record: dict = {
            "image_id": image_id,
            "registered_in_models": registered_in_models,
            "registered_in_best_model": name in best_registered_set,
            "registered_in_any_model": bool(registered_in_models),
        }
        stats = db["per_image"].get(image_id) if image_id is not None else None
        if stats is None:
            record.update(
                {
                    "keypoints": 0,
                    "raw_matches_total": 0,
                    "raw_match_pairs": 0,
                    "verified_inlier_matches_total": 0,
                    "verified_pair_count": 0,
                    "verified_config_counts": {},
                    "verified_neighbors_registered": 0,
                    "verified_neighbors_unregistered": 0,
                    "verified_inlier_matches_to_registered": 0,
                    "verified_inlier_matches_to_unregistered": 0,
                    "max_verified_inliers_to_registered": 0,
                    "neighbors": [],
                }
            )
        else:
            neighbors = []
            for neighbor_id, inliers, config in adjacency.get(image_id, []):
                neighbor_name = db_images.get(neighbor_id)
                neighbors.append(
                    {
                        "image_id": neighbor_id,
                        "name": neighbor_name,
                        "inliers": inliers,
                        "config": config,
                        "registered_in_best_model": neighbor_name in best_registered_set,
                    }
                )
            neighbors.sort(key=lambda item: (-item["inliers"], item["image_id"]))
            to_registered = [item for item in neighbors if item["registered_in_best_model"]]
            to_unregistered = [item for item in neighbors if not item["registered_in_best_model"]]
            record.update(
                {
                    "keypoints": stats["keypoints"],
                    "raw_matches_total": stats["raw_matches_total"],
                    "raw_match_pairs": stats["raw_match_pairs"],
                    "verified_inlier_matches_total": stats["verified_inlier_matches_total"],
                    "verified_pair_count": stats["verified_pair_count"],
                    "verified_config_counts": stats["verified_config_counts"],
                    "verified_neighbors_registered": len(to_registered),
                    "verified_neighbors_unregistered": len(to_unregistered),
                    "verified_inlier_matches_to_registered": sum(item["inliers"] for item in to_registered),
                    "verified_inlier_matches_to_unregistered": sum(item["inliers"] for item in to_unregistered),
                    "max_verified_inliers_to_registered": max(
                        (item["inliers"] for item in to_registered), default=0
                    ),
                    "neighbors": neighbors,
                }
            )
        per_image[name] = record

    registered_id_set = {name_to_id[name] for name in best_registered_set if name in name_to_id}
    graph = {
        "registered_registered": _empty_pair_class(),
        "registered_unregistered": _empty_pair_class(),
        "unregistered_unregistered": _empty_pair_class(),
    }

    def pair_class(image_id1: int, image_id2: int) -> str:
        first_registered = image_id1 in registered_id_set
        second_registered = image_id2 in registered_id_set
        if first_registered and second_registered:
            return "registered_registered"
        if first_registered or second_registered:
            return "registered_unregistered"
        return "unregistered_unregistered"

    for pair in db["raw_pairs"]:
        bucket = graph[pair_class(pair["image_id1"], pair["image_id2"])]
        bucket["raw_pairs"] += 1
        bucket["raw_matches_total"] += pair["rows"]
    for pair in db["verified_pairs"]:
        bucket = graph[pair_class(pair["image_id1"], pair["image_id2"])]
        bucket["verified_pairs"] += 1
        bucket["verified_inliers_total"] += pair["rows"]
        config_key = str(pair["config"])
        counts = bucket["verified_config_counts"]
        counts[config_key] = counts.get(config_key, 0) + 1
    for bucket in graph.values():
        bucket["verified_config_counts"] = dict(sorted(bucket["verified_config_counts"].items()))

    return {
        "models": models,
        "best_model_index": best_model_index,
        "best_model_registered_count": best_model["registered_count"] if best_model else 0,
        "best_model_registered": best_registered,
        "best_model_unregistered": best_unregistered,
        "never_registered": never_registered,
        "missing_from_database": missing_from_database,
        "missing_from_official": missing_from_official,
        "per_image": per_image,
        "graph": graph,
    }


def parse_mapper_log(path: Path) -> dict:
    """Extract initial pairs, registration attempts and failure events from mapper.log."""
    initial_re = re.compile(r"Registering initial image pair #(\d+) and #(\d+)")
    register_re = re.compile(r"Registering image #(\d+) \(num_reg_frames=(\d+)\)")
    sees_re = re.compile(r"=> Image sees (\d+) / (\d+) points")
    matches_count_re = re.compile(r"\]\s+(\d+) in [\d.]+s")
    images_count_re = re.compile(r"\]\s+(\d+) in [\d.]+s \(connected (\d+)\)")

    reconstructions: list[dict] = []
    current: dict | None = None
    last_attempt: dict | None = None
    discarded_no_initial_pair = 0
    linear_solver_failures = 0
    loaded_matches_pairs: int | None = None
    images_loaded: int | None = None
    images_connected: int | None = None
    expect_matches_count = False
    expect_images_count = False

    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    for line in lines:
        if "Loading matches" in line:
            expect_matches_count = True
            continue
        if "Loading images" in line:
            expect_images_count = True
            continue
        if expect_matches_count:
            match = matches_count_re.search(line)
            if match:
                loaded_matches_pairs = int(match.group(1))
                expect_matches_count = False
        if expect_images_count:
            match = images_count_re.search(line)
            if match:
                images_loaded = int(match.group(1))
                images_connected = int(match.group(2))
                expect_images_count = False

        initial_match = initial_re.search(line)
        if initial_match:
            current = {
                "index": len(reconstructions),
                "initial_pair": [int(initial_match.group(1)), int(initial_match.group(2))],
                "attempts": [],
                "kept": False,
            }
            reconstructions.append(current)
            last_attempt = None
            continue
        register_match = register_re.search(line)
        if register_match:
            if current is None:
                current = {
                    "index": len(reconstructions),
                    "initial_pair": None,
                    "attempts": [],
                    "kept": False,
                }
                reconstructions.append(current)
            last_attempt = {
                "image_id": int(register_match.group(1)),
                "num_reg_frames": int(register_match.group(2)),
                "sees_points": None,
                "total_points": None,
                "registered": True,
            }
            current["attempts"].append(last_attempt)
            continue
        sees_match = sees_re.search(line)
        if sees_match and last_attempt is not None:
            last_attempt["sees_points"] = int(sees_match.group(1))
            last_attempt["total_points"] = int(sees_match.group(2))
            continue
        if "Could not register, trying another image." in line and last_attempt is not None:
            last_attempt["registered"] = False
            continue
        if "Keeping successful reconstruction" in line and current is not None:
            current["kept"] = True
            current = None
            last_attempt = None
            continue
        if "Discarding reconstruction due to no initial pair" in line:
            discarded_no_initial_pair += 1
            continue
        if "Linear solver failure" in line:
            linear_solver_failures += 1
            continue

    for reconstruction in reconstructions:
        initial_pair = reconstruction["initial_pair"] or []
        successful_attempts = [
            attempt["image_id"] for attempt in reconstruction["attempts"] if attempt["registered"]
        ]
        failed_attempts = [
            attempt["image_id"] for attempt in reconstruction["attempts"] if not attempt["registered"]
        ]
        ordered_ids: list[int] = []
        for image_id in list(initial_pair) + successful_attempts:
            if image_id not in ordered_ids:
                ordered_ids.append(image_id)
        reconstruction["registered_image_ids"] = ordered_ids
        reconstruction["failed_image_ids"] = failed_attempts
        reconstruction["failed_attempts"] = [
            attempt for attempt in reconstruction["attempts"] if not attempt["registered"]
        ]

    return {
        "reconstruction_count": len(reconstructions),
        "kept_reconstructions": sum(1 for item in reconstructions if item["kept"]),
        "discarded_no_initial_pair": discarded_no_initial_pair,
        "linear_solver_failures": linear_solver_failures,
        "loaded_matches_pairs": loaded_matches_pairs,
        "images_loaded": images_loaded,
        "images_connected": images_connected,
        "initial_pairs": [item["initial_pair"] for item in reconstructions if item["initial_pair"]],
        "reconstructions": reconstructions,
    }


def read_jpeg_dimensions(path: Path) -> tuple[int, int]:
    """Read JPEG width/height from the first SOF marker using stdlib only."""
    with Path(path).open("rb") as handle:
        data = handle.read(1 << 20)
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError(f"{path}: not a JPEG file (missing SOI marker)")
    index = 2
    while index + 3 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        while index < len(data) and data[index] == 0xFF:
            index += 1
        if index >= len(data):
            break
        marker = data[index]
        index += 1
        if marker == 0xD9 or marker == 0xDA:
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > len(data):
            break
        segment_length = struct.unpack(">H", data[index:index + 2])[0]
        if segment_length < 2:
            raise ValueError(f"{path}: invalid JPEG segment length")
        if marker in JPEG_SOF_MARKERS:
            if index + 7 > len(data):
                break
            height, width = struct.unpack(">HH", data[index + 3:index + 7])
            if width <= 0 or height <= 0:
                raise ValueError(f"{path}: invalid JPEG dimensions {width}x{height}")
            return width, height
        index += segment_length
    raise ValueError(f"{path}: JPEG SOF marker not found")


def resolve_image_path(dataset_root: Path, name: str) -> Path | None:
    dataset_root = Path(dataset_root)
    basename = Path(name).name
    candidates = [
        dataset_root / name,
        dataset_root / "images" / name,
        dataset_root / "images" / basename,
        dataset_root / "images" / "dslr_images_undistorted" / basename,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def collect_image_properties(dataset_root: Path, image_names: list[str]) -> dict:
    """Collect stdlib-only image-level properties (dimensions, bytes, density proxy)."""
    dataset_root = Path(dataset_root)
    records: dict[str, dict] = {}
    for name in image_names:
        path = resolve_image_path(dataset_root, name)
        if path is None:
            records[name] = {"found": False}
            continue
        width, height = read_jpeg_dimensions(path)
        byte_count = path.stat().st_size
        pixels = width * height
        try:
            relative_path = path.relative_to(dataset_root).as_posix()
        except ValueError:
            relative_path = path.name
        records[name] = {
            "found": True,
            "path": relative_path,
            "width": width,
            "height": height,
            "aspect_ratio": round(width / height, 4),
            "megapixels": round(pixels / 1_000_000.0, 4),
            "bytes": byte_count,
            "bytes_per_pixel": round(byte_count / pixels, 4),
        }
    return {
        "images": records,
        "method": (
            "stdlib JPEG SOF dimension parsing and file size; bytes_per_pixel is a coarse "
            "JPEG compression-density proxy, not a pixel gradient or entropy measurement"
        ),
    }


def extract_command_flags(command: list | None) -> dict:
    """Extract --flag value pairs from a recorded command list."""
    flags: dict[str, object] = {}
    if not isinstance(command, list):
        return flags
    index = 0
    while index < len(command):
        token = str(command[index])
        if token.startswith("--"):
            key = token[2:]
            if "=" in key:
                flag_name, value = key.split("=", 1)
                flags[flag_name] = value
                index += 1
            elif index + 1 < len(command) and not str(command[index + 1]).startswith("--"):
                flags[key] = str(command[index + 1])
                index += 2
            else:
                flags[key] = True
                index += 1
        else:
            index += 1
    return flags


def summarize_run_manifest(path: Path) -> dict:
    """Summarize colmap_manifest.json without copying large stderr tails."""
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    raw_stages = manifest.get("stages", {}) or {}
    stages: dict[str, dict] = {}
    for name, stage in raw_stages.items():
        if not isinstance(stage, dict):
            continue
        command = stage.get("command")
        stages[name] = {
            "command": command,
            "command_flags": extract_command_flags(command if isinstance(command, list) else None),
            "exit_code": stage.get("exit_code"),
            "seconds": stage.get("seconds"),
        }
    aligner_source = manifest.get("model_aligner_attempts")
    if not aligner_source and isinstance(raw_stages, dict):
        aligner_source = raw_stages.get("model_aligner_attempts")
    aligner_attempts = []
    for attempt in aligner_source or []:
        if not isinstance(attempt, dict):
            continue
        command = attempt.get("command")
        aligner_attempts.append(
            {
                "command": command,
                "command_flags": extract_command_flags(command if isinstance(command, list) else None),
                "exit_code": attempt.get("exit_code"),
                "seconds": attempt.get("seconds"),
                "max_error": attempt.get("max_error"),
            }
        )
    return {
        "pipeline": manifest.get("pipeline"),
        "status": manifest.get("status"),
        "gpu": manifest.get("gpu"),
        "registered_images": manifest.get("registered_images"),
        "reference_camera_poses": manifest.get("reference_camera_poses"),
        "best_model": manifest.get("best_model"),
        "models": manifest.get("models"),
        "camera": manifest.get("camera"),
        "alignment_max_error": manifest.get("aligned_sfm_export", {}).get("alignment_max_error")
        if isinstance(manifest.get("aligned_sfm_export"), dict)
        else None,
        "stages": stages,
        "model_aligner_attempts": aligner_attempts,
    }


def load_official_images(dataset_root: Path) -> tuple[list[str], Path | None]:
    """Load official image names from ETH3D calibration or the images directory."""
    dataset_root = Path(dataset_root)
    calibration_path = dataset_root / "dslr_calibration_undistorted" / "images.txt"
    if calibration_path.is_file():
        return [record["name"] for record in parse_colmap_images_txt(calibration_path)], calibration_path
    images_dir = dataset_root / "images"
    if not images_dir.is_dir():
        raise FileNotFoundError(f"dataset images directory not found: {images_dir}")
    names: list[str] = []
    undistorted_dir = images_dir / "dslr_images_undistorted"
    if undistorted_dir.is_dir():
        names = [
            f"dslr_images_undistorted/{path.name}"
            for path in sorted(undistorted_dir.iterdir())
            if path.is_file()
        ]
    else:
        names = [path.name for path in sorted(images_dir.iterdir()) if path.is_file()]
    if not names:
        raise ValueError(f"no dataset images found under {images_dir}")
    return names, None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_evidence(
    run_dir: Path, dataset_root: Path, code_commit: str = DEFAULT_CODE_COMMIT
) -> dict:
    """Build the complete diagnosis evidence dictionary."""
    run_dir = Path(run_dir)
    dataset_root = Path(dataset_root)
    database_path = run_dir / "database.db"
    model_text_dir = run_dir / "model_text"
    mapper_log_path = run_dir / "logs" / "mapper.log"
    manifest_path = run_dir / "colmap_manifest.json"

    official_names, calibration_path = load_official_images(dataset_root)
    db = load_colmap_database(database_path)
    sparse_models = load_sparse_models(model_text_dir)
    summary = summarize_registration(official_names, db, sparse_models)
    mapper_log = parse_mapper_log(mapper_log_path) if mapper_log_path.is_file() else None
    image_properties = collect_image_properties(dataset_root, official_names)
    run_manifest = summarize_run_manifest(manifest_path) if manifest_path.is_file() else None

    mapper_vs_models: list[dict] = []
    reconstructions = mapper_log["reconstructions"] if mapper_log else []
    for model in summary["models"]:
        model_ids = set(model["registered_image_ids"])
        entry: dict = {
            "model_index": model["model_index"],
            "model_registered_count": model["registered_count"],
            "model_registered_image_ids": sorted(model_ids),
        }
        index = model["model_index"]
        if index < len(reconstructions):
            recon = reconstructions[index]
            recon_ids = set(recon["registered_image_ids"])
            initial_pair = recon["initial_pair"] or []
            entry.update(
                {
                    "mapper_log_registered_count": len(recon_ids),
                    "mapper_log_registered_image_ids": sorted(recon_ids),
                    "log_only_ids": sorted(recon_ids - model_ids),
                    "model_only_ids": sorted(model_ids - recon_ids),
                    "initial_pair": initial_pair,
                    "initial_pair_in_model": all(image_id in model_ids for image_id in initial_pair),
                    "failed_image_ids": recon["failed_image_ids"],
                    "kept": recon["kept"],
                }
            )
        else:
            entry.update(
                {
                    "mapper_log_registered_count": None,
                    "mapper_log_registered_image_ids": None,
                    "log_only_ids": None,
                    "model_only_ids": None,
                    "initial_pair": None,
                    "initial_pair_in_model": None,
                    "failed_image_ids": None,
                    "kept": None,
                }
            )
        mapper_vs_models.append(entry)

    hash_inputs: list[tuple[str, Path]] = [
        ("database.db", database_path),
        ("logs/mapper.log", mapper_log_path),
        ("colmap_manifest.json", manifest_path),
    ]
    for model in sparse_models:
        images_txt = Path(model["path"]) / "images.txt"
        hash_inputs.append((f"model_text/{model['model_index']}/images.txt", images_txt))
    if calibration_path is not None:
        hash_inputs.append(("dataset/dslr_calibration_undistorted/images.txt", calibration_path))
    inputs_sha256 = {
        label: sha256_file(path) for label, path in hash_inputs if path.is_file()
    }

    evidence = {
        "schema_version": 1,
        "kind": "eth3d_office_registration_diagnosis_evidence",
        "project_id": "KYN-LAB",
        "ticket": "TR-005-B",
        "experiment_id": "R-001",
        "code_commit": code_commit,
        "provenance_note": (
            "code_commit is the commit that introduced the diagnosis script and this evidence; "
            "the JSON is regenerated deterministically from the Git-external office run with no timestamp."
        ),
        "scene": "office",
        "run_dir": run_dir.as_posix(),
        "dataset_root": dataset_root.as_posix(),
        "official_image_count": len(official_names),
        "official_images_source": (
            calibration_path.relative_to(dataset_root).as_posix()
            if calibration_path is not None
            else "images_directory_listing"
        ),
        "official_images": official_names,
        "database_images": [db["images"][image_id] for image_id in sorted(db["images"])],
        "missing_from_database": summary["missing_from_database"],
        "missing_from_official": summary["missing_from_official"],
        "best_model_index": summary["best_model_index"],
        "best_model_registered_count": summary["best_model_registered_count"],
        "best_model_registered": summary["best_model_registered"],
        "best_model_unregistered": summary["best_model_unregistered"],
        "never_registered": summary["never_registered"],
        "sparse_models": summary["models"],
        "per_image": summary["per_image"],
        "graph": summary["graph"],
        "database_summary": db["summary"],
        "verified_pairs": db["verified_pairs"],
        "mapper_log": mapper_log,
        "mapper_vs_models": mapper_vs_models,
        "image_properties": image_properties,
        "run_manifest": run_manifest,
        "inputs_sha256": inputs_sha256,
        "limitations": [
            "Pixel-level texture/entropy was not computed: decoding 26 full-resolution 6221x4146 JPEGs in pure Python is too heavy for a stdlib-only script. Keypoint counts and JPEG bytes-per-pixel are used only as coarse texture/detail proxies.",
            "Single existing run analyzed; no parameter sweep or re-run was executed by this diagnosis.",
            "No ground-truth occlusion or visibility labels are available; overlap is inferred only from two-view verified inlier counts.",
            "COLMAP two_view_geometries config values are reported as stored (2=CALIBRATED, 3=UNCALIBRATED, 6=PLANAR_OR_PANORAMIC in the COLMAP enum); no geometric re-verification was run.",
            "Evidence JSON contains no timestamp so repeated runs are byte-stable for diffing.",
        ],
    }
    return evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path, help="COLMAP run directory (database.db, model_text, logs)")
    parser.add_argument("--dataset-root", required=True, type=Path, help="ETH3D scene root (dslr_calibration_undistorted, images)")
    parser.add_argument("--output", required=True, type=Path, help="Output evidence JSON path")
    parser.add_argument(
        "--code-commit",
        default=DEFAULT_CODE_COMMIT,
        help="Repository commit that produced this evidence",
    )
    args = parser.parse_args(argv)
    evidence = build_evidence(args.run_dir, args.dataset_root, args.code_commit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote diagnosis evidence: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
