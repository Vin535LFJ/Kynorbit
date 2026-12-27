import { describe, expect, it } from "vitest";
import * as THREE from "three";
import {
  projectReferenceAxes,
  REFERENCE_AXIS_DEFINITIONS,
} from "../src/reference-axes";

describe("reference axes projection", () => {
  it("maps world axes into an identity camera frame", () => {
    const directions = projectReferenceAxes(new THREE.Quaternion());
    expect(directions.x).toEqual({ x: 1, y: 0, depth: 0 });
    expect(directions.y).toEqual({ x: 0, y: 1, depth: 0 });
    expect(directions.z).toEqual({ x: 0, y: 0, depth: 1 });
  });

  it("rotates projected axes with a half-turn camera rotation", () => {
    const rotation = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);
    const directions = projectReferenceAxes(rotation);
    expect(directions.x.x).toBeCloseTo(-1, 6);
    expect(directions.x.y).toBeCloseTo(0, 6);
    expect(directions.y.y).toBeCloseTo(1, 6);
    expect(directions.z.depth).toBeCloseTo(-1, 6);
  });

  it("defines exactly X, Y and Z with stable colors", () => {
    expect(REFERENCE_AXIS_DEFINITIONS.map(({ name, label }) => [name, label])).toEqual([
      ["x", "X"],
      ["y", "Y"],
      ["z", "Z"],
    ]);
    expect(new Set(REFERENCE_AXIS_DEFINITIONS.map(({ color }) => color)).size).toBe(3);
  });
});
