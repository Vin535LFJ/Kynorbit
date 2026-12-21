#!/usr/bin/env python3
"""Run the calibrated ETH3D R-001 COLMAP dense stereo baseline.

Creates an auditable run directory outside the Git worktree. Optional official
ETH3D laser-scan evaluation runs through the pinned evaluator Dockerfile.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from prepare_r001_ground_truth_mlp import prepare_mlp
from validate_r001_dataset import expected_image_count, parse_cameras, parse_images, validate_dataset

EVALUATOR_IMAGE = "kynorbit/eth3d-multiview-evaluation:r001-0daa4f4"
TOLERANCES = "0.01,0.02,0.05,0.1,0.2,0.5"

def fusion_input_type_for_patch_match(geom_consistency: bool) -> str:
    """Select the COLMAP Stereo Fusion input matching PatchMatch output maps."""
    return "geometric" if geom_consistency else "photometric"



def find_git_root(path: Path) -> Path | None:
    for candidate in (path, Path.cwd(), Path(__file__).resolve().parents[1]):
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


def ensure_outside_git(path: Path, label: str) -> Path:
    resolved = path.expanduser().resolve()
    root = find_git_root(resolved)
    if root is not None and (resolved == root or root in resolved.parents):
        raise ValueError(f"{label} must be outside Git worktree {root}: {resolved}")
    return resolved


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_license_manifest(
    data_root: Path, explicit_manifest: Path | None = None
) -> dict:
    manifest_path = (
        explicit_manifest.expanduser().resolve()
        if explicit_manifest is not None
        else (data_root / "download_manifest.json").resolve()
    )
    if not manifest_path.is_file():
        raise ValueError(
            f"Missing {manifest_path}; pass --download-manifest pointing to the downloader output"
        )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("dataset_id") != "DS-ETH3D":
        raise ValueError("Download manifest is not an ETH3D manifest")
    acknowledgement = manifest.get("license_acknowledgement", {})
    if (
        manifest.get("license") != "CC BY-NC-SA 4.0"
        or acknowledgement.get("confirmed_by_user") is not True
        or acknowledgement.get("scope") != "non-commercial experimentation only"
    ):
        raise ValueError("ETH3D non-commercial license acknowledgement missing or invalid")

    scene = str(manifest.get("scene") or "delivery_area")
    expected = {
        f"{scene}_dslr_undistorted.7z",
        f"{scene}_dslr_scan_eval.7z",
    }
    archives = manifest.get("required_files", [])
    found = {Path(item.get("path", "")).name for item in archives}
    if found != expected:
        raise ValueError(
            f"Download manifest must list exactly the two official {scene} archives; "
            f"expected {sorted(expected)}, found {sorted(found)}"
        )
    verified = []
    for item in archives:
        archive = Path(item["path"]).expanduser().resolve()
        if not archive.is_file():
            raise ValueError(f"Manifest archive missing: {archive}")
        if archive.stat().st_size != int(item.get("bytes", -1)):
            raise ValueError(f"Archive byte-size mismatch: {archive}")
        actual_sha = sha256_file(archive)
        if actual_sha.lower() != item.get("sha256", "").lower():
            raise ValueError(f"Archive SHA-256 mismatch: {archive}")
        verified.append({
            "name": archive.name,
            "path": str(archive),
            "bytes": archive.stat().st_size,
            "sha256": actual_sha,
            "url": item.get("url"),
        })
    return {
        "manifest_path": str(manifest_path),
        "scene": scene,
        "license": manifest["license"],
        "license_acknowledgement": acknowledgement,
        "downloaded_at_utc": manifest.get("downloaded_at_utc"),
        "archives": verified,
    }

def hardlink_or_copy(source: Path, destination: Path) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(source, destination)
        return "hardlink"
    except OSError:
        shutil.copy2(source, destination)
        return "copy"


def prepare_colmap_inputs(
    workspace_root: Path,
    validation: dict,
    input_model_directory: Path | None = None,
) -> dict:
    image_dir = Path(validation["images"]["directory"])
    default_model_dir = Path(validation["calibration"]["directory"])
    source_model_dir = (
        input_model_directory.expanduser().resolve()
        if input_model_directory is not None
        else default_model_dir
    )
    if not source_model_dir.is_dir():
        raise ValueError(f"COLMAP input model directory does not exist: {source_model_dir}")

    model_dir = workspace_root / "input_model"
    prepared_images = workspace_root / "input_images"
    model_dir.mkdir(parents=True, exist_ok=True)
    prepared_images.mkdir(parents=True, exist_ok=True)

    cameras_file = source_model_dir / "cameras.txt"
    images_file = source_model_dir / "images.txt"
    points_file = source_model_dir / "points3D.txt"
    missing = [path.name for path in (cameras_file, images_file) if not path.is_file()]
    if missing:
        raise ValueError(
            "COLMAP input model must be a text model containing cameras.txt and images.txt; "
            f"missing {missing} in {source_model_dir}"
        )
    cameras = parse_cameras(cameras_file, "PINHOLE")
    records = parse_images(images_file, set(cameras))

    by_name: dict[str, list[Path]] = {}
    for candidate in image_dir.rglob("*"):
        if candidate.is_file():
            by_name.setdefault(candidate.name.casefold(), []).append(candidate.resolve())

    prepared_records = []
    for record in records:
        relative_text = record["name"].replace("\\", "/")
        relative = PurePosixPath(relative_text)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe image path in COLMAP images.txt: {record['name']}")
        matches = by_name.get(relative.name.casefold(), [])
        if len(matches) != 1:
            raise ValueError(
                f"COLMAP image name must resolve to exactly one source file: {record['name']} "
                f"(found {len(matches)})"
            )
        source = matches[0]
        destination = prepared_images.joinpath(*relative.parts).resolve()
        if prepared_images.resolve() not in destination.parents:
            raise ValueError(f"Image path escapes prepared workspace: {record['name']}")
        method = hardlink_or_copy(source, destination)
        prepared_records.append(
            {
                "image_name": record["name"],
                "source": str(source),
                "prepared": str(destination),
                "method": method,
            }
        )

    shutil.copy2(cameras_file, model_dir / "cameras.txt")
    shutil.copy2(images_file, model_dir / "images.txt")
    if points_file.is_file():
        shutil.copy2(points_file, model_dir / "points3D.txt")
        points_mode = "copied_from_input_model"
    else:
        (model_dir / "points3D.txt").write_text("", encoding="utf-8")
        points_mode = "empty_file_no_sparse_points_supplied"

    model_source_files = {}
    for name in ("cameras.txt", "images.txt", "points3D.txt"):
        source_file = source_model_dir / name
        if source_file.is_file():
            model_source_files[name] = {
                "bytes": source_file.stat().st_size,
                "sha256": sha256_file(source_file),
            }

    return {
        "model_directory": str(model_dir),
        "model_source_directory": str(source_model_dir),
        "model_source_kind": (
            "USER_SUPPLIED_COLMAP_TEXT_MODEL"
            if input_model_directory is not None
            else "ETH3D_PROVIDED_CALIBRATION_MODEL"
        ),
        "model_source_files": model_source_files,
        "image_directory": str(prepared_images),
        "image_count": len(prepared_records),
        "points3d_mode": points_mode,
        "hardlinked_images": sum(item["method"] == "hardlink" for item in prepared_records),
        "copied_images": sum(item["method"] == "copy" for item in prepared_records),
        "image_map": prepared_records,
    }



def docker_mount_source(path: Path, windows: bool | None = None) -> str:
    """Return a Docker Desktop-compatible host path for bind mounts."""
    raw = str(path.expanduser())
    use_windows_format = os.name == "nt" if windows is None else windows
    if use_windows_format:
        # Preserve a drive-qualified path even when unit-tested on a non-Windows host.
        normalized = raw.replace("\\", "/")
        if len(normalized) >= 3 and normalized[1] == ":" and normalized[2] == "/":
            return normalized
        return str(path.expanduser().resolve()).replace("\\", "/")
    return str(path.expanduser().resolve())


def require_nvidia_gpu(gpu_index: str) -> dict:
    """Fail before PatchMatch if the selected NVIDIA CUDA device is unavailable."""
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        raise RuntimeError(
            "nvidia-smi was not found. COLMAP PatchMatch Stereo needs a CUDA-capable "
            "NVIDIA GPU; run the CPU sparse baseline separately."
        )
    probe = subprocess.run(
        [
            nvidia_smi,
            "--query-gpu=name,memory.total,driver_version",
            "--format=csv,noheader",
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if probe.returncode != 0:
        raise RuntimeError(
            "nvidia-smi could not query the GPU: " + (probe.stderr or probe.stdout).strip()
        )
    devices = [line.strip() for line in probe.stdout.splitlines() if line.strip()]
    try:
        selected = int(gpu_index)
    except ValueError as exc:
        raise ValueError("--gpu-index must be a non-negative integer") from exc
    if selected < 0 or selected >= len(devices):
        raise RuntimeError(
            f"Requested GPU index {selected}, but nvidia-smi reported {len(devices)} device(s)"
        )
    return {"gpu_index": selected, "device": devices[selected], "device_count": len(devices)}


def command_to_string(command: list[str]) -> str:
    if os.name == "nt":
        return subprocess.list2cmdline(command)
    import shlex
    return shlex.join(command)


def write_manifest(manifest: dict) -> None:
    destination = Path(manifest["run_manifest"])
    temporary = Path(str(destination) + ".partial")
    temporary.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(destination)


def run_step(name: str, command: list[str], log_dir: Path, manifest: dict) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = log_dir / f"{name}.stdout.log"
    stderr_path = log_dir / f"{name}.stderr.log"
    step = {
        "name": name,
        "command": command_to_string(command),
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "RUNNING",
        "stdout_log": str(stdout_path),
        "stderr_log": str(stderr_path),
    }
    manifest.setdefault("steps", []).append(step)
    write_manifest(manifest)

    command_to_run: list[str] | str = command
    use_shell = False
    if os.name == "nt" and Path(command[0]).suffix.casefold() in {".bat", ".cmd"}:
        command_to_run = subprocess.list2cmdline(command)
        use_shell = True

    started = time.time()
    result = subprocess.run(
        command_to_run,
        cwd=manifest["working_directory"],
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
        shell=use_shell,
    )
    stdout_path.write_text(result.stdout or "", encoding="utf-8")
    stderr_path.write_text(result.stderr or "", encoding="utf-8")
    step["duration_seconds"] = round(time.time() - started, 3)
    step["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    step["return_code"] = result.returncode
    step["status"] = "SUCCESS" if result.returncode == 0 else "FAILED"
    write_manifest(manifest)
    if result.returncode != 0:
        raise RuntimeError(
            f"Step {name} failed with exit code {result.returncode}; "
            f"see {stderr_path} and {stdout_path}"
        )


def parse_evaluator_metrics(stdout: str) -> dict:
    labels = ("Tolerances", "Completenesses", "Accuracies", "F1-scores")
    parsed: dict[str, list[float]] = {}
    for raw_line in stdout.splitlines():
        key, separator, value = raw_line.partition(":")
        key = key.strip()
        if separator and key in labels:
            try:
                parsed[key] = [float(item) for item in value.split()]
            except ValueError as exc:
                raise ValueError(f"Could not parse ETH3D evaluator output line: {raw_line}") from exc
    missing = [label for label in labels if label not in parsed]
    if missing:
        raise ValueError("ETH3D evaluator output is missing metric line(s): " + ", ".join(missing))
    lengths = {len(values) for values in parsed.values()}
    if len(lengths) != 1 or not lengths or next(iter(lengths)) == 0:
        raise ValueError("ETH3D evaluator metric vectors have inconsistent or empty lengths")
    results = []
    for index, tolerance in enumerate(parsed["Tolerances"]):
        results.append({
            "tolerance_m": tolerance,
            "completeness": parsed["Completenesses"][index],
            "accuracy": parsed["Accuracies"][index],
            "f1_score": parsed["F1-scores"][index],
        })
    headline = next((item for item in results if abs(item["tolerance_m"] - 0.02) < 1e-9), None)
    return {"by_tolerance": results, "headline_2cm": headline}


def capture_environment(colmap_exe: str, output_dir: Path) -> dict:
    report = {
        "python": sys.version,
        "platform": platform.platform(),
        "colmap_executable": shutil.which(colmap_exe) or colmap_exe,
        "nvidia_smi": None,
    }
    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        probe = subprocess.run(
            [nvidia_smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        report["nvidia_smi"] = {
            "return_code": probe.returncode,
            "stdout": probe.stdout.strip(),
            "stderr": probe.stderr.strip(),
        }
    (output_dir / "environment.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--download-manifest", type=Path, help="Manifest emitted by download_eth3d.py (may live outside data-root)")
    parser.add_argument("--colmap-exe", default="colmap")
    parser.add_argument("--gpu-index", default="0")
    parser.add_argument("--max-image-size", type=int, default=1200)
    parser.add_argument("--cache-size-gb", type=float, default=4.0)
    parser.add_argument(
        "--geom-consistency",
        action="store_true",
        help="Use geometric consistency (higher VRAM demand; start without it on an 8GB GPU)",
    )
    parser.add_argument("--run-poisson-mesher", action="store_true")
    parser.add_argument(
        "--run-evaluator",
        action="store_true",
        help="Build and run the pinned official ETH3D evaluator Docker image",
    )
    parser.add_argument("--evaluator-image", default=EVALUATOR_IMAGE)
    parser.add_argument("--alignment-file", type=Path)
    parser.add_argument(
        "--input-model",
        type=Path,
        help="Optional COLMAP text model directory (cameras.txt/images.txt/points3D.txt); "
             "defaults to the ETH3D provided camera-pose model",
    )
    parser.add_argument(
        "--input-model-aligned-to-reference",
        action="store_true",
        help="Assert that --input-model was aligned to ETH3D provided camera centers; "
             "required when evaluating a custom model against ETH3D scan ground truth",
    )
    args = parser.parse_args()

    run_dir: Path | None = None
    manifest: dict | None = None
    try:
        data_root = args.data_root.expanduser().resolve()
        if not data_root.is_dir():
            raise ValueError(f"Data root does not exist: {data_root}")
        output_root = ensure_outside_git(args.output_root, "Output root")
        if data_root == output_root or data_root in output_root.parents or output_root in data_root.parents:
            raise ValueError("Data root and output root must not contain one another")
        if args.max_image_size <= 0 or args.cache_size_gb <= 0:
            raise ValueError("Image size and cache size must be positive")
        if args.input_model_aligned_to_reference and args.input_model is None:
            raise ValueError("--input-model-aligned-to-reference requires --input-model")
        if args.run_evaluator and args.input_model is not None and not args.input_model_aligned_to_reference:
            raise ValueError(
                "Refusing ETH3D evaluation of a custom COLMAP model that is not explicitly "
                "declared aligned to the ETH3D reference camera-center frame"
            )

        fusion_input_type = fusion_input_type_for_patch_match(args.geom_consistency)
        license_manifest = load_license_manifest(data_root, args.download_manifest)
        scene = license_manifest.get("scene") or data_root.name
        validation = validate_dataset(data_root, expected_image_count(scene), scene)
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        run_dir = output_root / f"R-001_{run_id}"
        workspace_dir = run_dir / "workspace"
        logs_dir = run_dir / "logs"
        dense_dir = workspace_dir / "dense"
        run_dir.mkdir(parents=True, exist_ok=False)

        if not shutil.which(args.colmap_exe) and not Path(args.colmap_exe).is_file():
            raise FileNotFoundError(
                f"COLMAP executable not found: {args.colmap_exe}. Install COLMAP and add it to PATH."
            )

        manifest = {
            "experiment_id": "R-001",
            "dataset_id": "DS-ETH3D",
            "scene": scene,
            "status": "RUNNING",
            "started_at_utc": datetime.now(timezone.utc).isoformat(),
            "data_root": str(data_root),
            "output_directory": str(run_dir),
            "working_directory": str(run_dir),
            "run_manifest": str(run_dir / "run_manifest.json"),
            "license": "CC BY-NC-SA 4.0",
            "license_acknowledged": True,
            "license_and_download_manifest": license_manifest,
            "data_preflight": validation,
            "camera_pose_source": (
                "ETH3D_PROVIDED_CAMERA_POSES"
                if args.input_model is None
                else (
                    "INDEPENDENT_SFM_ALIGNED_TO_ETH3D_REFERENCE"
                    if args.input_model_aligned_to_reference
                    else "CUSTOM_COLMAP_MODEL_FRAME_UNVERIFIED"
                )
            ),
            "input_model": {
                "path": str(args.input_model.expanduser().resolve()) if args.input_model else str(Path(validation["calibration"]["directory"])),
                "kind": "USER_SUPPLIED_COLMAP_TEXT_MODEL" if args.input_model else "ETH3D_PROVIDED_CALIBRATION_MODEL",
                "declared_aligned_to_eth3d_reference": bool(args.input_model_aligned_to_reference),
            },
            "dense_stereo_configuration": {
                "patch_match_stereo": {
                    "geom_consistency": bool(args.geom_consistency),
                    "gpu_index": args.gpu_index,
                    "max_image_size": args.max_image_size,
                    "cache_size_gb": args.cache_size_gb,
                    "window_radius": 4,
                    "window_step": 2,
                    "num_samples": 10,
                    "num_iterations": 5,
                    "filter": True,
                },
                "stereo_fusion": {
                    "input_type": fusion_input_type,
                    "max_image_size": args.max_image_size,
                    "cache_size_gb": args.cache_size_gb,
                },
            },
            "profile": {
                "name": "8GB_GPU_CONSERVATIVE",
                "gpu_index": args.gpu_index,
                "max_image_size": args.max_image_size,
                "cache_size_gb": args.cache_size_gb,
                "geom_consistency": args.geom_consistency,
                "stereo_fusion_input_type": fusion_input_type,
                "window_radius": 4,
                "window_step": 2,
                "num_samples": 10,
                "num_iterations": 5,
                "note": "PatchMatch geometric-consistency output is paired with the matching Stereo Fusion input type; lower max_image_size or disable geometric consistency if OOM occurs.",
            },
            "stages": {
                "input_preparation": "PENDING",
                "image_undistortion": "PENDING",
                "patch_match_stereo": "PENDING",
                "stereo_fusion": "PENDING",
                "poisson_meshing": "NOT_REQUESTED",
                "eth3d_evaluation": "NOT_REQUESTED",
            },
            "steps": [],
            "outputs": {},
        }
        write_manifest(manifest)
        manifest["environment"] = capture_environment(args.colmap_exe, run_dir)
        manifest["environment"]["selected_cuda_gpu"] = require_nvidia_gpu(args.gpu_index)
        prepared = prepare_colmap_inputs(workspace_dir, validation, args.input_model)
        manifest["prepared_inputs"] = {
            key: value for key, value in prepared.items() if key != "image_map"
        }
        (run_dir / "prepared_image_map.json").write_text(
            json.dumps(prepared["image_map"], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        manifest["stages"]["input_preparation"] = "SUCCESS"
        write_manifest(manifest)

        colmap = args.colmap_exe
        run_step(
            "image_undistorter",
            [
                colmap, "image_undistorter",
                "--image_path", prepared["image_directory"],
                "--input_path", prepared["model_directory"],
                "--output_path", str(dense_dir),
                "--output_type", "COLMAP",
                "--max_image_size", str(args.max_image_size),
            ],
            logs_dir, manifest,
        )
        manifest["stages"]["image_undistortion"] = "SUCCESS"
        write_manifest(manifest)

        run_step(
            "patch_match_stereo",
            [
                colmap, "patch_match_stereo",
                "--workspace_path", str(dense_dir),
                "--workspace_format", "COLMAP",
                "--PatchMatchStereo.geom_consistency", "true" if args.geom_consistency else "false",
                "--PatchMatchStereo.gpu_index", args.gpu_index,
                "--PatchMatchStereo.max_image_size", str(args.max_image_size),
                "--PatchMatchStereo.cache_size", str(args.cache_size_gb),
                "--PatchMatchStereo.window_radius", "4",
                "--PatchMatchStereo.window_step", "2",
                "--PatchMatchStereo.num_samples", "10",
                "--PatchMatchStereo.num_iterations", "5",
                "--PatchMatchStereo.filter", "true",
            ],
            logs_dir, manifest,
        )
        manifest["stages"]["patch_match_stereo"] = "SUCCESS"
        write_manifest(manifest)

        fused_ply = dense_dir / "fused.ply"
        run_step(
            "stereo_fusion",
            [
                colmap, "stereo_fusion",
                "--workspace_path", str(dense_dir),
                "--workspace_format", "COLMAP",
                "--input_type", fusion_input_type,
                "--output_path", str(fused_ply),
                "--StereoFusion.max_image_size", str(args.max_image_size),
                "--StereoFusion.cache_size", str(args.cache_size_gb),
            ],
            logs_dir, manifest,
        )
        if not fused_ply.is_file() or fused_ply.stat().st_size == 0:
            raise RuntimeError("COLMAP stereo_fusion succeeded but fused.ply is missing or empty")
        manifest["stages"]["stereo_fusion"] = "SUCCESS"
        manifest["outputs"]["fused_point_cloud"] = str(fused_ply)
        manifest["outputs"]["fused_point_cloud_bytes"] = fused_ply.stat().st_size
        write_manifest(manifest)

        if args.run_poisson_mesher:
            mesh = dense_dir / "meshed-poisson.ply"
            run_step(
                "poisson_mesher",
                [
                    colmap, "poisson_mesher",
                    "--input_path", str(fused_ply),
                    "--output_path", str(mesh),
                ],
                logs_dir, manifest,
            )
            if not mesh.is_file() or mesh.stat().st_size == 0:
                raise RuntimeError("Poisson mesher reported success but output mesh is missing")
            manifest["stages"]["poisson_meshing"] = "SUCCESS"
            manifest["outputs"]["poisson_mesh"] = str(mesh)
            write_manifest(manifest)

        if args.run_evaluator:
            docker = shutil.which("docker")
            if not docker:
                raise FileNotFoundError("Docker executable not found; install Docker Desktop or omit --run-evaluator")
            evaluator_dir = Path(__file__).resolve().parent.parent / "experiments" / "R-001-ETH3D" / "evaluator"
            dockerfile = evaluator_dir / "Dockerfile"
            if not dockerfile.is_file():
                raise FileNotFoundError(f"Evaluator Dockerfile missing: {dockerfile}")
            run_step(
                "build_eth3d_evaluator",
                [docker, "build", "-f", str(dockerfile), "-t", args.evaluator_image, str(evaluator_dir)],
                logs_dir, manifest,
            )
            prepared_mlp = run_dir / "ground_truth_evaluation.mlp"
            mlp_report = prepare_mlp(data_root, prepared_mlp, args.alignment_file, "/data")
            manifest["ground_truth_alignment"] = mlp_report
            write_manifest(manifest)

            evaluation_dir = run_dir / "evaluation"
            evaluation_dir.mkdir(parents=True, exist_ok=True)
            run_step(
                "eth3d_official_evaluation",
                [
                    docker, "run", "--rm",
                    "--mount", f"type=bind,source={docker_mount_source(data_root)},target=/data,readonly",
                    "--mount", f"type=bind,source={docker_mount_source(run_dir)},target=/out",
                    args.evaluator_image,
                    "--reconstruction_ply_path", "/out/workspace/dense/fused.ply",
                    "--ground_truth_mlp_path", "/out/ground_truth_evaluation.mlp",
                    "--tolerances", TOLERANCES,
                    "--accuracy_cloud_output_path", "/out/evaluation/accuracy",
                    "--completeness_cloud_output_path", "/out/evaluation/completeness",
                ],
                logs_dir, manifest,
            )
            evaluation_stdout = (logs_dir / "eth3d_official_evaluation.stdout.log").read_text(encoding="utf-8")
            manifest["evaluation_metrics"] = parse_evaluator_metrics(evaluation_stdout)
            manifest["stages"]["eth3d_evaluation"] = "SUCCESS"
            manifest["outputs"]["evaluation_directory"] = str(evaluation_dir)

        manifest["status"] = (
            "RECONSTRUCTION_AND_EVALUATION_COMPLETED"
            if args.run_evaluator else "RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN"
        )
        manifest["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        write_manifest(manifest)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        if manifest is not None:
            manifest["status"] = "FAILED"
            manifest["failure"] = str(exc)
            manifest["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
            write_manifest(manifest)
        print(
            json.dumps(
                {"status": "FAILED", "run_directory": str(run_dir) if run_dir else None, "error": str(exc)},
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
