import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { migrateRuntimeSceneDocument, RuntimeSceneMigrationError, validateRuntimeSceneDocument } from "../src/scene/scene-document";

const root = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const fixtureRoot = resolve(root, "schemas/fixtures");
const schema = JSON.parse(readFileSync(resolve(root, "schemas/runtime-scene-v0.1.schema.json"), "utf8"));
const sourceManifest = JSON.parse(readFileSync(resolve(root, "viewer/fixtures/synthetic-package/scene.json"), "utf8"));
const readFixture = (path: string) => JSON.parse(readFileSync(path, "utf8"));

describe("Runtime Scene production contract", () => {
  it("binds the document to the exact source Scene Manifest bytes", () => {
    const document = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    const sceneBytes = readFileSync(resolve(root, "viewer/fixtures/synthetic-package/scene.json"));
    const digest = createHash("sha256").update(sceneBytes).digest("hex");
    expect(document.source.scene_manifest_sha256).toBe(digest);
  });

  it("accepts every shared Runtime Scene valid fixture", () => {
    const names = readdirSync(resolve(fixtureRoot, "valid")).filter((name) => name.startsWith("runtime-scene.v0.1.") && name.endsWith(".valid.json"));
    expect(names.length).toBeGreaterThanOrEqual(2);
    for (const name of names) {
      const doc = readFixture(resolve(fixtureRoot, "valid", name));
      expect(validateRuntimeSceneDocument(doc, sourceManifest, schema), name).toEqual([]);
    }
  });

  it("rejects every shared Runtime Scene invalid fixture", () => {
    const names = readdirSync(resolve(fixtureRoot, "invalid")).filter((name) => name.startsWith("runtime-scene.v0.1.") && name.endsWith(".invalid.json"));
    expect(names.length).toBeGreaterThanOrEqual(21);
    for (const name of names) {
      const doc = readFixture(resolve(fixtureRoot, "invalid", name));
      expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).length, name).toBeGreaterThan(0);
    }
  });

  it("rejects a trailing line feed after a schema-pattern identifier", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    doc.scene_id += "\n";
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "SCHEMA_PATTERN")).toBe(true);
  });

  it("rejects duplicate source asset IDs once, independent of object count", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    const duplicateManifest = structuredClone(sourceManifest);
    const assetId = doc.objects[0].asset_ref.asset_id;
    duplicateManifest.assets.push({ asset_id: assetId, manifest_uri: "assets/replacement.asset.json" });
    doc.objects.push(structuredClone(doc.objects[0]));
    const issues = validateRuntimeSceneDocument(doc, duplicateManifest, schema);
    const codes = issues.map((issue) => issue.code);
    expect(codes).toContain("RT_SOURCE_ASSET_ID_DUPLICATE");
    expect(issues.filter((issue) => issue.code === "RT_SOURCE_ASSET_ID_DUPLICATE")).toHaveLength(1);
    expect(codes).toContain("RT_ASSET_REF_MANIFEST_MISMATCH");
  });

  it("does not match missing asset IDs against malformed source registry entries", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    delete doc.objects[0].asset_ref.asset_id;
    const malformedManifest = structuredClone(sourceManifest);
    malformedManifest.assets = [{ manifest_uri: doc.objects[0].asset_ref.manifest_uri }];
    const codes = validateRuntimeSceneDocument(doc, malformedManifest, schema).map((issue) => issue.code);
    expect(codes).toContain("RT_ASSET_REF_UNKNOWN");
  });

  it("does not emit a dangling-parent diagnostic when the required parent field is absent", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    delete (doc.objects[0] as unknown as Record<string, unknown>).parent_object_id;
    const codes = validateRuntimeSceneDocument(doc, sourceManifest, schema).map((issue) => issue.code);
    expect(codes).toContain("SCHEMA_REQUIRED");
    expect(codes).not.toContain("RT_PARENT_DANGLING");
  });

  it("validates deep parent chains without call-stack overflow", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    const template = doc.objects[0];
    doc.objects = Array.from({ length: 2500 }, (_, index) => ({
      ...structuredClone(template),
      object_id: `obj_${index.toString(16).padStart(32, "0")}`,
      parent_object_id: index === 0 ? null : `obj_${(index - 1).toString(16).padStart(32, "0")}`,
    }));
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema)).toEqual([]);
    doc.objects[0].parent_object_id = doc.objects[doc.objects.length - 1].object_id;
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_GRAPH_CYCLE")).toBe(true);
  });

  it("checks real calendar timestamps and the 14-hour offset limit", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    for (const timestamp of ["2024-02-29T23:59:59+14:00", "2026-12-21T12:00:00-05:30"]) {
      doc.version.created_at = timestamp;
      expect(validateRuntimeSceneDocument(doc, sourceManifest, schema)).toEqual([]);
    }
    for (const timestamp of ["2026-02-30T12:00:00Z", "2025-02-29T12:00:00Z", "2026-12-21T24:00:00Z", "2026-12-21T25:00:00Z", "2026-12-21T12:00:00+14:01", "2026-12-21T12:00:00+15:00", "2026-12-21T12:00:00+08:60"]) {
      doc.version.created_at = timestamp;
      expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_TIMESTAMP_INVALID")).toBe(true);
    }
  });

  it("uses the same quaternion unit tolerance boundary as Python", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    doc.objects[0].local_transform.rotation = [1 + 0.5e-6, 0, 0, 0];
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_QUATERNION_NOT_UNIT")).toBe(false);
    doc.objects[0].local_transform.rotation = [1 + 1.5e-6, 0, 0, 0];
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_QUATERNION_NOT_UNIT")).toBe(true);
  });

  it("enforces scale status/unit pairs and rejects zero scene versions", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    doc.version.scene_version = "v0000";
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_SCENE_VERSION_ZERO")).toBe(true);
    doc.version.scene_version = "v0001";
    doc.coordinate_system.unit = "m";
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_SCALE_STATUS_UNIT_CONFLICT")).toBe(true);
  });

  it("handles oversized scene-version digit strings without numeric coercion", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    doc.version.scene_version = `v${"1".repeat(5000)}`;
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_SCENE_VERSION_ZERO")).toBe(false);
    doc.version.scene_version = `v${"0".repeat(5000)}`;
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_SCENE_VERSION_ZERO")).toBe(true);
  });

  it("does not treat prototype-named scale statuses as known enum values", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    (doc as unknown as { scale_status: string }).scale_status = "toString";
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "RT_SCALE_STATUS_UNIT_CONFLICT")).toBe(false);
  });

  it("rejects prototype-named additional properties", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    Object.assign(doc, JSON.parse('{"toString":"unexpected"}'));
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "SCHEMA_ADDITIONAL_PROPERTY")).toBe(true);
  });

  it("counts Unicode code points for schema string limits", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    doc.name = "😀".repeat(200);
    doc.objects[0].name = "😀".repeat(200);
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema)).toEqual([]);
    doc.name = "😀".repeat(257);
    expect(validateRuntimeSceneDocument(doc, sourceManifest, schema).some((issue) => issue.code === "SCHEMA_MAX_LENGTH")).toBe(true);
  });
});

describe("Runtime Scene migration extension point", () => {
  it("accepts an unchanged v1 document and fails closed for unsupported versions", () => {
    const doc = readFixture(resolve(fixtureRoot, "valid", "runtime-scene.v0.1.valid.json"));
    expect(migrateRuntimeSceneDocument(doc, 1, 1)).toBe(doc);
    expect(() => migrateRuntimeSceneDocument({ ...doc, schema_version: true }, 1, 1)).toThrow(RuntimeSceneMigrationError);
    expect(() => migrateRuntimeSceneDocument(doc, Number.NaN, 1)).toThrow(RuntimeSceneMigrationError);
    try {
      migrateRuntimeSceneDocument(doc, 0, 1);
      throw new Error("expected migration to fail");
    } catch (error) {
      expect(error).toBeInstanceOf(RuntimeSceneMigrationError);
      expect((error as RuntimeSceneMigrationError).code).toBe("RT_MIGRATION_UNSUPPORTED");
    }
  });
});
