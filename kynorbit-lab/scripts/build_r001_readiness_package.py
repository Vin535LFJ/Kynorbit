#!/usr/bin/env python3
"""Build the DP0 G3 readiness scene package for R-001 Independent SfM-Dense 2400 px.

Reads existing local R-001 evidence, verifies hashes, writes v1 Scene/Asset/Run/
Quality manifests with relative URIs, and validates the resulting package. It
does not modify source runs and does not commit large assets to Git.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402

COORDINATE_SYSTEM = {
    "frame_id": "eth3d_delivery_area_reference",
    "handedness": "right_handed",
    "up_axis": "+Z",
    "unit": "m",
}
CONVENTIONS = {
    "transform_layout": "row_major",
    "pose_direction": "T_cw",
    "quaternion_order": "wxyz",
    "pixel_center": "integer",
}
RIGHTS = {
    "status": "RESEARCH_ONLY",
    "license": "CC BY-NC-SA 4.0",
    "notes": "ETH3D delivery_area; user-confirmed non-commercial research use only (2026-12-15). Not commercial-ready.",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_if_needed(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if destination.stat().st_size != source.stat().st_size:
            raise RuntimeError(f"existing destination differs in size: {destination}")
        if sha256_file(destination) != sha256_file(source):
            raise RuntimeError(f"existing destination differs in hash: {destination}")
        return
    shutil.copy2(source, destination)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def build(args: argparse.Namespace) -> dict:
    package = args.package_root.resolve()
    package.mkdir(parents=True, exist_ok=True)
    for sub in ("assets", "reports", "runs", "inputs/aligned_model_text", "logs", "evidence"):
        (package / sub).mkdir(parents=True, exist_ok=True)

    # Copy small inputs/logs; large source assets are hardlinked/copied separately.
    input_files = []
    for name in ("cameras.txt", "images.txt", "points3D.txt"):
        src = args.input_model_dir / name
        if not src.is_file():
            raise FileNotFoundError(src)
        dst = package / "inputs" / "aligned_model_text" / name
        copy_if_needed(src, dst)
        input_files.append(
            {
                "uri": f"inputs/aligned_model_text/{name}",
                "bytes": dst.stat().st_size,
                "sha256": sha256_file(dst),
            }
        )

    log_uris = []
    for src in sorted(args.logs_dir.glob("*.log")):
        dst = package / "logs" / src.name
        copy_if_needed(src, dst)
        log_uris.append(f"logs/{src.name}")

    fused = package / "assets" / "independent-2400-fused.ply"
    mesh = package / "assets" / "independent-2400-poisson.ply"
    preview = package / "assets" / "independent-2400-poisson-preview.glb"
    for path in (fused, mesh, preview):
        if not path.is_file():
            raise FileNotFoundError(f"required package asset missing: {path}")

    fused_bytes, fused_sha = fused.stat().st_size, sha256_file(fused)
    mesh_bytes, mesh_sha = mesh.stat().st_size, sha256_file(mesh)
    preview_bytes, preview_sha = preview.stat().st_size, sha256_file(preview)
    preview_stats = contracts.load_json(args.preview_stats)

    original_run = contracts.load_json(args.original_run_manifest)
    evaluation = contracts.load_json(args.evaluation_results)
    diagnostics = contracts.load_json(args.diagnostics)
    integrity = diagnostics["runs"]["independent_sfm_dense_2400"]
    mesh_diag = integrity["mesh"]
    point_diag = integrity["point_cloud"]

    # Evidence copies (small files only).
    copy_if_needed(args.original_run_manifest, package / "evidence" / "original_run_manifest.json")
    copy_if_needed(args.evaluation_results, package / "evidence" / "official_fused_evaluation_results.json")
    copy_if_needed(args.diagnostics, package / "evidence" / "mesh_and_pointcloud_geometry_integrity.json")

    provenance_common = {
        "source_dataset_id": "DS-ETH3D",
        "source_run_id": original_run["run_id"] if "run_id" in original_run else "R-001_20261216T121257Z",
        "code_commit": args.code_commit,
    }

    fused_asset = {
        "schema_version": 1,
        "kind": "asset",
        "asset_id": "r001-delivery-area-independent-2400-fused",
        "name": "R-001 delivery_area Independent SfM-Dense 2400 px fused point cloud",
        "representation_type": "point_cloud",
        "native_format": "ply",
        "media_type": "application/octet-stream",
        "uri": "assets/independent-2400-fused.ply",
        "bytes": fused_bytes,
        "sha256": fused_sha,
        "coordinate_system": COORDINATE_SYSTEM,
        "rights": RIGHTS,
        "provenance": {
            **provenance_common,
            "pipeline": "R-001 Independent SfM -> Dense MVS -> Stereo Fusion (2400 px)",
            "tool": "COLMAP",
            "tool_version": "3.13.0 (CUDA 12.6)",
        },
        "notes": "Source asset: original fused.ply from the local R-001 run directory; not converted.",
    }
    mesh_asset = {
        "schema_version": 1,
        "kind": "asset",
        "asset_id": "r001-delivery-area-independent-2400-poisson",
        "name": "R-001 delivery_area Independent SfM-Dense 2400 px Poisson mesh (source PLY)",
        "representation_type": "mesh",
        "native_format": "ply",
        "media_type": "application/octet-stream",
        "uri": "assets/independent-2400-poisson.ply",
        "bytes": mesh_bytes,
        "sha256": mesh_sha,
        "coordinate_system": COORDINATE_SYSTEM,
        "rights": RIGHTS,
        "provenance": {
            **provenance_common,
            "pipeline": "R-001 Independent SfM -> Dense MVS -> Poisson mesher (2400 px, depth 13)",
            "tool": "COLMAP",
            "tool_version": "3.13.0 (CUDA 12.6)",
        },
        "notes": "Source mesh retained as native PLY; not evaluated by the official ETH3D fused-point-cloud evaluator.",
    }
    preview_asset = {
        "schema_version": 1,
        "kind": "asset",
        "asset_id": "r001-delivery-area-independent-2400-poisson-preview",
        "name": "Derived preview GLB of R-001 2400 px Poisson mesh",
        "representation_type": "mesh",
        "native_format": "glb",
        "media_type": "model/gltf-binary",
        "uri": "assets/independent-2400-poisson-preview.glb",
        "bytes": preview_bytes,
        "sha256": preview_sha,
        "coordinate_system": COORDINATE_SYSTEM,
        "rights": RIGHTS,
        "provenance": {
            **provenance_common,
            "pipeline": "R-001 scene package preview derivative",
            "tool": "Open3D",
            "tool_version": "0.20.0 + Kynorbit preview GLB writer 0.1",
        },
        "is_derived": True,
        "derived_from": {
            "source_uri": "assets/independent-2400-poisson.ply",
            "source_sha256": mesh_sha,
            "tool": "Open3D",
            "tool_version": "0.20.0 + Kynorbit preview GLB writer 0.1",
            "parameters": {
                "operation": "simplify_quadric_decimation + remove_unreferenced_vertices + custom GLB export",
                "target_triangles": preview_stats["target_triangles"],
                "output_vertices": preview_stats["output_vertices"],
                "output_triangles": preview_stats["output_triangles"],
                "has_vertex_colors": preview_stats["has_colors"],
                "source_vertices": preview_stats["source_vertices"],
                "source_triangles": preview_stats["source_triangles"],
                "conversion_seconds": preview_stats["seconds"],
                "open3d_version": preview_stats["open3d_version"],
                "generator": preview_stats["generator"],
            },
        },
        "notes": "Preview derivative for browser inspection only; does not replace the source Poisson PLY.",
    }

    write_json(package / "assets" / "independent-2400-fused.asset.json", fused_asset)
    write_json(package / "assets" / "independent-2400-poisson.asset.json", mesh_asset)
    write_json(package / "assets" / "independent-2400-poisson-preview.asset.json", preview_asset)

    # Point-cloud quality report: official ETH3D fused-point-cloud metrics only.
    point_metrics = []
    for tolerance_key, values in sorted(evaluation["metrics"].items(), key=lambda item: float(item[0])):
        tolerance = float(tolerance_key)
        for metric_name in ("accuracy", "completeness", "f1"):
            point_metrics.append(
                {
                    "name": metric_name,
                    "value": values[metric_name],
                    "metric_family": "point_cloud_geometry",
                    "representation_type": "point_cloud",
                    "unit": "ratio",
                    "tolerance": {"value": tolerance, "unit": "m"},
                    "higher_is_better": True,
                }
            )
    point_report = {
        "schema_version": 1,
        "kind": "quality",
        "report_id": "r001-delivery-area-independent-2400-fused-official-eval",
        "subject_asset_id": "r001-delivery-area-independent-2400-fused",
        "evaluated_representation": "point_cloud",
        "evaluation_method": {
            "name": evaluation["evaluator"]["name"],
            "version": evaluation["evaluator"]["commit"],
            "commit": evaluation["evaluator"]["commit"],
        },
        "reference": {
            "type": "official_benchmark_reference",
            "description": "ETH3D official fused point-cloud evaluation against laser scan ground truth; original scan_alignment.mlp transforms preserved.",
            "source": evaluation["evaluator"]["source"],
        },
        "metrics": point_metrics,
        "known_limitations": [
            "Applies to the fused point cloud (fused.ply) only; does not evaluate the Poisson mesh.",
            "Independent SfM-Dense 2400 px route; metrics must not be substituted for Known-Pose or 1200 px results.",
            "Official evaluation was run separately with the pinned evaluator image because the Runner in-run docker build could not reach Docker Hub in this environment.",
            "Human visual acceptance remains PENDING; AI-side diagnostics do not replace user acceptance.",
        ],
        "automated_visual_review": "NOT_RUN",
        "human_acceptance": "PENDING",
        "notes": "Values copied from evidence/official_fused_evaluation_results.json without modification.",
    }
    write_json(package / "reports" / "quality-pointcloud.json", point_report)

    def metric(name: str, value, family: str, unit: str | None = None, higher_is_better: bool | None = None) -> dict:
        item = {
            "name": name,
            "value": value,
            "metric_family": family,
            "representation_type": "mesh",
        }
        if unit is not None:
            item["unit"] = unit
        if higher_is_better is not None:
            item["higher_is_better"] = higher_is_better
        return item

    mesh_metrics = [
        metric("vertices", mesh_diag["vertices"], "mesh_topology", "count"),
        metric("triangles", mesh_diag["triangles"], "mesh_topology", "count"),
        metric("is_watertight", mesh_diag["is_watertight"], "mesh_topology"),
        metric("is_edge_manifold", mesh_diag["is_edge_manifold"], "mesh_topology"),
        metric("is_vertex_manifold", mesh_diag["is_vertex_manifold"], "mesh_topology"),
        metric("unique_edges", mesh_diag["edges"]["unique_edges"], "mesh_topology", "count"),
        metric("boundary_edges", mesh_diag["edges"]["boundary_edges"], "mesh_topology", "count", False),
        metric(
            "nonmanifold_edges_gt2_faces",
            mesh_diag["edges"]["nonmanifold_edges_gt2_faces"],
            "mesh_topology",
            "count",
            False,
        ),
        metric("boundary_loops_count", mesh_diag["boundary_loops"]["count"], "mesh_topology", "count", False),
        metric(
            "largest_boundary_loop_edges",
            max(mesh_diag["boundary_loops"]["largest_edge_counts"]),
            "mesh_topology",
            "count",
            False,
        ),
        metric(
            "connected_components_count",
            mesh_diag["connected_components"]["count"],
            "mesh_topology",
            "count",
            False,
        ),
        metric(
            "largest_component_triangle_share",
            mesh_diag["connected_components"]["largest_component_triangle_share"],
            "mesh_topology",
            "ratio",
        ),
        metric(
            "components_ge_1pct_triangles",
            mesh_diag["connected_components"]["components_ge_1pct_triangles"],
            "mesh_topology",
            "count",
        ),
        metric("total_area", mesh_diag["total_area_m2"], "mesh_geometry", "m^2"),
        metric(
            "zero_area_fraction",
            mesh_diag["triangle_area"]["zero_area_fraction"],
            "mesh_topology",
            "ratio",
            False,
        ),
        metric(
            "point_cloud_sor_outlier_fraction",
            point_diag["sor_nb20_std2"]["outlier_fraction"],
            "other",
            "ratio",
            False,
        ),
        metric("point_cloud_points", point_diag["points"], "other", "count"),
    ]
    mesh_report = {
        "schema_version": 1,
        "kind": "quality",
        "report_id": "r001-delivery-area-independent-2400-poisson-diagnostics",
        "subject_asset_id": "r001-delivery-area-independent-2400-poisson",
        "evaluated_representation": "mesh",
        "evaluation_method": {
            "name": "kynorbit-mesh-geometry-integrity",
            "version": "indep_2400_integrity.py (2026-12-16)",
        },
        "reference": {
            "type": "diagnostic_only",
            "description": "AI-side topology, boundary and geometry diagnostics; not an official ETH3D metric and not human visual acceptance.",
        },
        "metrics": mesh_metrics,
        "known_limitations": [
            "Mesh diagnostics only; official ETH3D fused-point-cloud F1/Accuracy/Completeness are not mesh quality metrics and are intentionally absent here.",
            "Poisson mesh is not watertight; large boundary loops and components are expected from limited 44-image coverage.",
            "Diagnostics were produced on the source meshed-poisson.ply, not on the simplified preview GLB.",
            "Human visual acceptance remains PENDING.",
        ],
        "automated_visual_review": "NOT_RUN",
        "human_acceptance": "PENDING",
        "notes": "Values copied from evidence/mesh_and_pointcloud_geometry_integrity.json without modification.",
    }
    write_json(package / "reports" / "quality-mesh.json", mesh_report)

    # Minimal v1 Run Manifest mapping the original R-001 run.
    profile = original_run.get("profile", {})
    config_hash = hashlib.sha256(
        json.dumps(profile, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    run_manifest = {
        "schema_version": 1,
        "kind": "run",
        "run_id": "R-001_20261216T121257Z",
        "pipeline_id": "r001.independent-sfm-dense",
        "status": "PARTIAL",
        "started_at": original_run["started_at_utc"],
        "ended_at": original_run["finished_at_utc"],
        "code_commit": args.code_commit,
        "tool": {"name": "COLMAP", "version": "3.13.0 (CUDA 12.6) / kynorbit-lab run_r001_mvs.py"},
        "config_hash": config_hash,
        "inputs": input_files,
        "outputs": [
            {"uri": "assets/independent-2400-fused.ply", "bytes": fused_bytes, "sha256": fused_sha},
            {"uri": "assets/independent-2400-poisson.ply", "bytes": mesh_bytes, "sha256": mesh_sha},
        ],
        "environment": original_run.get("environment", {}),
        "logs": log_uris,
        "notes": (
            "Mapped from original evidence/original_run_manifest.json. Original status is "
            "RECONSTRUCTION_COMPLETED_EVALUATION_NOT_RUN; all reconstruction stages SUCCESS. "
            "Official fused point-cloud evaluation was executed separately with the pinned evaluator "
            "image and is recorded in reports/quality-pointcloud.json."
        ),
    }
    write_json(package / "runs" / "independent-2400.run.json", run_manifest)

    scene_manifest = {
        "schema_version": 1,
        "kind": "scene",
        "scene_id": "r001-delivery-area-independent-2400",
        "name": "R-001 ETH3D delivery_area — Independent SfM-Dense 2400 px",
        "description": (
            "First DP0/G3 readiness scene package built from real R-001 local evidence. "
            "Research-only ETH3D delivery_area asset under CC BY-NC-SA 4.0; not commercial-ready. "
            "Point-cloud quality and mesh diagnostics are separate reports."
        ),
        "coordinate_system": COORDINATE_SYSTEM,
        "conventions": CONVENTIONS,
        "assets": [
            {
                "asset_id": "r001-delivery-area-independent-2400-fused",
                "manifest_uri": "assets/independent-2400-fused.asset.json",
            },
            {
                "asset_id": "r001-delivery-area-independent-2400-poisson",
                "manifest_uri": "assets/independent-2400-poisson.asset.json",
            },
            {
                "asset_id": "r001-delivery-area-independent-2400-poisson-preview",
                "manifest_uri": "assets/independent-2400-poisson-preview.asset.json",
            },
        ],
        "quality_report_uris": [
            "reports/quality-pointcloud.json",
            "reports/quality-mesh.json",
        ],
        "source": {
            "dataset_id": "DS-ETH3D",
            "rights": RIGHTS,
            "source_run_id": "R-001_20261216T121257Z",
            "notes": "Original run manifest and evaluation/diagnostic evidence copied under evidence/; raw ETH3D data remains outside the package and Git.",
        },
    }
    write_json(package / "scene.json", scene_manifest)

    result = contracts.validate_scene_package(package)
    run_errors = contracts.validate_manifest(run_manifest, "run")
    return {
        "package_root": str(package),
        "package_validation": result,
        "run_manifest_errors": run_errors,
        "ok": result["ok"] and not run_errors,
        "summary": {
            "scene_id": scene_manifest["scene_id"],
            "fused_ply": {"bytes": fused_bytes, "sha256": fused_sha},
            "poisson_ply": {"bytes": mesh_bytes, "sha256": mesh_sha},
            "preview_glb": {"bytes": preview_bytes, "sha256": preview_sha},
            "point_cloud_metric_count": len(point_metrics),
            "mesh_metric_count": len(mesh_metrics),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument("--original-run-manifest", type=Path, required=True)
    parser.add_argument("--evaluation-results", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, required=True)
    parser.add_argument("--input-model-dir", type=Path, required=True)
    parser.add_argument("--logs-dir", type=Path, required=True)
    parser.add_argument("--preview-stats", type=Path, required=True)
    parser.add_argument("--code-commit", default="200c05a319954efcdf8ae11cd4b0293ac4048f79")
    args = parser.parse_args()
    result = build(args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
