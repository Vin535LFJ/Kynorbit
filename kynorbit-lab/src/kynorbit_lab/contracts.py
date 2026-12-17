"""Minimal DP0 manifest contracts: schema validation, safe URI resolution, hashes and coordinate conventions.

This module intentionally uses only the Python standard library so it can run in
CI without extra dependencies. It implements the JSON Schema subset used by the
four v1 manifest schemas in ``schemas/``.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

SCHEMA_DIR = Path(__file__).resolve().parents[3] / "schemas"
SCHEMA_FILES = {
    "scene": "scene-manifest.schema.json",
    "asset": "asset-manifest.schema.json",
    "run": "run-manifest.schema.json",
    "quality": "quality-report.schema.json",
}
URI_PATTERN = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9._-]*(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*$")
SCHEME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
HEX64_PATTERN = re.compile(r"^[0-9a-f]{64}$")
VALID_CENTER_CONVENTIONS = {"integer", "half_integer"}
LENGTH_TO_METERS = {"m": 1.0, "cm": 0.01, "mm": 0.001}


class ContractError(ValueError):
    """Error with a stable machine-readable code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


# ---------------------------------------------------------------------------
# JSON loading and minimal JSON Schema Draft 2020-12 subset validation
# ---------------------------------------------------------------------------


def load_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_schema(kind: str, schema_dir: Path = SCHEMA_DIR) -> dict[str, Any]:
    if kind not in SCHEMA_FILES:
        raise ValueError(f"unknown manifest kind: {kind}")
    return load_json(Path(schema_dir) / SCHEMA_FILES[kind])


def _resolve_ref(ref: str, root_schema: dict[str, Any]) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"only local $ref is supported: {ref}")
    node: Any = root_schema
    for raw_part in ref[2:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        node = node[part]
    if not isinstance(node, dict):
        raise ValueError(f"$ref does not resolve to a schema object: {ref}")
    return node


def _json_type_matches(instance: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(instance, dict)
    if expected == "array":
        return isinstance(instance, list)
    if expected == "string":
        return isinstance(instance, str)
    if expected == "boolean":
        return isinstance(instance, bool)
    if expected == "null":
        return instance is None
    if expected == "integer":
        return isinstance(instance, int) and not isinstance(instance, bool)
    if expected == "number":
        return isinstance(instance, (int, float)) and not isinstance(instance, bool) and math.isfinite(instance)
    return False


def validate_schema(instance: Any, schema: dict[str, Any], *, root_schema: dict[str, Any] | None = None, path: str = "$") -> list[str]:
    """Validate ``instance`` against the subset of JSON Schema used by Kynorbit v1 schemas."""
    root = root_schema or schema
    errors: list[str] = []

    if "$ref" in schema:
        return validate_schema(instance, _resolve_ref(schema["$ref"], root), root_schema=root, path=path)

    if "type" in schema:
        expected = schema["type"]
        expected_types = expected if isinstance(expected, list) else [expected]
        if not any(_json_type_matches(instance, item) for item in expected_types):
            errors.append(f"SCHEMA_TYPE {path}: expected {'/'.join(expected_types)}")
            return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"SCHEMA_CONST {path}: expected {schema['const']!r}")

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"SCHEMA_ENUM {path}: value {instance!r} is not in {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"SCHEMA_MIN_LENGTH {path}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"SCHEMA_MAX_LENGTH {path}: longer than {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"SCHEMA_PATTERN {path}: does not match {schema['pattern']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"SCHEMA_MINIMUM {path}: below {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"SCHEMA_MAXIMUM {path}: above {schema['maximum']}")

    if isinstance(instance, dict):
        for required_key in schema.get("required", []):
            if required_key not in instance:
                errors.append(f"SCHEMA_REQUIRED {path}: missing required field {required_key!r}")
        properties = schema.get("properties", {})
        for key, subschema in properties.items():
            if key in instance:
                errors.extend(validate_schema(instance[key], subschema, root_schema=root, path=f"{path}.{key}"))
        additional = schema.get("additionalProperties", True)
        for key in instance:
            if key in properties:
                continue
            if additional is False:
                errors.append(f"SCHEMA_ADDITIONAL_PROPERTY {path}: unexpected field {key!r}")
            elif isinstance(additional, dict):
                errors.extend(validate_schema(instance[key], additional, root_schema=root, path=f"{path}.{key}"))

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"SCHEMA_MIN_ITEMS {path}: fewer than {schema['minItems']} items")
        if "items" in schema:
            for index, item in enumerate(instance):
                errors.extend(validate_schema(item, schema["items"], root_schema=root, path=f"{path}[{index}]"))

    for subschema in schema.get("allOf", []):
        errors.extend(validate_schema(instance, subschema, root_schema=root, path=path))

    if "anyOf" in schema:
        if not any(not validate_schema(instance, sub, root_schema=root, path=path) for sub in schema["anyOf"]):
            errors.append(f"SCHEMA_ANY_OF {path}: no alternative matched")

    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if not validate_schema(instance, sub, root_schema=root, path=path))
        if matches != 1:
            errors.append(f"SCHEMA_ONE_OF {path}: expected exactly one match, got {matches}")

    if "if" in schema:
        condition_matches = not validate_schema(instance, schema["if"], root_schema=root, path=path)
        if condition_matches and "then" in schema:
            errors.extend(validate_schema(instance, schema["then"], root_schema=root, path=path))
        if not condition_matches and "else" in schema:
            errors.extend(validate_schema(instance, schema["else"], root_schema=root, path=path))

    return errors


