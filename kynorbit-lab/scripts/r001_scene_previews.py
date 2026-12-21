#!/usr/bin/env python3
"""Render per-scene previews and compute mesh diagnostics for R-001 ETH3D runs (TR-005-D).

Runs in the WSL `kynorbit-preview` environment (open3d + numpy); the pure helper
functions in this module are stdlib-only so CI tests can import them without
open3d/numpy installed.

For one scene run directory containing `workspace/dense/fused.ply` and
`workspace/dense/meshed-poisson.ply` plus the ETH3D dataset root with
`dslr_calibration_undistorted/{cameras.txt,images.txt}`:

  * fixed-view preview: camera placed at an official registered image pose
    (COLMAP world-to-camera quaternion/translation converted to eye/target/up);
  * novel-view previews: perspective overview, top and front views derived from
    the point-cloud AABB;
  * mesh diagnostics: vertices, faces, connected components, boundary /
    non-manifold edges, degenerate faces, AABB, input SHA-256.

View definitions are deterministic (fixed official-camera pose + AABB-derived
novel views, no randomness); the metadata JSONs additionally record the run
directory, input hashes and invocation for provenance. Outputs are written to
explicitly given output paths (previews directory + diagnostics JSON).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PROJECT_ID = "KYN-LAB"
EXPERIMENT_ID = "R-001"
TASK_IDS = ["TR-005"]
TOOL_NAME = "kynorbit-r001-scene-previews"
TOOL_VERSION = "0.1.0"


# ---------------------------------------------------------------------------
# Pure stdlib helpers (importable in CI tests)
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_cameras_txt(path: Path) -> dict[int, dict[str, Any]]:
    """Parse a COLMAP text cameras.txt (PINHOLE only)."""
    cameras: dict[int, dict[str, Any]] = {}
    for line_no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 8:
            raise ValueError(f"{path}:{line_no}: malformed camera record")
        camera_id = int(fields[0])
        model = fields[1]
        width, height = int(fields[2]), int(fields[3])
        params = [float(value) for value in fields[4:]]
        if model != "PINHOLE" or len(params) != 4:
            raise ValueError(f"{path}:{line_no}: expected PINHOLE with 4 params, got {model}/{len(params)}")
        if camera_id in cameras:
            raise ValueError(f"{path}:{line_no}: duplicate camera id {camera_id}")
        if width <= 0 or height <= 0 or params[0] <= 0 or params[1] <= 0:
            raise ValueError(f"{path}:{line_no}: invalid PINHOLE dimensions/focal lengths")
        cameras[camera_id] = {
            "camera_id": camera_id,
            "model": model,
            "width": width,
            "height": height,
            "params": params,
        }
    if not cameras:
        raise ValueError(f"{path}: no camera records found")
    return cameras


def parse_images_txt(path: Path) -> list[dict[str, Any]]:
    """Parse COLMAP text images.txt pose rows (skipping POINTS2D rows)."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    records: list[dict[str, Any]] = []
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
            qvec = [float(value) for value in fields[1:5]]
            tvec = [float(value) for value in fields[5:8]]
            camera_id = int(fields[8])
        except ValueError as exc:
            raise ValueError(f"{path}:{index}: invalid pose values") from exc
        name = " ".join(fields[9:])
        records.append(
            {
                "image_id": image_id,
                "qvec": qvec,
                "tvec": tvec,
                "camera_id": camera_id,
                "name": name,
            }
        )
        # Canonical COLMAP images.txt stores one POINTS2D row after each pose row.
        if index < len(lines):
            index += 1
    if not records:
        raise ValueError(f"{path}: no COLMAP image pose records found")
    return records


