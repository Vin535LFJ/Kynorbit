#!/usr/bin/env python3
"""Build lightweight, browser-friendly 3D review assets for the human acceptance packet.

Inputs (read-only, outside Git):
  - ETH3D delivery_area laser-scan evaluation point clouds (dslr_scan_eval/scan1.ply, scan2.ply
    + scan_alignment.mlp) -> merged, aligned, voxel-downsampled, NO colour (ground truth).
  - R-001 Independent SfM-Dense 1200px run: fused.ply (coloured point cloud) and
    meshed-poisson.ply (Poisson mesh, decimated for interactive viewing).
Outputs (default: <repo>/review3d/assets/, ignored by Git):
  gt.ply, fused1200.ply (binary_little_endian, float32 xyz so three.js PLYLoader can read them),
  mesh1200.glb, stats.json (source SHA-256, point/triangle counts, voxel sizes, robust extents).

Requires Open3D + NumPy (WSL `kynorbit-preview` env). Example:
  python kynorbit-lab/scripts/prepare_review3d.py \
      --data-root /mnt/d/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval \
      --run-dir /mnt/d/KynorbitRuns/R001/independent-sfm-dense-1200/R-001_20261216T120247Z/workspace/dense \
      --out-dir review3d/assets

This is a display-only derivative: statistics in the repository are computed from the original
point clouds, not from these downsampled files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import open3d as o3d


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_ply(path: Path, points: np.ndarray, colors: np.ndarray | None = None) -> None:
    """Write binary little-endian PLY with float32 xyz (+ optional uchar rgb)."""
    pts = np.ascontiguousarray(points, dtype="<f4")
    fields = [("x", "<f4"), ("y", "<f4"), ("z", "<f4")]
    header = [
        "ply",
        "format binary_little_endian 1.0",
        f"element vertex {len(pts)}",
        "property float x",
        "property float y",
        "property float z",
    ]
    arrays = [pts[:, 0], pts[:, 1], pts[:, 2]]
    if colors is not None:
        cols = np.asarray(colors, dtype=np.float64)
        if cols.max() <= 1.0:
            cols = cols * 255.0
        cols = np.clip(np.rint(cols), 0, 255).astype(np.uint8)
        header += ["property uchar red", "property uchar green", "property uchar blue"]
        fields += [("red", "u1"), ("green", "u1"), ("blue", "u1")]
        arrays += [cols[:, 0], cols[:, 1], cols[:, 2]]
    header.append("end_header")
    record = np.empty(len(pts), dtype=fields)
    for name, _ in fields:
        record[name] = arrays.pop(0)
    with path.open("wb") as f:
        f.write(("\n".join(header) + "\n").encode("ascii"))
        f.write(record.tobytes())


def downsample(pcd: o3d.geometry.PointCloud, target: int) -> tuple[o3d.geometry.PointCloud, float]:
    voxel = 0.005
    while True:
        current = pcd.voxel_down_sample(voxel)
        if len(current.points) <= target or voxel > 0.2:
            return current, voxel
        voxel *= 1.5


def robust_extent(points: np.ndarray) -> dict:
    p1 = np.percentile(points, 1, axis=0)
    p99 = np.percentile(points, 99, axis=0)
    return {
        "min_p1": [round(float(v), 3) for v in p1],
        "max_p99": [round(float(v), 3) for v in p99],
        "size_p1_p99": [round(float(v), 3) for v in (p99 - p1)],
    }


def load_aligned_gt(data_dir: Path) -> o3d.geometry.PointCloud:
    tree = ET.parse(data_dir / "scan_alignment.mlp")
    merged = o3d.geometry.PointCloud()
    for mesh in tree.getroot().iter("MLMesh"):
        name = mesh.get("filename")
        values = [float(v) for v in mesh.find("MLMatrix44").text.strip().split()]
        matrix = np.array(values, dtype=np.float64).reshape(4, 4)
        pcd = o3d.io.read_point_cloud(str(data_dir / name))
        pcd.transform(matrix)
        merged += pcd
    return merged


def main() -> int:
    here = Path(__file__).resolve()
    repo = here.parents[2]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", default="D:/KynorbitData/ETH3D/extracted/delivery_area/dslr_scan_eval")
    ap.add_argument("--run-dir", default="D:/KynorbitRuns/R001/independent-sfm-dense-1200/R-001_20261216T120247Z/workspace/dense")
    ap.add_argument("--out-dir", default=str(repo / "review3d" / "assets"))
    ap.add_argument("--gt-target", type=int, default=450_000)
    ap.add_argument("--fused-target", type=int, default=450_000)
    ap.add_argument("--mesh-target", type=int, default=200_000)
    args = ap.parse_args()

    data_dir = Path(args.data_root)
    run_dir = Path(args.run_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stats: dict[str, object] = {"sources": {}}

    gt = load_aligned_gt(data_dir)
    gt_down, gt_voxel = downsample(gt, args.gt_target)
    gt_pts = np.asarray(gt_down.points)
    write_ply(out_dir / "gt.ply", gt_pts)
    stats["gt"] = {
        "source_points": len(gt.points),
        "kept_points": len(gt_pts),
        "voxel_m": gt_voxel,
        "has_color": False,
        "extent": robust_extent(gt_pts),
    }
    stats["sources"]["scan1.ply"] = sha256(data_dir / "scan1.ply")
    stats["sources"]["scan2.ply"] = sha256(data_dir / "scan2.ply")

    fused = o3d.io.read_point_cloud(str(run_dir / "fused.ply"))
    fused_down, fused_voxel = downsample(fused, args.fused_target)
    fused_pts = np.asarray(fused_down.points)
    fused_cols = np.asarray(fused_down.colors) if fused_down.has_colors() else None
    write_ply(out_dir / "fused1200.ply", fused_pts, fused_cols)
    stats["fused1200"] = {
        "source_points": len(fused.points),
        "kept_points": len(fused_pts),
        "voxel_m": fused_voxel,
        "has_color": fused_cols is not None,
        "extent": robust_extent(fused_pts),
    }
    stats["sources"]["fused.ply"] = sha256(run_dir / "fused.ply")

    mesh = o3d.io.read_triangle_mesh(str(run_dir / "meshed-poisson.ply"))
    source_triangles = len(mesh.triangles)
    if source_triangles > args.mesh_target:
        mesh = mesh.simplify_quadric_decimation(target_number_of_triangles=args.mesh_target)
    mesh.compute_vertex_normals()
    o3d.io.write_triangle_mesh(str(out_dir / "mesh1200.glb"), mesh, write_ascii=False)
    stats["mesh1200"] = {
        "source_triangles": source_triangles,
        "kept_triangles": len(mesh.triangles),
        "vertices": len(mesh.vertices),
    }
    stats["sources"]["meshed-poisson.ply"] = sha256(run_dir / "meshed-poisson.ply")

    (out_dir / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