def validate_manifest(manifest: Any, kind: str, schema_dir: Path = SCHEMA_DIR) -> list[str]:
    schema = load_schema(kind, schema_dir)
    errors = validate_schema(manifest, schema)
    if not errors and manifest.get("kind") != kind:
        errors.append(f"SCHEMA_KIND_MISMATCH $: expected kind={kind!r}")
    return errors


# ---------------------------------------------------------------------------
# Relative URI resolution and artifact verification
# ---------------------------------------------------------------------------


def validate_relative_uri(uri: Any) -> str:
    if not isinstance(uri, str) or not uri:
        raise ContractError("URI_INVALID", "URI must be a non-empty string")
    if "\\" in uri:
        raise ContractError("URI_INVALID", f"backslashes are not allowed: {uri!r}")
    if uri.startswith("/") or SCHEME_PATTERN.match(uri):
        raise ContractError("URI_ABSOLUTE", f"absolute or scheme URI is not allowed: {uri!r}")
    if "%" in uri:
        raise ContractError("URI_ENCODED", f"percent-encoded URI is not allowed in v1: {uri!r}")
    parts = uri.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ContractError("URI_TRAVERSAL", f"empty or dot path segment is not allowed: {uri!r}")
    if not URI_PATTERN.match(uri):
        raise ContractError("URI_INVALID", f"URI does not match conservative relative-URI grammar: {uri!r}")
    return uri


def resolve_asset_uri(root: Path, relative_uri: str) -> Path:
    """Resolve a relative URI under ``root`` and reject traversal or symlink escape."""
    validate_relative_uri(relative_uri)
    root_resolved = Path(root).resolve()
    candidate = (root_resolved / relative_uri).resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError as exc:
        raise ContractError("URI_OUTSIDE_ROOT", f"URI escapes package root: {relative_uri!r}") from exc
    return candidate


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_artifact(root: Path, ref: dict[str, Any]) -> list[str]:
    """Verify that ``ref['uri']`` stays under root and matches bytes + SHA-256."""
    errors: list[str] = []
    try:
        path = resolve_asset_uri(root, ref.get("uri"))
    except ContractError as exc:
        return [f"{exc.code} $: {exc.message}"]
    if not path.exists():
        return [f"ASSET_FILE_MISSING {ref.get('uri')}: file not found under package root"]
    if not path.is_file():
        return [f"ASSET_NOT_FILE {ref.get('uri')}: path is not a regular file"]
    actual_bytes = path.stat().st_size
    if actual_bytes != ref.get("bytes"):
        errors.append(f"ASSET_SIZE_MISMATCH {ref.get('uri')}: expected {ref.get('bytes')} bytes, got {actual_bytes}")
    expected_sha = ref.get("sha256")
    if not isinstance(expected_sha, str) or not HEX64_PATTERN.match(expected_sha):
        errors.append(f"ASSET_SHA256_INVALID {ref.get('uri')}: invalid sha256 field")
    else:
        actual_sha = sha256_file(path)
        if actual_sha != expected_sha:
            errors.append(f"ASSET_HASH_MISMATCH {ref.get('uri')}: expected {expected_sha}, got {actual_sha}")
    return errors


