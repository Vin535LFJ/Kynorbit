import * as THREE from "three";

export const REFERENCE_GRID_NAME = "reference-grid";
export const REFERENCE_GRID_MAX_DIVISIONS = 100;

export interface ReferenceGridBounds {
  min: [number, number, number];
  max: [number, number, number];
}

export interface ReferenceGridLayout {
  /** Full grid width/depth in meters (square grid). */
  size: number;
  /** Number of cells per side. */
  divisions: number;
  /** Cell size in meters (1 m unless the scene footprint is very large). */
  cellSize: number;
  /** XZ center of the grid in Runtime Scene coordinates. */
  center: [number, number];
  /** Y coordinate of the grid plane: the lowest scene bound (floor reference). */
  floorY: number;
}

export function computeReferenceGridLayout(bounds: ReferenceGridBounds): ReferenceGridLayout {
  const extentX = Math.max(0, bounds.max[0] - bounds.min[0]);
  const extentZ = Math.max(0, bounds.max[2] - bounds.min[2]);
  const extent = Math.max(extentX, extentZ, 1);
  let cellSize = 1;
  while (Math.ceil(extent / cellSize) > REFERENCE_GRID_MAX_DIVISIONS) {
    cellSize *= 2;
  }
  const divisions = Math.max(2, Math.ceil(extent / cellSize));
  return {
    size: divisions * cellSize,
    divisions,
    cellSize,
    center: [(bounds.min[0] + bounds.max[0]) / 2, (bounds.min[2] + bounds.max[2]) / 2],
    floorY: bounds.min[1],
  };
}

/**
 * Viewer reference grid: a display-only helper that is NOT a Scene Asset.
 * It is hidden by default so it never obscures reconstruction assets, and it is
 * never added to `loadedObjects`, the Layers panel, or any object/quality count.
 */
export function createReferenceGrid(bounds: ReferenceGridBounds, enabled = false): THREE.GridHelper {
  const layout = computeReferenceGridLayout(bounds);
  const grid = new THREE.GridHelper(layout.size, layout.divisions, 0x4a6078, 0x2a3a4a);
  grid.name = REFERENCE_GRID_NAME;
  grid.position.set(layout.center[0], layout.floorY, layout.center[1]);
  grid.visible = enabled;
  const material = grid.material as THREE.LineBasicMaterial;
  material.transparent = true;
  material.opacity = 0.55;
  material.depthWrite = false;
  grid.userData.referenceGrid = { ...layout, isSceneAsset: false };
  return grid;
}
