import * as THREE from "three";

export interface RuntimeSceneObject {
  object_id: string;
  name?: string;
  asset_ref: { asset_id: string; manifest_uri: string };
  parent_object_id: string | null;
  local_transform: {
    translation: [number, number, number];
    rotation: [number, number, number, number];
    scale: [number, number, number];
  };
  visible: boolean;
}

export interface RuntimeSceneLike {
  scene_id: string;
  version: { scene_version: string };
  scale_status: string;
  scale_source?: string;
  coordinate_system: { up_axis: string; unit: string; frame_id: string };
  objects: RuntimeSceneObject[];
}

export interface RuntimeObjectRecord {
  objectId: string;
  assetId: string;
  object: THREE.Group;
  visible: boolean;
}

export function instantiateRuntimeScene(
  document: RuntimeSceneLike,
  assetTemplates: Map<string, THREE.Object3D>,
): { root: THREE.Group; records: RuntimeObjectRecord[] } {
  const root = new THREE.Group();
  root.name = document.scene_id;
  const groups = new Map<string, THREE.Group>();
  const records: RuntimeObjectRecord[] = [];

  for (const item of document.objects) {
    if (groups.has(item.object_id)) {
      throw new Error(`RT_OBJECT_ID_DUPLICATE ${item.object_id}`);
    }
    const group = new THREE.Group();
    group.name = item.name ?? item.object_id;
    group.userData.objectId = item.object_id;
    group.userData.assetId = item.asset_ref.asset_id;
    group.position.fromArray(item.local_transform.translation);
    const [w, x, y, z] = item.local_transform.rotation;
    group.quaternion.set(x, y, z, w);
    group.scale.fromArray(item.local_transform.scale);
    group.visible = item.visible;

    const template = assetTemplates.get(item.asset_ref.asset_id);
    if (template) group.add(template.clone(true));
    groups.set(item.object_id, group);
    records.push({
      objectId: item.object_id,
      assetId: item.asset_ref.asset_id,
      object: group,
      visible: item.visible,
    });
  }

  for (const item of document.objects) {
    const group = groups.get(item.object_id);
    if (!group) throw new Error(`RT_OBJECT_GROUP_MISSING ${item.object_id}`);
    if (item.parent_object_id === null) {
      root.add(group);
      continue;
    }
    const parent = groups.get(item.parent_object_id);
    if (!parent) throw new Error(`RT_PARENT_DANGLING ${item.parent_object_id}`);
    parent.add(group);
  }

  for (const template of assetTemplates.values()) template.removeFromParent();
  return { root, records };
}
