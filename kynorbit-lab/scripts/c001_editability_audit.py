#!/usr/bin/env python3
"""C-001 editability audit (TR-008-B).

Stdlib-only audit that compares the committed C-001 pilot packages:

* GLB node names (parsed from the GLB header + JSON chunk) vs the
  ``object_id`` set in ``task_result.json`` (exact identity, no missing,
  extra or duplicate ids);
* object counts (C001-T01/T04: 13, C001-T05: 16) and per-object categories;
* Scene Manifest / Asset Manifest / ``task_result.json`` ID and hash
  consistency;
* C001-T04 edit metadata (only ``table`` targeted and changed).

Writes a deterministic evidence JSON (no timestamps or absolute paths).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SUITE_DIR = ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_DIR = SUITE_DIR / "pilot-runs"
DEFAULT_OUT = PILOT_DIR / "editability-audit.json"

TOOL_NAME = "kynorbit-c001-editability-audit"
TOOL_VERSION = "0.1.0"
GLB_MAGIC = b"glTF"
SOURCE_DATASET_ID = "C001-PROCEDURAL-TASK-SUITE"
TASK_IDS = ["C001-T01", "C001-T04", "C001-T05"]
EXPECTED_OBJECT_COUNTS = {"C001-T01": 13, "C001-T04": 13, "C001-T05": 16}
FLOAT_TOLERANCE = 1e-6


class AuditError(RuntimeError):
    pass


def parse_glb_json(path: Path) -> dict[str, Any]:
    """Parse a binary glTF 2.0 container and return its JSON chunk."""
    data = Path(path).read_bytes()
    if len(data) < 12:
        raise ValueError(f"GLB too short: {len(data)} bytes")
    magic, version, total_length = struct.unpack_from("<4sII", data, 0)
    if magic != GLB_MAGIC:
        raise ValueError(f"bad GLB magic: {magic!r}")
    if version != 2:
        raise ValueError(f"unsupported GLB version: {version}")
    if total_length != len(data):
        raise ValueError(f"GLB length mismatch: header={total_length} actual={len(data)}")
    offset = 12
    while offset + 8 <= len(data):
        chunk_length, chunk_type = struct.unpack_from("<I4s", data, offset)
        offset += 8
        if offset + chunk_length > len(data):
            raise ValueError("GLB chunk exceeds file length")
        chunk = data[offset : offset + chunk_length]
        offset += chunk_length
        if chunk_type == b"JSON":
            try:
                gltf = json.loads(chunk.decode("utf-8"))
            except Exception as exc:  # noqa: BLE001 - surface as ValueError
                raise ValueError(f"invalid GLB JSON chunk: {exc}") from exc
            if not isinstance(gltf, dict):
                raise ValueError("GLB JSON chunk is not an object")
            return gltf
    raise ValueError("GLB has no JSON chunk")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _sha256_text_file(path: Path) -> str:
    """SHA-256 of a text file with CRLF normalized to LF (Windows checkout may convert EOL)."""
    data = Path(path).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _rel(path: Path, base: Path) -> str:
    try:
        return Path(path).resolve().relative_to(Path(base).resolve()).as_posix()
    except ValueError:
        return Path(path).name


def _close(a: Any, b: Any) -> bool:
    if not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)) or len(a) != len(b):
        return False
    return all(isinstance(x, (int, float)) and isinstance(y, (int, float)) and abs(x - y) <= FLOAT_TOLERANCE for x, y in zip(a, b))


def _check(checks: list[dict[str, Any]], check_id: str, passed: bool, detail: str) -> None:
    checks.append({"check_id": check_id, "passed": bool(passed), "detail": detail})


def audit_task(suite_dir: Path, task_id: str) -> dict[str, Any]:
    """Audit one C-001 pilot package (GLB nodes vs task_result and manifests)."""
    suite_dir = Path(suite_dir)
    pilot_dir = suite_dir / "pilot-runs"
    package_dir = pilot_dir / task_id
    task_result_path = package_dir / "task_result.json"
    if not task_result_path.is_file():
        raise AuditError(f"missing task_result.json for {task_id}: {task_result_path}")
    task_result = _load_json(task_result_path)
    outputs = task_result.get("outputs", {})
    glb_path = package_dir / outputs["asset_glb"]
    scene_path = package_dir / outputs["scene_manifest"]
    asset_path = package_dir / outputs["asset_manifest"]
    quality_path = package_dir / outputs["quality_report"]
    run_report_path = package_dir / "run_report.json"

    gltf = parse_glb_json(glb_path)
    nodes = gltf.get("nodes", [])
    node_names = [node.get("name") if isinstance(node.get("name"), str) else "" for node in nodes]
    node_name_counts = Counter(node_names)
    duplicate_node_names = sorted(name for name, count in node_name_counts.items() if count > 1)
    nodes_by_name: dict[str, dict[str, Any]] = {}
    for node in nodes:
        name = node.get("name") if isinstance(node.get("name"), str) else ""
        nodes_by_name.setdefault(name, node)

    objects = task_result.get("objects", [])
    object_ids = [obj.get("object_id") for obj in objects]
    object_id_counts = Counter(object_ids)
    duplicate_object_ids = sorted(str(oid) for oid, count in object_id_counts.items() if count > 1)

    glb_name_set = set(node_names)
    task_id_set = set(object_ids)
    missing_in_glb = sorted(str(oid) for oid in task_id_set - glb_name_set)
    extra_in_glb = sorted(str(name) for name in glb_name_set - task_id_set)
    exact_set_match = (
        not missing_in_glb
        and not extra_in_glb
        and not duplicate_node_names
        and not duplicate_object_ids
        and len(node_names) == len(object_ids)
    )

    categories: Counter[str] = Counter()
    per_object: list[dict[str, Any]] = []
    category_mismatches: list[str] = []
    transform_mismatches: list[str] = []
    for obj in sorted(objects, key=lambda item: str(item.get("object_id", ""))):
        object_id = str(obj.get("object_id", ""))
        category = str(obj.get("category", ""))
        categories[category] += 1
        node = nodes_by_name.get(object_id)
        glb_category = None
        if node is not None:
            extras = node.get("extras")
            if isinstance(extras, dict):
                glb_category = extras.get("category")
        category_matches = node is not None and glb_category == category
        transform_matches = (
            node is not None
            and _close(node.get("translation"), obj.get("center"))
            and _close(node.get("scale"), obj.get("size"))
        )
        if not category_matches:
            category_mismatches.append(object_id)
        if not transform_matches:
            transform_mismatches.append(object_id)
        per_object.append(
            {
                "object_id": object_id,
                "category": category,
                "glb_present": node is not None,
                "glb_category": glb_category,
                "glb_mesh": node.get("mesh") if node is not None else None,
                "glb_translation": node.get("translation") if node is not None else None,
                "glb_scale": node.get("scale") if node is not None else None,
                "category_matches": category_matches,
                "transform_matches": transform_matches,
            }
        )

    glb_sha256 = _sha256_file(glb_path)
    glb_bytes = glb_path.stat().st_size
    scene = _load_json(scene_path)
    asset = _load_json(asset_path)
    quality = _load_json(quality_path) if quality_path.is_file() else {}
    run_report = _load_json(run_report_path) if run_report_path.is_file() else {}

    suffix = task_id.split("-", 1)[1].lower()
    version = str(task_result.get("task_version", ""))
    expected_scene_id = f"c001-{suffix}-{version}"
    expected_asset_id = f"{expected_scene_id}-geometry"
    expected_run_id = f"c001-{suffix}-{task_result.get('suite_version', '')}"
    scene_assets = scene.get("assets", [])
    scene_asset = scene_assets[0] if len(scene_assets) == 1 else {}
    manifest_checks: dict[str, bool] = {
        "scene_single_asset": len(scene_assets) == 1,
        "scene_id_expected": scene.get("scene_id") == expected_scene_id,
        "asset_id_expected": asset.get("asset_id") == expected_asset_id,
        "scene_asset_id_matches_asset_manifest": scene_asset.get("asset_id") == asset.get("asset_id"),
        "scene_manifest_uri_matches_task_result": scene_asset.get("manifest_uri") == outputs.get("asset_manifest"),
        "asset_uri_matches_task_result": asset.get("uri") == outputs.get("asset_glb"),
        "asset_sha256_matches_file": asset.get("sha256") == glb_sha256,
        "asset_sha256_matches_task_result": outputs.get("asset_glb_sha256") == glb_sha256,
        "asset_bytes_matches_file": asset.get("bytes") == glb_bytes,
        "asset_bytes_matches_task_result": outputs.get("asset_glb_bytes") == glb_bytes,
        "scene_sha256_matches_task_result": outputs.get("scene_manifest_sha256") == _sha256_text_file(scene_path),
        "quality_report_uri_matches_task_result": scene.get("quality_report_uris") == [outputs.get("quality_report")],
        "source_dataset_id_consistent": (
            scene.get("source", {}).get("dataset_id") == SOURCE_DATASET_ID
            and asset.get("provenance", {}).get("source_dataset_id") == SOURCE_DATASET_ID
        ),
        "source_run_id_consistent": (
            scene.get("source", {}).get("source_run_id") == expected_run_id
            and asset.get("provenance", {}).get("source_run_id") == expected_run_id
        ),
        "quality_subject_matches_asset_id": quality.get("subject_asset_id") == asset.get("asset_id"),
        "provenance_code_commit_consistent": (
            bool(run_report)
            and asset.get("provenance", {}).get("code_commit") == run_report.get("code_commit")
            and quality.get("evaluation_method", {}).get("commit") == run_report.get("code_commit")
        ),
    }
    manifest_errors = sorted(name for name, ok in manifest_checks.items() if not ok)
    manifests = {
        "scene_id": scene.get("scene_id"),
        "asset_id": asset.get("asset_id"),
        "checks": manifest_checks,
        "errors": manifest_errors,
        "consistent": not manifest_errors,
    }

    expected_count = EXPECTED_OBJECT_COUNTS.get(task_id)
    object_count = {
        "glb_nodes": len(node_names),
        "task_result_objects": len(object_ids),
        "expected": expected_count,
        "matches_expected": expected_count is not None and len(node_names) == expected_count and len(object_ids) == expected_count,
    }

    checks: list[dict[str, Any]] = []
    _check(
        checks,
        "object_count_matches_expected",
        object_count["matches_expected"],
        f"glb={len(node_names)} task_result={len(object_ids)} expected={expected_count}",
    )
    _check(
        checks,
        "glb_node_names_exact_match",
        exact_set_match,
        f"missing_in_glb={missing_in_glb} extra_in_glb={extra_in_glb} "
        f"duplicate_glb={duplicate_node_names} duplicate_task_result={duplicate_object_ids}",
    )
    _check(checks, "categories_match", not category_mismatches, f"mismatches={category_mismatches}")
    _check(checks, "transforms_match", not transform_mismatches, f"mismatches={transform_mismatches}")
    _check(checks, "manifests_consistent", not manifest_errors, f"errors={manifest_errors}")

    edit_check: dict[str, Any] | None = None
    if task_id == "C001-T04":
        edit = task_result.get("edit") or {}
        before = task_result.get("before_objects") or []
        before_by_id = {str(obj.get("object_id")): obj for obj in before}
        after_by_id = {str(obj.get("object_id")): obj for obj in objects}
        changed_ids = sorted(
            object_id
            for object_id in after_by_id
            if before_by_id.get(object_id) != after_by_id[object_id]
        )
        target = str(edit.get("object_id", ""))
        target_after = after_by_id.get(target, {})
        target_before = before_by_id.get(target, {})
        target_only_changed = changed_ids == [target] and target in after_by_id and target in before_by_id
        target_size_applied = _close(target_after.get("size"), edit.get("new_size")) and not _close(target_before.get("size"), edit.get("new_size"))
        target_color_applied = _close(target_after.get("color"), edit.get("new_color")) and not _close(target_before.get("color"), edit.get("new_color"))
        edit_check = {
            "target_object_id": target,
            "changed_object_ids": changed_ids,
            "only_target_changed": target_only_changed,
            "target_size_applied": target_size_applied,
            "target_color_applied": target_color_applied,
        }
        _check(checks, "edit_target_is_table", target == "table", f"target={target}")
        _check(checks, "edit_only_target_changed", target_only_changed, f"changed={changed_ids}")
        _check(checks, "edit_target_size_applied", target_size_applied, f"new_size={edit.get('new_size')}")
        _check(checks, "edit_target_color_applied", target_color_applied, f"new_color={edit.get('new_color')}")

    result: dict[str, Any] = {
        "task_id": task_id,
        "seed": task_result.get("seed"),
        "suite_version": task_result.get("suite_version"),
        "task_version": task_result.get("task_version"),
        "package_dir": _rel(package_dir, suite_dir),
        "glb": {
            "path": _rel(glb_path, suite_dir),
            "bytes": glb_bytes,
            "sha256": glb_sha256,
            "node_count": len(node_names),
            "node_names_sorted": sorted(node_names),
            "duplicate_node_names": duplicate_node_names,
            "material_count": len(gltf.get("materials", [])),
        },
        "task_result": {
            "path": _rel(task_result_path, suite_dir),
            "sha256": _sha256_text_file(task_result_path),
            "object_count": len(object_ids),
            "object_ids_sorted": sorted(str(oid) for oid in object_ids),
            "duplicate_object_ids": duplicate_object_ids,
        },
        "identity": {
            "exact_set_match": exact_set_match,
            "missing_in_glb": missing_in_glb,
            "extra_in_glb": extra_in_glb,
            "category_mismatches": category_mismatches,
            "transform_mismatches": transform_mismatches,
        },
        "object_count": object_count,
        "categories": {name: categories[name] for name in sorted(categories)},
        "per_object": per_object,
        "manifests": manifests,
        "edit_check": edit_check,
        "checks": checks,
        "passed": all(item["passed"] for item in checks),
    }
    return result


DEFAULT_TOOL_CODE_COMMIT = "7d79cfae48e87d7b0c159aff7b380b4555d6f22a"  # commit that added this audit script
PILOT_PACKAGE_CODE_COMMIT = "b5c1038cb189713726bc1b0e160a8d9dcb07d946"  # C-001 generator commit recorded in the pilot packages


def build_report(suite_dir: Path, code_commit: str = DEFAULT_TOOL_CODE_COMMIT) -> dict[str, Any]:
    """Audit all three pilot tasks and return the deterministic evidence report."""
    tasks = {}
    for task_id in TASK_IDS:
        tasks[task_id] = audit_task(suite_dir, task_id)
    passed_tasks = sum(1 for task in tasks.values() if task["passed"])
    return {
        "schema_version": 1,
        "kind": "c001_editability_audit",
        "project_id": "KYN-LAB",
        "experiment_id": "C-001",
        "task_ids": ["TR-008", "BM-010"],
        "tool": {
            "name": TOOL_NAME,
            "version": TOOL_VERSION,
            "code_commit": code_commit,
            "pilot_package_code_commit": PILOT_PACKAGE_CODE_COMMIT,
        },
        "method": (
            "Stdlib-only audit of the committed C-001 pilot packages: parse the GLB JSON chunk and compare GLB node names "
            "with task_result.json object_id values (exact identity, no missing/extra/duplicate), verify per-object category "
            "and translation/scale against task_result, verify Scene/Asset/Quality manifest ids, hashes and provenance, and "
            "for C001-T04 verify that only the target object `table` was edited with the declared new size/color."
        ),
        "tasks": tasks,
        "summary": {
            "tasks_checked": len(tasks),
            "tasks_passed": passed_tasks,
            "object_counts": {task_id: task["object_count"]["glb_nodes"] for task_id, task in tasks.items()},
            "all_passed": passed_tasks == len(tasks),
        },
        "all_passed": passed_tasks == len(tasks),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--suite-dir", type=Path, default=SUITE_DIR)
    parser.add_argument("--out", type=Path, default=None, help="Output JSON path (default: <suite>/pilot-runs/editability-audit.json)")
    parser.add_argument("--code-commit", default=DEFAULT_TOOL_CODE_COMMIT)
    args = parser.parse_args(argv)
    suite_dir = args.suite_dir.expanduser().resolve()
    out_path = (args.out or (suite_dir / "pilot-runs" / "editability-audit.json")).expanduser().resolve()
    report = build_report(suite_dir, args.code_commit)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary = {
        "all_passed": report["all_passed"],
        "summary": report["summary"],
        "output": _rel(out_path, suite_dir),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
