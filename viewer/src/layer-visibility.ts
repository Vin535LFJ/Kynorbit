export interface RuntimeVisibilityItem {
  object_id: string;
  parent_object_id: string | null;
  visible: boolean;
  asset_ref: { asset_id: string };
}

export interface LoadedVisibilityNode {
  assetId: string;
  objectId?: string;
  visible: boolean;
}

export type RuntimeObjectDisplayState = "visible" | "hidden" | "not rendered";

export interface LayerCheckboxState {
  enabled: boolean;
  checked: boolean;
  indeterminate: boolean;
}

/**
 * Display state shown in the Runtime Scene panel.
 * - Assets not rendered by Viewer (unsupported/error) are reported as "not rendered".
 * - Renderable objects reflect the live scene-graph node visibility (including toggles and ancestors).
 */
export function runtimeObjectDisplayState(
  item: RuntimeVisibilityItem,
  allItems: readonly RuntimeVisibilityItem[],
  loadedNodes: readonly LoadedVisibilityNode[],
  renderableAssetIds: ReadonlySet<string>,
): RuntimeObjectDisplayState {
  if (!renderableAssetIds.has(item.asset_ref.asset_id)) return "not rendered";

  const loadedByObjectId = new Map<string, LoadedVisibilityNode>();
  for (const node of loadedNodes) {
    if (node.objectId) loadedByObjectId.set(node.objectId, node);
  }
  const itemsById = new Map<string, RuntimeVisibilityItem>();
  for (const candidate of allItems) itemsById.set(candidate.object_id, candidate);

  let current: RuntimeVisibilityItem | undefined = item;
  const visited = new Set<string>();
  while (current && !visited.has(current.object_id)) {
    visited.add(current.object_id);
    const loaded = loadedByObjectId.get(current.object_id);
    const effectiveVisible = loaded ? loaded.visible : current.visible;
    if (!effectiveVisible) return "hidden";
    current = current.parent_object_id ? itemsById.get(current.parent_object_id) : undefined;
  }
  return "visible";
}

/**
 * Aggregate checkbox state for a Layer card across all Runtime Scene instances of one asset.
 */
export function layerCheckboxState(
  assetId: string,
  loadedNodes: readonly LoadedVisibilityNode[],
  renderableAssetIds: ReadonlySet<string>,
): LayerCheckboxState {
  if (!renderableAssetIds.has(assetId)) {
    return { enabled: false, checked: false, indeterminate: false };
  }
  const nodes = loadedNodes.filter((node) => node.assetId === assetId);
  if (nodes.length === 0) {
    return { enabled: false, checked: false, indeterminate: false };
  }
  const visibleCount = nodes.filter((node) => node.visible).length;
  return {
    enabled: true,
    checked: visibleCount === nodes.length,
    indeterminate: visibleCount > 0 && visibleCount < nodes.length,
  };
}
