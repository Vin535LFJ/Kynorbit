#!/usr/bin/env python3
"""Run a reproducible CPU COLMAP sparse-SfM baseline for ETH3D (shared or multi-camera)."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import time
from pathlib import Path


CAMERA_CONFIGURATION_CHOICES = ("auto", "shared", "multi")


def validate_pinhole_camera(
    camera: dict, source: str, seen_ids: set[int] | None = None
) -> dict:
    """Validate one PINHOLE camera record and return a normalized copy."""
    camera_id = camera.get("camera_id")
    if not isinstance(camera_id, int) or isinstance(camera_id, bool):
        raise ValueError(f"{source}: invalid camera id {camera_id!r}")
    if seen_ids is not None:
        if camera_id in seen_ids:
            raise ValueError(f"{source}: duplicate camera id {camera_id}")
        seen_ids.add(camera_id)
    model = camera.get("model")
    if model != "PINHOLE":
        raise ValueError(f"{source}: expected PINHOLE camera, got {model!r}")
    width, height = camera.get("width"), camera.get("height")
    if (
        not isinstance(width, int) or isinstance(width, bool)
        or not isinstance(height, int) or isinstance(height, bool)
        or width <= 0 or height <= 0
    ):
        raise ValueError(f"{source}: invalid dimensions for camera {camera_id}")
    raw_params = camera.get("params")
    if not isinstance(raw_params, (list, tuple)):
        raise ValueError(f"{source}: invalid PINHOLE parameters for camera {camera_id}")
    try:
        params = [float(value) for value in raw_params]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{source}: invalid PINHOLE parameters for camera {camera_id}") from exc
    if len(params) != 4:
        raise ValueError(f"{source}: expected four PINHOLE parameters; got {len(params)}")
    if not all(math.isfinite(value) for value in params):
        raise ValueError(f"{source}: non-finite camera parameter for camera {camera_id}")
    if params[0] <= 0 or params[1] <= 0:
        raise ValueError(f"{source}: invalid PINHOLE focal lengths for camera {camera_id}")
    return {
        "camera_id": camera_id,
        "model": "PINHOLE",
        "width": width,
        "height": height,
        "params": params,
    }


def parse_pinhole_cameras(path: Path) -> list[dict]:
    """Parse all PINHOLE camera records, validating ids, dimensions and parameters."""
    records: list[dict] = []
    seen_ids: set[int] = set()
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 8:
            raise ValueError(f"{path}:{line_no}: malformed camera record")
        try:
            camera_id, model = int(fields[0]), fields[1]
            width, height = int(fields[2]), int(fields[3])
            params = [float(value) for value in fields[4:]]
        except ValueError as exc:
            raise ValueError(f"{path}:{line_no}: invalid camera record") from exc
        records.append(
            validate_pinhole_camera(
                {
                    "camera_id": camera_id,
                    "model": model,
                    "width": width,
                    "height": height,
                    "params": params,
                },
                f"{path}:{line_no}",
                seen_ids,
            )
        )
    if not records:
        raise ValueError(f"No camera records found in {path}")
    return sorted(records, key=lambda record: record["camera_id"])


def parse_single_pinhole_camera(path: Path) -> dict:
    records = parse_pinhole_cameras(path)
    if len(records) != 1:
        raise ValueError(f"Expected exactly one shared camera; found {len(records)}")
    return records[0]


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


def parse_image_cameras(path: Path) -> list[dict]:
    """Parse image name -> camera_id mapping from COLMAP images.txt pose rows only."""
    lines = path.read_text(encoding="utf-8").splitlines()
    images: list[dict] = []
    seen_ids: set[int] = set()
    seen_names: set[str] = set()
    index = 0
    while index < len(lines):
        row = lines[index].strip()
        index += 1
        if not row or row.startswith("#"):
            continue
        fields = row.split()
        if len(fields) < 10:
            raise ValueError(f"{path}:{index}: malformed COLMAP image pose row")
        try:
            image_id = int(fields[0])
            pose = [float(value) for value in fields[1:8]]
            camera_id = int(fields[8])
        except ValueError as exc:
            raise ValueError(f"{path}:{index}: invalid image pose row") from exc
        name = " ".join(fields[9:])
        if image_id in seen_ids:
            raise ValueError(f"{path}:{index}: duplicate image id {image_id}")
        if not name:
            raise ValueError(f"{path}:{index}: missing image filename")
        if name.casefold() in seen_names:
            raise ValueError(f"{path}:{index}: duplicate image name {name}")
        if not all(math.isfinite(value) for value in pose):
            raise ValueError(f"{path}:{index}: non-finite image pose")
        if math.sqrt(sum(value * value for value in pose[:4])) < 1e-10:
            raise ValueError(f"{path}:{index}: zero quaternion")
        images.append({"image_id": image_id, "camera_id": camera_id, "name": name})
        seen_ids.add(image_id)
        seen_names.add(name.casefold())
        # Skip a following POINTS2D row only when it actually looks like one.
        index = _skip_points2d_row(lines, index)
    if not images:
        raise ValueError(f"No COLMAP image pose records found in {path}")
    return images


def build_camera_configuration(
    cameras_path: Path, images_path: Path, requested: str = "auto"
) -> dict:
    if requested not in CAMERA_CONFIGURATION_CHOICES:
        raise ValueError(f"Unsupported camera configuration: {requested}")
    cameras = parse_pinhole_cameras(cameras_path)
    images = parse_image_cameras(images_path)
    camera_ids = {camera["camera_id"] for camera in cameras}
    for image in images:
        if image["camera_id"] not in camera_ids:
            raise ValueError(
                f"{images_path}: image {image['name']} references unknown camera id "
                f"{image['camera_id']}"
            )
    if requested == "auto":
        mode = "shared" if len(cameras) == 1 else "multi"
    else:
        mode = requested
    if mode == "shared" and len(cameras) != 1:
        raise ValueError(f"Expected exactly one shared camera; found {len(cameras)}")
    image_counts = {str(camera["camera_id"]): 0 for camera in cameras}
    for image in images:
        image_counts[str(image["camera_id"])] += 1
    return {
        "requested": requested,
        "mode": mode,
        "cameras": cameras,
        "images": images,
        "camera_image_counts": image_counts,
        "camera": cameras[0] if len(cameras) == 1 else None,
    }


COLMAP_CAMERA_MODEL_NAMES = {
    0: "SIMPLE_PINHOLE",
    1: "PINHOLE",
    2: "SIMPLE_RADIAL",
    3: "RADIAL",
    4: "OPENCV",
    5: "OPENCV_FISHEYE",
    6: "FULL_OPENCV",
    7: "FOV",
    8: "SIMPLE_RADIAL_FISHEYE",
    9: "RADIAL_FISHEYE",
    10: "THIN_PRISM_FISHEYE",
}
PINHOLE_MODEL_ID = 1


def encode_pinhole_params(params: list[float]) -> bytes:
    if len(params) != 4 or not all(math.isfinite(value) for value in params):
        raise ValueError("PINHOLE camera requires four finite parameters")
    return struct.pack("<4d", *(float(value) for value in params))


def decode_camera_params(blob: bytes) -> list[float]:
    if blob is None or len(blob) % 8 != 0:
        raise ValueError("Invalid COLMAP camera parameter BLOB")
    return list(struct.unpack(f"<{len(blob) // 8}d", blob))


def _database_camera_rows(connection: sqlite3.Connection) -> list[dict]:
    rows = connection.execute(
        "SELECT camera_id, model, width, height, params, prior_focal_length "
        "FROM cameras ORDER BY camera_id"
    ).fetchall()
    records = []
    for camera_id, model_id, width, height, params_blob, prior in rows:
        records.append({
            "camera_id": camera_id,
            "model_id": model_id,
            "model": COLMAP_CAMERA_MODEL_NAMES.get(model_id, f"UNKNOWN_{model_id}"),
            "width": width,
            "height": height,
            "params": decode_camera_params(params_blob),
            "prior_focal_length": prior,
        })
    return records


def _database_image_cameras(connection: sqlite3.Connection) -> dict[str, int]:
    rows = connection.execute("SELECT name, camera_id FROM images ORDER BY name").fetchall()
    return {name: camera_id for name, camera_id in rows}


def _normalized_official_cameras(cameras: list[dict]) -> list[dict]:
    seen: set[int] = set()
    normalized = [
        validate_pinhole_camera(camera, "official cameras", seen) for camera in cameras
    ]
    if not normalized:
        raise ValueError("No official cameras provided")
    return sorted(normalized, key=lambda record: record["camera_id"])


def patch_database_cameras(
    database_path: Path,
    cameras: list[dict],
    image_cameras: list[dict],
    prior_focal_length: int = 1,
) -> dict:
    """Replace COLMAP sqlite cameras, image->camera links and rig/frame links with official calibration."""
    official_cameras = _normalized_official_cameras(cameras)
    official_by_id = {camera["camera_id"]: camera for camera in official_cameras}
    official_image_map: dict[str, int] = {}
    seen_names: set[str] = set()
    for image in image_cameras:
        name = image.get("name")
        camera_id = image.get("camera_id")
        if not isinstance(name, str) or not name:
            raise ValueError("Image record is missing a filename")
        if name.casefold() in seen_names:
            raise ValueError(f"Duplicate official image name {name}")
        if camera_id not in official_by_id:
            raise ValueError(f"Image {name} references unknown camera id {camera_id}")
        seen_names.add(name.casefold())
        official_image_map[name] = camera_id

    database_path = Path(database_path)
    connection = sqlite3.connect(str(database_path))
    try:
        tables = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        if "cameras" not in tables or "images" not in tables:
            raise ValueError(f"COLMAP database is missing cameras/images tables: {database_path}")
        camera_columns = {row[1] for row in connection.execute("PRAGMA table_info(cameras)")}
        required_camera_columns = {
            "camera_id", "model", "width", "height", "params", "prior_focal_length"
        }
        if not required_camera_columns <= camera_columns:
            raise ValueError(
                "Unsupported COLMAP cameras table schema: missing "
                + ", ".join(sorted(required_camera_columns - camera_columns))
            )
        image_columns = {row[1] for row in connection.execute("PRAGMA table_info(images)")}
        if not {"name", "camera_id"} <= image_columns:
            raise ValueError("Unsupported COLMAP images table schema")

        rig_tables = {"rigs", "frames", "frame_data"}
        present_rig_tables = rig_tables & tables
        if present_rig_tables and not rig_tables <= tables:
            raise ValueError(
                "Unsupported COLMAP rig schema: missing "
                + ", ".join(sorted(rig_tables - tables))
            )
        use_rigs = rig_tables <= tables
        pre_rig_count = pre_frame_count = pre_frame_data_count = 0
        if use_rigs:
            required_columns = {
                "rigs": {"rig_id", "ref_sensor_id", "ref_sensor_type"},
                "frames": {"frame_id", "rig_id"},
                "frame_data": {"frame_id", "data_id", "sensor_id", "sensor_type"},
            }
            for table_name, columns in required_columns.items():
                actual = {row[1] for row in connection.execute(f"PRAGMA table_info({table_name})")}
                if not columns <= actual:
                    raise ValueError(
                        f"Unsupported COLMAP {table_name} table schema: missing "
                        + ", ".join(sorted(columns - actual))
                    )
            if "rig_sensors" in tables:
                rig_sensor_count = connection.execute(
                    "SELECT COUNT(*) FROM rig_sensors"
                ).fetchone()[0]
                if rig_sensor_count:
                    raise ValueError("Unsupported multi-sensor COLMAP rig database")
            image_ids = {row[0] for row in connection.execute("SELECT image_id FROM images")}
            pre_frame_data = connection.execute(
                "SELECT frame_id, data_id, sensor_id, sensor_type FROM frame_data"
            ).fetchall()
            if (
                len(pre_frame_data) != len(image_ids)
                or {row[1] for row in pre_frame_data} != image_ids
                or any(row[3] != 0 for row in pre_frame_data)
            ):
                raise ValueError(
                    "Unsupported COLMAP frame_data layout: expected one camera sensor per image"
                )
            pre_rig_count = connection.execute("SELECT COUNT(*) FROM rigs").fetchone()[0]
            pre_frame_count = connection.execute("SELECT COUNT(*) FROM frames").fetchone()[0]
            pre_frame_data_count = len(pre_frame_data)

        pre_cameras = _database_camera_rows(connection)
        pre_image_map = _database_image_cameras(connection)
        missing_images = sorted(set(official_image_map) - set(pre_image_map))
        unexpected_images = sorted(set(pre_image_map) - set(official_image_map))
        if missing_images or unexpected_images:
            raise ValueError(
                "COLMAP database images do not match official images.txt: "
                f"missing={missing_images[:5]} unexpected={unexpected_images[:5]}"
            )

        with connection:
            for camera in official_cameras:
                params_blob = encode_pinhole_params(camera["params"])
                cursor = connection.execute(
                    "UPDATE cameras SET model = ?, width = ?, height = ?, params = ?, "
                    "prior_focal_length = ? WHERE camera_id = ?",
                    (
                        PINHOLE_MODEL_ID, camera["width"], camera["height"], params_blob,
                        prior_focal_length, camera["camera_id"],
                    ),
                )
                if cursor.rowcount == 0:
                    connection.execute(
                        "INSERT INTO cameras "
                        "(camera_id, model, width, height, params, prior_focal_length) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            camera["camera_id"], PINHOLE_MODEL_ID, camera["width"],
                            camera["height"], params_blob, prior_focal_length,
                        ),
                    )
                elif cursor.rowcount != 1:
                    raise RuntimeError(f"Unexpected camera update count for {camera['camera_id']}")
            for name, camera_id in sorted(official_image_map.items()):
                cursor = connection.execute(
                    "UPDATE images SET camera_id = ? WHERE name = ?", (camera_id, name)
                )
                if cursor.rowcount != 1:
                    raise RuntimeError(f"Unexpected image update count for {name}")
            official_ids = sorted(official_by_id)
            placeholders = ",".join("?" for _ in official_ids)
            connection.execute(
                f"DELETE FROM cameras WHERE camera_id NOT IN ({placeholders})", official_ids
            )

            rig_frame_patch = {
                "applied": False,
                "reason": "database has no COLMAP rigs/frames tables",
            }
            if use_rigs:
                image_rows = connection.execute(
                    "SELECT image_id, camera_id FROM images ORDER BY image_id"
                ).fetchall()
                used_camera_ids = sorted({camera_id for _, camera_id in image_rows})
                rig_ids = {
                    camera_id: index
                    for index, camera_id in enumerate(used_camera_ids, start=1)
                }
                connection.execute("DELETE FROM frame_data")
                connection.execute("DELETE FROM frames")
                connection.execute("DELETE FROM rigs")
                if "rig_sensors" in tables:
                    connection.execute("DELETE FROM rig_sensors")
                for camera_id in used_camera_ids:
                    connection.execute(
                        "INSERT INTO rigs (rig_id, ref_sensor_id, ref_sensor_type) "
                        "VALUES (?, ?, 0)",
                        (rig_ids[camera_id], camera_id),
                    )
                for image_id, camera_id in image_rows:
                    connection.execute(
                        "INSERT INTO frames (frame_id, rig_id) VALUES (?, ?)",
                        (image_id, rig_ids[camera_id]),
                    )
                    connection.execute(
                        "INSERT INTO frame_data "
                        "(frame_id, data_id, sensor_id, sensor_type) VALUES (?, ?, ?, 0)",
                        (image_id, image_id, camera_id),
                    )
                rig_rows = connection.execute(
                    "SELECT rig_id, ref_sensor_id, ref_sensor_type FROM rigs ORDER BY rig_id"
                ).fetchall()
                frame_rows = connection.execute(
                    "SELECT frame_id, rig_id FROM frames ORDER BY frame_id"
                ).fetchall()
                frame_data_rows = connection.execute(
                    "SELECT frame_id, data_id, sensor_id, sensor_type "
                    "FROM frame_data ORDER BY frame_id, data_id"
                ).fetchall()
                expected_rigs = [(rig_ids[camera_id], camera_id, 0) for camera_id in used_camera_ids]
                expected_frames = [
                    (image_id, rig_ids[camera_id]) for image_id, camera_id in image_rows
                ]
                expected_frame_data = [
                    (image_id, image_id, camera_id, 0) for image_id, camera_id in image_rows
                ]
                if [tuple(row) for row in rig_rows] != expected_rigs:
                    raise ValueError("COLMAP database rigs do not match patched cameras")
                if [tuple(row) for row in frame_rows] != expected_frames:
                    raise ValueError("COLMAP database frames do not match patched images")
                if [tuple(row) for row in frame_data_rows] != expected_frame_data:
                    raise ValueError("COLMAP database frame_data does not match patched cameras")
                rig_frame_patch = {
                    "applied": True,
                    "schema": "COLMAP rigs/frames/frame_data",
                    "pre_patch_rig_count": pre_rig_count,
                    "pre_patch_frame_count": pre_frame_count,
                    "pre_patch_frame_data_count": pre_frame_data_count,
                    "post_patch_rig_count": len(rig_rows),
                    "post_patch_frame_count": len(frame_rows),
                    "post_patch_frame_data_count": len(frame_data_rows),
                    "post_patch_rigs": [
                        {
                            "rig_id": row[0],
                            "ref_sensor_id": row[1],
                            "ref_sensor_type": row[2],
                        }
                        for row in rig_rows
                    ],
                    "verified": True,
                }

            post_cameras = _database_camera_rows(connection)
            post_image_map = _database_image_cameras(connection)
            normalized_post = [
                {key: record[key] for key in ("camera_id", "model", "width", "height", "params")}
                for record in post_cameras
            ]
            if normalized_post != official_cameras:
                raise ValueError(
                    "COLMAP database cameras do not match official cameras after patching"
                )
            if post_image_map != official_image_map:
                raise ValueError(
                    "COLMAP database image->camera mapping does not match official "
                    "images.txt after patching"
                )
            foreign_key_violations = [
                list(row) for row in connection.execute("PRAGMA foreign_key_check")
            ]
            if foreign_key_violations:
                raise ValueError(
                    "COLMAP database has foreign key violations after patching: "
                    f"{foreign_key_violations[:5]}"
                )
    finally:
        connection.close()

    counts = {str(camera["camera_id"]): 0 for camera in official_cameras}
    for camera_id in post_image_map.values():
        counts[str(camera_id)] += 1
    return {
        "database_path": str(database_path),
        "applied": True,
        "verified": True,
        "pre_patch_camera_count": len(pre_cameras),
        "pre_patch_cameras": pre_cameras,
        "pre_patch_image_camera_map": pre_image_map,
        "post_patch_camera_count": len(post_cameras),
        "post_patch_cameras": post_cameras,
        "post_patch_image_camera_map": post_image_map,
        "expected_cameras": official_cameras,
        "expected_image_camera_map": official_image_map,
        "cameras_match_official": True,
        "image_camera_mapping_match_official": True,
        "missing_official_images": [],
        "unexpected_database_images": [],
        "camera_image_counts": counts,
        "prior_focal_length": prior_focal_length,
        "foreign_key_violations": [],
        "rig_frame_patch": rig_frame_patch,
    }


def camera_centers_from_images_txt(path: Path) -> list[tuple[str, float, float, float]]:
    """Convert COLMAP world-to-camera quaternion/translation records to camera centers."""
    lines = path.read_text(encoding="utf-8").splitlines()
    output: list[tuple[str, float, float, float]] = []
    used_names: set[str] = set()
    index = 0
    while index < len(lines):
        row = lines[index].strip()
        index += 1
        if not row or row.startswith("#"):
            continue
        fields = row.split()
        if len(fields) < 10:
            raise ValueError(f"{path}:{index}: malformed COLMAP image pose row")
        try:
            q = [float(value) for value in fields[1:5]]
            t = [float(value) for value in fields[5:8]]
            name = " ".join(fields[9:])
        except ValueError as exc:
            raise ValueError(f"{path}:{index}: invalid pose values") from exc
        norm = math.sqrt(sum(value * value for value in q))
        if norm < 1e-10:
            raise ValueError(f"{path}:{index}: zero quaternion")
        qw, qx, qy, qz = [value / norm for value in q]
        rotation = [
            [1 - 2 * (qy*qy + qz*qz), 2 * (qx*qy - qz*qw), 2 * (qx*qz + qy*qw)],
            [2 * (qx*qy + qz*qw), 1 - 2 * (qx*qx + qz*qz), 2 * (qy*qz - qx*qw)],
            [2 * (qx*qz - qy*qw), 2 * (qy*qz + qx*qw), 1 - 2 * (qx*qx + qy*qy)],
        ]
        # C = -R^T * t
        center = [
            -sum(rotation[row_index][col] * t[row_index] for row_index in range(3))
            for col in range(3)
        ]
        if name.casefold() in used_names:
            raise ValueError(f"{path}:{index}: duplicate image name {name}")
        if not all(math.isfinite(value) for value in center):
            raise ValueError(f"{path}:{index}: non-finite camera center")
        output.append((name, center[0], center[1], center[2]))
        used_names.add(name.casefold())
        # Skip a following POINTS2D row only when it actually looks like one.
        index = _skip_points2d_row(lines, index)
    if not output:
        raise ValueError(f"No COLMAP camera poses found in {path}")
    return output


def resolve_image_root(data_root: Path, reference_centers: list[tuple[str, float, float, float]]) -> Path:
    """Choose the shallowest directory preserving COLMAP reference image names."""
    candidates = [data_root, data_root / "images", data_root / "images" / "dslr_images_undistorted"]
    for candidate in candidates:
        if candidate.is_dir() and all((candidate / name).is_file() for name, *_ in reference_centers):
            return candidate
    raise ValueError(
        "Could not preserve the original COLMAP image names from cameras/images.txt "
        "while mapping them to extracted image files"
    )

def find_git_root() -> Path | None:
    for candidate in (Path.cwd(), Path(__file__).resolve().parents[1]):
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
        raise ValueError(f"Reconstruction output must be outside Git worktree ({git_root})")
    return resolved


def run_stage(
    command: list[str],
    log_path: Path,
    timeout_seconds: int,
) -> dict:
    started = time.time()
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
        stdout = result.stdout or ""
        stderr = result.stderr or ""
        log_path.write_text(
            "COMMAND: " + " ".join(command) + "\n\nSTDOUT:\n" + stdout +
            "\nSTDERR:\n" + stderr,
            encoding="utf-8",
        )
        return {
            "command": command,
            "exit_code": result.returncode,
            "seconds": round(time.time() - started, 2),
            "log": str(log_path),
            "stdout_tail": stdout[-4000:],
            "stderr_tail": stderr[-4000:],
        }
    except subprocess.TimeoutExpired as exc:
        log_path.write_text(
            "COMMAND: " + " ".join(command) + "\nTIMEOUT after " +
            str(timeout_seconds) + " seconds\n" + str(exc),
            encoding="utf-8",
        )
        return {
            "command": command,
            "exit_code": 124,
            "seconds": round(time.time() - started, 2),
            "log": str(log_path),
            "error": "timeout",
        }
    except OSError as exc:
        log_path.write_text("COMMAND: " + " ".join(command) + "\nERROR: " + str(exc), encoding="utf-8")
        return {
            "command": command,
            "exit_code": 127,
            "seconds": round(time.time() - started, 2),
            "log": str(log_path),
            "error": str(exc),
        }


def find_models(sparse_dir: Path) -> list[Path]:
    if not sparse_dir.is_dir():
        return []
    return sorted(
        path for path in sparse_dir.iterdir()
        if path.is_dir() and any((path / name).is_file() for name in ("cameras.bin", "cameras.txt"))
    )


def count_colmap_pose_records(images_file: Path) -> int:
    """Count image pose records in COLMAP images.txt, not POINTS2D rows."""
    lines = images_file.read_text(encoding="utf-8").splitlines()
    count = 0
    index = 0
    while index < len(lines):
        row = lines[index].strip()
        index += 1
        if not row or row.startswith("#"):
            continue
        fields = row.split()
        if len(fields) < 10:
            continue
        try:
            int(fields[0])
            int(fields[8])
        except ValueError:
            continue
        count += 1
        # Skip a following POINTS2D row only when it actually looks like one.
        index = _skip_points2d_row(lines, index)
    return count


def model_registered_images(
    colmap: str, model_path: Path, output_root: Path, index: int, timeout_seconds: int
) -> tuple[int, dict]:
    text_path = output_root / "model_text" / str(index)
    text_path.mkdir(parents=True, exist_ok=True)
    result = run_stage(
        [
            colmap, "model_converter",
            "--input_path", str(model_path),
            "--output_path", str(text_path),
            "--output_type", "TXT",
        ],
        output_root / "logs" / f"model_converter_{index}.log",
        timeout_seconds,
    )
    if result["exit_code"] != 0:
        return 0, result
    images_file = text_path / "images.txt"
    if not images_file.is_file():
        return 0, result
    return count_colmap_pose_records(images_file), result


def detect_model_aligner_error_flag(help_text: str) -> str | None:
    """Return the COLMAP model_aligner robust threshold option supported by this version."""
    # The robust option contains the shorter substring. Test it first.
    if "--robust_alignment_max_error" in help_text:
        return "robust_alignment_max_error"
    if "--alignment_max_error" in help_text:
        return "alignment_max_error"
    return None


def read_help_log(path: Path) -> str:
    """Read the complete COLMAP command help log (never the truncated manifest tail)."""
    if not path.is_file():
        raise FileNotFoundError(f"COLMAP help log was not written: {path}")
    return path.read_text(encoding="utf-8", errors="replace")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--colmap", default="colmap")
    parser.add_argument("--max-image-size", type=int, default=1600)
    parser.add_argument("--max-features", type=int, default=8192)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--timeout-seconds", type=int, default=3600)
    parser.add_argument(
        "--camera-configuration",
        choices=CAMERA_CONFIGURATION_CHOICES,
        default="auto",
        help=(
            "Camera configuration mode: auto (shared for 1 camera, multi for >1), "
            "shared (single PINHOLE camera), or multi (per-image camera_id from images.txt)"
        ),
    )
    args = parser.parse_args()

    manifest: dict = {
        "experiment_id": "R-001",
        "pipeline": "COLMAP_CPU_INDEPENDENT_SPARSE_SFM",
        "status": "NOT_STARTED",
        "gpu": "NOT_USED",
        "data_root": str(args.data_root.expanduser().resolve()),
        "output_root": None,
        "stages": {},
        "registered_images": 0,
        "provided_calibration_export": None,
        "independent_sfm_export": None,
        "aligned_sfm_export": None,
    }

    try:
        data_root = args.data_root.expanduser().resolve()
        output_root = validate_output_directory(args.output)
        if not data_root.is_dir():
            raise ValueError(f"Data root is not a directory: {data_root}")
        calibration_dir = data_root / "dslr_calibration_undistorted"
        image_dir = data_root / "images" / "dslr_images_undistorted"
        camera_file = calibration_dir / "cameras.txt"
        images_file = calibration_dir / "images.txt"
        if not camera_file.is_file() or not images_file.is_file() or not image_dir.is_dir():
            raise ValueError("Dataset is missing image or COLMAP calibration inputs")
        camera_config = build_camera_configuration(
            camera_file, images_file, args.camera_configuration
        )
        camera = camera_config["camera"]
        cameras = camera_config["cameras"]
        image_cameras = camera_config["images"]
        reference_centers = camera_centers_from_images_txt(images_file)
        colmap_path = shutil.which(args.colmap)
        if not colmap_path and Path(args.colmap).is_file():
            colmap_path = str(Path(args.colmap).expanduser().resolve())
        if not colmap_path:
            raise ValueError(f"COLMAP executable not found: {args.colmap}")
        output_root.mkdir(parents=True, exist_ok=True)
        (output_root / "logs").mkdir(exist_ok=True)
        (output_root / "sparse").mkdir(exist_ok=True)
        manifest["output_root"] = str(output_root)
        manifest["camera_configuration"] = camera_config["mode"]
        manifest["camera_configuration_requested"] = camera_config["requested"]
        manifest["camera"] = camera
        manifest["cameras"] = cameras
        manifest["camera_image_counts"] = camera_config["camera_image_counts"]
        manifest["database_camera_patch"] = {
            "applied": False,
            "mode": camera_config["mode"],
            "verified": None,
            "reason": (
                "shared mode passes official PINHOLE intrinsics via ImageReader.single_camera=1"
                if camera_config["mode"] == "shared"
                else "pending multi-camera database patch"
            ),
        }
        manifest["reference_camera_poses"] = len(reference_centers)
        manifest["colmap_executable"] = colmap_path

        # Save camera-center priors in the exact reference coordinate frame represented by
        # the provided COLMAP model. Model alignment later estimates a Sim(3) to this frame.
        refs_path = output_root / "reference_camera_centers.txt"
        refs_path.write_text(
            "\n".join(f"{name} {x:.12g} {y:.12g} {z:.12g}" for name, x, y, z in reference_centers) + "\n",
            encoding="utf-8",
        )
        manifest["reference_camera_centers_file"] = str(refs_path)

        # First export the official supplied sparse model as a separately-labelled baseline.
        provided_ply = output_root / "provided_calibrated_sparse.ply"
        manifest["stages"]["provided_model_export"] = run_stage(
            [
                colmap_path, "model_converter",
                "--input_path", str(calibration_dir),
                "--output_path", str(provided_ply),
                "--output_type", "PLY",
            ],
            output_root / "logs" / "provided_model_export.log",
            args.timeout_seconds,
        )
        if manifest["stages"]["provided_model_export"]["exit_code"] == 0 and provided_ply.is_file():
            manifest["provided_calibration_export"] = {
                "path": str(provided_ply),
                "bytes": provided_ply.stat().st_size,
                "kind": "PROVIDED_CALIBRATED_SPARSE_MODEL_NOT_NEW_SFM",
            }

        database = output_root / "database.db"
        feature_camera = camera if camera_config["mode"] == "shared" else cameras[0]
        params = ",".join(f"{value:.12g}" for value in feature_camera["params"])
        image_root = resolve_image_root(data_root, reference_centers)

        help_extract = run_stage(
            [colmap_path, "feature_extractor", "-h"],
            output_root / "logs" / "feature_extractor_help.log",
            60,
        )
        help_match = run_stage(
            [colmap_path, "exhaustive_matcher", "-h"],
            output_root / "logs" / "exhaustive_matcher_help.log",
            60,
        )
        # Parse complete help logs; manifest tails are intentionally truncated.
        extract_help = read_help_log(output_root / "logs" / "feature_extractor_help.log")
        match_help = read_help_log(output_root / "logs" / "exhaustive_matcher_help.log")
        extraction_gpu_flag = "FeatureExtraction.use_gpu" if "FeatureExtraction.use_gpu" in extract_help else "SiftExtraction.use_gpu"
        matching_gpu_flag = "FeatureMatching.use_gpu" if "FeatureMatching.use_gpu" in match_help else "SiftMatching.use_gpu"
        extraction_size_flag = "FeatureExtraction.max_image_size" if "FeatureExtraction.max_image_size" in extract_help else "SiftExtraction.max_image_size"
        extraction_threads_flag = "FeatureExtraction.num_threads" if "FeatureExtraction.num_threads" in extract_help else "SiftExtraction.num_threads"
        matching_threads_flag = "FeatureMatching.num_threads" if "FeatureMatching.num_threads" in match_help else "SiftMatching.num_threads"
        extraction_features_flag = "FeatureExtraction.max_num_features" if "FeatureExtraction.max_num_features" in extract_help else "SiftExtraction.max_num_features"

        manifest["stages"]["feature_extractor"] = run_stage(
            [
                colmap_path, "feature_extractor",
                "--database_path", str(database),
                "--image_path", str(image_root),
                "--ImageReader.single_camera",
                "1" if camera_config["mode"] == "shared" else "0",
                "--ImageReader.camera_model", "PINHOLE",
                "--ImageReader.camera_params", params,
                "--" + extraction_gpu_flag, "0",
                "--" + extraction_size_flag, str(args.max_image_size),
                "--" + extraction_threads_flag, str(args.threads),
                "--" + extraction_features_flag, str(args.max_features),
            ],
            output_root / "logs" / "feature_extractor.log",
            args.timeout_seconds,
        )
        if manifest["stages"]["feature_extractor"]["exit_code"] != 0:
            manifest["status"] = "FAILED_FEATURE_EXTRACTION"
            raise RuntimeError("COLMAP feature extraction failed")

        if camera_config["mode"] == "multi":
            try:
                manifest["database_camera_patch"] = patch_database_cameras(
                    database, cameras, image_cameras
                )
            except Exception:
                manifest["status"] = "FAILED_DATABASE_CAMERA_PATCH"
                raise

        manifest["stages"]["exhaustive_matcher"] = run_stage(
            [
                colmap_path, "exhaustive_matcher",
                "--database_path", str(database),
                "--" + matching_gpu_flag, "0",
                "--" + matching_threads_flag, str(args.threads),
            ],
            output_root / "logs" / "exhaustive_matcher.log",
            args.timeout_seconds,
        )
        if manifest["stages"]["exhaustive_matcher"]["exit_code"] != 0:
            manifest["status"] = "FAILED_EXHAUSTIVE_MATCHING"
            raise RuntimeError("COLMAP exhaustive matching failed")

        manifest["stages"]["mapper"] = run_stage(
            [
                colmap_path, "mapper",
                "--database_path", str(database),
                "--image_path", str(image_root),
                "--output_path", str(output_root / "sparse"),
                "--Mapper.ba_refine_focal_length", "0",
                "--Mapper.ba_refine_principal_point", "0",
                "--Mapper.ba_refine_extra_params", "0",
            ],
            output_root / "logs" / "mapper.log",
            args.timeout_seconds,
        )
        if manifest["stages"]["mapper"]["exit_code"] != 0:
            manifest["status"] = "FAILED_MAPPER"
            raise RuntimeError("COLMAP mapper failed")

        models = find_models(output_root / "sparse")
        if not models:
            manifest["status"] = "NO_SPARSE_MODEL_CREATED"
            raise RuntimeError("COLMAP mapper completed but produced no sparse model directory")

        best_model = None
        best_count = -1
        model_summaries = []
        for idx, model in enumerate(models):
            count, conversion = model_registered_images(colmap_path, model, output_root, idx, args.timeout_seconds)
            model_summaries.append({"path": str(model), "registered_images": count})
            if count > best_count:
                best_count = count
                best_model = model
        manifest["models"] = model_summaries
        manifest["registered_images"] = max(best_count, 0)
        if best_model is None or best_count < 3:
            manifest["status"] = "INSUFFICIENT_REGISTERED_IMAGES"
            raise RuntimeError(f"Only {best_count} registered images in the best sparse model")

        independent_ply = output_root / "independent_sfm_sparse.ply"
        manifest["stages"]["independent_model_export"] = run_stage(
            [
                colmap_path, "model_converter",
                "--input_path", str(best_model),
                "--output_path", str(independent_ply),
                "--output_type", "PLY",
            ],
            output_root / "logs" / "independent_model_export.log",
            args.timeout_seconds,
        )
        if manifest["stages"]["independent_model_export"]["exit_code"] != 0 or not independent_ply.is_file():
            manifest["status"] = "FAILED_SPARSE_PLY_EXPORT"
            raise RuntimeError("Could not export independent sparse model to PLY")
        manifest["independent_sfm_export"] = {
            "path": str(independent_ply),
            "bytes": independent_ply.stat().st_size,
            "kind": "INDEPENDENT_CPU_SFM_UNALIGNED",
        }

        # Align the independently reconstructed camera centers to the official supplied
        # image-pose coordinate frame. This avoids comparing arbitrary SfM coordinates
        # directly with the scan_eval model.
        align_help = run_stage(
            [colmap_path, "model_aligner", "-h"],
            output_root / "logs" / "model_aligner_help.log",
            60,
        )
        align_text = read_help_log(output_root / "logs" / "model_aligner_help.log")
        align_flag = detect_model_aligner_error_flag(align_text)
        aligned_model_dir = output_root / "aligned_model"
        aligned_model_dir.mkdir(parents=True, exist_ok=True)
        alignment_attempts = []
        aligned_model = None
        alignment_thresholds = [0.5, 1.0, 2.0, 5.0, 10.0]
        for attempt_index, max_error in enumerate(alignment_thresholds, start=1):
            attempt_model = output_root / "aligned_models" / f"threshold_{max_error:g}"
            attempt_model.mkdir(parents=True, exist_ok=True)
            alignment_command = [
                colmap_path, "model_aligner",
                "--input_path", str(best_model),
                "--output_path", str(attempt_model),
                "--ref_images_path", str(refs_path),
                "--ref_is_gps", "0",
                "--min_common_images", "3",
            ]
            if align_flag:
                alignment_command.extend(["--" + align_flag, str(max_error)])
            attempt = run_stage(
                alignment_command,
                output_root / "logs" / f"model_aligner_threshold_{max_error:g}.log",
                args.timeout_seconds,
            )
            attempt["max_error"] = max_error
            attempt["output_model"] = str(attempt_model)
            alignment_attempts.append(attempt)
            if attempt["exit_code"] == 0 and any(
                (attempt_model / name).is_file()
                for name in ("cameras.bin", "cameras.txt")
            ):
                aligned_model = attempt_model
                break
        manifest["stages"]["model_aligner_attempts"] = alignment_attempts
        manifest["alignment_thresholds_attempted"] = [item["max_error"] for item in alignment_attempts]
        aligned_ply = output_root / "independent_sfm_aligned.ply"
        if aligned_model is not None:
            manifest["stages"]["aligned_model_export"] = run_stage(
                [
                    colmap_path, "model_converter",
                    "--input_path", str(aligned_model),
                    "--output_path", str(aligned_ply),
                    "--output_type", "PLY",
                ],
                output_root / "logs" / "aligned_model_export.log",
                args.timeout_seconds,
            )
            if manifest["stages"]["aligned_model_export"]["exit_code"] == 0 and aligned_ply.is_file():
                manifest["aligned_sfm_export"] = {
                    "path": str(aligned_ply),
                    "bytes": aligned_ply.stat().st_size,
                    "kind": "INDEPENDENT_CPU_SFM_ALIGNED_TO_PROVIDED_CAMERA_CENTERS",
                    "alignment_max_error": next(
                        item["max_error"] for item in alignment_attempts
                        if item["exit_code"] == 0 and item["output_model"] == str(aligned_model)
                    ),
                }
        manifest["status"] = (
            "SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS"
            if manifest["aligned_sfm_export"] else "SPARSE_SFM_PASS_ALIGNMENT_FAILED"
        )
        manifest["best_model"] = str(best_model)
        manifest["reference_camera_centers_preview"] = [
            {"name": name, "xyz": [x, y, z]}
            for name, x, y, z in reference_centers[:5]
        ]
    except Exception as exc:
        manifest["error"] = str(exc)
        if manifest["status"] == "NOT_STARTED":
            manifest["status"] = "FAILED_PREFLIGHT_OR_SETUP"

    output_root_value = manifest.get("output_root")
    if output_root_value:
        output_root = Path(output_root_value)
        output_root.mkdir(parents=True, exist_ok=True)
        manifest_path = output_root / "colmap_manifest.json"
        manifest["generated_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(manifest_path.read_text(encoding="utf-8"))
    else:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0 if manifest["status"] in {"SPARSE_SFM_AND_REFERENCE_ALIGNMENT_PASS", "SPARSE_SFM_PASS_ALIGNMENT_FAILED"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
