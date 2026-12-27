import * as THREE from "three";

export interface LayerDisplayState {
  opacity: number;
  color: string;
  useSourceColors: boolean;
  useSourceOpacity: boolean;
}

const HEX_COLOR = /^#[0-9a-f]{6}$/i;

export function clampLayerOpacity(value: number): number {
  if (!Number.isFinite(value)) return 1;
  return Math.min(1, Math.max(0, value));
}

export function normalizeLayerColor(value: string, fallback = "#ffffff"): string {
  return HEX_COLOR.test(value) ? value.toLowerCase() : fallback.toLowerCase();
}

type DisplayMaterial = THREE.Material & {
  color?: THREE.Color;
  vertexColors?: boolean;
};

interface DisplayMaterialBaseline {
  color?: THREE.Color;
  vertexColors: boolean;
  opacity: number;
  transparent: boolean;
  depthWrite: boolean;
}

function eachDisplayMaterial(root: THREE.Object3D, visit: (material: DisplayMaterial) => void): void {
  root.traverse((object) => {
    const renderable = object as THREE.Mesh | THREE.Points;
    const materials = Array.isArray(renderable.material) ? renderable.material : [renderable.material];
    for (const material of materials) {
      if (material instanceof THREE.Material) visit(material as DisplayMaterial);
    }
  });
}

function getBaseline(material: DisplayMaterial): DisplayMaterialBaseline {
  const stored = material.userData.kynorbitDisplayBaseline as DisplayMaterialBaseline | undefined;
  if (stored) return stored;
  const baseline: DisplayMaterialBaseline = {
    color: material.color instanceof THREE.Color ? material.color.clone() : undefined,
    vertexColors: Boolean(material.vertexColors),
    opacity: material.opacity,
    transparent: material.transparent,
    depthWrite: material.depthWrite,
  };
  material.userData.kynorbitDisplayBaseline = baseline;
  return baseline;
}

export function readLayerDisplayBaseline(
  root: THREE.Object3D,
  fallbackColor = "#ffffff",
): Pick<LayerDisplayState, "opacity" | "color"> {
  let opacity = 1;
  let color = normalizeLayerColor(fallbackColor);
  let found = false;
  eachDisplayMaterial(root, (material) => {
    if (found) return;
    found = true;
    opacity = clampLayerOpacity(material.opacity);
    if (material.color instanceof THREE.Color) color = `#${material.color.getHexString()}`;
  });
  return { opacity, color };
}

/**
 * Applies display-only material overrides. Geometry, transforms and visibility remain untouched.
 * Source color and opacity modes restore each material's Viewer-loaded baseline.
 */
export function applyLayerDisplay(root: THREE.Object3D, state: LayerDisplayState): void {
  const opacity = clampLayerOpacity(state.opacity);
  const color = normalizeLayerColor(state.color);
  eachDisplayMaterial(root, (material) => {
    const baseline = getBaseline(material);
    if (material.color instanceof THREE.Color) {
      if (state.useSourceColors && baseline.color) material.color.copy(baseline.color);
      else material.color.set(color);
    }
    if ("vertexColors" in material) {
      material.vertexColors = state.useSourceColors ? baseline.vertexColors : false;
    }
    material.opacity = state.useSourceOpacity ? baseline.opacity : opacity;
    material.transparent = state.useSourceOpacity
      ? baseline.transparent
      : material.opacity < 1 || baseline.transparent;
    material.depthWrite = state.useSourceOpacity
      ? baseline.depthWrite
      : material.opacity < 1
        ? false
        : baseline.depthWrite;
    material.needsUpdate = true;
  });
}
