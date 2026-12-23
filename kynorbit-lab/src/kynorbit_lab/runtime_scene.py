"""Production semantic validation for Kynorbit Runtime Scene Documents.

The JSON Schema remains the single structural contract. This module adds
cross-field, graph, timestamp, transform and source-manifest semantics.
"""
from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from . import contracts

SCENE_VERSION_RE = re.compile(r"^v([0-9]+)$")
TIMESTAMP_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})$"
)
QUATERNION_UNIT_TOLERANCE = 1e-6


def _is_finite_number(value: Any) -> bool:
    """Return whether a JSON numeric value is finite and safely representable as a float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


@dataclass(frozen=True)
class RuntimeSceneIssue:
    """Stable validation diagnostic with a machine code and JSON path."""

    code: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def _schema_issues(document: Any, schema_dir: Any) -> list[RuntimeSceneIssue]:
    errors = contracts.validate_manifest(document, "runtime_scene", schema_dir)
    issues: list[RuntimeSceneIssue] = []
    for error in errors:
        match = re.match(r"^([A-Z0-9_]+) ([^:]+): (.*)$", error)
        if match:
            issues.append(RuntimeSceneIssue(match.group(1), match.group(2), match.group(3)))
        else:
            issues.append(RuntimeSceneIssue("SCHEMA_INVALID", "$", error))
    return issues


def _semantic_issues(document: Any, source_scene_manifest: dict[str, Any] | None) -> list[RuntimeSceneIssue]:
    if not isinstance(document, dict):
        return []
    issues: list[RuntimeSceneIssue] = []

    def add(code: str, path: str, message: str) -> None:
        issues.append(RuntimeSceneIssue(code, path, message))

    source = document.get("source")
    if isinstance(source, dict):
        source_scene_id = source.get("source_scene_id")
        if source_scene_id and source_scene_id != document.get("scene_id"):
            add("RT_SOURCE_SCENE_ID_MISMATCH", "$.source.source_scene_id", "source scene ID must match scene_id")

    coordinate = document.get("coordinate_system")
    status = document.get("scale_status")
    if isinstance(coordinate, dict):
        unit = coordinate.get("unit")
        expected_unit = {
            "METRIC_VERIFIED": "m",
            "ARBITRARY": "arbitrary",
            "UNKNOWN": "unknown",
        }.get(status) if isinstance(status, str) else None
        if expected_unit is not None and unit != expected_unit:
            add(
                "RT_SCALE_STATUS_UNIT_CONFLICT",
                "$.coordinate_system.unit",
                f"scale_status {status!r} requires unit {expected_unit!r}, got {unit!r}",
            )
        if coordinate.get("up_axis") != "+Y":
            add("RT_COORDINATE_FRAME_INVALID", "$.coordinate_system.up_axis", "Runtime Scene coordinates must be +Y-up")

    version = document.get("version")
    if isinstance(version, dict):
        scene_version = version.get("scene_version")
        parent_version = version.get("parent_scene_version")
        for field, value in (("scene_version", scene_version), ("parent_scene_version", parent_version)):
            if isinstance(value, str):
                match = SCENE_VERSION_RE.fullmatch(value)
                if match and not match.group(1).lstrip("0"):
                    add("RT_SCENE_VERSION_ZERO", f"$.version.{field}", "scene versions start at v0001")
        if scene_version is not None and parent_version == scene_version:
            add("RT_VERSION_SELF_PARENT", "$.version.parent_scene_version", "a scene version cannot parent itself")
        created_at = version.get("created_at")
        if isinstance(created_at, str):
            if not TIMESTAMP_RE.fullmatch(created_at):
                add("RT_TIMESTAMP_INVALID", "$.version.created_at", "timestamp must be an ISO 8601 date-time with timezone")
            else:
                try:
                    clock_match = re.search(r"T(\d{2}):(\d{2}):(\d{2})", created_at)
                    if clock_match:
                        hour, minute, second = (int(part) for part in clock_match.groups())
                        if hour > 23 or minute > 59 or second > 59:
                            raise ValueError("clock time must be within 00:00:00 and 23:59:59")
                    offset_match = re.search(r"([+-])(\d{2}):(\d{2})$", created_at)
                    if offset_match:
                        offset_hour = int(offset_match.group(2))
                        offset_minute = int(offset_match.group(3))
                        if offset_minute > 59 or offset_hour > 14 or (offset_hour == 14 and offset_minute != 0):
                            raise ValueError("timezone offset must be within ±14:00")
                    parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                    offset = parsed.utcoffset()
                    if offset is None:
                        raise ValueError("timezone is required")
                except ValueError as exc:
                    add("RT_TIMESTAMP_INVALID", "$.version.created_at", str(exc))

    objects = document.get("objects")
    if not isinstance(objects, list):
        return issues

    ids: dict[str, int] = {}
    for index, obj in enumerate(objects):
        if not isinstance(obj, dict):
            continue
        path = f"$.objects[{index}]"
        object_id = obj.get("object_id")
        if isinstance(object_id, str):
            if object_id in ids:
                add("RT_OBJECT_ID_DUPLICATE", f"{path}.object_id", f"duplicates $.objects[{ids[object_id]}]")
            else:
                ids[object_id] = index

        components = obj.get("components", [])
        if isinstance(components, list):
            component_types = [item.get("component_type") for item in components if isinstance(item, dict) and isinstance(item.get("component_type"), str)]
            if len(component_types) != len(set(component_types)):
                add("RT_COMPONENT_DUPLICATE_TYPE", f"{path}.components", "component_type must be unique per object")

        transform = obj.get("local_transform")
        if isinstance(transform, dict):
            for field in ("translation", "rotation", "scale"):
                values = transform.get(field, [])
                if isinstance(values, list):
                    for item_index, value in enumerate(values):
                        if not _is_finite_number(value):
                            add(
                                "RT_TRANSFORM_NON_FINITE",
                                f"{path}.local_transform.{field}[{item_index}]",
                                "transform values must be finite JSON numbers",
                            )
            rotation = transform.get("rotation", [])
            if (
                isinstance(rotation, list)
                and len(rotation) == 4
                and all(_is_finite_number(v) for v in rotation)
            ):
                norm = math.hypot(*(float(v) for v in rotation))
                if norm == 0.0 or abs(norm - 1.0) > QUATERNION_UNIT_TOLERANCE:
                    add(
                        "RT_QUATERNION_NOT_UNIT",
                        f"{path}.local_transform.rotation",
                        f"quaternion norm must be 1 ± {QUATERNION_UNIT_TOLERANCE}; got {norm:.9g}",
                    )
            scale = transform.get("scale", [])
            if isinstance(scale, list):
                for item_index, value in enumerate(scale):
                    if _is_finite_number(value) and value <= 0:
                        add("RT_SCALE_NON_POSITIVE", f"{path}.local_transform.scale[{item_index}]", "scale must be greater than zero")

        if source_scene_manifest is not None:
            asset_ref = obj.get("asset_ref")
            if isinstance(asset_ref, dict):
                asset_id = asset_ref.get("asset_id")
                assets = source_scene_manifest.get("assets", []) if isinstance(source_scene_manifest, dict) else []
                registry: dict[str, dict[str, Any]] = {}
                duplicate_asset_ids: set[str] = set()
                if isinstance(assets, list):
                    for item in assets:
                        if not isinstance(item, dict) or not isinstance(item.get("asset_id"), str):
                            continue
                        source_asset_id = item["asset_id"]
                        if source_asset_id in registry:
                            duplicate_asset_ids.add(source_asset_id)
                        registry[source_asset_id] = item
                for duplicate_id in sorted(duplicate_asset_ids):
                    add("RT_SOURCE_ASSET_ID_DUPLICATE", "$.source_manifest.assets", f"source Scene Manifest contains duplicate asset_id {duplicate_id!r}")
                if not isinstance(asset_id, str) or asset_id not in registry:
                    add("RT_ASSET_REF_UNKNOWN", f"{path}.asset_ref.asset_id", f"asset {asset_id!r} is absent from source Scene Manifest")
                elif registry[asset_id].get("manifest_uri") != asset_ref.get("manifest_uri"):
                    add("RT_ASSET_REF_MANIFEST_MISMATCH", f"{path}.asset_ref.manifest_uri", "manifest URI differs from source Scene Manifest")

    for index, obj in enumerate(objects):
        if not isinstance(obj, dict):
            continue
        object_id = obj.get("object_id")
        parent_id = obj.get("parent_object_id")
        if parent_id is None:
            continue
        if parent_id == object_id:
            add("RT_PARENT_SELF", f"$.objects[{index}].parent_object_id", "an object cannot parent itself")
        elif not isinstance(parent_id, str) or parent_id not in ids:
            add("RT_PARENT_DANGLING", f"$.objects[{index}].parent_object_id", f"parent {parent_id!r} does not exist")

    # Iterative traversal avoids Python recursion limits for deep imported scenes.
    state: dict[str, int] = {}
    cycle_reported = False
    for start_id in ids:
        if state.get(start_id) == 2 or cycle_reported:
            continue
        trail: list[str] = []
        current_id = start_id
        while current_id in ids:
            current_state = state.get(current_id, 0)
            if current_state == 1:
                add(
                    "RT_GRAPH_CYCLE",
                    f"$.objects[{ids[current_id]}].parent_object_id",
                    "parent graph contains a cycle",
                )
                cycle_reported = True
                break
            if current_state == 2:
                break
            state[current_id] = 1
            trail.append(current_id)
            parent_id = objects[ids[current_id]].get("parent_object_id")
            if not isinstance(parent_id, str) or parent_id == current_id:
                break
            current_id = parent_id
        for visited_id in trail:
            state[visited_id] = 2
    return issues


def validate_runtime_scene_document(
    document: Any,
    source_scene_manifest: dict[str, Any] | None = None,
    schema_dir: Any = contracts.SCHEMA_DIR,
) -> list[RuntimeSceneIssue]:
    """Return structural and semantic issues; an empty list means the document is valid."""
    return _schema_issues(document, schema_dir) + _semantic_issues(document, source_scene_manifest)


def migrate_runtime_scene_document(document: Any, from_schema_version: int, to_schema_version: int) -> Any:
    """Migration extension point. No historical migrations are implemented in RT-004."""
    if (
        type(from_schema_version) is not int
        or type(to_schema_version) is not int
        or from_schema_version != to_schema_version
        or to_schema_version != 1
    ):
        raise contracts.ContractError(
            "RT_MIGRATION_UNSUPPORTED",
            f"no migration from Runtime Scene schema {from_schema_version} to {to_schema_version}",
        )
    if not isinstance(document, dict) or type(document.get("schema_version")) is not int or document.get("schema_version") != 1:
        raise contracts.ContractError("RT_MIGRATION_SOURCE_INVALID", "document does not match declared schema version 1")
    return document
