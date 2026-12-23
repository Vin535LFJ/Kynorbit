"""Minimal DP0 manifest contracts: schema validation, safe URI resolution, hashes and coordinate conventions.

This module intentionally uses only the Python standard library so it can run in
CI without extra dependencies. It implements the JSON Schema subset used by the
versioned manifest contracts in ``schemas/``.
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
    "dataset": "dataset-manifest.schema.json",
    "dataset_subset": "dataset-subset-manifest.schema.json",
    "split": "split-manifest.schema.json",
    "benchmark_definition": "benchmark-definition.schema.json",
    "dataset_integrity": "dataset-integrity-manifest.schema.json",
    "scene_package_spec": "scene-package-spec.schema.json",
    "run_spec": "run-spec.schema.json",
    "runtime_scene": "runtime-scene-v0.1.schema.json",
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


def _is_finite_json_number(value: Any) -> bool:
    """Match JavaScript's finite-number boundary without leaking int conversion overflow."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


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
        return _is_finite_json_number(instance) and (
            not isinstance(instance, float) or instance.is_integer()
        )
    if expected == "number":
        return _is_finite_json_number(instance)
    return False


def _json_values_equal(left: Any, right: Any) -> bool:
    """Compare JSON values without Python's bool-is-int equality leak."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if type(left) is not type(right):
        return False
    if isinstance(left, list):
        return len(left) == len(right) and all(_json_values_equal(a, b) for a, b in zip(left, right))
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_json_values_equal(left[key], right[key]) for key in left)
    return left == right


def _schema_pattern_matches(pattern: str, instance: str) -> bool:
    """Avoid Python's special final-newline behavior for a terminal dollar anchor."""
    if pattern.endswith("$"):
        backslashes = len(pattern) - len(pattern.rstrip("\\"))
        if backslashes % 2 == 0:
            pattern = pattern[:-1] + r"\Z"
    return re.search(pattern, instance) is not None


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

    if "const" in schema and not _json_values_equal(instance, schema["const"]):
        errors.append(f"SCHEMA_CONST {path}: expected {schema['const']!r}")

    if "enum" in schema and not any(_json_values_equal(instance, item) for item in schema["enum"]):
        errors.append(f"SCHEMA_ENUM {path}: value {instance!r} is not in {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"SCHEMA_MIN_LENGTH {path}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"SCHEMA_MAX_LENGTH {path}: longer than {schema['maxLength']}")
        if "pattern" in schema and not _schema_pattern_matches(schema["pattern"], instance):
            errors.append(f"SCHEMA_PATTERN {path}: does not match {schema['pattern']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"SCHEMA_MINIMUM {path}: below {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"SCHEMA_MAXIMUM {path}: above {schema['maximum']}")
        # Generic JSON Schema Draft 2020-12 numeric bounds (shared validator increment;
        # not a Runtime Scene production contract registration).
        if "exclusiveMinimum" in schema and not instance > schema["exclusiveMinimum"]:
            errors.append(f"SCHEMA_EXCLUSIVE_MINIMUM {path}: must be greater than {schema['exclusiveMinimum']}")
        if "exclusiveMaximum" in schema and not instance < schema["exclusiveMaximum"]:
            errors.append(f"SCHEMA_EXCLUSIVE_MAXIMUM {path}: must be less than {schema['exclusiveMaximum']}")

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
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"SCHEMA_MAX_ITEMS {path}: more than {schema['maxItems']} items")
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
# Dataset / Subset / Split / Benchmark / Integrity semantics (KF-002)
# ---------------------------------------------------------------------------

LIFECYCLE_ORDER = [
    "SOURCE_LINKED",
    "FETCHED",
    "ARCHIVE_VERIFIED",
    "EXTRACTED",
    "TREE_VERIFIED",
    "PREFLIGHTED",
    "RESOLVABLE",
]


def _is_safe_member_path(path: Any) -> bool:
    if not isinstance(path, str) or not path:
        return False
    if "\\" in path or path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        return False
    parts = path.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        return False
    return True


