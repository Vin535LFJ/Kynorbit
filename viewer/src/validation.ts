import type { AssetManifest, QualityReport, SceneManifest } from "./types";
import { ViewerError, validateRelativeUri } from "./security";

const ID_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]*$/;
const SHA256_PATTERN = /^[0-9a-f]{64}$/;
const REPRESENTATIONS = new Set([
  "point_cloud",
  "mesh",
  "gaussian",
  "nerf",
  "colmap",
  "rig_motion",
  "video",
  "image",
  "procedural",
  "other",
]);
const FORMATS = new Set([
  "ply",
  "glb",
  "gltf",
  "colmap_model",
  "gaussian",
  "nerf",
  "rig_motion",
  "video",
  "image",
  "other",
]);
const METRIC_FAMILIES = new Set([
  "point_cloud_geometry",
  "mesh_topology",
  "mesh_geometry",
  "visual_quality",
  "performance",
  "other",
]);

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function requireString(obj: Record<string, unknown>, key: string, path: string): string {
  const value = obj[key];
  if (typeof value !== "string" || value.length === 0) {
    throw new ViewerError("SCHEMA_REQUIRED", `${path}.${key} must be a non-empty string`);
  }
  return value;
}

function requireId(obj: Record<string, unknown>, key: string, path: string): string {
  const value = requireString(obj, key, path);
  if (!ID_PATTERN.test(value)) {
    throw new ViewerError("SCHEMA_PATTERN", `${path}.${key} has invalid id syntax`);
  }
  return value;
}

function validateCoordinateSystem(raw: unknown, path: string): void {
  if (!isObject(raw)) {
    throw new ViewerError("SCHEMA_REQUIRED", `${path}.coordinate_system is required`);
  }
  requireId(raw, "frame_id", `${path}.coordinate_system`);
  if (raw.handedness !== "right_handed") {
    throw new ViewerError("SCHEMA_ENUM", `${path}.coordinate_system.handedness must be right_handed`);
  }
  if (raw.up_axis !== "+Y" && raw.up_axis !== "+Z") {
    throw new ViewerError("SCHEMA_ENUM", `${path}.coordinate_system.up_axis must be +Y or +Z`);
  }
  if (!["m", "cm", "mm", "arbitrary"].includes(String(raw.unit))) {
    throw new ViewerError("SCHEMA_ENUM", `${path}.coordinate_system.unit is unsupported`);
  }
}

function validateRights(raw: unknown, path: string): void {
  if (!isObject(raw)) {
    throw new ViewerError("SCHEMA_REQUIRED", `${path}.rights is required`);
  }
  const status = requireString(raw, "status", `${path}.rights`);
  if (!["RESEARCH_ONLY", "COMMERCIAL_READY", "RIGHTS_NOT_INDEPENDENTLY_VERIFIED", "UNKNOWN"].includes(status)) {
    throw new ViewerError("SCHEMA_ENUM", `${path}.rights.status is unsupported`);
  }
  requireString(raw, "license", `${path}.rights`);
}

export function validateSceneManifest(raw: unknown): SceneManifest {
  if (!isObject(raw)) {
    throw new ViewerError("SCHEMA_TYPE", "$ must be an object");
  }
  if (raw.schema_version !== 1) {
    throw new ViewerError("SCHEMA_VERSION_UNSUPPORTED", `unsupported schema_version: ${String(raw.schema_version)}`);
  }
  if (raw.kind !== "scene") {
    throw new ViewerError("SCHEMA_KIND_MISMATCH", "expected kind=scene");
  }
  requireId(raw, "scene_id", "$");
  requireString(raw, "name", "$");
  validateCoordinateSystem(raw.coordinate_system, "$");
  const conventions = raw.conventions;
  if (!isObject(conventions)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.conventions is required");
  }
  for (const key of ["transform_layout", "pose_direction", "quaternion_order", "pixel_center"]) {
    requireString(conventions, key, "$.conventions");
  }
  if (!Array.isArray(raw.assets) || raw.assets.length === 0) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.assets must be a non-empty array");
  }
  for (const [index, item] of raw.assets.entries()) {
    if (!isObject(item)) {
      throw new ViewerError("SCHEMA_TYPE", `$.assets[${index}] must be an object`);
    }
    requireId(item, "asset_id", `$.assets[${index}]`);
    validateRelativeUri(requireString(item, "manifest_uri", `$.assets[${index}]`));
  }
  if (!Array.isArray(raw.quality_report_uris) || raw.quality_report_uris.length === 0) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.quality_report_uris must be a non-empty array");
  }
  for (const uri of raw.quality_report_uris) {
    validateRelativeUri(uri);
  }
  if (!isObject(raw.source)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.source is required");
  }
  requireId(raw.source, "dataset_id", "$.source");
  validateRights(raw.source.rights, "$.source");
  return raw as unknown as SceneManifest;
}

