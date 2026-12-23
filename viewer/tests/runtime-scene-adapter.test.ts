import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { instantiateRuntimeScene, type RuntimeSceneLike } from "../src/runtime-scene-adapter";

function document(objects: RuntimeSceneLike["objects"]): RuntimeSceneLike {
  return {
    scene_id: "runtime-fixture",
    version: { scene_version: "v0001" },
    scale_status: "UNKNOWN",
    coordinate_system: { frame_id: "runtime_y", up_axis: "+Y", unit: "unknown" },
    objects,
  };
}

function item(id: string, assetId: string, parent: string | null, x: number, visible = true) {
  return {
    object_id: id,
    name: id,
    asset_ref: { asset_id: assetId, manifest_uri: `assets/${assetId}.json` },
    parent_object_id: parent,
    local_transform: { translation: [x, 0, 0] as [number, number, number], rotation: [1, 0, 0, 0] as [number, number, number, number], scale: [1, 1, 1] as [number, number, number] },
    visible,
  };
}

describe("Runtime Scene Viewer adapter", () => {
  it("instantiates transforms, hierarchy and visibility from the document", () => {
    const template = new THREE.Group();
    template.add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial()));
    const result = instantiateRuntimeScene(document([
      item("obj_parent", "mesh", null, 2),
      item("obj_child", "mesh", "obj_parent", 3, false),
    ]), new Map([["mesh", template]]));

    expect(result.root.children).toHaveLength(1);
    const parent = result.root.children[0] as THREE.Group;
    expect(parent.position.x).toBe(2);
    expect(parent.children).toHaveLength(2); // asset instance + child Runtime Scene object
    const child = parent.children.find((candidate) => candidate.userData.objectId === "obj_child") as THREE.Group;
    expect(child).toBeDefined();
    expect(child.position.x).toBe(3);
    expect(child.visible).toBe(false);
    expect(result.records).toHaveLength(2);
    expect(template.parent).toBeNull();
  });

  it("creates independent instances when multiple objects reference one asset", () => {
    const template = new THREE.Group();
    template.add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial()));
    const result = instantiateRuntimeScene(document([
      item("obj_a", "mesh", null, 0),
      item("obj_b", "mesh", null, 4),
    ]), new Map([["mesh", template]]));
    expect(result.root.children).toHaveLength(2);
    expect(result.root.children[0]).not.toBe(result.root.children[1]);
    expect(result.root.children[0].children[0]).not.toBe(result.root.children[1].children[0]);
  });

  it("retains scene-graph nodes whose asset representation is not yet renderable", () => {
    const result = instantiateRuntimeScene(document([item("obj_unrendered", "unsupported", null, 0)]), new Map());
    expect(result.records).toHaveLength(1);
    expect(result.root.children).toHaveLength(1);
    expect(result.root.children[0].children).toHaveLength(0);
  });

  it("fails closed for dangling parent references", () => {
    expect(() => instantiateRuntimeScene(document([item("obj_child", "mesh", "missing", 0)]), new Map())).toThrow("RT_PARENT_DANGLING");
  });
});