def validate_dataset_semantics(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for index, ref in enumerate(manifest.get("subsets", [])):
        try:
            validate_relative_uri(ref.get("manifest_uri"))
        except ContractError as exc:
            errors.append(f"{exc.code} $.subsets[{index}].manifest_uri: {exc.message}")
        subset_id = ref.get("subset_id")
        if subset_id in seen:
            errors.append(f"DATASET_SUBSET_DUPLICATE $: subset_id {subset_id!r} listed twice")
        seen.add(subset_id)
    license_info = manifest.get("license", {})
    if license_info.get("status") == "COMMERCIAL_READY" and not license_info.get("commercial_use_allowed"):
        errors.append("DATASET_LICENSE_INCONSISTENT $: COMMERCIAL_READY requires commercial_use_allowed=true")
    if (
        license_info.get("status") == "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION"
        and license_info.get("commercial_use_allowed")
    ):
        errors.append(
            "DATASET_LICENSE_INCONSISTENT $: non-commercial scope cannot set commercial_use_allowed=true"
        )
    return errors


def validate_dataset_subset_semantics(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    rights = manifest.get("rights", {})
    gates = manifest.get("license_gates", {})
    if not rights.get("commercial_use_allowed") and gates.get("commercial_use") == "ALLOWED":
        errors.append("SUBSET_LICENSE_GATE_CONFLICT $: commercial_use gate ALLOWED but rights forbid commercial use")
    if not rights.get("redistribution_allowed") and gates.get("redistribution") == "ALLOWED":
        errors.append("SUBSET_LICENSE_GATE_CONFLICT $: redistribution gate ALLOWED but rights forbid redistribution")
    if rights.get("status") == "LEGAL_REVIEW_REQUIRED" and gates.get("data") == "ALLOWED":
        errors.append("SUBSET_LICENSE_GATE_CONFLICT $: data gate ALLOWED while license review is required")

    archives = manifest.get("archives", [])
    source = manifest.get("source", {})
    if not archives and not source.get("source_subset"):
        errors.append("SUBSET_ARCHIVES_MISSING $: subset must declare archives or source.source_subset for derived subsets")
    if archives and source.get("source_subset"):
        # derived subset can reference source subset; keep allowed but note it cannot also claim standalone preflight
        pass
    seen_files: set[str] = set()
    for index, archive in enumerate(archives):
        filename = archive.get("file")
        if filename in seen_files:
            errors.append(f"SUBSET_ARCHIVE_DUPLICATE $.archives[{index}]: {filename!r}")
        seen_files.add(filename)
        sha = archive.get("sha256")
        source = archive.get("checksum_source")
        official = archive.get("official_checksum")
        if official and (not sha or not isinstance(source, str) or source.startswith("LOCAL_HASH_PINNED")):
            errors.append(
                f"SUBSET_CHECKSUM_SOURCE_INVALID $.archives[{index}]: official_checksum=true requires a "
                "published upstream SHA-256 and a non-local checksum_source"
            )
        if sha is None and source not in {"PENDING_FIRST_ACQUISITION", None}:
            errors.append(
                f"SUBSET_CHECKSUM_SOURCE_INVALID $.archives[{index}]: sha256=null only allowed with "
                "PENDING_FIRST_ACQUISITION"
            )
        if sha is None and source is None:
            errors.append(
                f"SUBSET_CHECKSUM_SOURCE_INVALID $.archives[{index}]: sha256=null requires PENDING_FIRST_ACQUISITION"
            )

    integrity_status = manifest.get("integrity", {}).get("status")
    preflight_status = manifest.get("preflight", {}).get("status", "NOT_RUN")
    if integrity_status in {"ARCHIVE_TESTED", "EXTRACTED_TREE_VERIFIED", "PREFLIGHT_PASSED"} or (
        isinstance(preflight_status, str) and preflight_status.startswith("PREFLIGHT_PASSED")
    ):
        for index, archive in enumerate(archives):
            if not archive.get("sha256"):
                errors.append(
                    f"SUBSET_ARCHIVE_UNHASHED $.archives[{index}]: verified/preflight status requires pinned sha256"
                )
    if isinstance(preflight_status, str) and preflight_status.startswith("PREFLIGHT_PASSED"):
        if integrity_status not in {"EXTRACTED_TREE_VERIFIED", "PREFLIGHT_PASSED"}:
            errors.append(
                "SUBSET_INTEGRITY_INCONSISTENT $: PREFLIGHT_PASSED requires integrity.status "
                "EXTRACTED_TREE_VERIFIED or PREFLIGHT_PASSED"
            )
    split = manifest.get("split", {})
    if split.get("role") == "HELD_OUT_FINAL_VALIDATION" and split.get("frozen") and not split.get("split_sha256"):
        errors.append("SUBSET_SPLIT_UNFROZEN_HASH $: frozen held-out split requires split_sha256")
    return errors


def compute_split_content_sha256(split: dict[str, Any]) -> str:
    groups = split.get("groups", {})
    canonical = json.dumps(groups, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_split_semantics(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    seen: dict[str, str] = {}
    total_items = 0
    groups = manifest.get("groups", {})
    for group_name in ("dev", "validation", "held_out", "test"):
        for index, item in enumerate(groups.get(group_name, [])):
            total_items += 1
            item_id = item.get("item_id")
            if item_id in seen:
                errors.append(
                    f"SPLIT_ITEM_LEAKAGE $.groups.{group_name}[{index}]: item {item_id!r} already in {seen[item_id]}"
                )
            else:
                seen[item_id] = group_name
    if total_items == 0:
        errors.append("SPLIT_EMPTY $: at least one item must be assigned")
    if manifest.get("frozen"):
        expected = compute_split_content_sha256(manifest)
        if manifest.get("content_sha256") != expected:
            errors.append(
                f"SPLIT_CONTENT_HASH_MISMATCH $: content_sha256 {manifest.get('content_sha256')!r} "
                f"!= computed {expected!r}"
            )
        if not groups.get("dev") and not groups.get("held_out") and not groups.get("test"):
            errors.append("SPLIT_FROZEN_EMPTY $: frozen split has no evaluable group")
    return errors


def validate_benchmark_semantics(definition: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    refs = definition.get("dataset_refs", [])
    held_out_refs = [ref for ref in refs if ref.get("role") == "HELD_OUT"]
    policy = definition.get("held_out_policy", {})
    if held_out_refs:
        if not policy.get("requires_config_freeze"):
            errors.append("BENCHMARK_HELDOUT_POLICY $: held-out refs require requires_config_freeze=true")
        if not policy.get("single_evaluation"):
            errors.append("BENCHMARK_HELDOUT_POLICY $: held-out refs require single_evaluation=true")
    protocol = definition.get("evaluation_protocol", {})
    seen_metric: set[tuple[str, str]] = set()
    for index, metric in enumerate(protocol.get("metrics", [])):
        key = (metric.get("applies_to"), metric.get("name"))
        if key in seen_metric:
            errors.append(f"BENCHMARK_METRIC_DUPLICATE $.evaluation_protocol.metrics[{index}]: {key}")
        seen_metric.add(key)
        if metric.get("applies_to") == "mesh" and metric.get("name", "").lower() in {"f1", "accuracy", "completeness"}:
            errors.append(
                f"BENCHMARK_METRIC_REPRESENTATION_MIXED $.evaluation_protocol.metrics[{index}]: "
                "mesh metrics must be mesh-specific and must not reuse point-cloud metric names"
            )
    return errors


def validate_integrity_semantics(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    state = manifest.get("lifecycle_state")
    state_index = LIFECYCLE_ORDER.index(state) if state in LIFECYCLE_ORDER else -1
    if state == "FAILED" and not manifest.get("errors"):
        errors.append("INTEGRITY_FAILED_WITHOUT_ERRORS $: FAILED state requires errors")

    local_pinned = False
    for archive_index, archive in enumerate(manifest.get("archives", [])):
        member_seen: set[str] = set()
        source = str(archive.get("checksum_source", ""))
        if source.startswith("LOCAL_HASH_PINNED"):
            local_pinned = True
        if manifest.get("official_checksum_published") and source.startswith("LOCAL_HASH_PINNED"):
            errors.append(
                f"INTEGRITY_CHECKSUM_SOURCE_INVALID $.archives[{archive_index}]: "
                "official_checksum_published=true forbids LOCAL_HASH_PINNED checksum_source"
            )
        if state in {"ARCHIVE_VERIFIED", "EXTRACTED", "TREE_VERIFIED", "PREFLIGHTED", "RESOLVABLE"}:
            if archive.get("archive_test") != "PASSED":
                errors.append(
                    f"INTEGRITY_ARCHIVE_NOT_TESTED $.archives[{archive_index}]: lifecycle {state} requires archive_test=PASSED"
                )
        if archive.get("member_count") != len(archive.get("members", [])):
            errors.append(
                f"INTEGRITY_MEMBER_COUNT_MISMATCH $.archives[{archive_index}]: member_count does not match members list"
            )
        for member_index, member in enumerate(archive.get("members", [])):
            path = member.get("path")
            if not _is_safe_member_path(path):
                errors.append(
                    f"INTEGRITY_UNSAFE_MEMBER_PATH $.archives[{archive_index}].members[{member_index}]: {path!r}"
                )
            if path in member_seen:
                errors.append(f"INTEGRITY_DUPLICATE_MEMBER_PATH $: {path!r}")
            member_seen.add(path)
    if not manifest.get("archives") and not manifest.get("derived_from"):
        errors.append("INTEGRITY_SOURCE_MISSING $: archives empty requires derived_from provenance")
    if local_pinned and not manifest.get("local_hash_pinned"):
        errors.append("INTEGRITY_LOCAL_PIN_FLAG $: LOCAL_HASH_PINNED source requires local_hash_pinned=true")
    if not manifest.get("official_checksum_published") and manifest.get("local_hash_pinned") is False:
        # no archive source is local-pinned and no official checksum is published is inconsistent only when archives exist
        if manifest.get("archives"):
            errors.append(
                "INTEGRITY_CHECKSUM_SOURCE_MISSING $: archives exist but neither official checksum nor local hash pin is recorded"
            )

    extracted_seen: set[str] = set()
    total_bytes = 0
    for file_index, record in enumerate(manifest.get("extracted_files", [])):
        path = record.get("path")
        if not _is_safe_member_path(path):
            errors.append(f"INTEGRITY_UNSAFE_EXTRACTED_PATH $.extracted_files[{file_index}]: {path!r}")
        if path in extracted_seen:
            errors.append(f"INTEGRITY_DUPLICATE_EXTRACTED_PATH $: {path!r}")
        extracted_seen.add(path)
        total_bytes += int(record.get("bytes", 0))
    summary = manifest.get("summary", {})
    if summary.get("file_count") != len(manifest.get("extracted_files", [])):
        errors.append("INTEGRITY_SUMMARY_MISMATCH $: summary.file_count != len(extracted_files)")
    if summary.get("total_bytes") != total_bytes:
        errors.append("INTEGRITY_SUMMARY_MISMATCH $: summary.total_bytes != sum(extracted_files.bytes)")

    checks = manifest.get("preflight_checks", [])
    checks_passed = all(check.get("status") == "PASSED" for check in checks)
    if state_index >= LIFECYCLE_ORDER.index("TREE_VERIFIED") and not manifest.get("extracted_files"):
        errors.append(f"INTEGRITY_TREE_EMPTY $: lifecycle {state} requires non-empty extracted_files")
    if state in {"PREFLIGHTED", "RESOLVABLE"} and not checks_passed:
        errors.append(f"INTEGRITY_PREFLIGHT_INCOMPLETE $: lifecycle {state} requires all preflight checks PASSED")
    if state == "RESOLVABLE" and manifest.get("errors"):
        errors.append("INTEGRITY_RESOLVABLE_WITH_ERRORS $: RESOLVABLE state must not contain errors")
    return errors


def validate_integrity_tree(
    root: Path,
    integrity: dict[str, Any],
    *,
    allow_extra: bool = True,
) -> list[str]:
    """Verify the extracted directory matches the Integrity Manifest file-by-file."""
    errors: list[str] = []
    root_resolved = Path(root).resolve()
    if not root_resolved.is_dir():
        return [f"INTEGRITY_TREE_MISSING {root_resolved}: extracted directory not found"]
    recorded: dict[str, dict[str, Any]] = {}
    for record in integrity.get("extracted_files", []):
        path = record.get("path")
        if not _is_safe_member_path(path):
            errors.append(f"INTEGRITY_UNSAFE_EXTRACTED_PATH $: {path!r}")
            continue
        recorded[path] = record
        candidate = (root_resolved / path).resolve()
        try:
            candidate.relative_to(root_resolved)
        except ValueError:
            errors.append(f"INTEGRITY_PATH_ESCAPE $: {path!r} escapes extracted root")
            continue
        if not candidate.is_file():
            errors.append(f"INTEGRITY_TREE_FILE_MISSING {path}")
            continue
        actual_bytes = candidate.stat().st_size
        if actual_bytes != record.get("bytes"):
            errors.append(f"INTEGRITY_TREE_SIZE_MISMATCH {path}: expected {record.get('bytes')}, got {actual_bytes}")
        actual_sha = sha256_file(candidate)
        if actual_sha != record.get("sha256"):
            errors.append(f"INTEGRITY_TREE_HASH_MISMATCH {path}: expected {record.get('sha256')}, got {actual_sha}")
    if not allow_extra:
        for path in root_resolved.rglob("*"):
            if path.is_file():
                relative = path.relative_to(root_resolved).as_posix()
                if relative not in recorded:
                    errors.append(f"INTEGRITY_TREE_UNRECORDED_FILE {relative}")
    return errors


# ---------------------------------------------------------------------------
# Scene Package Spec / Run Spec semantics (PD-002 / PD-005)
# ---------------------------------------------------------------------------

SPEC_ADAPTER_REPRESENTATION = {
    "eth3d_fused_point_cloud": "point_cloud",
    "mesh_diagnostics": "mesh",
}


def _is_safe_spec_source_path(path: Any) -> bool:
    if not isinstance(path, str) or not path:
        return False
    if "\\" in path or path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        return False
    return not any(part in {"", ".", ".."} for part in path.split("/"))


def validate_scene_package_spec_semantics(spec: dict[str, Any]) -> list[str]:
    """Cross-field rules the JSON Schema cannot express for a Scene Package Spec."""
    errors: list[str] = []
    asset_ids: dict[str, int] = {}
    asset_uris: dict[str, str] = {}
    package_uris: dict[str, str] = {}

    def claim_uri(uri: Any, label: str) -> None:
        if not isinstance(uri, str):
            return
        try:
            validate_relative_uri(uri)
        except ContractError as exc:
            errors.append(f"{exc.code} {label}: {exc.message}")
            return
        if uri in package_uris:
            errors.append(f"SPEC_PACKAGE_URI_DUPLICATE {label}: {uri!r} already used by {package_uris[uri]}")
        else:
            package_uris[uri] = label

    for group in ("inputs", "logs", "evidence"):
        for index, entry in enumerate(spec.get(group, [])):
            label = f"$.{group}[{index}]"
            if not _is_safe_spec_source_path(entry.get("source", {}).get("path")):
                errors.append(f"SPEC_UNSAFE_SOURCE_PATH {label}: {entry.get('source', {}).get('path')!r}")
            claim_uri(entry.get("package_uri"), label)

    for index, asset in enumerate(spec.get("assets", [])):
        label = f"$.assets[{index}]"
        asset_id = asset.get("asset_id")
        if asset_id in asset_ids:
            errors.append(f"SPEC_ASSET_ID_DUPLICATE {label}: {asset_id!r} already used by $.assets[{asset_ids[asset_id]}]")
        else:
            asset_ids[asset_id] = index
        if not _is_safe_spec_source_path(asset.get("source", {}).get("path")):
            errors.append(f"SPEC_UNSAFE_SOURCE_PATH {label}: {asset.get('source', {}).get('path')!r}")
        claim_uri(asset.get("package_uri"), label)
        if isinstance(asset.get("package_uri"), str):
            asset_uris[asset["package_uri"]] = str(asset_id)

    for index, asset in enumerate(spec.get("assets", [])):
        if not asset.get("is_derived"):
            continue
        derived = asset.get("derived_from") or {}
        source_uri = derived.get("source_uri")
        if source_uri not in asset_uris:
            errors.append(
                f"SPEC_DERIVED_SOURCE_UNKNOWN $.assets[{index}].derived_from.source_uri: "
                f"{source_uri!r} is not the package_uri of any asset in this spec"
            )

    for index, report in enumerate(spec.get("quality_reports", [])):
        label = f"$.quality_reports[{index}]"
        claim_uri(report.get("report_uri"), label)
        subject = report.get("subject_asset_id")
        if subject not in asset_ids:
            errors.append(f"SPEC_QUALITY_SUBJECT_UNKNOWN {label}: {subject!r} is not an asset in this spec")
        evaluated = report.get("evaluated_representation")
        metrics_from = report.get("metrics_from", {})
        adapter = metrics_from.get("adapter")
        expected = SPEC_ADAPTER_REPRESENTATION.get(adapter)
        if expected is not None and expected != evaluated:
            errors.append(
                f"SPEC_ADAPTER_REPRESENTATION_MISMATCH {label}: adapter {adapter!r} produces "
                f"{expected!r} metrics but evaluated_representation is {evaluated!r}"
            )
        if adapter == "explicit":
            for metric_index, metric in enumerate(metrics_from.get("metrics", [])):
                if metric.get("representation_type") != evaluated:
                    errors.append(
                        f"SPEC_METRIC_REPRESENTATION_MISMATCH {label}.metrics_from.metrics[{metric_index}]: "
                        f"{metric.get('representation_type')!r} != {evaluated!r}"
                    )
        if report.get("automated_visual_review") != "NOT_RUN" and not report.get(
            "automated_review_evidence_uri"
        ):
            errors.append(
                f"SPEC_AUTOMATED_REVIEW_EVIDENCE_REQUIRED {label}: automated_visual_review="
                f"{report.get('automated_visual_review')!r} requires automated_review_evidence_uri"
            )
        if report.get("human_acceptance") != "PENDING":
            errors.append(
                f"SPEC_HUMAN_ACCEPTANCE_NOT_PENDING {label}: the builder must never write "
                f"human_acceptance={report.get('human_acceptance')!r}"
            )
    return errors


def validate_run_spec_semantics(spec: dict[str, Any]) -> list[str]:
    """Run Spec rules beyond JSON Schema: source-root naming and safe project paths."""
    errors: list[str] = []
    for key, value in (spec.get("source_roots") or {}).items():
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", key):
            errors.append(f"RUN_SPEC_SOURCE_ROOT_NAME $: {key!r} must match [A-Z][A-Z0-9_]*")
        if not isinstance(value, str) or not value.strip():
            errors.append(f"RUN_SPEC_SOURCE_ROOT_EMPTY $.{key}: value must be a non-empty path")
    path = spec.get("scene_package_spec")
    if isinstance(path, str):
        try:
            validate_relative_uri(path)
        except ContractError as exc:
            errors.append(f"{exc.code} $.scene_package_spec: {exc.message}")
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

    runtime_scene_path = root / "runtime-scene.json"
    if runtime_scene_path.is_file():
        try:
            runtime_document = load_json(runtime_scene_path)
        except Exception as exc:
            errors.append(f"RUNTIME_SCENE_INVALID_JSON {exc}")
        else:
            from .runtime_scene import validate_runtime_scene_document

            runtime_issues = validate_runtime_scene_document(runtime_document, scene, schema_dir)
            errors.extend(f"{issue.code} {issue.path}: {issue.message}" for issue in runtime_issues)
            source = runtime_document.get("source", {}) if isinstance(runtime_document, dict) else {}
            if source.get("scene_manifest_uri") != scene_filename:
                errors.append("RUNTIME_SCENE_SOURCE_URI_MISMATCH expected scene.json")
            if source.get("scene_manifest_sha256") != sha256_file(scene_path):
                errors.append("RUNTIME_SCENE_SOURCE_HASH_MISMATCH runtime-scene.json does not bind exact scene.json bytes")
            if runtime_document.get("scene_id") != scene.get("scene_id"):
                errors.append("RUNTIME_SCENE_ID_MISMATCH runtime scene ID differs from Scene Manifest")
            summary["runtime_scene"] = {
                "scene_version": runtime_document.get("version", {}).get("scene_version"),
                "object_count": len(runtime_document.get("objects", [])),
                "scale_status": runtime_document.get("scale_status"),
            }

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
