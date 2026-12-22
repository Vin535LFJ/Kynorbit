/**
 * PROPOSED design-stage TypeScript types for the Kynorbit Runtime Scene Document v0.1 (RT-002).
 *
 * Source of truth: schemas/runtime-scene-v0.1.schema.json (schema_version = 1, kind = "runtime_scene").
 * Status: PROPOSED — ADR-0015 is ACCEPTED (2026-12-21), but this remains a design-stage draft. Do not import from viewer runtime code until RT-004 finalizes and registers the production contract.
 * JSON field names are snake_case to match the schema; no runtime state belongs in this document.
 */

export type AssetId = string;
/** Stable object-instance identity: "obj_" + 32 lowercase hex characters. */
export type ObjectId = `obj_${string}`;
/** Immutable scene version label: "v0001", "v0002", ...; "v0000" and other zero versions are invalid. */
export type SceneVersion = `v${string}`;

export interface CoordinateSystem {
  frame_id: string;
  handedness: "right_handed";
  up_axis: "+Y" | "+Z";
  unit: "m" | "cm" | "mm" | "arbitrary";
}

export interface TransformConvention {
  vector_convention: "column_vector";
  matrix_layout: "row_major";
  quaternion_order: "wxyz";
  composition_order: "TRS";
}

export interface AssetReference {
  asset_id: AssetId;
  /** Relative URI of the Asset Manifest v1, resolved against the source Scene Package root. */
  manifest_uri: string;
}

/** Translation in scene units; rotation is a unit quaternion in wxyz order; scale components are > 0. */
export interface ObjectTransform {
  translation: [number, number, number];
  rotation: [number, number, number, number];
  scale: [number, number, number];
}

export interface Component {
  component_type: string;
  version: number;
  data: Record<string, unknown>;
}

export interface ExtensionNamespace {
  version: number;
  data: Record<string, unknown>;
}

export interface SceneObject {
  object_id: ObjectId;
  /** Display name only; never used as identity. */
  name: string;
  asset_ref: AssetReference;
  parent_object_id: ObjectId | null;
  local_transform: ObjectTransform;
  visible: boolean;
  /** Advisory renderer hint only; must not be used for identity or capability checks. */
  renderer_hint?: string;
  components?: Component[];
  extensions?: Record<string, ExtensionNamespace>;
}

export interface SceneSource {
  scene_manifest_uri: string;
  scene_manifest_sha256: string;
  source_scene_id?: string;
  notes?: string;
}

export interface SceneVersionMetadata {
  scene_version: SceneVersion;
  parent_scene_version: SceneVersion | null;
  created_at: string;
  created_by: { name: string; version: string };
  change_summary?: string;
}

export interface RuntimeSceneDocument {
  schema_version: 1;
  kind: "runtime_scene";
  scene_id: string;
  name?: string;
  description?: string;
  source: SceneSource;
  coordinate_system: CoordinateSystem;
  transform_convention: TransformConvention;
  scale_status: "METRIC_VERIFIED" | "ARBITRARY" | "UNKNOWN";
  scale_source?: string;
  version: SceneVersionMetadata;
  objects: SceneObject[];
  extensions?: Record<string, ExtensionNamespace>;
}

/** Version index entry (stored outside the document in scene-versions.json; see design doc §9). */
export interface SceneVersionIndexEntry {
  metadata: SceneVersionMetadata;
  document_uri: string;
  document_sha256: string;
  object_count: number;
}