# ---------------------------------------------------------------------------
# Quality-report semantic binding
# ---------------------------------------------------------------------------


def validate_quality_report_binding(report: dict[str, Any]) -> list[str]:
    """Enforce representation/metric-family separation beyond JSON Schema conditionals."""
    errors: list[str] = []
    evaluated = report.get("evaluated_representation")
    for index, metric in enumerate(report.get("metrics", [])):
        path = f"$.metrics[{index}]"
        if metric.get("representation_type") != evaluated:
            errors.append(
                f"QUALITY_REPRESENTATION_MISMATCH {path}: metric representation_type "
                f"{metric.get('representation_type')!r} != evaluated_representation {evaluated!r}"
            )
        if evaluated == "mesh" and metric.get("metric_family") == "point_cloud_geometry":
            errors.append(
                f"QUALITY_POINTCLOUD_METRIC_ON_MESH {path}: point-cloud geometry metrics "
                "must not be attached to a mesh quality report"
            )
        if evaluated == "point_cloud" and metric.get("metric_family") in {"mesh_topology", "mesh_geometry"}:
            errors.append(
                f"QUALITY_MESH_METRIC_ON_POINTCLOUD {path}: mesh diagnostics must not be attached "
                "to a point-cloud quality report"
            )
    return errors


# ---------------------------------------------------------------------------
# Scene package validation
# ---------------------------------------------------------------------------


