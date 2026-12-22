/** Runtime Scene Document production validator. JSON Schema is passed from the canonical shared schema file. */
export type JsonRecord = Record<string, unknown>;
export interface RuntimeSceneIssue { code: string; path: string; message: string; }
export type SceneVersion = `v${string}`;
export interface RuntimeSceneDocument {
  schema_version: 1;
  kind: "runtime_scene";
  scene_id: string;
  name?: string;
  description?: string;
  source: { scene_manifest_uri: string; scene_manifest_sha256: string; source_scene_id?: string; notes?: string };
  coordinate_system: { frame_id: string; handedness: "right_handed"; up_axis: "+Y"; unit: "m" | "arbitrary" | "unknown" };
  transform_convention: { vector_convention: "column_vector"; matrix_layout: "row_major"; quaternion_order: "wxyz"; composition_order: "TRS" };
  scale_status: "METRIC_VERIFIED" | "ARBITRARY" | "UNKNOWN";
  scale_source?: string;
  version: { scene_version: SceneVersion; parent_scene_version: SceneVersion | null; created_at: string; created_by: { name: string; version: string }; change_summary?: string };
  objects: Array<{
    object_id: `obj_${string}`; name: string;
    asset_ref: { asset_id: string; manifest_uri: string };
    parent_object_id: `obj_${string}` | null;
    local_transform: { translation: [number, number, number]; rotation: [number, number, number, number]; scale: [number, number, number] };
    visible: boolean; renderer_hint?: string;
    components?: Array<{ component_type: string; version: number; data: Record<string, unknown> }>;
    extensions?: Record<string, { version: number; data: Record<string, unknown> }>;
  }>;
  extensions?: Record<string, { version: number; data: Record<string, unknown> }>;
}
type Schema = Record<string, any>;

const isRecord = (value: unknown): value is JsonRecord =>
  typeof value === "object" && value !== null && !Array.isArray(value);
const sameJson = (a: unknown, b: unknown): boolean => JSON.stringify(a) === JSON.stringify(b);
const finiteNumber = (value: unknown): value is number =>
  typeof value === "number" && Number.isFinite(value);

function typeMatches(value: unknown, expected: string): boolean {
  switch (expected) {
    case "object": return isRecord(value);
    case "array": return Array.isArray(value);
    case "string": return typeof value === "string";
    case "boolean": return typeof value === "boolean";
    case "null": return value === null;
    case "integer": return typeof value === "number" && Number.isInteger(value) && Number.isFinite(value);
    case "number": return finiteNumber(value);
    default: return false;
  }
}

function resolveRef(ref: string, root: Schema): Schema {
  if (!ref.startsWith("#/")) throw new Error(`only local $ref is supported: ${ref}`);
  return ref.slice(2).split("/").reduce((node: any, raw: string) => {
    const part = raw.replace(/~1/g, "/").replace(/~0/g, "~");
    return node[part];
  }, root);
}

