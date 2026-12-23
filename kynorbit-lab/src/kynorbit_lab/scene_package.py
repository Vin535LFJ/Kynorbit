"""Reusable Scene Package Builder (PD-002).

A *Scene Package Spec* (v1, ``kind = scene_package_spec``) declares which external
files become package assets, which evidence files become quality reports, and how
the run is described. The builder:

* resolves every ``source.root`` name to a directory supplied on the command line
  or through ``KYNORBIT_SOURCE_ROOT_<NAME>`` — never from a hard-coded machine path;
* copies (or hard-links) files into the package and records bytes + SHA-256;
* converts evidence into v1 Quality Reports through explicit metric adapters,
  keeping point-cloud metrics and mesh diagnostics in separate reports;
* writes a v1 Run Manifest and Scene Manifest, then validates the whole package
  with :func:`kynorbit_lab.contracts.validate_scene_package`.

The builder never writes ``human_acceptance`` other than ``PENDING`` and never
invents metrics: every metric value is read from a declared evidence file.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any, Callable

from . import contracts
from .datasets import DatasetError, DatasetResolver
from .runtime_scene import build_runtime_scene_document

SPEC_KIND = "scene_package_spec"
DATASET_ROOT_NAME = "DATASET"


class ScenePackageError(RuntimeError):
    """Raised when a Scene Package Spec cannot be built."""


# ---------------------------------------------------------------------------
# Source root resolution
# ---------------------------------------------------------------------------


def resolve_source_roots(
    spec: dict[str, Any],
    cli_roots: dict[str, str] | None = None,
    environ: dict[str, str] | None = None,
    resolver: DatasetResolver | None = None,
    license_purpose: str = "experiment",
) -> dict[str, Path]:
    """Resolve ``source.root`` names to directories.

    Precedence: explicit CLI mapping, then ``KYNORBIT_SOURCE_ROOT_<NAME>``, then —
    for the reserved root name ``DATASET`` only — the Dataset Resolver driven by
    ``source.dataset_id`` / ``source.subset_id`` / ``source.dataset_version``.
    Every root referenced by the spec must resolve; unused roots are ignored.
    """
    env = os.environ if environ is None else environ
    cli_roots = cli_roots or {}
    required: set[str] = set()
    for group in ("inputs", "logs", "evidence"):
        for entry in spec.get(group, []):
            required.add(entry["source"]["root"])
    for asset in spec.get("assets", []):
        required.add(asset["source"]["root"])

    resolved: dict[str, Path] = {}
    missing: list[str] = []
    for name in sorted(required):
        raw = cli_roots.get(name) or env.get(f"KYNORBIT_SOURCE_ROOT_{name}")
        if raw:
            path = Path(raw).expanduser()
            if not path.is_dir():
                raise ScenePackageError(f"SOURCE_ROOT_NOT_DIRECTORY {name}: {path}")
            resolved[name] = path.resolve()
            continue
        if name == DATASET_ROOT_NAME and resolver is not None:
            resolved[name] = resolve_dataset_root(spec, resolver, license_purpose)
            continue
        missing.append(name)
    if missing:
        raise ScenePackageError(
            "SOURCE_ROOT_UNRESOLVED " + ", ".join(missing) + " (use --source-root NAME=PATH or KYNORBIT_SOURCE_ROOT_<NAME>)"
        )
    return resolved


def resolve_dataset_root(
    spec: dict[str, Any],
    resolver: DatasetResolver,
    license_purpose: str = "experiment",
) -> Path:
    """Resolve the reserved ``DATASET`` source root through the Dataset Resolver.

    The spec must declare ``source.subset_id``; ``source.dataset_version`` is used
    as a pin when present. License gates are enforced before any path is returned.
    """
    source = spec.get("source", {})
    dataset_id = source.get("dataset_id")
    subset_id = source.get("subset_id")
    if not dataset_id or not subset_id:
        raise ScenePackageError(
            "DATASET_ROOT_REQUIRES_SUBSET: source.dataset_id and source.subset_id are required "
            "to resolve the reserved DATASET source root"
        )
    try:
        subset = resolver.load_subset(dataset_id, subset_id, source.get("dataset_version"))
        resolver.check_license(subset, license_purpose)
        return resolver.resolve(subset)
    except DatasetError as exc:
        raise ScenePackageError(f"DATASET_ROOT_UNRESOLVED {dataset_id}/{subset_id}: {exc}") from exc


def resolve_source_path(roots: dict[str, Path], source: dict[str, str]) -> Path:
    root = roots[source["root"]]
    relative = source["path"]
    if not contracts._is_safe_member_path(relative):  # noqa: SLF001 - shared guard
        raise ScenePackageError(f"SPEC_UNSAFE_SOURCE_PATH {source['root']}:{relative}")
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ScenePackageError(f"SPEC_SOURCE_ESCAPES_ROOT {source['root']}:{relative}") from exc
    return candidate


# ---------------------------------------------------------------------------
# File materialisation
# ---------------------------------------------------------------------------


def materialise(source: Path, destination: Path, *, link_mode: str = "copy") -> dict[str, Any]:
    """Copy or hard-link ``source`` to ``destination`` and return the artifact record."""
    if not source.is_file():
        raise ScenePackageError(f"SOURCE_FILE_MISSING {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    source_sha = contracts.sha256_file(source)
    source_bytes = source.stat().st_size
    reused = False
    if destination.exists():
        if destination.stat().st_size != source_bytes or contracts.sha256_file(destination) != source_sha:
            raise ScenePackageError(f"DESTINATION_CONFLICT {destination}: existing file differs from source")
        reused = True
    elif link_mode == "hardlink":
        try:
            os.link(source, destination)
        except OSError:
            shutil.copy2(source, destination)
    else:
        shutil.copy2(source, destination)
    if contracts.sha256_file(destination) != source_sha:
        raise ScenePackageError(f"DESTINATION_HASH_MISMATCH {destination}")
    return {
        "uri": None,  # filled by the caller
        "bytes": source_bytes,
        "sha256": source_sha,
        "source_path": str(source),
        "reused_existing": reused,
    }


# ---------------------------------------------------------------------------
# Metric adapters
# ---------------------------------------------------------------------------


def _eth3d_fused_point_cloud(evidence: dict[str, Any]) -> list[dict[str, Any]]:
    metrics: list[dict[str, Any]] = []
    for tolerance_key, values in sorted(evidence.get("metrics", {}).items(), key=lambda item: float(item[0])):
        tolerance = float(tolerance_key)
        for name in ("accuracy", "completeness", "f1"):
            metrics.append(
                {
                    "name": name,
                    "value": values[name],
                    "metric_family": "point_cloud_geometry",
                    "representation_type": "point_cloud",
                    "unit": "ratio",
                    "tolerance": {"value": tolerance, "unit": "m"},
                    "higher_is_better": True,
                }
            )
    if not metrics:
        raise ScenePackageError("ADAPTER_NO_METRICS eth3d_fused_point_cloud: evidence has no metrics")
    return metrics


def _mesh_metric(name: str, value: Any, family: str, unit: str | None = None, higher_is_better: bool | None = None) -> dict[str, Any]:
    item: dict[str, Any] = {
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


def _mesh_diagnostics(evidence: dict[str, Any], run_key: str, include_point_cloud: bool) -> list[dict[str, Any]]:
    runs = evidence.get("runs")
    if not isinstance(runs, dict) or run_key not in runs:
        raise ScenePackageError(f"ADAPTER_RUN_KEY_MISSING mesh_diagnostics: {run_key!r} not in evidence runs")
    run = runs[run_key]
    mesh = run.get("mesh")
    if not isinstance(mesh, dict):
        raise ScenePackageError(f"ADAPTER_MESH_BLOCK_MISSING mesh_diagnostics: runs.{run_key}.mesh")
    edges = mesh.get("edges", {})
    loops = mesh.get("boundary_loops", {})
    components = mesh.get("connected_components", {})
    triangle_area = mesh.get("triangle_area", {})
    largest_loop = max(loops.get("largest_edge_counts", [0]) or [0])

    metrics = [
        _mesh_metric("vertices", mesh["vertices"], "mesh_topology", "count"),
        _mesh_metric("triangles", mesh["triangles"], "mesh_topology", "count"),
        _mesh_metric("is_watertight", mesh["is_watertight"], "mesh_topology"),
        _mesh_metric("is_edge_manifold", mesh["is_edge_manifold"], "mesh_topology"),
        _mesh_metric("is_vertex_manifold", mesh["is_vertex_manifold"], "mesh_topology"),
        _mesh_metric("unique_edges", edges["unique_edges"], "mesh_topology", "count"),
        _mesh_metric("boundary_edges", edges["boundary_edges"], "mesh_topology", "count", False),
        _mesh_metric("nonmanifold_edges_gt2_faces", edges["nonmanifold_edges_gt2_faces"], "mesh_topology", "count", False),
        _mesh_metric("boundary_loops_count", loops["count"], "mesh_topology", "count", False),
        _mesh_metric("largest_boundary_loop_edges", largest_loop, "mesh_topology", "count", False),
        _mesh_metric("connected_components_count", components["count"], "mesh_topology", "count", False),
        _mesh_metric(
            "largest_component_triangle_share",
            components["largest_component_triangle_share"],
            "mesh_topology",
            "ratio",
        ),
        _mesh_metric(
            "components_ge_1pct_triangles",
            components["components_ge_1pct_triangles"],
            "mesh_topology",
            "count",
        ),
        _mesh_metric("total_area", mesh["total_area_m2"], "mesh_geometry", "m^2"),
        _mesh_metric("zero_area_fraction", triangle_area["zero_area_fraction"], "mesh_topology", "ratio", False),
    ]
    if include_point_cloud:
        point = run.get("point_cloud")
        if not isinstance(point, dict):
            raise ScenePackageError(f"ADAPTER_POINT_CLOUD_BLOCK_MISSING mesh_diagnostics: runs.{run_key}.point_cloud")
        metrics.append(
            _mesh_metric(
                "source_point_cloud_sor_outlier_fraction",
                point["sor_nb20_std2"]["outlier_fraction"],
                "other",
                "ratio",
                False,
            )
        )
        metrics.append(_mesh_metric("source_point_cloud_points", point["points"], "other", "count"))
    return metrics


ADAPTERS: dict[str, Callable[[dict[str, Any], dict[str, Any]], list[dict[str, Any]]]] = {}


def _adapt(adapter: str, evidence: dict[str, Any], options: dict[str, Any]) -> list[dict[str, Any]]:
    if adapter == "eth3d_fused_point_cloud":
        return _eth3d_fused_point_cloud(evidence)
    if adapter == "mesh_diagnostics":
        return _mesh_diagnostics(
            evidence,
            options["run_key"],
            bool(options.get("include_point_cloud_diagnostics", False)),
        )
    if adapter == "explicit":
        return [dict(metric) for metric in options["metrics"]]
    raise ScenePackageError(f"ADAPTER_UNKNOWN {adapter}")


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------


def load_spec(spec_path: Path) -> dict[str, Any]:
    spec = contracts.load_json(Path(spec_path))
    errors = contracts.validate_manifest(spec, SPEC_KIND)
    if not errors:
        errors = contracts.validate_scene_package_spec_semantics(spec)
    if errors:
        raise ScenePackageError(f"Invalid scene package spec {spec_path}: " + "; ".join(errors))
    return spec


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def build_scene_package(
    spec_path: Path,
    package_root: Path,
    *,
    source_roots: dict[str, str] | None = None,
    code_commit: str,
    link_mode: str = "copy",
    environ: dict[str, str] | None = None,
    resolver: DatasetResolver | None = None,
    license_purpose: str = "experiment",
) -> dict[str, Any]:
    spec = load_spec(spec_path)
    roots = resolve_source_roots(spec, source_roots, environ, resolver, license_purpose)
    package = Path(package_root).resolve()
    package.mkdir(parents=True, exist_ok=True)

    copied: list[dict[str, Any]] = []

    def copy_group(group: str) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for entry in spec.get(group, []):
            source = resolve_source_path(roots, entry["source"])
            uri = entry["package_uri"]
            destination = contracts.resolve_asset_uri(package, uri)
            if not source.is_file():
                if entry.get("required", True):
                    raise ScenePackageError(f"SOURCE_FILE_MISSING {group}: {source}")
                continue
            record = materialise(source, destination, link_mode=link_mode)
            record["uri"] = uri
            record["group"] = group
            records.append(record)
            copied.append(record)
        return records

    input_records = copy_group("inputs")
    log_records = copy_group("logs")
    copy_group("evidence")

    asset_manifests: list[dict[str, Any]] = []
    asset_refs: list[dict[str, str]] = []
    asset_sha_by_uri: dict[str, str] = {}
    asset_records: list[dict[str, Any]] = []
    for asset in spec["assets"]:
        source = resolve_source_path(roots, asset["source"])
        uri = asset["package_uri"]
        destination = contracts.resolve_asset_uri(package, uri)
        record = materialise(source, destination, link_mode=link_mode)
        record["uri"] = uri
        record["group"] = "assets"
        copied.append(record)
        asset_records.append(record)
        asset_sha_by_uri[uri] = record["sha256"]

        manifest: dict[str, Any] = {
            "schema_version": 1,
            "kind": "asset",
            "asset_id": asset["asset_id"],
            "representation_type": asset["representation_type"],
            "native_format": asset["native_format"],
            "uri": uri,
            "bytes": record["bytes"],
            "sha256": record["sha256"],
            "coordinate_system": spec["scene"]["coordinate_system"],
            "rights": spec["source"]["rights"],
            "provenance": {
                "source_dataset_id": spec["source"]["dataset_id"],
                "pipeline": asset["provenance"]["pipeline"],
                "tool": asset["provenance"]["tool"],
                "tool_version": asset["provenance"]["tool_version"],
            },
        }
        if asset.get("name"):
            manifest["name"] = asset["name"]
        if asset.get("media_type"):
            manifest["media_type"] = asset["media_type"]
        source_run_id = asset["provenance"].get("source_run_id") or spec["source"].get("source_run_id")
        if source_run_id:
            manifest["provenance"]["source_run_id"] = source_run_id
        commit = asset["provenance"].get("code_commit") or code_commit
        if commit:
            manifest["provenance"]["code_commit"] = commit
        if asset.get("is_derived"):
            derived = asset["derived_from"]
            if derived["source_uri"] not in asset_sha_by_uri:
                raise ScenePackageError(
                    f"SPEC_DERIVED_SOURCE_ORDER {asset['asset_id']}: derived_from.source_uri "
                    f"{derived['source_uri']!r} must be declared before the derived asset"
                )
            manifest["is_derived"] = True
            manifest["derived_from"] = {
                "source_uri": derived["source_uri"],
                "source_sha256": asset_sha_by_uri[derived["source_uri"]],
                "tool": derived["tool"],
                "tool_version": derived["tool_version"],
                "parameters": derived["parameters"],
            }
        if asset.get("notes"):
            manifest["notes"] = asset["notes"]

        manifest_uri = f"{uri}.asset.json"
        _write_json(contracts.resolve_asset_uri(package, manifest_uri), manifest)
        asset_manifests.append(manifest)
        asset_refs.append({"asset_id": asset["asset_id"], "manifest_uri": manifest_uri})

    report_uris: list[str] = []
    report_summaries: list[dict[str, Any]] = []
    for report in spec["quality_reports"]:
        options = report["metrics_from"]
        adapter = options["adapter"]
        evidence: dict[str, Any] = {}
        if options.get("evidence_uri"):
            evidence = contracts.load_json(contracts.resolve_asset_uri(package, options["evidence_uri"]))
        metrics = _adapt(adapter, evidence, options)
        report_manifest = {
            "schema_version": 1,
            "kind": "quality",
            "report_id": report["report_id"],
            "subject_asset_id": report["subject_asset_id"],
            "evaluated_representation": report["evaluated_representation"],
            "evaluation_method": report["evaluation_method"],
            "reference": report["reference"],
            "metrics": metrics,
            "known_limitations": report["known_limitations"],
            "automated_visual_review": report["automated_visual_review"],
            "human_acceptance": "PENDING",
        }
        if report.get("notes"):
            report_manifest["notes"] = report["notes"]
        _write_json(contracts.resolve_asset_uri(package, report["report_uri"]), report_manifest)
        report_uris.append(report["report_uri"])
        report_summaries.append(
            {
                "report_id": report["report_id"],
                "adapter": adapter,
                "evaluated_representation": report["evaluated_representation"],
                "metric_count": len(metrics),
            }
        )

    run_spec = spec["run"]
    config_hash = hashlib.sha256(
        json.dumps(run_spec["config"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    run_manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "run",
        "run_id": run_spec["run_id"],
        "pipeline_id": run_spec["pipeline_id"],
        "status": run_spec["status"],
        "started_at": run_spec["started_at"],
        "code_commit": code_commit,
        "tool": run_spec["tool"],
        "config_hash": config_hash,
        "inputs": [{"uri": r["uri"], "bytes": r["bytes"], "sha256": r["sha256"]} for r in input_records],
        "outputs": [{"uri": r["uri"], "bytes": r["bytes"], "sha256": r["sha256"]} for r in asset_records],
        "environment": run_spec.get("environment", {}),
        "logs": [r["uri"] for r in log_records],
    }
    if run_spec.get("ended_at"):
        run_manifest["ended_at"] = run_spec["ended_at"]
    if run_spec.get("notes"):
        run_manifest["notes"] = run_spec["notes"]
    run_manifest_uri = f"runs/{run_spec['run_id']}.run.json"
    _write_json(contracts.resolve_asset_uri(package, run_manifest_uri), run_manifest)

    scene_manifest = {
        "schema_version": 1,
        "kind": "scene",
        "scene_id": spec["scene"]["scene_id"],
        "name": spec["scene"]["name"],
        "coordinate_system": spec["scene"]["coordinate_system"],
        "conventions": spec["scene"]["conventions"],
        "assets": asset_refs,
        "quality_report_uris": report_uris,
        "source": {
            "dataset_id": spec["source"]["dataset_id"],
            "rights": spec["source"]["rights"],
        },
    }
    if spec["scene"].get("description"):
        scene_manifest["description"] = spec["scene"]["description"]
    if spec["source"].get("source_run_id"):
        scene_manifest["source"]["source_run_id"] = spec["source"]["source_run_id"]
    if spec["source"].get("notes"):
        scene_manifest["source"]["notes"] = spec["source"]["notes"]
    _write_json(package / "scene.json", scene_manifest)

    runtime_scene_summary = None
    runtime_scene_config = spec.get("runtime_scene")
    if runtime_scene_config:
        try:
            runtime_document = build_runtime_scene_document(
                package / "scene.json",
                scale_status=runtime_scene_config["scale_status"],
                scale_source=runtime_scene_config["scale_source"],
                created_at=runtime_scene_config.get("created_at"),
            )
            _write_json(package / "runtime-scene.json", runtime_document)
            runtime_scene_summary = {
                "uri": "runtime-scene.json",
                "scene_version": runtime_document["version"]["scene_version"],
                "object_count": len(runtime_document["objects"]),
                "scale_status": runtime_document["scale_status"],
            }
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            raise ScenePackageError(f"RUNTIME_SCENE_BUILD_FAILED {exc}") from exc

    validation = contracts.validate_scene_package(package)
    run_errors = contracts.validate_manifest(run_manifest, "run")
    return {
        "ok": validation["ok"] and not run_errors,
        "spec_id": spec["spec_id"],
        "package_root": str(package),
        "scene_id": scene_manifest["scene_id"],
        "source_roots": {name: str(path) for name, path in sorted(roots.items())},
        "link_mode": link_mode,
        "copied": copied,
        "assets": [
            {"asset_id": m["asset_id"], "uri": m["uri"], "bytes": m["bytes"], "sha256": m["sha256"]}
            for m in asset_manifests
        ],
        "quality_reports": report_summaries,
        "run_manifest_uri": run_manifest_uri,
        "runtime_scene": runtime_scene_summary,
        "package_validation": validation,
        "run_manifest_errors": run_errors,
    }