def validate_scene_package(
    package_root: Path,
    *,
    scene_filename: str = "scene.json",
    schema_dir: Path = SCHEMA_DIR,
) -> dict[str, Any]:
    """Validate scene manifest, referenced asset manifests, binaries and quality report."""
    root = Path(package_root).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    summary: dict[str, Any] = {"package_root": str(root), "assets": [], "quality_reports": []}

    scene_path = root / scene_filename
    if not scene_path.is_file():
        return {"ok": False, "errors": [f"SCENE_MANIFEST_MISSING {scene_filename}"], "warnings": [], **summary}
    try:
        scene = load_json(scene_path)
    except Exception as exc:  # pragma: no cover - defensive
        return {"ok": False, "errors": [f"SCENE_MANIFEST_INVALID_JSON {exc}"], "warnings": [], **summary}
    errors.extend(validate_manifest(scene, "scene", schema_dir))
    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings, **summary}

    asset_ids: dict[str, dict[str, Any]] = {}
    for index, ref in enumerate(scene["assets"]):
        try:
            manifest_path = resolve_asset_uri(root, ref["manifest_uri"])
        except ContractError as exc:
            errors.append(f"{exc.code} $.assets[{index}]: {exc.message}")
            continue
        if not manifest_path.is_file():
            errors.append(f"ASSET_MANIFEST_MISSING {ref['manifest_uri']}")
            continue
        try:
            asset = load_json(manifest_path)
        except Exception as exc:
            errors.append(f"ASSET_MANIFEST_INVALID_JSON {ref['manifest_uri']}: {exc}")
            continue
        manifest_errors = validate_manifest(asset, "asset", schema_dir)
        if manifest_errors:
            errors.extend(f"{item} [{ref['manifest_uri']}]" for item in manifest_errors)
            continue
        if asset["asset_id"] != ref["asset_id"]:
            errors.append(
                f"ASSET_ID_MISMATCH {ref['manifest_uri']}: scene expects {ref['asset_id']!r}, "
                f"manifest has {asset['asset_id']!r}"
            )
        if asset["asset_id"] in asset_ids:
            errors.append(f"ASSET_ID_DUPLICATE {asset['asset_id']}")
        if asset["coordinate_system"] != scene["coordinate_system"]:
            errors.append(f"COORDINATE_SYSTEM_MISMATCH {asset['asset_id']}: asset frame/unit differs from scene")
        artifact_errors = verify_artifact(root, {"uri": asset["uri"], "bytes": asset["bytes"], "sha256": asset["sha256"]})
        errors.extend(f"{item} [asset {asset['asset_id']}]" for item in artifact_errors)
        if asset.get("is_derived"):
            derived = asset.get("derived_from", {})
            try:
                source_path = resolve_asset_uri(root, derived.get("source_uri"))
            except ContractError as exc:
                errors.append(f"{exc.code} [asset {asset['asset_id']} derived_from]: {exc.message}")
            else:
                if not source_path.is_file():
                    errors.append(f"DERIVED_SOURCE_MISSING {derived.get('source_uri')} [asset {asset['asset_id']}]")
                elif sha256_file(source_path) != derived.get("source_sha256"):
                    errors.append(f"DERIVED_SOURCE_HASH_MISMATCH {derived.get('source_uri')} [asset {asset['asset_id']}]")
        asset_ids[asset["asset_id"]] = asset
        summary["assets"].append(
            {
                "asset_id": asset["asset_id"],
                "representation_type": asset["representation_type"],
                "native_format": asset["native_format"],
                "uri": asset["uri"],
                "bytes": asset["bytes"],
            }
        )

    for report_index, report_uri in enumerate(scene["quality_report_uris"]):
        try:
            report_path = resolve_asset_uri(root, report_uri)
        except ContractError as exc:
            errors.append(f"{exc.code} $.quality_report_uris[{report_index}]: {exc.message}")
            continue
        if not report_path.is_file():
            errors.append(f"QUALITY_REPORT_MISSING {report_uri}")
            continue
        try:
            report = load_json(report_path)
        except Exception as exc:
            errors.append(f"QUALITY_REPORT_INVALID_JSON {report_uri}: {exc}")
            continue
        report_errors = validate_manifest(report, "quality", schema_dir)
        errors.extend(f"{item} [{report_uri}]" for item in report_errors)
        if not report_errors:
            errors.extend(f"{item} [{report_uri}]" for item in validate_quality_report_binding(report))
            if report["subject_asset_id"] not in asset_ids:
                errors.append(f"QUALITY_SUBJECT_UNKNOWN {report['subject_asset_id']} [{report_uri}]")
            else:
                subject = asset_ids[report["subject_asset_id"]]
                if subject["representation_type"] != report["evaluated_representation"]:
                    errors.append(
                        f"QUALITY_SUBJECT_REPRESENTATION_MISMATCH {report['subject_asset_id']}: "
                        f"asset is {subject['representation_type']!r}, report evaluates "
                        f"{report['evaluated_representation']!r}"
                    )
            summary["quality_reports"].append(
                {
                    "report_id": report["report_id"],
                    "subject_asset_id": report["subject_asset_id"],
                    "evaluated_representation": report["evaluated_representation"],
                    "metric_count": len(report["metrics"]),
                }
            )

    return {"ok": not errors, "errors": errors, "warnings": warnings, **summary}


# ---------------------------------------------------------------------------
# Coordinate, unit, camera pose and pixel-center golden helpers
# ---------------------------------------------------------------------------


def _normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        raise ValueError("zero-length vector")
    return [value / norm for value in vector]


def quaternion_to_matrix(quaternion: list[float], order: str = "wxyz") -> list[list[float]]:
    """Return a 3x3 rotation matrix for a unit quaternion in wxyz or xyzw order."""
    if len(quaternion) != 4:
        raise ValueError("quaternion must have four components")
    if order == "wxyz":
        w, x, y, z = _normalize(quaternion)
    elif order == "xyzw":
        x, y, z, w = _normalize(quaternion)
    else:
        raise ValueError(f"unsupported quaternion order: {order}")
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def rigid_matrix(quaternion: list[float], translation: list[float], quaternion_order: str = "wxyz") -> list[list[float]]:
    rotation = quaternion_to_matrix(quaternion, quaternion_order)
    if len(translation) != 3:
        raise ValueError("translation must have three components")
    return [
        [rotation[0][0], rotation[0][1], rotation[0][2], float(translation[0])],
        [rotation[1][0], rotation[1][1], rotation[1][2], float(translation[1])],
        [rotation[2][0], rotation[2][1], rotation[2][2], float(translation[2])],
        [0.0, 0.0, 0.0, 1.0],
    ]


