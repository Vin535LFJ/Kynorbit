import * as THREE from "three";

export type ReferenceAxisName = "x" | "y" | "z";

export interface ReferenceAxisDirection {
  x: number;
  y: number;
  depth: number;
}

export type ReferenceAxisDirections = Record<ReferenceAxisName, ReferenceAxisDirection>;

export const REFERENCE_AXIS_DEFINITIONS = [
  { name: "x", label: "X", color: "#ff6259", world: new THREE.Vector3(1, 0, 0) },
  { name: "y", label: "Y", color: "#54d67b", world: new THREE.Vector3(0, 1, 0) },
  { name: "z", label: "Z", color: "#5aa9ff", world: new THREE.Vector3(0, 0, 1) },
] as const;

function roundDirection(value: number): number {
  return Math.round(value * 1_000_000) / 1_000_000;
}

/**
 * Projects world-space unit axes into camera space for a display-only orientation gizmo.
 * Camera-space +X points right, +Y points up, and +Z points toward the viewer.
 */
export function projectReferenceAxes(cameraQuaternion: THREE.Quaternion): ReferenceAxisDirections {
  const inverseCameraRotation = cameraQuaternion.clone().invert();
  const project = (worldAxis: THREE.Vector3): ReferenceAxisDirection => {
    const direction = worldAxis.clone().applyQuaternion(inverseCameraRotation);
    return {
      x: roundDirection(direction.x),
      y: roundDirection(direction.y),
      depth: roundDirection(direction.z),
    };
  };
  return {
    x: project(REFERENCE_AXIS_DEFINITIONS[0].world),
    y: project(REFERENCE_AXIS_DEFINITIONS[1].world),
    z: project(REFERENCE_AXIS_DEFINITIONS[2].world),
  };
}
