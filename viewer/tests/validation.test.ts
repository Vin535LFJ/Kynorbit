import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { validateAssetManifest, validateQualityReport, validateSceneManifest } from "../src/validation";
import { ViewerError } from "../src/security";

const fixtures = resolve(__dirname, "..", "..", "schemas", "fixtures");

function load(relative: string): unknown {
  return JSON.parse(readFileSync(resolve(fixtures, relative), "utf-8"));
}

describe("viewer manifest validation", () => {
  it("accepts valid scene, asset and quality fixtures", () => {
    expect(validateSceneManifest(load("valid/scene-manifest.valid.json")).scene_id).toBe("fixture-delivery-area");
    expect(validateAssetManifest(load("valid/asset-manifest.pointcloud.valid.json")).representation_type).toBe("point_cloud");
    expect(validateAssetManifest(load("valid/asset-manifest.mesh.valid.json")).is_derived).toBe(true);
    expect(validateQualityReport(load("valid/quality-report.pointcloud.valid.json")).evaluated_representation).toBe("point_cloud");
    expect(validateQualityReport(load("valid/quality-report.mesh.valid.json")).evaluated_representation).toBe("mesh");
  });

  it("rejects invalid scene, asset and quality fixtures", () => {
    expect(() => validateSceneManifest(load("invalid/scene-manifest.missing-coordinate-system.invalid.json"))).toThrow(ViewerError);
    expect(() => validateAssetManifest(load("invalid/asset-manifest.unknown-representation.invalid.json"))).toThrow(ViewerError);
    expect(() => validateQualityReport(load("invalid/quality-report.pointcloud-f1-on-mesh.invalid.json"))).toThrow(ViewerError);
  });

  it("rejects unsupported schema versions", () => {
    const scene = load("valid/scene-manifest.valid.json") as Record<string, unknown>;
    expect(() => validateSceneManifest({ ...scene, schema_version: 2 })).toThrow(/SCHEMA_VERSION_UNSUPPORTED/);
  });
});
