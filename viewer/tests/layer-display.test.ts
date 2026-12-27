import { describe, expect, it } from "vitest";
import * as THREE from "three";
import {
  applyLayerDisplay,
  clampLayerOpacity,
  normalizeLayerColor,
  readLayerDisplayBaseline,
} from "../src/layer-display";

describe("display-only layer controls", () => {
  it("changes opacity, color and source-color mode without touching transforms or visibility", () => {
    const pointsMaterial = new THREE.PointsMaterial({ color: 0xffffff, vertexColors: true });
    const meshMaterial = new THREE.MeshStandardMaterial({ color: 0xcfd8e3, vertexColors: true });
    const points = new THREE.Points(new THREE.BufferGeometry(), pointsMaterial);
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), meshMaterial);
    const root = new THREE.Group();
    points.position.set(1, 2, 3);
    points.visible = false;
    root.add(points, mesh);

    applyLayerDisplay(root, {
      opacity: 0.55,
      color: "#FF8A4C",
      useSourceColors: false,
      useSourceOpacity: false,
    });

    for (const material of [pointsMaterial, meshMaterial]) {
      expect(material.color.getHexString()).toBe("ff8a4c");
      expect(material.opacity).toBe(0.55);
      expect(material.transparent).toBe(true);
      expect(material.depthWrite).toBe(false);
      expect(material.vertexColors).toBe(false);
    }
    expect(points.position.toArray()).toEqual([1, 2, 3]);
    expect(points.visible).toBe(false);
  });

  it("restores each material's Viewer-loaded color and rendering state on reset", () => {
    const material = new THREE.PointsMaterial({
      color: 0x123456,
      vertexColors: true,
      opacity: 0.7,
      transparent: true,
      depthWrite: false,
    });
    const points = new THREE.Points(new THREE.BufferGeometry(), material);
    expect(readLayerDisplayBaseline(points)).toEqual({ opacity: 0.7, color: "#123456" });
    applyLayerDisplay(points, {
      opacity: 0.4,
      color: "#00ff00",
      useSourceColors: false,
      useSourceOpacity: false,
    });
    applyLayerDisplay(points, {
      opacity: 0.7,
      color: "#123456",
      useSourceColors: true,
      useSourceOpacity: true,
    });

    expect(material.color.getHexString()).toBe("123456");
    expect(material.opacity).toBe(0.7);
    expect(material.transparent).toBe(true);
    expect(material.depthWrite).toBe(false);
    expect(material.vertexColors).toBe(true);
  });

  it("keeps independent Viewer-loaded baselines for multi-material meshes", () => {
    const first = new THREE.MeshStandardMaterial({
      color: 0x112233,
      opacity: 0.8,
      transparent: true,
      depthWrite: false,
    });
    const second = new THREE.MeshStandardMaterial({
      color: 0x445566,
      opacity: 0.6,
      transparent: true,
      depthWrite: true,
    });
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), [first, second]);
    expect(readLayerDisplayBaseline(mesh)).toEqual({ opacity: 0.8, color: "#112233" });

    applyLayerDisplay(mesh, {
      opacity: 0.35,
      color: "#00ff00",
      useSourceColors: false,
      useSourceOpacity: false,
    });
    expect(first.color.getHexString()).toBe("00ff00");
    expect(second.color.getHexString()).toBe("00ff00");

    applyLayerDisplay(mesh, {
      opacity: 0.8,
      color: "#112233",
      useSourceColors: true,
      useSourceOpacity: true,
    });
    expect(first.color.getHexString()).toBe("112233");
    expect(first.opacity).toBe(0.8);
    expect(first.depthWrite).toBe(false);
    expect(second.color.getHexString()).toBe("445566");
    expect(second.opacity).toBe(0.6);
    expect(second.depthWrite).toBe(true);
  });

  it("preserves a non-vertex-colored point cloud's original fallback color", () => {
    const material = new THREE.PointsMaterial({ color: 0x66ccff, vertexColors: false });
    const points = new THREE.Points(new THREE.BufferGeometry(), material);
    const baseline = readLayerDisplayBaseline(points);
    expect(baseline).toEqual({ opacity: 1, color: "#66ccff" });

    applyLayerDisplay(points, {
      ...baseline,
      useSourceColors: true,
      useSourceOpacity: true,
    });
    expect(material.color.getHexString()).toBe("66ccff");
    expect(material.vertexColors).toBe(false);
  });

  it("normalizes invalid display values", () => {
    expect(clampLayerOpacity(Number.NaN)).toBe(1);
    expect(clampLayerOpacity(-2)).toBe(0);
    expect(clampLayerOpacity(4)).toBe(1);
    expect(normalizeLayerColor("#AABBCC")).toBe("#aabbcc");
    expect(normalizeLayerColor("not-a-color", "#123456")).toBe("#123456");
  });
});