function schemaErrors(instance: unknown, schema: Schema, root: Schema = schema, path = "$"): RuntimeSceneIssue[] {
  const errors: RuntimeSceneIssue[] = [];
  const add = (code: string, message: string): void => errors.push({ code, path, message });
  if ("$ref" in schema) return schemaErrors(instance, resolveRef(schema.$ref, root), root, path);

  if ("type" in schema) {
    const expectedTypes: string[] = Array.isArray(schema.type) ? schema.type : [schema.type];
    if (!expectedTypes.some((item) => typeMatches(instance, item))) {
      add("SCHEMA_TYPE", `expected ${expectedTypes.join("/")}`);
      return errors;
    }
  }
  if ("const" in schema && !sameJson(instance, schema.const)) add("SCHEMA_CONST", `expected ${JSON.stringify(schema.const)}`);
  if ("enum" in schema && !(schema.enum as unknown[]).some((item) => sameJson(instance, item))) {
    add("SCHEMA_ENUM", `value is not in ${JSON.stringify(schema.enum)}`);
  }
  if (typeof instance === "string") {
    if ("minLength" in schema && instance.length < schema.minLength) add("SCHEMA_MIN_LENGTH", `shorter than ${schema.minLength}`);
    if ("maxLength" in schema && instance.length > schema.maxLength) add("SCHEMA_MAX_LENGTH", `longer than ${schema.maxLength}`);
    if ("pattern" in schema && !(new RegExp(schema.pattern).test(instance))) add("SCHEMA_PATTERN", `does not match ${schema.pattern}`);
  }
  if (finiteNumber(instance)) {
    if ("minimum" in schema && instance < schema.minimum) add("SCHEMA_MINIMUM", `below ${schema.minimum}`);
    if ("maximum" in schema && instance > schema.maximum) add("SCHEMA_MAXIMUM", `above ${schema.maximum}`);
    if ("exclusiveMinimum" in schema && !(instance > schema.exclusiveMinimum)) add("SCHEMA_EXCLUSIVE_MINIMUM", `must be greater than ${schema.exclusiveMinimum}`);
    if ("exclusiveMaximum" in schema && !(instance < schema.exclusiveMaximum)) add("SCHEMA_EXCLUSIVE_MAXIMUM", `must be less than ${schema.exclusiveMaximum}`);
  }
  if (isRecord(instance)) {
    for (const key of schema.required ?? []) {
      if (!(key in instance)) add("SCHEMA_REQUIRED", `missing required field '${key}'`);
    }
    const properties: Schema = schema.properties ?? {};
    for (const [key, sub] of Object.entries(properties)) {
      if (key in instance) errors.push(...schemaErrors(instance[key], sub as Schema, root, `${path}.${key}`));
    }
    for (const [key, value] of Object.entries(instance)) {
      if (key in properties) continue;
      if (schema.additionalProperties === false) add("SCHEMA_ADDITIONAL_PROPERTY", `unexpected field '${key}'`);
      else if (isRecord(schema.additionalProperties)) {
        errors.push(...schemaErrors(value, schema.additionalProperties as Schema, root, `${path}.${key}`));
      }
    }
  }
  if (Array.isArray(instance)) {
    if ("minItems" in schema && instance.length < schema.minItems) add("SCHEMA_MIN_ITEMS", `fewer than ${schema.minItems} items`);
    if ("maxItems" in schema && instance.length > schema.maxItems) add("SCHEMA_MAX_ITEMS", `more than ${schema.maxItems} items`);
    if ("items" in schema) instance.forEach((item, index) => errors.push(...schemaErrors(item, schema.items, root, `${path}[${index}]`)));
  }
  for (const sub of schema.allOf ?? []) errors.push(...schemaErrors(instance, sub, root, path));
  if ("anyOf" in schema && !schema.anyOf.some((sub: Schema) => schemaErrors(instance, sub, root, path).length === 0)) {
    add("SCHEMA_ANY_OF", "no alternative matched");
  }
  if ("oneOf" in schema) {
    const matches = schema.oneOf.filter((sub: Schema) => schemaErrors(instance, sub, root, path).length === 0).length;
    if (matches !== 1) add("SCHEMA_ONE_OF", `expected exactly one match, got ${matches}`);
  }
  if ("if" in schema) {
    const condition = schemaErrors(instance, schema.if, root, path).length === 0;
    if (condition && schema.then) errors.push(...schemaErrors(instance, schema.then, root, path));
    if (!condition && schema.else) errors.push(...schemaErrors(instance, schema.else, root, path));
  }
  return errors;
}

const timestampPattern = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|([+-])(\d{2}):(\d{2}))$/;
function validTimestamp(value: string): boolean {
  const match = timestampPattern.exec(value);
  if (!match) return false;
  const [datePart, timePart] = value.split("T");
  const [year, month, day] = datePart.split("-").map(Number);
  const [hour, minute, second] = timePart.slice(0, 8).split(":").map(Number);
  if (month < 1 || month > 12 || hour > 23 || minute > 59 || second > 59) return false;
  if (year < 1) return false;
  const monthEnd = new Date(0);
  monthEnd.setUTCFullYear(year, month, 0);
  const days = monthEnd.getUTCDate();
  if (day < 1 || day > days) return false;
  if (match[1]) {
    const offsetHour = Number(match[2]);
    const offsetMinute = Number(match[3]);
    if (offsetMinute > 59 || offsetHour > 14 || (offsetHour === 14 && offsetMinute !== 0)) return false;
  }
  return true;
}

