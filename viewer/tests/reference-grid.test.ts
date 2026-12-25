import { describe, expect, it } from "vitest";
import * as THREE from "three";
import {
  REFERENCE_GRID_MAX_DIVISIONS,
  REFERENCE_GRID_NAME,
  computeReferenceGridLayout,
  createReferenceGrid,
} from "../src/reference-grid";

describe("reference grid", () => {
  it("computes a 1 m-cell layout covering the scene footprint at the lowest bound", () => {
    const layout = computeReferenceGridLayout({ min: [-25.8, -5.3, -29.4], max: [15.8, 0.4, 10.3] });
    expect(layout.cellSize).toBe(1);
    expect(layout.divisions).toBe(42);
    expect(layout.size).toBe(42);
    expect(layout.center[0]).toBeCloseTo(-5.0, 6);
    expect(layout.center[1]).toBeCloseTo(-9.55, 6);
    expect(layout.floorY).toBe(-5.3);
  });

  it("caps divisions for very large footprints by doubling the cell size", () => {
    const layout = computeReferenceGridLayout({ min: [0, 0, 0], max: [250, 1, 10] });
    expect(layout.cellSize).toBe(4);
    expect(layout.divisions).toBe(63);
    expect(layout.divisions).toBeLessThanOrEqual(REFERENCE_GRID_MAX_DIVISIONS);
    expect(layout.size).toBe(252);
    expect(layout.floorY).toBe(0);
  });

  it("handles degenerate or tiny bounds without collapsing", () => {
    const layout = computeReferenceGridLayout({ min: [0, 0, 0], max: [0, 0, 0] });
    expect(layout.cellSize).toBe(1);
    expect(layout.divisions).toBe(2);
    expect(layout.size).toBe(2);
  });

  it("creates a hidden, non-asset GridHelper by default", () => {
    const grid = createReferenceGrid({ min: [-1, -2, -1], max: [1, 0, 1] });
    expect(grid).toBeInstanceOf(THREE.GridHelper);
    expect(grid.name).toBe(REFERENCE_GRID_NAME);
    expect(grid.visible).toBe(false);
    expect(grid.position.toArray()).toEqual([0, -2, 0]);
    expect(grid.userData.referenceGrid.isSceneAsset).toBe(false);
    expect(grid.userData.referenceGrid.size).toBe(2);
    expect(grid.userData.referenceGrid.divisions).toBe(2);
  });

  it("can be created enabled only through explicit opt-in", () => {
    const grid = createReferenceGrid({ min: [-1, -2, -1], max: [1, 0, 1] }, true);
    expect(grid.visible).toBe(true);
    grid.visible = false;
    expect(grid.visible).toBe(false);
  });
});