def invert_rigid(matrix: list[list[float]]) -> list[list[float]]:
    """Invert a rigid 4x4 homogeneous transform (row-major nested matrix)."""
    rotation = [[matrix[row][col] for col in range(3)] for row in range(3)]
    translation = [matrix[row][3] for row in range(3)]
    transposed = [[rotation[col][row] for col in range(3)] for row in range(3)]
    inverse_translation = [-sum(transposed[row][col] * translation[col] for col in range(3)) for row in range(3)]
    return [
        [transposed[0][0], transposed[0][1], transposed[0][2], inverse_translation[0]],
        [transposed[1][0], transposed[1][1], transposed[1][2], inverse_translation[1]],
        [transposed[2][0], transposed[2][1], transposed[2][2], inverse_translation[2]],
        [0.0, 0.0, 0.0, 1.0],
    ]


def transform_point(matrix: list[list[float]], point: list[float]) -> list[float]:
    if len(point) != 3:
        raise ValueError("point must have three components")
    return [
        matrix[row][0] * point[0] + matrix[row][1] * point[1] + matrix[row][2] * point[2] + matrix[row][3]
        for row in range(3)
    ]


def convert_pose_direction(matrix: list[list[float]], from_direction: str, to_direction: str) -> list[list[float]]:
    if from_direction not in {"T_wc", "T_cw"} or to_direction not in {"T_wc", "T_cw"}:
        raise ValueError("pose direction must be T_wc or T_cw")
    if from_direction == to_direction:
        return [row[:] for row in matrix]
    return invert_rigid(matrix)


def flatten_matrix(matrix: list[list[float]], layout: str = "row_major") -> list[float]:
    if layout == "row_major":
        return [float(matrix[row][col]) for row in range(4) for col in range(4)]
    if layout == "column_major":
        return [float(matrix[row][col]) for col in range(4) for row in range(4)]
    raise ValueError(f"unsupported matrix layout: {layout}")


def unflatten_matrix(values: list[float], layout: str = "row_major") -> list[list[float]]:
    if len(values) != 16:
        raise ValueError("matrix must have 16 values")
    if layout == "row_major":
        return [[float(values[row * 4 + col]) for col in range(4)] for row in range(4)]
    if layout == "column_major":
        return [[float(values[col * 4 + row]) for col in range(4)] for row in range(4)]
    raise ValueError(f"unsupported matrix layout: {layout}")


def convert_matrix_layout(values: list[float], from_layout: str, to_layout: str) -> list[float]:
    return flatten_matrix(unflatten_matrix(values, from_layout), to_layout)


def convert_length(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit == to_unit:
        if from_unit not in LENGTH_TO_METERS and from_unit != "arbitrary":
            raise ValueError(f"unsupported unit: {from_unit}")
        return float(value)
    if from_unit == "arbitrary" or to_unit == "arbitrary":
        raise ValueError("cannot convert between arbitrary scene units and metric units")
    if from_unit not in LENGTH_TO_METERS or to_unit not in LENGTH_TO_METERS:
        raise ValueError(f"unsupported unit conversion: {from_unit} -> {to_unit}")
    return float(value) * LENGTH_TO_METERS[from_unit] / LENGTH_TO_METERS[to_unit]


def convert_principal_point(cx: float, cy: float, from_center: str, to_center: str) -> tuple[float, float]:
    if from_center not in VALID_CENTER_CONVENTIONS or to_center not in VALID_CENTER_CONVENTIONS:
        raise ValueError("pixel center convention must be integer or half_integer")
    if from_center == to_center:
        return float(cx), float(cy)
    offset = 0.5 if from_center == "integer" else -0.5
    return float(cx) + offset, float(cy) + offset


def project_pinhole(
    point_camera: list[float],
    fx: float,
    fy: float,
    cx: float,
    cy: float,
    *,
    principal_point_center: str = "integer",
    target_pixel_center: str = "integer",
) -> tuple[float, float]:
    if len(point_camera) != 3:
        raise ValueError("camera-space point must have three components")
    x, y, z = point_camera
    if z == 0:
        raise ValueError("cannot project a point with z=0")
    cx_out, cy_out = convert_principal_point(cx, cy, principal_point_center, target_pixel_center)
    return fx * (x / z) + cx_out, fy * (y / z) + cy_out