def quat_to_rotation(qvec: list[float]) -> list[list[float]]:
    """COLMAP quaternion (qw, qx, qy, qz) -> 3x3 world-to-camera rotation."""
    qw, qx, qy, qz = qvec
    norm = math.sqrt(qw * qw + qx * qx + qy * qy + qz * qz)
    if norm < 1e-10:
        raise ValueError("zero quaternion")
    qw, qx, qy, qz = qw / norm, qx / norm, qy / norm, qz / norm
    return [
        [1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
        [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
        [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)],
    ]


def colmap_pose_to_view(record: dict[str, Any]) -> dict[str, Any]:
    """Convert a COLMAP world-to-camera pose into an Open3D eye/target/up view.

    COLMAP camera coordinates: x right, y down, z forward. Camera centre is
    C = -R^T t; forward = R^T [0,0,1]; up = R^T [0,-1,0].
    """
    rotation = quat_to_rotation(record["qvec"])
    tvec = record["tvec"]

    def mat_t_vec(row: int) -> list[float]:
        return [rotation[col][row] for col in range(3)]

    # C = -R^T t
    eye = [-sum(rotation[row][col] * tvec[row] for row in range(3)) for col in range(3)]
    forward = mat_t_vec(2)
    up = [-value for value in mat_t_vec(1)]
    target = [eye[i] + forward[i] for i in range(3)]
    return {
        "image_id": record["image_id"],
        "image_name": record["name"],
        "camera_id": record["camera_id"],
        "eye": [round(value, 6) for value in eye],
        "target": [round(value, 6) for value in target],
        "up": [round(value, 6) for value in up],
    }


def vertical_fov_deg(camera: dict[str, Any]) -> float:
    """Vertical field of view in degrees from PINHOLE intrinsics."""
    fy = camera["params"][1]
    height = camera["height"]
    return math.degrees(2.0 * math.atan(height / (2.0 * fy)))


def horizontal_fov_deg(camera: dict[str, Any]) -> float:
    fx = camera["params"][0]
    width = camera["width"]
    return math.degrees(2.0 * math.atan(width / (2.0 * fx)))


def aabb_center_diagonal(aabb_min: list[float], aabb_max: list[float]) -> tuple[list[float], float]:
    center = [(aabb_min[i] + aabb_max[i]) / 2.0 for i in range(3)]
    diagonal = math.sqrt(sum((aabb_max[i] - aabb_min[i]) ** 2 for i in range(3)))
    if diagonal <= 0:
        raise ValueError("degenerate AABB with zero diagonal")
    return center, diagonal


def novel_views(aabb_min: list[float], aabb_max: list[float]) -> dict[str, dict[str, Any]]:
    """Deterministic novel viewpoints (overview, top, front) from the scene AABB."""
    center, diagonal = aabb_center_diagonal(aabb_min, aabb_max)

    def offset(direction: list[float], scale: float) -> list[float]:
        norm = math.sqrt(sum(value * value for value in direction))
        unit = [value / norm for value in direction]
        return [round(center[i] + unit[i] * diagonal * scale, 6) for i in range(3)]

    return {
        "overview": {
            "eye": offset([-0.75, -1.0, 0.55], 0.95),
            "target": [round(value, 6) for value in center],
            "up": [0.0, 0.0, 1.0],
            "fov_deg": 45.0,
        },
        "top": {
            "eye": offset([0.0, -0.05, 1.0], 1.0),
            "target": [round(value, 6) for value in center],
            "up": [0.0, 1.0, 0.0],
            "fov_deg": 45.0,
        },
        "front": {
            "eye": offset([0.0, -1.0, 0.12], 0.95),
            "target": [round(value, 6) for value in center],
            "up": [0.0, 0.0, 1.0],
            "fov_deg": 45.0,
        },
    }


# ---------------------------------------------------------------------------
# Open3D-dependent rendering / diagnostics (imported lazily)
# ---------------------------------------------------------------------------


def _render_one(renderer: Any, geometry: Any, material: Any, view: dict[str, Any], name: str) -> None:
    import open3d as o3d  # noqa: F401 - imported for side effects / availability

    renderer.scene.clear_geometry()
    renderer.scene.add_geometry(name, geometry, material)
    renderer.setup_camera(
        float(view["fov_deg"]),
        [float(v) for v in view["target"]],
        [float(v) for v in view["eye"]],
        [float(v) for v in view["up"]],
    )
    image = renderer.render_to_image()
    return image


def render_previews(
    run_dir: Path,
    dataset_root: Path,
    out_dir: Path,
    width: int,
    height: int,
    fixed_image: str | None = None,
    point_size: float = 2.0,
) -> dict[str, Any]:
    import numpy as np
    import open3d as o3d

    dense_dir = run_dir / "workspace" / "dense"
    fused_path = dense_dir / "fused.ply"
    mesh_path = dense_dir / "meshed-poisson.ply"
    for path in (fused_path, mesh_path):
        if not path.is_file():
            raise FileNotFoundError(f"missing dense output: {path}")

    calibration_dir = dataset_root / "dslr_calibration_undistorted"
    cameras = parse_cameras_txt(calibration_dir / "cameras.txt")
    images = parse_images_txt(calibration_dir / "images.txt")
    if fixed_image:
        candidates = [item for item in images if item["name"] == fixed_image]
        if not candidates:
            raise ValueError(f"fixed image not found in images.txt: {fixed_image}")
        fixed_record = candidates[0]
    else:
        fixed_record = images[0]
    if fixed_record["camera_id"] not in cameras:
        raise ValueError(f"fixed image camera_id {fixed_record['camera_id']} not in cameras.txt")
    fixed_camera = cameras[fixed_record["camera_id"]]
    fixed_view = colmap_pose_to_view(fixed_record)
    fixed_view["fov_deg"] = round(vertical_fov_deg(fixed_camera), 6)
    fixed_view["fov_convention"] = "open3d_offscreen_setup_camera_vertical_fov_deg"
    fixed_view["official_horizontal_fov_deg"] = round(horizontal_fov_deg(fixed_camera), 6)
    fixed_view["camera_model"] = fixed_camera["model"]
    fixed_view["camera_params"] = fixed_camera["params"]
    fixed_view["image_width"] = fixed_camera["width"]
    fixed_view["image_height"] = fixed_camera["height"]

    point_cloud = o3d.io.read_point_cloud(str(fused_path))
    mesh = o3d.io.read_triangle_mesh(str(mesh_path))
    if not point_cloud.has_points():
        raise ValueError(f"empty point cloud: {fused_path}")
    points = np.asarray(point_cloud.points)
    aabb_min = [round(float(v), 6) for v in points.min(axis=0)]
    aabb_max = [round(float(v), 6) for v in points.max(axis=0)]
    # Novel views frame the 1st-99th percentile box so isolated outlier points do
    # not shrink the main structure; the full AABB is still reported in meta.
    percentile_bounds = np.percentile(points, [1.0, 99.0], axis=0)
    robust_min = [round(float(v), 6) for v in percentile_bounds[0]]
    robust_max = [round(float(v), 6) for v in percentile_bounds[1]]
    views = {"fixed_view": fixed_view}
    for name, view in novel_views(robust_min, robust_max).items():
        views[f"novel_view_{name}"] = view

    out_dir.mkdir(parents=True, exist_ok=True)
    renderer = o3d.visualization.rendering.OffscreenRenderer(width, height)
    renderer.scene.set_background([0.05, 0.05, 0.06, 1.0])
    pc_material = o3d.visualization.rendering.MaterialRecord()
    pc_material.shader = "defaultUnlit"
    pc_material.point_size = float(point_size)
    mesh_material = o3d.visualization.rendering.MaterialRecord()
    mesh_material.shader = "defaultUnlit"

    outputs: dict[str, Any] = {}
    for view_name, view in views.items():
        # point cloud render for every view
        image = _render_one(renderer, point_cloud, pc_material, view, "fused")
        file_name = f"{view_name}_fused.png"
        o3d.io.write_image(str(out_dir / file_name), image)
        outputs[f"{view_name}_fused"] = {
            "file": file_name,
            "bytes": (out_dir / file_name).stat().st_size,
            "sha256": sha256_file(out_dir / file_name),
            "geometry": "fused_point_cloud",
            "view": view,
        }
    # mesh renders for the novel views only (fixed view + overview)
    for view_name in ("novel_view_overview", "fixed_view"):
        image = _render_one(renderer, mesh, mesh_material, views[view_name], "mesh")
        file_name = f"{view_name}_mesh.png"
        o3d.io.write_image(str(out_dir / file_name), image)
        outputs[f"{view_name}_mesh"] = {
            "file": file_name,
            "bytes": (out_dir / file_name).stat().st_size,
            "sha256": sha256_file(out_dir / file_name),
            "geometry": "poisson_mesh",
            "view": views[view_name],
        }

    meta = {
        "schema_version": 1,
        "kind": "r001_scene_previews",
        "project_id": PROJECT_ID,
        "experiment_id": EXPERIMENT_ID,
        "task_ids": TASK_IDS,
        "scene": dataset_root.name,
        "run_dir": str(run_dir),
        "dataset_root": str(dataset_root),
        "renderer": {
            "library": "open3d",
            "version": getattr(o3d, "__version__", "unknown"),
            "offscreen": True,
            "width": width,
            "height": height,
            "background_rgba": [0.05, 0.05, 0.06, 1.0],
            "point_size": point_size,
        },
        "inputs": {
            "fused_point_cloud": {"path": str(fused_path), "bytes": fused_path.stat().st_size, "sha256": sha256_file(fused_path)},
            "poisson_mesh": {"path": str(mesh_path), "bytes": mesh_path.stat().st_size, "sha256": sha256_file(mesh_path)},
            "cameras_txt_sha256": sha256_file(calibration_dir / "cameras.txt"),
            "images_txt_sha256": sha256_file(calibration_dir / "images.txt"),
        },
        "point_cloud_stats": {
            "points": int(len(points)),
            "has_colors": bool(point_cloud.has_colors()),
            "aabb_min": aabb_min,
            "aabb_max": aabb_max,
            "robust_aabb_min_p1": robust_min,
            "robust_aabb_max_p99": robust_max,
        },
        "fixed_view_source": {
            "selection": "explicit" if fixed_image else "first_pose_row_in_images_txt",
            "image_id": fixed_record["image_id"],
            "image_name": fixed_record["name"],
            "camera_id": fixed_record["camera_id"],
        },
        "views": outputs,
    }
    return meta


def mesh_diagnostics(mesh_path: Path, code_commit: str | None = None) -> dict[str, Any]:
    import numpy as np
    import open3d as o3d

    mesh = o3d.io.read_triangle_mesh(str(mesh_path))
    vertices = np.asarray(mesh.vertices)
    triangles = np.asarray(mesh.triangles)
    if vertices.size == 0 or triangles.size == 0:
        raise ValueError(f"empty mesh: {mesh_path}")

    edges = np.vstack([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
    edges.sort(axis=1)
    unique_edges, edge_counts = np.unique(edges, axis=0, return_counts=True)
    boundary_edges = int((edge_counts == 1).sum())
    non_manifold_edges = int((edge_counts > 2).sum())
    manifold_edges = int((edge_counts == 2).sum())

    v0 = vertices[triangles[:, 0]]
    v1 = vertices[triangles[:, 1]]
    v2 = vertices[triangles[:, 2]]
    face_areas = 0.5 * np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1)
    degenerate_faces = int((face_areas < 1e-12).sum())

    cluster_triangles, cluster_sizes, cluster_areas = mesh.cluster_connected_triangles()
    cluster_sizes = np.asarray(cluster_sizes)
    cluster_areas = np.asarray(cluster_areas)
    component_count = int(cluster_sizes.size)
    largest_component_triangles = int(cluster_sizes.max()) if component_count else 0
    area_total = float(cluster_areas.sum())
    largest_component_area_share = float(cluster_areas.max() / area_total) if component_count and area_total > 0 else None

    aabb_min = [round(float(v), 6) for v in vertices.min(axis=0)]
    aabb_max = [round(float(v), 6) for v in vertices.max(axis=0)]

    return {
        "schema_version": 1,
        "kind": "r001_mesh_diagnostics",
        "project_id": PROJECT_ID,
        "experiment_id": EXPERIMENT_ID,
        "task_ids": TASK_IDS,
        "input": {
            "path": str(mesh_path),
            "bytes": mesh_path.stat().st_size,
            "sha256": sha256_file(mesh_path),
        },
        "tool": {
            "name": TOOL_NAME,
            "version": TOOL_VERSION,
            "code_commit": code_commit,
            "library": "open3d",
            "library_version": getattr(o3d, "__version__", "unknown"),
            "numpy_version": np.__version__,
            "python_version": platform.python_version(),
        },
        "metrics": {
            "vertices": int(len(vertices)),
            "faces": int(len(triangles)),
            "connected_components": component_count,
            "largest_component_faces": largest_component_triangles,
            "largest_component_area_share": largest_component_area_share,
            "edges_total": int(unique_edges.shape[0]),
            "manifold_edges": manifold_edges,
            "boundary_edges": boundary_edges,
            "non_manifold_edges": non_manifold_edges,
            "watertight_edge_manifold": boundary_edges == 0 and non_manifold_edges == 0,
            "degenerate_faces": degenerate_faces,
            "has_vertex_colors": bool(mesh.has_vertex_colors()),
            "aabb_min": aabb_min,
            "aabb_max": aabb_max,
        },
        "notes": [
            "Diagnostics describe the Poisson mesh only; the official ETH3D evaluator scores fused.ply point cloud, not this mesh.",
            "watertight_edge_manifold is an edge-count criterion (no boundary edges, no edges shared by more than two faces); it is not a full topological genus/self-intersection proof.",
        ],
    }


def _detect_code_commit() -> str | None:
    try:
        result = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10, check=True)
        return result.stdout.strip()
    except Exception:
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-dir", required=True, type=Path, help="R-001 run dir containing workspace/dense/{fused,meshed-poisson}.ply")
    parser.add_argument("--dataset-root", required=True, type=Path, help="ETH3D scene root with dslr_calibration_undistorted/")
    parser.add_argument("--out-dir", required=True, type=Path, help="Directory for preview PNGs + preview-meta.json")
    parser.add_argument("--diagnostics-out", type=Path, default=None, help="Output path for mesh-diagnostics.json")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fixed-image", default=None)
    parser.add_argument("--point-size", type=float, default=2.0)
    parser.add_argument("--code-commit", default=None)
    args = parser.parse_args(argv)

    started = time.time()
    raw_argv = list(argv) if argv is not None else sys.argv[1:]
    invocation = {"argv": [Path(sys.argv[0]).name, *raw_argv], "exit_code": 0}
    code_commit = args.code_commit or _detect_code_commit()
    out_dir = args.out_dir.expanduser().resolve()
    meta = render_previews(
        args.run_dir.expanduser().resolve(),
        args.dataset_root.expanduser().resolve(),
        out_dir,
        args.width,
        args.height,
        fixed_image=args.fixed_image,
        point_size=args.point_size,
    )
    meta["tool"] = {"name": TOOL_NAME, "version": TOOL_VERSION, "code_commit": code_commit}
    meta["invocation"] = invocation
    (out_dir / "preview-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    diagnostics_path = args.diagnostics_out
    if diagnostics_path is not None:
        diagnostics_path = diagnostics_path.expanduser().resolve()
        diagnostics_path.parent.mkdir(parents=True, exist_ok=True)
        diagnostics = mesh_diagnostics(args.run_dir.expanduser().resolve() / "workspace" / "dense" / "meshed-poisson.ply", code_commit)
        diagnostics["invocation"] = invocation
        diagnostics_path.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    print(json.dumps({"preview_meta": str(out_dir / "preview-meta.json"), "views": sorted(meta["views"]), "diagnostics": str(diagnostics_path) if diagnostics_path else None}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