export function validateAssetManifest(raw: unknown): AssetManifest {
  if (!isObject(raw)) {
    throw new ViewerError("SCHEMA_TYPE", "asset manifest must be an object");
  }
  if (raw.schema_version !== 1) {
    throw new ViewerError("SCHEMA_VERSION_UNSUPPORTED", `unsupported schema_version: ${String(raw.schema_version)}`);
  }
  if (raw.kind !== "asset") {
    throw new ViewerError("SCHEMA_KIND_MISMATCH", "expected kind=asset");
  }
  requireId(raw, "asset_id", "$");
  const representation = requireString(raw, "representation_type", "$");
  if (!REPRESENTATIONS.has(representation)) {
    throw new ViewerError("SCHEMA_ENUM", `unknown representation_type: ${representation}`);
  }
  const format = requireString(raw, "native_format", "$");
  if (!FORMATS.has(format)) {
    throw new ViewerError("SCHEMA_ENUM", `unknown native_format: ${format}`);
  }
  validateRelativeUri(requireString(raw, "uri", "$"));
  if (typeof raw.bytes !== "number" || !Number.isInteger(raw.bytes) || raw.bytes < 1) {
    throw new ViewerError("SCHEMA_TYPE", "$.bytes must be a positive integer");
  }
  const sha = requireString(raw, "sha256", "$");
  if (!SHA256_PATTERN.test(sha)) {
    throw new ViewerError("SCHEMA_PATTERN", "$.sha256 must be 64 lowercase hex characters");
  }
  validateCoordinateSystem(raw.coordinate_system, "$");
  validateRights(raw.rights, "$");
  if (!isObject(raw.provenance)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.provenance is required");
  }
  for (const key of ["source_dataset_id", "pipeline", "tool", "tool_version"]) {
    requireString(raw.provenance, key, "$.provenance");
  }
  if (raw.is_derived === true && !isObject(raw.derived_from)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.derived_from is required when is_derived is true");
  }
  if (isObject(raw.derived_from)) {
    validateRelativeUri(requireString(raw.derived_from, "source_uri", "$.derived_from"));
  }
  return raw as unknown as AssetManifest;
}

export function validateQualityReport(raw: unknown): QualityReport {
  if (!isObject(raw)) {
    throw new ViewerError("SCHEMA_TYPE", "quality report must be an object");
  }
  if (raw.schema_version !== 1) {
    throw new ViewerError("SCHEMA_VERSION_UNSUPPORTED", `unsupported schema_version: ${String(raw.schema_version)}`);
  }
  if (raw.kind !== "quality") {
    throw new ViewerError("SCHEMA_KIND_MISMATCH", "expected kind=quality");
  }
  requireId(raw, "report_id", "$");
  requireId(raw, "subject_asset_id", "$");
  const evaluated = requireString(raw, "evaluated_representation", "$");
  if (!REPRESENTATIONS.has(evaluated)) {
    throw new ViewerError("SCHEMA_ENUM", `unknown evaluated_representation: ${evaluated}`);
  }
  if (!isObject(raw.evaluation_method) || !isObject(raw.reference)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.evaluation_method and $.reference are required");
  }
  requireString(raw.evaluation_method, "name", "$.evaluation_method");
  requireString(raw.evaluation_method, "version", "$.evaluation_method");
  requireString(raw.reference, "type", "$.reference");
  if (!Array.isArray(raw.metrics) || raw.metrics.length === 0) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.metrics must be a non-empty array");
  }
  for (const [index, metric] of raw.metrics.entries()) {
    if (!isObject(metric)) {
      throw new ViewerError("SCHEMA_TYPE", `$.metrics[${index}] must be an object`);
    }
    requireString(metric, "name", `$.metrics[${index}]`);
    if (!("value" in metric)) {
      throw new ViewerError("SCHEMA_REQUIRED", `$.metrics[${index}].value is required`);
    }
    const family = requireString(metric, "metric_family", `$.metrics[${index}]`);
    if (!METRIC_FAMILIES.has(family)) {
      throw new ViewerError("SCHEMA_ENUM", `unknown metric_family: ${family}`);
    }
    if (metric.representation_type !== evaluated) {
      throw new ViewerError(
        "QUALITY_REPRESENTATION_MISMATCH",
        `metric ${String(metric.name)} representation does not match report representation`,
      );
    }
    if (evaluated === "mesh" && family === "point_cloud_geometry") {
      throw new ViewerError(
        "QUALITY_POINTCLOUD_METRIC_ON_MESH",
        `point-cloud metric ${String(metric.name)} must not be attached to a mesh report`,
      );
    }
  }
  if (!Array.isArray(raw.known_limitations)) {
    throw new ViewerError("SCHEMA_REQUIRED", "$.known_limitations must be an array");
  }
  requireString(raw, "automated_visual_review", "$");
  requireString(raw, "human_acceptance", "$");
  return raw as unknown as QualityReport;
}
