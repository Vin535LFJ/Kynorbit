import { describe, expect, it } from "vitest";
import {
  layerCheckboxState,
  runtimeObjectDisplayState,
  type RuntimeVisibilityItem,
} from "../src/layer-visibility";

function item(objectId: string, assetId: string, parent: string | null = null, visible = true): RuntimeVisibilityItem {
  return {
    object_id: objectId,
    parent_object_id: parent,
    visible,
    asset_ref: { asset_id: assetId },
  };
}

describe("Runtime Scene visibility display sync", () => {
  it("keeps visibility state independent for repeated instances of the same asset", () => {
    const items = [
      item("obj_a", "mesh-a", null, true),
      item("obj_b", "mesh-a", null, false),
      item("obj_c", "mesh-b", null, true),
    ];
    const nodes = [
      { assetId: "mesh-a", objectId: "obj_a", visible: true },
      { assetId: "mesh-a", objectId: "obj_b", visible: false },
      { assetId: "mesh-b", objectId: "obj_c", visible: true },
    ];
    const renderable = new Set(["mesh-a", "mesh-b"]);
    expect(runtimeObjectDisplayState(items[0], items, nodes, renderable)).toBe("visible");
    expect(runtimeObjectDisplayState(items[1], items, nodes, renderable)).toBe("hidden");
    expect(runtimeObjectDisplayState(items[2], items, nodes, renderable)).toBe("visible");
  });

  it("reflects live node visibility after a layer toggle instead of static manifest flags", () => {
    const items = [item("obj_a", "mesh-a"), item("obj_b", "mesh-b")];
    const nodes = [
      { assetId: "mesh-a", objectId: "obj_a", visible: false },
      { assetId: "mesh-b", objectId: "obj_b", visible: true },
    ];
    const renderable = new Set(["mesh-a", "mesh-b"]);
    expect(runtimeObjectDisplayState(items[0], items, nodes, renderable)).toBe("hidden");
    expect(runtimeObjectDisplayState(items[1], items, nodes, renderable)).toBe("visible");
  });

  it("hides a child when an ancestor object is hidden", () => {
    const items = [item("parent", "mesh-a", null, true), item("child", "mesh-b", "parent", true)];
    const nodes = [
      { assetId: "mesh-a", objectId: "parent", visible: false },
      { assetId: "mesh-b", objectId: "child", visible: true },
    ];
    expect(runtimeObjectDisplayState(items[1], items, nodes, new Set(["mesh-a", "mesh-b"]))).toBe("hidden");
  });

  it("reports unsupported assets as not rendered and disables their checkboxes", () => {
    const items = [item("obj_ply", "poisson-ply"), item("obj_glb", "preview-glb")];
    const nodes = [
      { assetId: "poisson-ply", objectId: "obj_ply", visible: true },
      { assetId: "preview-glb", objectId: "obj_glb", visible: true },
    ];
    const renderable = new Set(["preview-glb"]);
    expect(runtimeObjectDisplayState(items[0], items, nodes, renderable)).toBe("not rendered");
    expect(runtimeObjectDisplayState(items[1], items, nodes, renderable)).toBe("visible");
    expect(layerCheckboxState("poisson-ply", nodes, renderable)).toEqual({
      enabled: false,
      checked: false,
      indeterminate: false,
    });
  });

  it("initializes layer checkboxes from Runtime Scene object visibility including partial selection", () => {
    const renderable = new Set(["mesh-a"]);
    const allHidden = [{ assetId: "mesh-a", objectId: "obj_a", visible: false }];
    expect(layerCheckboxState("mesh-a", allHidden, renderable)).toEqual({
      enabled: true,
      checked: false,
      indeterminate: false,
    });
    const mixed = [
      { assetId: "mesh-a", objectId: "obj_a", visible: true },
      { assetId: "mesh-a", objectId: "obj_b", visible: false },
    ];
    expect(layerCheckboxState("mesh-a", mixed, renderable)).toEqual({
      enabled: true,
      checked: false,
      indeterminate: true,
    });
  });
});
