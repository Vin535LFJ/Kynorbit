import { describe, expect, it } from "vitest";
import { ViewerError, normalizePackageBase, resolvePackageUri, validateRelativeUri } from "../src/security";

describe("relative URI safety", () => {
  it("accepts conservative nested relative URIs", () => {
    expect(validateRelativeUri("assets/independent-2400-fused.ply")).toBe("assets/independent-2400-fused.ply");
    expect(resolvePackageUri("http://localhost:4173/package/", "reports/quality-mesh.json")).toBe(
      "http://localhost:4173/package/reports/quality-mesh.json",
    );
  });

  it("rejects absolute, scheme, backslash, traversal and encoded URIs", () => {
    const unsafe = [
      "/etc/passwd",
      "C:/Windows/win.ini",
      "file:///etc/passwd",
      "assets\\mesh.glb",
      "../outside.txt",
      "assets/../../outside.txt",
      "assets/%2e%2e/outside.txt",
      "assets//mesh.glb",
      "",
    ];
    for (const uri of unsafe) {
      expect(() => validateRelativeUri(uri), uri).toThrow(ViewerError);
    }
  });

  it("rejects unsafe package bases", () => {
    expect(() => normalizePackageBase("package/")).toThrow(ViewerError);
    expect(() => normalizePackageBase("/package/../")).toThrow(ViewerError);
    expect(normalizePackageBase("/package/")).toBe("/package/");
  });
});