function semanticErrors(document: unknown, sourceManifest?: JsonRecord): RuntimeSceneIssue[] {
  if (!isRecord(document)) return [];
  const issues: RuntimeSceneIssue[] = [];
  const add = (code: string, path: string, message: string): void => issues.push({ code, path, message });
  const source = document.source;
  if (isRecord(source) && source.source_scene_id && source.source_scene_id !== document.scene_id) {
    add("RT_SOURCE_SCENE_ID_MISMATCH", "$.source.source_scene_id", "source scene ID must match scene_id");
  }
  const coordinate = document.coordinate_system;
  if (isRecord(coordinate)) {
    const status = document.scale_status;
    const expected: Record<string, string> = { METRIC_VERIFIED: "m", ARBITRARY: "arbitrary", UNKNOWN: "unknown" };
    if (typeof status === "string" && expected[status] && coordinate.unit !== expected[status]) {
      add("RT_SCALE_STATUS_UNIT_CONFLICT", "$.coordinate_system.unit", `scale_status '${status}' requires unit '${expected[status]}', got '${String(coordinate.unit)}'`);
    }
    if (coordinate.up_axis !== "+Y") add("RT_COORDINATE_FRAME_INVALID", "$.coordinate_system.up_axis", "Runtime Scene coordinates must be +Y-up");
  }
  const version = document.version;
  if (isRecord(version)) {
    for (const field of ["scene_version", "parent_scene_version"]) {
      const value = version[field];
      if (typeof value === "string" && /^v\d+$/.test(value) && Number(value.slice(1)) === 0) {
        add("RT_SCENE_VERSION_ZERO", `$.version.${field}`, "scene versions start at v0001");
      }
    }
    if (version.scene_version !== undefined && version.scene_version !== null && version.parent_scene_version === version.scene_version) {
      add("RT_VERSION_SELF_PARENT", "$.version.parent_scene_version", "a scene version cannot parent itself");
    }
    if (typeof version.created_at === "string" && !validTimestamp(version.created_at)) {
      add("RT_TIMESTAMP_INVALID", "$.version.created_at", "timestamp has an invalid calendar date, clock time or timezone offset");
    }
  }
  const objects = document.objects;
  if (!Array.isArray(objects)) return issues;
  const ids = new Map<string, number>();
  objects.forEach((obj, index) => {
    if (!isRecord(obj)) return;
    const path = `$.objects[${index}]`;
    if (typeof obj.object_id === "string") {
      const previous = ids.get(obj.object_id);
      if (previous !== undefined) add("RT_OBJECT_ID_DUPLICATE", `${path}.object_id`, `duplicates $.objects[${previous}]`);
      else ids.set(obj.object_id, index);
    }
    if (Array.isArray(obj.components)) {
      const types = obj.components.filter(isRecord).map((item) => item.component_type).filter((value) => typeof value === "string");
      if (new Set(types).size !== types.length) add("RT_COMPONENT_DUPLICATE_TYPE", `${path}.components`, "component_type must be unique per object");
    }
    const transform = obj.local_transform;
    if (isRecord(transform)) {
      for (const field of ["translation", "rotation", "scale"]) {
        const values = transform[field];
        if (Array.isArray(values)) values.forEach((value, itemIndex) => {
          if (!finiteNumber(value)) add("RT_TRANSFORM_NON_FINITE", `${path}.local_transform.${field}[${itemIndex}]`, "transform values must be finite JSON numbers");
        });
      }
      const rotation = transform.rotation;
      if (Array.isArray(rotation) && rotation.length === 4 && rotation.every(finiteNumber)) {
        const norm = Math.sqrt(rotation.reduce((sum: number, value: number) => sum + value * value, 0));
        if (norm === 0 || Math.abs(norm - 1) > 1e-6) {
          add("RT_QUATERNION_NOT_UNIT", `${path}.local_transform.rotation`, `quaternion norm must be 1 ± 0.000001; got ${norm.toFixed(9)}`);
        }
      }
      if (Array.isArray(transform.scale)) transform.scale.forEach((value, itemIndex) => {
        if (finiteNumber(value) && value <= 0) add("RT_SCALE_NON_POSITIVE", `${path}.local_transform.scale[${itemIndex}]`, "scale must be greater than zero");
      });
    }
    const assetRef = obj.asset_ref;
    if (sourceManifest && isRecord(assetRef)) {
      const assets = Array.isArray(sourceManifest.assets) ? sourceManifest.assets.filter(isRecord) : [];
      const assetId = assetRef.asset_id;
      const asset = assets.find((item) => item.asset_id === assetId);
      if (!asset) add("RT_ASSET_REF_UNKNOWN", `${path}.asset_ref.asset_id`, `asset '${String(assetId)}' is absent from source Scene Manifest`);
      else if (asset.manifest_uri !== assetRef.manifest_uri) {
        add("RT_ASSET_REF_MANIFEST_MISMATCH", `${path}.asset_ref.manifest_uri`, "manifest URI differs from source Scene Manifest");
      }
    }
  });
  objects.forEach((obj, index) => {
    if (!isRecord(obj) || obj.parent_object_id === null) return;
    if (obj.parent_object_id === obj.object_id) add("RT_PARENT_SELF", `$.objects[${index}].parent_object_id`, "an object cannot parent itself");
    else if (typeof obj.parent_object_id !== "string" || !ids.has(obj.parent_object_id)) {
      add("RT_PARENT_DANGLING", `$.objects[${index}].parent_object_id`, `parent '${String(obj.parent_object_id)}' does not exist`);
    }
  });
  const state = new Map<string, number>();
  let cycleReported = false;
  const visit = (id: string): void => {
    if (cycleReported || !ids.has(id)) return;
    if (state.get(id) === 1) {
      add("RT_GRAPH_CYCLE", `$.objects[${ids.get(id)}].parent_object_id`, "parent graph contains a cycle");
      cycleReported = true;
      return;
    }
    if (state.get(id) === 2) return;
    state.set(id, 1);
    const parent = (objects[ids.get(id)!] as JsonRecord).parent_object_id;
    if (typeof parent === "string" && parent !== id) visit(parent);
    state.set(id, 2);
  };
  for (const id of ids.keys()) visit(id);
  return issues;
}

