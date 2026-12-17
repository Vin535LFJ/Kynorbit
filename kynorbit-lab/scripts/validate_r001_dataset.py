#!/usr/bin/env python3
"""Validate extracted ETH3D scene images, COLMAP calibration and eval scan.

Works for any ETH3D high-res DSLR scene directory (e.g. ``delivery_area``, ``office``,
``courtyard``); pass ``--scene`` / ``--expected-images`` or rely on the directory name
and the scene's tracked subset manifest for the expected image count.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def unique_named_directories(root: Path, name: str) -> list[Path]:
    candidates = []
    if root.name.casefold() == name.casefold():
        candidates.append(root)
    candidates.extend(path for path in root.rglob(name) if path.is_dir())
    return sorted(set(path.resolve() for path in candidates))


def parse_cameras(path: Path, expected_model: str) -> dict[int, dict]:
    cameras: dict[int, dict] = {}
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 8:
            raise ValueError(f"{path}:{line_number}: expected CAMERA_ID MODEL WIDTH HEIGHT PARAMS")
        try:
            camera_id = int(fields[0])
            model = fields[1]
            width, height = int(fields[2]), int(fields[3])
            params = [float(value) for value in fields[4:]]
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number}: invalid camera row: {exc}") from exc
        if camera_id in cameras:
            raise ValueError(f"{path}:{line_number}: duplicate camera id {camera_id}")
        if model != expected_model:
            raise ValueError(f"{path}:{line_number}: expected {expected_model}, found {model}")
        if width <= 0 or height <= 0 or not params or not all(math.isfinite(x) for x in params):
            raise ValueError(f"{path}:{line_number}: invalid image dimensions or camera parameters")
        if model == "PINHOLE" and len(params) != 4:
            raise ValueError(f"{path}:{line_number}: PINHOLE requires fx fy cx cy (4 parameters)")
        if model == "PINHOLE" and (params[0] <= 0 or params[1] <= 0):
            raise ValueError(f"{path}:{line_number}: PINHOLE focal lengths must be positive")
        cameras[camera_id] = {
            "model": model, "width": width, "height": height, "params": params
        }
    if not cameras:
        raise ValueError(f"No camera records found in {path}")
    return cameras


def parse_images(path: Path, camera_ids: set[int]) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    images: list[dict] = []
    seen_ids: set[int] = set()
    seen_names: set[str] = set()
    index = 0
    while index < len(lines):
        raw = lines[index].strip()
        index += 1
        if not raw or raw.startswith("#"):
            continue
        fields = raw.split()
        if len(fields) < 10:
            raise ValueError(
                f"{path}:{index}: expected IMAGE_ID QW QX QY QZ TX TY TZ CAMERA_ID NAME"
            )
        try:
            image_id = int(fields[0])
            pose = [float(value) for value in fields[1:8]]
            camera_id = int(fields[8])
        except ValueError as exc:
            raise ValueError(f"{path}:{index}: invalid image pose row: {exc}") from exc
        name = " ".join(fields[9:])
        if image_id in seen_ids:
            raise ValueError(f"{path}:{index}: duplicate image id {image_id}")
        if camera_id not in camera_ids:
            raise ValueError(f"{path}:{index}: image references unknown camera id {camera_id}")
        if not all(math.isfinite(value) for value in pose):
            raise ValueError(f"{path}:{index}: non-finite image pose")
        quaternion_norm = math.sqrt(sum(value * value for value in pose[:4]))
        if quaternion_norm < 1e-8:
            raise ValueError(f"{path}:{index}: zero-length rotation quaternion")
        if not name:
            raise ValueError(f"{path}:{index}: missing image filename")
        if name.casefold() in seen_names:
            raise ValueError(f"{path}:{index}: duplicate image filename {name}")
        seen_ids.add(image_id)
        seen_names.add(name.casefold())
        images.append({"image_id": image_id, "camera_id": camera_id, "name": name})
        # COLMAP images.txt has a POINTS2D row after every image row; it may be empty.
        if index < len(lines):
            index += 1
    if not images:
        raise ValueError(f"No image pose records found in {path}")
    return images


def inspect_ply(path: Path) -> dict:
    header = bytearray()
    with path.open("rb") as source:
        for _ in range(20000):
            line = source.readline()
            if not line:
                break
            header.extend(line)
            if line.strip() == b"end_header":
                break
    try:
        text = header.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError(f"PLY header is not ASCII: {path}") from exc
    if "end_header" not in text:
        raise ValueError(f"PLY end_header not found: {path}")
    vertex_count = None
    ply_format = None
    for line in text.splitlines():
        fields = line.split()
        if len(fields) == 3 and fields[0] == "element" and fields[1] == "vertex":
            vertex_count = int(fields[2])
        if len(fields) == 3 and fields[0] == "format":
            ply_format = fields[1]
    if vertex_count is None or vertex_count <= 0:
        raise ValueError(f"PLY has no positive vertex count: {path}")
    if path.stat().st_size <= len(header):
        raise ValueError(f"PLY has no vertex payload after its header: {path}")
    return {
        "path": str(path.resolve()),
        "bytes": path.stat().st_size,
        "format": ply_format,
        "vertex_count": vertex_count,
    }


def inspect_scan_alignment(path: Path) -> list[dict]:
    """Parse MeshLab scan transforms and ensure every referenced PLY exists."""
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid scan_alignment.mlp XML: {exc}") from exc

    base = path.parent.resolve()
    records: list[dict] = []
    for mesh in tree.iter():
        if mesh.tag.split("}")[-1] != "MLMesh":
            continue
        filename = mesh.attrib.get("filename") or mesh.attrib.get("label")
        if not filename:
            raise ValueError(f"MLMesh in {path} has no filename or label")
        relative = Path(filename.replace(chr(92), "/"))
        target = (base / relative).resolve()
        try:
            target.relative_to(base)
        except ValueError as exc:
            raise ValueError(f"Scan path escapes scan_eval directory: {filename}") from exc
        if not target.is_file():
            raise ValueError(f"scan_alignment.mlp references missing scan: {target}")

        matrix_node = next(
            (node for node in mesh.iter() if node.tag.split("}")[-1] == "MLMatrix44"),
            None,
        )
        if matrix_node is None or not (matrix_node.text or "").strip():
            raise ValueError(f"MLMesh {filename} has no MLMatrix44 transform")
        try:
            matrix = [float(value) for value in (matrix_node.text or "").split()]
        except ValueError as exc:
            raise ValueError(f"Invalid MLMatrix44 values for {filename}") from exc
        if len(matrix) != 16 or not all(math.isfinite(value) for value in matrix):
            raise ValueError(f"MLMatrix44 for {filename} must contain 16 finite values")
        records.append({"filename": filename, "path": str(target), "matrix44": matrix})

    if not records:
        raise ValueError(f"No MLMesh transforms found in scan alignment: {path}")
    return records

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


def expected_image_count(scene: str) -> int:
    """Read the expected image count from the tracked DS-ETH3D subset manifest when available."""
    manifest = (
        Path(__file__).resolve().parents[2]
        / "05-datasets" / "manifests" / "DS-ETH3D" / f"{scene}.manifest.json"
    )
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            count = data.get("scene", {}).get("image_count")
            if isinstance(count, int) and count > 0:
                return count
        except (OSError, json.JSONDecodeError):
            pass
    if scene == "delivery_area":
        return 44
    raise ValueError(
        f"No expected image count for scene {scene!r}; pass --expected-images explicitly"
    )


def validate_dataset(root: Path, expected_images: int | None = None, scene: str | None = None) -> dict:
    root = root.expanduser().resolve()
    scene = scene or root.name
    git_root = find_git_root()
    if git_root is not None and (root == git_root or git_root in root.parents):
        raise ValueError(f"Dataset root must be outside the Git worktree ({git_root})")
    if not root.is_dir():
        raise ValueError(f"Dataset root is not a directory: {root}")
    if expected_images is None:
        expected_images = expected_image_count(scene)

    image_dirs = unique_named_directories(root, "dslr_images_undistorted")
    calibration_dirs = unique_named_directories(root, "dslr_calibration_undistorted")
    if len(image_dirs) != 1:
        raise ValueError(
            f"Expected exactly one dslr_images_undistorted directory, found {len(image_dirs)}"
        )
    if len(calibration_dirs) != 1:
        raise ValueError(
            "Expected exactly one dslr_calibration_undistorted directory containing "
            f"cameras.txt and images.txt; found {len(calibration_dirs)} candidate directories"
        )

    image_dir = image_dirs[0]
    calibration_dir = calibration_dirs[0]
    camera_file = calibration_dir / "cameras.txt"
    poses_file = calibration_dir / "images.txt"
    if not camera_file.is_file() or not poses_file.is_file():
        raise ValueError(
            f"Calibration directory must contain cameras.txt and images.txt: {calibration_dir}"
        )

    image_files = sorted(
        path for path in image_dir.rglob("*")
        if path.is_file() and path.suffix.casefold() in IMAGE_SUFFIXES
    )
    if len(image_files) != expected_images:
        raise ValueError(
            f"Expected {expected_images} undistorted images, found {len(image_files)} in {image_dir}"
        )
    jpeg_magic = bytes((0xFF, 0xD8, 0xFF))
    png_magic = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
    for image_path in image_files:
        with image_path.open("rb") as image_stream:
            signature = image_stream.read(8)
        if image_path.suffix.casefold() in {".jpg", ".jpeg"} and not signature.startswith(jpeg_magic):
            raise ValueError(f"Invalid JPEG signature: {image_path}")
        if image_path.suffix.casefold() == ".png" and signature != png_magic:
            raise ValueError(f"Invalid PNG signature: {image_path}")
    image_names = {path.name.casefold() for path in image_files}
    cameras = parse_cameras(camera_file, expected_model="PINHOLE")
    image_records = parse_images(poses_file, set(cameras))
    if len(image_records) != expected_images:
        raise ValueError(
            f"Expected {expected_images} image pose records, found {len(image_records)} in {poses_file}"
        )

    missing_images = [
        item["name"] for item in image_records
        if Path(item["name"]).name.casefold() not in image_names
    ]
    if missing_images:
        raise ValueError(
            "Calibration references image files that are not present: "
            + ", ".join(missing_images[:10])
        )

    scan_dirs = unique_named_directories(root, "dslr_scan_eval")
    if len(scan_dirs) != 1:
        raise ValueError(f"Expected exactly one dslr_scan_eval directory, found {len(scan_dirs)}")
    scan_dir = scan_dirs[0]
    alignment_file = scan_dir / "scan_alignment.mlp"
    if not alignment_file.is_file():
        raise ValueError(f"Missing scan alignment file: {alignment_file}")
    expected_scan_names = {"scan1.ply", "scan2.ply"}
    actual_scan_names = {
        path.name.casefold() for path in scan_dir.glob("*.ply") if path.is_file()
    }
    if actual_scan_names != expected_scan_names:
        raise ValueError(
            "dslr_scan_eval must contain exactly scan1.ply and scan2.ply; "
            f"found {sorted(actual_scan_names)}"
        )

    alignment_records = inspect_scan_alignment(alignment_file)
    aligned_names = [Path(item["filename"]).name.casefold() for item in alignment_records]
    if len(aligned_names) != len(set(aligned_names)) or set(aligned_names) != expected_scan_names:
        raise ValueError(
            "scan_alignment.mlp must contain exactly one transform for scan1.ply and scan2.ply; "
            f"found {aligned_names}"
        )
    scans = [inspect_ply(Path(item["path"])) for item in alignment_records]

    return {
        "experiment_id": "R-001",
        "dataset_id": "DS-ETH3D",
        "scene": scene,
        "status": "PREFLIGHT_PASS_NOT_RECONSTRUCTED",
        "dataset_root": str(root),
        "images": {
            "directory": str(image_dir),
            "count": len(image_files),
            "total_bytes": sum(path.stat().st_size for path in image_files),
        },
        "calibration": {
            "directory": str(calibration_dir),
            "cameras_file": str(camera_file),
            "image_poses_file": str(poses_file),
            "camera_models": sorted({item["model"] for item in cameras.values()}),
            "camera_count": len(cameras),
            "image_pose_count": len(image_records),
            "matched_image_count": len(image_records) - len(missing_images),
        },
        "reference_scan_alignment": {"path": str(alignment_file), "transforms": alignment_records},
        "reference_scans": scans,
        "reconstruction": "NOT_RUN",
        "geometry_evaluation": "NOT_RUN",
        "visual_acceptance": "NOT_RUN",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--scene", default=None, help="ETH3D scene name (default: data-root directory name)")
    parser.add_argument(
        "--expected-images",
        type=int,
        default=None,
        help="Expected image count (default: 44 for delivery_area, otherwise read from the tracked subset manifest)",
    )
    args = parser.parse_args()
    try:
        report = validate_dataset(args.data_root, args.expected_images, args.scene)
    except Exception as exc:
        print(
            json.dumps({"status": "PREFLIGHT_FAIL", "error": str(exc)}, ensure_ascii=False, indent=2)
        )
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
