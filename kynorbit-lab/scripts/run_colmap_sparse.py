#!/usr/bin/env python3
"""Run a reproducible CPU COLMAP sparse-SfM baseline for ETH3D delivery_area."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


def parse_single_pinhole_camera(path: Path) -> dict:
    records = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 8:
            raise ValueError(f"{path}:{line_no}: malformed camera record")
        camera_id, model = int(fields[0]), fields[1]
        width, height = int(fields[2]), int(fields[3])
        params = [float(value) for value in fields[4:]]
        if model != "PINHOLE" or len(params) != 4:
            raise ValueError(f"Expected one PINHOLE camera with four parameters; got {model}/{len(params)}")
        if width <= 0 or height <= 0 or params[0] <= 0 or params[1] <= 0:
            raise ValueError(f"{path}:{line_no}: invalid PINHOLE dimensions/focal lengths")
        if not all(math.isfinite(value) for value in params):
            raise ValueError(f"{path}:{line_no}: non-finite camera parameter")
        records.append({"camera_id": camera_id, "model": model, "width": width, "height": height, "params": params})
    if len(records) != 1:
        raise ValueError(f"Expected exactly one shared camera; found {len(records)}")
    return records[0]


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
        # COLMAP images.txt stores one 2D observation row after each image pose row.
        if index < len(lines):
            index += 1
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
        # Every pose record is followed by one POINTS2D row, possibly empty.
        if index < len(lines):
            index += 1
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
        camera = parse_single_pinhole_camera(camera_file)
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
        manifest["camera"] = camera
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
        params = ",".join(f"{value:.12g}" for value in camera["params"])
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
                "--ImageReader.single_camera", "1",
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