/** Empty array means valid. Schema and semantic diagnostics use stable codes and JSON paths. */
export function validateRuntimeSceneDocument(
  document: unknown,
  sourceSceneManifest: JsonRecord | undefined,
  schema: Schema,
): RuntimeSceneIssue[] {
  return [...schemaErrors(document, schema), ...semanticErrors(document, sourceSceneManifest)];
}


export class RuntimeSceneMigrationError extends Error {
  readonly code: "RT_MIGRATION_UNSUPPORTED" | "RT_MIGRATION_SOURCE_INVALID";
  constructor(code: "RT_MIGRATION_UNSUPPORTED" | "RT_MIGRATION_SOURCE_INVALID", message: string) {
    super(message);
    this.name = "RuntimeSceneMigrationError";
    this.code = code;
  }
}

/** RT-004 migration extension point; no historical schema migrations are implemented. */
export function migrateRuntimeSceneDocument(document: unknown, fromSchemaVersion: number, toSchemaVersion: number): unknown {
  if (fromSchemaVersion !== toSchemaVersion || toSchemaVersion !== 1) {
    throw new RuntimeSceneMigrationError(
      "RT_MIGRATION_UNSUPPORTED",
      `no migration from Runtime Scene schema ${fromSchemaVersion} to ${toSchemaVersion}`,
    );
  }
  if (!isRecord(document) || document.schema_version !== 1) {
    throw new RuntimeSceneMigrationError("RT_MIGRATION_SOURCE_INVALID", "document does not match declared schema version 1");
  }
  return document;
}
