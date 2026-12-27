import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { parseGlb } from "./loaders/glb";
import { parsePointCloudPly } from "./loaders/ply";
import { ViewerError, normalizePackageBase, resolvePackageUri } from "./security";
import runtimeSceneSchema from "../../schemas/runtime-scene-v0.1.schema.json";
import { instantiateRuntimeScene, type RuntimeSceneLike } from "./runtime-scene-adapter";
import { createReferenceGrid, type ReferenceGridBounds, type ReferenceGridLayout } from "./reference-grid";
import { layerCheckboxState, runtimeObjectDisplayState } from "./layer-visibility";
import {
  applyLayerDisplay,
  clampLayerOpacity,
  normalizeLayerColor,
  readLayerDisplayBaseline,
  type LayerDisplayState,
} from "./layer-display";
import {
  projectReferenceAxes,
  REFERENCE_AXIS_DEFINITIONS,
  type ReferenceAxisName,
} from "./reference-axes";
import { validateRuntimeSceneDocument } from "./scene/scene-document";
import type { AssetLoadState, AssetManifest, QualityReport, SceneManifest, ViewerState } from "./types";
import { validateAssetManifest, validateQualityReport, validateSceneManifest } from "./validation";

const state: ViewerState = {
  status: "loading",
  webgl2: false,
  packageBase: "",
  assets: [],
  qualityReportCount: 0,
  errors: [],
  warnings: [],
  layerDisplay: {},
  referenceAxes: {
    visible: true,
    isSceneAsset: false,
    countedInObjectCount: false,
    labels: ["X", "Y", "Z"],
  },
};
window.__KYNORBIT_STATE__ = state;

function mustElement<T extends HTMLElement>(id: string): T {
  const element = document.getElementById(id);
  if (!element) {
    throw new Error(`missing DOM element: ${id}`);
  }
  return element as T;
}

const canvas = mustElement<HTMLCanvasElement>("viewport");
const errorPanel = mustElement<HTMLDivElement>("error-panel");
const sceneTitle = mustElement<HTMLDivElement>("scene-title");
const sceneMeta = mustElement<HTMLDivElement>("scene-meta");
const layersContainer = mustElement<HTMLDivElement>("layers");
const runtimeSceneContainer = mustElement<HTMLDivElement>("runtime-scene");
const qualityContainer = mustElement<HTMLDivElement>("quality");
const performanceContainer = mustElement<HTMLDivElement>("performance");
const hud = mustElement<HTMLDivElement>("hud");
const axisGizmo = mustElement<HTMLDivElement>("axis-gizmo");
const axisCaption = mustElement<HTMLDivElement>("axis-caption");

function mustAxisElement<T extends Element>(axis: ReferenceAxisName, selector: string): T {
  const element = axisGizmo.querySelector<T>(`[data-axis="${axis}"] ${selector}`);
  if (!element) throw new Error(`missing axis gizmo element: ${axis} ${selector}`);
  return element;
}

const axisElements = new Map(
  REFERENCE_AXIS_DEFINITIONS.map(({ name }) => [
    name,
    {
      line: mustAxisElement<SVGLineElement>(name, "line"),
      marker: mustAxisElement<SVGCircleElement>(name, ".axis-depth-marker"),
      label: mustAxisElement<SVGTextElement>(name, "text"),
    },
  ]),
);

function escapeHtml(value: unknown): string {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function recordError(error: unknown): string {
  const message = error instanceof Error ? error.message : String(error);
  state.errors.push(message);
  errorPanel.classList.remove("hidden");
  errorPanel.textContent = state.errors.join("\n");
  return message;
}

function addWarning(message: string): void {
  state.warnings.push(message);
}

async function fetchJson(url: string, missingCode: string): Promise<unknown> {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) {
    throw new ViewerError(missingCode, `${url} returned HTTP ${response.status}`);
  }
  try {
    return await response.json();
  } catch (error) {
    throw new ViewerError("INVALID_JSON", `${url}: ${error instanceof Error ? error.message : String(error)}`);
  }
}

async function fetchJsonWithHash(url: string, missingCode: string): Promise<{ value: unknown; sha256: string }> {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) throw new ViewerError(missingCode, `${url} returned HTTP ${response.status}`);
  const buffer = await response.arrayBuffer();
  const digest = await sha256Hex(buffer);
  try {
    return { value: JSON.parse(new TextDecoder().decode(buffer)) as unknown, sha256: digest };
  } catch (error) {
    throw new ViewerError("INVALID_JSON", `${url}: ${error instanceof Error ? error.message : String(error)}`);
  }
}

async function fetchOptionalJson(url: string): Promise<unknown | null> {
  const response = await fetch(url, { cache: "no-store" });
  if (response.status === 404) return null;
  if (!response.ok) throw new ViewerError("RUNTIME_SCENE_FETCH_FAILED", `${url} returned HTTP ${response.status}`);
  try {
    return await response.json() as unknown;
  } catch (error) {
    throw new ViewerError("INVALID_JSON", `${url}: ${error instanceof Error ? error.message : String(error)}`);
  }
}

async function fetchBinary(url: string, expectedBytes: number): Promise<ArrayBuffer> {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) {
    throw new ViewerError("ASSET_FILE_MISSING", `${url} returned HTTP ${response.status}`);
  }
  const buffer = await response.arrayBuffer();
  if (buffer.byteLength !== expectedBytes) {
    throw new ViewerError(
      "ASSET_SIZE_MISMATCH",
      `${url}: expected ${expectedBytes} bytes, received ${buffer.byteLength}`,
    );
  }
  return buffer;
}

async function sha256Hex(buffer: ArrayBuffer): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  return Array.from(new Uint8Array(digest))
    .map((byte) => byte.toString(16).padStart(2, "0"))
    .join("");
}

function metaGrid(entries: Array<[string, string]>): string {
  return `<div class="kv">${entries
    .map(([key, value]) => `<div>${escapeHtml(key)}</div><div>${escapeHtml(value)}</div>`)
    .join("")}</div>`;
}

let renderer: THREE.WebGLRenderer;
let scene: THREE.Scene;
let camera: THREE.PerspectiveCamera;
let controls: OrbitControls;
let lastAxisCameraQuaternion = new THREE.Quaternion();
let initialCameraPosition = new THREE.Vector3();
let initialTarget = new THREE.Vector3();
let fitPending = true;
let gridHelper: THREE.GridHelper;

const loadedObjects: Array<{ assetId: string; object: THREE.Object3D; visible: boolean; objectId?: string }> = [];
const renderableAssetIds = new Set<string>();
const layerDisplayDefaults = new Map<string, LayerDisplayState>();
let activeRuntimeDocument: RuntimeSceneLike | null = null;

function setupRenderer(): void {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  const gl = renderer.getContext();
  state.webgl2 = typeof WebGL2RenderingContext !== "undefined" && gl instanceof WebGL2RenderingContext;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(canvas.clientWidth || 800, canvas.clientHeight || 600, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b0e12);
  camera = new THREE.PerspectiveCamera(50, (canvas.clientWidth || 800) / (canvas.clientHeight || 600), 0.01, 10000);
  camera.position.set(4, 4, 4);
  controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.enableRotate = true;
  controls.enableZoom = true;
  controls.enablePan = true;
  controls.addEventListener("change", () => syncCameraState());

  const hemisphere = new THREE.HemisphereLight(0xffffff, 0x334455, 1.4);
  scene.add(hemisphere);
  const directional = new THREE.DirectionalLight(0xffffff, 2.0);
  directional.position.set(10, 20, 15);
  scene.add(directional);
  gridHelper = createReferenceGrid({ min: [-1, -1, -1], max: [1, 1, 1] }, false);
  scene.add(gridHelper);
  syncReferenceGridState();

  window.addEventListener("resize", onResize);
  syncOrientationGizmo();
  syncCameraState();
  state.controls = { rotate: controls.enableRotate, zoom: controls.enableZoom, pan: controls.enablePan };
}

function onResize(): void {
  const width = canvas.clientWidth || 800;
  const height = canvas.clientHeight || 600;
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}

function syncCameraState(): void {
  state.camera = {
    position: [camera.position.x, camera.position.y, camera.position.z],
    target: [controls.target.x, controls.target.y, controls.target.z],
  };
  state.renderer = {
    width: renderer.domElement.width,
    height: renderer.domElement.height,
    pixelRatio: renderer.getPixelRatio(),
  };
  syncOrientationGizmo();
  hud.textContent = `WebGL2: ${state.webgl2 ? "yes" : "no"} · camera ${camera.position
    .toArray()
    .map((value) => value.toFixed(1))
    .join(", ")}`;
}

function setReferenceAxesContext(context: "Scene" | "Runtime", frameId: string, upAxis: string): void {
  if (!state.referenceAxes) return;
  state.referenceAxes.context = context;
  state.referenceAxes.frameId = frameId;
  state.referenceAxes.upAxis = upAxis;
  axisCaption.textContent = `${context} axes · ${upAxis} up`;
  axisGizmo.setAttribute(
    "aria-label",
    `${context} coordinate axes (${upAxis} up): X red, Y green, Z blue; filled endpoint points toward the camera, solid ring lies in the screen plane, dashed ring points away`,
  );
}

function syncOrientationGizmo(): void {
  if (!camera) return;
  if (state.referenceAxes?.screenDirections && lastAxisCameraQuaternion.angleTo(camera.quaternion) < 1e-6) return;
  lastAxisCameraQuaternion.copy(camera.quaternion);
  const directions = projectReferenceAxes(camera.quaternion);
  if (state.referenceAxes) state.referenceAxes.screenDirections = directions;
  const center = 50;
  const radius = 28;
  const fallbackOffsets: Record<ReferenceAxisName, [number, number]> = {
    x: [-15, -17],
    y: [0, -26],
    z: [15, -17],
  };
  for (const { name } of REFERENCE_AXIS_DEFINITIONS) {
    const elements = axisElements.get(name);
    if (!elements) continue;
    const direction = directions[name];
    const screenLength = Math.hypot(direction.x, direction.y);
    const endX = center + direction.x * radius;
    const endY = center - direction.y * radius;
    elements.line.setAttribute("x1", String(center));
    elements.line.setAttribute("y1", String(center));
    elements.line.setAttribute("x2", endX.toFixed(3));
    elements.line.setAttribute("y2", endY.toFixed(3));
    const [offsetX, offsetY] = fallbackOffsets[name];
    const labelX = screenLength < 0.16 ? center + offsetX : center + direction.x * 36;
    const labelY = screenLength < 0.16 ? center + offsetY : center - direction.y * 36;
    elements.label.setAttribute("x", labelX.toFixed(3));
    elements.label.setAttribute("y", labelY.toFixed(3));
    elements.marker.setAttribute("cx", endX.toFixed(3));
    elements.marker.setAttribute("cy", endY.toFixed(3));
    elements.marker.setAttribute("r", screenLength < 0.16 ? "5.5" : "3.2");
    elements.marker.classList.toggle("toward", direction.depth > 0.16);
    elements.marker.classList.toggle("in-plane", Math.abs(direction.depth) <= 0.16);
    elements.marker.classList.toggle("away", direction.depth < -0.16);
    elements.line.setAttribute("opacity", screenLength < 0.16 ? "0.35" : "1");
  }
}

function sceneBounds(includeHidden: boolean): THREE.Box3 {
  const box = new THREE.Box3();
  let hasObject = false;
  for (const item of loadedObjects) {
    if (!includeHidden && !item.visible) continue;
    const itemBox = new THREE.Box3().setFromObject(item.object);
    if (!itemBox.isEmpty()) {
      box.union(itemBox);
      hasObject = true;
    }
  }
  if (!hasObject) {
    box.set(new THREE.Vector3(-1, -1, -1), new THREE.Vector3(1, 1, 1));
  }
  return box;
}

function frameBox(box: THREE.Box3, direction: THREE.Vector3): void {
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const maxExtent = Math.max(size.x, size.y, size.z, 0.001);
  const distance = (maxExtent / 2) / Math.tan((camera.fov * Math.PI) / 360) * 1.35;
  camera.position.copy(center).addScaledVector(direction, distance);
  camera.near = Math.max(distance / 1000, 0.001);
  camera.far = distance * 100;
  camera.updateProjectionMatrix();
  controls.target.copy(center);
  controls.update();
}

function fitCameraToScene(): void {
  frameBox(sceneBounds(false), new THREE.Vector3(1, 0.75, 1).normalize());
  initialCameraPosition.copy(camera.position);
  initialTarget.copy(controls.target);
  syncCameraState();
}

const REVIEW_VIEW_DIRECTIONS: Record<string, [number, number, number]> = {
  iso: [1, 0.75, 1],
  front: [0, 0, 1],
  back: [0, 0, -1],
  left: [-1, 0, 0],
  right: [1, 0, 0],
  top: [0, 1, 0.05],
  bottom: [0, -1, 0.05],
};

function setReviewView(name: string): void {
  const direction = REVIEW_VIEW_DIRECTIONS[name];
  if (!direction) throw new Error(`Unknown review view: ${name}`);
  frameBox(sceneBounds(true), new THREE.Vector3(direction[0], direction[1], direction[2]).normalize());
  syncCameraState();
}

window.__KYNORBIT_VIEW__ = {
  views: Object.keys(REVIEW_VIEW_DIRECTIONS),
  setView: setReviewView,
  setGrid: setReferenceGridEnabled,
};

function syncReferenceGridState(): void {
  const layout = gridHelper.userData.referenceGrid as ReferenceGridLayout & { isSceneAsset: false };
  state.referenceGrid = {
    enabled: gridHelper.visible,
    isSceneAsset: false,
    countedInObjectCount: false,
    sizeMeters: layout.size,
    divisions: layout.divisions,
    cellSizeMeters: layout.cellSize,
    position: [gridHelper.position.x, gridHelper.position.y, gridHelper.position.z],
  };
}

function setReferenceGridEnabled(enabled: boolean): void {
  gridHelper.visible = enabled;
  const toggle = document.getElementById("toggle-grid") as HTMLInputElement | null;
  if (toggle) toggle.checked = enabled;
  syncReferenceGridState();
}

function configureReferenceGrid(bounds: ReferenceGridBounds): void {
  const enabled = gridHelper.visible;
  scene.remove(gridHelper);
  gridHelper.geometry.dispose();
  (gridHelper.material as THREE.Material).dispose();
  gridHelper = createReferenceGrid(bounds, enabled);
  scene.add(gridHelper);
  syncReferenceGridState();
}

function renderRuntimeSceneMeta(document: RuntimeSceneLike | null): void {
  activeRuntimeDocument = document;
  if (!document) {
    runtimeSceneContainer.textContent = "Legacy Scene Manifest v1 — runtime-scene.json not present.";
    return;
  }
  setReferenceAxesContext("Runtime", document.coordinate_system.frame_id, document.coordinate_system.up_axis);
  const objects = document.objects.map((item) =>
    `<li><strong>${escapeHtml(item.name ?? item.object_id)}</strong><div class="meta">${escapeHtml(item.object_id)} · asset ${escapeHtml(item.asset_ref.asset_id)} · ${runtimeObjectDisplayState(item, document.objects, loadedObjects, renderableAssetIds)}</div></li>`,
  ).join("");
  runtimeSceneContainer.innerHTML = `
    ${metaGrid([
      ["Scene version", document.version.scene_version],
      ["Scale status", document.scale_status],
      ["Scale source", document.scale_source ?? "—"],
      ["Runtime frame", `${document.coordinate_system.frame_id} · ${document.coordinate_system.up_axis} up · ${document.coordinate_system.unit}`],
      ["Objects", String(document.objects.length)],
      ["Visible rendered nodes", String(loadedObjects.filter((item) => item.visible && renderableAssetIds.has(item.assetId)).length)],
    ])}
    <ul class="runtime-object-list">${objects}</ul>
  `;
}

function syncLayerCardsFromLoadedObjects(): void {
  for (const card of layersContainer.querySelectorAll<HTMLElement>(".layer[data-asset-id]")) {
    const assetId = card.dataset.assetId ?? "";
    const checkbox = card.querySelector<HTMLInputElement>('input[type="checkbox"]');
    if (!checkbox) continue;
    const state = layerCheckboxState(assetId, loadedObjects, renderableAssetIds);
    checkbox.disabled = !state.enabled;
    checkbox.checked = state.checked;
    checkbox.indeterminate = state.indeterminate;
  }
}

function refreshRuntimeVisibilityUi(): void {
  state.visibleObjectCount = loadedObjects.filter((item) => item.visible).length;
  syncLayerCardsFromLoadedObjects();
  if (activeRuntimeDocument) renderRuntimeSceneMeta(activeRuntimeDocument);
}

function renderSceneMeta(sceneManifest: SceneManifest): void {
  sceneTitle.textContent = `${sceneManifest.name} · ${sceneManifest.scene_id}`;
  setReferenceAxesContext("Scene", sceneManifest.coordinate_system.frame_id, sceneManifest.coordinate_system.up_axis);
  sceneMeta.innerHTML = metaGrid([
    ["Scene ID", sceneManifest.scene_id],
    ["Manifest version", `v${sceneManifest.schema_version}`],
    ["Coordinate frame", sceneManifest.coordinate_system.frame_id],
    ["Handedness / up / unit", `${sceneManifest.coordinate_system.handedness} / ${sceneManifest.coordinate_system.up_axis} / ${sceneManifest.coordinate_system.unit}`],
    ["Conventions", `${sceneManifest.conventions.pose_direction}, ${sceneManifest.conventions.transform_layout}, quat ${sceneManifest.conventions.quaternion_order}, pixel ${sceneManifest.conventions.pixel_center}`],
    ["Source dataset", sceneManifest.source.dataset_id],
    ["Source run", sceneManifest.source.source_run_id ?? "—"],
    ["Rights", `${sceneManifest.source.rights.status} · ${sceneManifest.source.rights.license}`],
  ]);
}

function defaultLayerDisplay(object: THREE.Object3D): LayerDisplayState {
  return {
    ...readLayerDisplayBaseline(object),
    useSourceColors: true,
    useSourceOpacity: true,
  };
}

function findLayerCard(assetId: string): HTMLElement | undefined {
  return Array.from(layersContainer.querySelectorAll<HTMLElement>(".layer[data-asset-id]")).find(
    (card) => card.dataset.assetId === assetId,
  );
}

function applyLayerDisplayForAsset(assetId: string, display: LayerDisplayState): void {
  for (const record of loadedObjects) {
    if (record.assetId === assetId) applyLayerDisplay(record.object, display);
  }
}

function syncLayerDisplayControls(assetId: string, display: LayerDisplayState): void {
  const card = findLayerCard(assetId);
  if (!card) return;
  const opacityInput = card.querySelector<HTMLInputElement>('input[data-display-opacity]');
  const colorInput = card.querySelector<HTMLInputElement>('input[data-display-color]');
  const opacityOutput = card.querySelector<HTMLOutputElement>("output[data-display-opacity-output]");
  if (opacityInput) opacityInput.value = String(Math.round(display.opacity * 100));
  if (colorInput) colorInput.value = display.color;
  if (opacityOutput) opacityOutput.textContent = `${Math.round(display.opacity * 100)}%`;
}

function setLayerDisplay(assetId: string, requested: LayerDisplayState): void {
  const fallback = layerDisplayDefaults.get(assetId) ?? {
    opacity: 1,
    color: "#ffffff",
    useSourceColors: true,
    useSourceOpacity: true,
  };
  const display: LayerDisplayState = {
    opacity: clampLayerOpacity(requested.opacity),
    color: normalizeLayerColor(requested.color, fallback.color),
    useSourceColors: requested.useSourceColors,
    useSourceOpacity: requested.useSourceOpacity,
  };
  state.layerDisplay ??= {};
  state.layerDisplay[assetId] = display;
  applyLayerDisplayForAsset(assetId, display);
  syncLayerDisplayControls(assetId, display);
}

function applyStoredLayerDisplays(): void {
  for (const [assetId, display] of Object.entries(state.layerDisplay ?? {})) {
    applyLayerDisplayForAsset(assetId, display);
  }
}

function createLayerCard(asset: AssetManifest, loadState: AssetLoadState, object?: THREE.Object3D): void {
  const card = document.createElement("div");
  card.className = "layer";
  card.dataset.assetId = asset.asset_id;
  const badgeClass = loadState.status === "loaded" ? "ok" : loadState.status === "unsupported" ? "warn" : "error";
  const badgeText = loadState.status === "loaded" ? "loaded" : loadState.status === "unsupported" ? "not rendered" : "error";
  const details: Array<[string, string]> = [
    ["Asset ID", asset.asset_id],
    ["Manifest version", `v${asset.schema_version}`],
    ["Name", asset.name ?? asset.asset_id],
    ["Representation", `${asset.representation_type} / ${asset.native_format}`],
    ["URI", asset.uri],
    ["Bytes", String(asset.bytes)],
    ["SHA-256", asset.sha256],
    ["Coordinate", `${asset.coordinate_system.frame_id} · ${asset.coordinate_system.handedness} · ${asset.coordinate_system.up_axis} up · ${asset.coordinate_system.unit}`],
    ["Rights", `${asset.rights.status} · ${asset.rights.license}`],
    ["Provenance", `${asset.provenance.pipeline} · ${asset.provenance.tool} ${asset.provenance.tool_version}`],
  ];
  if (asset.provenance.source_run_id) details.push(["Source run", asset.provenance.source_run_id]);
  if (asset.provenance.code_commit) details.push(["Code commit", asset.provenance.code_commit]);
  if (asset.is_derived && asset.derived_from) {
    details.push(["Derived from", asset.derived_from.source_uri]);
    details.push(["Derived source SHA-256", asset.derived_from.source_sha256]);
    details.push(["Derived parameters", JSON.stringify(asset.derived_from.parameters)]);
  }
  if (loadState.status !== "loaded") {
    details.push(["Viewer rendering", `not rendered by Viewer v1 (${loadState.status}); node visibility in Runtime Scene applies to renderable instances only`]);
  }
  if (loadState.message) details.push(["Status", loadState.message]);
  if (loadState.loadMs !== undefined) details.push(["Load time", `${loadState.loadMs.toFixed(1)} ms`]);
  const initialCheckbox = layerCheckboxState(asset.asset_id, loadedObjects, renderableAssetIds);
  const initialDisplay = object ? defaultLayerDisplay(object) : null;
  if (object && initialDisplay) {
    layerDisplayDefaults.set(asset.asset_id, initialDisplay);
    state.layerDisplay ??= {};
    state.layerDisplay[asset.asset_id] = initialDisplay;
    applyLayerDisplay(object, initialDisplay);
  }
  const opacityPercent = initialDisplay ? Math.round(initialDisplay.opacity * 100) : 100;
  const displayControls = initialDisplay
    ? `
    <div class="layer-display-controls" data-display-controls>
      <label>
        <span>Opacity <output data-display-opacity-output>${opacityPercent}%</output></span>
        <input type="range" min="0" max="100" step="1" value="${opacityPercent}" data-display-opacity aria-label="opacity ${escapeHtml(asset.asset_id)}" />
      </label>
      <label>
        <span>Override color</span>
        <input type="color" value="${escapeHtml(initialDisplay.color)}" data-display-color aria-label="display color ${escapeHtml(asset.asset_id)}" />
      </label>
      <button type="button" data-reset-display>Reset display</button>
      <div class="layer-display-note">Display-only controls. Choosing a color overrides source vertex colors; Reset restores the Viewer's initial loaded appearance.</div>
    </div>`
    : "";
  card.innerHTML = `
    <div class="layer-head">
      <input type="checkbox" ${initialCheckbox.enabled && initialCheckbox.checked ? "checked" : ""} ${initialCheckbox.enabled ? "" : "disabled"} aria-label="toggle ${escapeHtml(asset.asset_id)}" />
      <strong>${escapeHtml(asset.name ?? asset.asset_id)}</strong>
      <span class="badge ${badgeClass}">${badgeText}</span>
    </div>
    <div class="muted">${escapeHtml(asset.representation_type)} · ${escapeHtml(asset.native_format)}</div>
    ${displayControls}
    ${object ? "" : `<div class="meta">Asset is in the Scene Manifest / Runtime Scene graph, but Viewer v1 does not render this representation (${escapeHtml(loadState.status)}). No renderable 3D object is toggled here.</div>`}
    <details><summary>Metadata</summary>${metaGrid(details)}</details>
  `;
  const checkbox = card.querySelector<HTMLInputElement>("input[type=checkbox]");
  if (checkbox) {
    checkbox.indeterminate = initialCheckbox.indeterminate;
  }
  if (checkbox && (object || renderableAssetIds.has(asset.asset_id))) {
    checkbox.addEventListener("change", () => {
      const records = loadedObjects.filter((item) => item.assetId === asset.asset_id);
      if (records.length > 0) {
        for (const record of records) {
          record.visible = checkbox.checked;
        }
      }
      for (const record of loadedObjects) {
        record.object.visible = record.visible;
      }
      if (object && records.length === 0) {
        object.visible = checkbox.checked;
      }
      refreshRuntimeVisibilityUi();
    });
  }
  if (object && initialDisplay) {
    const opacityInput = card.querySelector<HTMLInputElement>("input[data-display-opacity]");
    const colorInput = card.querySelector<HTMLInputElement>("input[data-display-color]");
    const resetButton = card.querySelector<HTMLButtonElement>("button[data-reset-display]");
    opacityInput?.addEventListener("input", () => {
      const current = state.layerDisplay?.[asset.asset_id] ?? initialDisplay;
      setLayerDisplay(asset.asset_id, {
        ...current,
        opacity: Number(opacityInput.value) / 100,
        useSourceOpacity: false,
      });
    });
    colorInput?.addEventListener("input", () => {
      const current = state.layerDisplay?.[asset.asset_id] ?? initialDisplay;
      setLayerDisplay(asset.asset_id, { ...current, color: colorInput.value, useSourceColors: false });
    });
    resetButton?.addEventListener("click", () => {
      setLayerDisplay(asset.asset_id, { ...initialDisplay });
    });
  }
  layersContainer.appendChild(card);
}

function renderQualityReport(report: QualityReport): void {
  const card = document.createElement("div");
  card.className = "quality-report";
  card.dataset.reportId = report.report_id;
  const rows = report.metrics
    .map((metric) => {
      const tolerance = metric.tolerance ? `${metric.tolerance.value} ${metric.tolerance.unit}` : "—";
      return `<tr>
        <td>${escapeHtml(metric.name)}</td>
        <td>${escapeHtml(metric.value === null ? "null" : metric.value)}</td>
        <td>${escapeHtml(metric.unit ?? "—")}</td>
        <td>${escapeHtml(tolerance)}</td>
        <td>${escapeHtml(metric.metric_family)}</td>
      </tr>`;
    })
    .join("");
  const bindingNote =
    report.evaluated_representation === "mesh"
      ? "Mesh diagnostics only — official fused-point-cloud F1 does not apply to Mesh."
      : report.evaluated_representation === "point_cloud"
        ? "Point-cloud geometry metrics — applies to the fused point cloud asset only."
        : "Representation-bound metrics.";
  card.innerHTML = `
    <h3>${escapeHtml(report.report_id)}</h3>
    <div class="muted"><span class="badge">${escapeHtml(report.evaluated_representation)}</span> subject: ${escapeHtml(report.subject_asset_id)}</div>
    <div class="meta" style="margin-top:4px">${escapeHtml(bindingNote)}</div>
    <div class="meta">Method: ${escapeHtml(report.evaluation_method.name)} ${escapeHtml(report.evaluation_method.version)} · Reference: ${escapeHtml(report.reference.type)}</div>
    <table>
      <thead><tr><th>Metric</th><th>Value</th><th>Unit</th><th>Tolerance</th><th>Family</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <div class="meta" style="margin-top:6px">Automated visual review: <strong>${escapeHtml(report.automated_visual_review)}</strong> · Human acceptance: <strong>${escapeHtml(report.human_acceptance)}</strong></div>
    <ul>${report.known_limitations.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
  `;
  qualityContainer.appendChild(card);
}

function countMeshTriangles(root: THREE.Object3D): { vertices: number; triangles: number } {
  let vertices = 0;
  let triangles = 0;
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh || !mesh.geometry) return;
    const geometry = mesh.geometry as THREE.BufferGeometry;
    const position = geometry.getAttribute("position");
    if (position) vertices += position.count;
    if (geometry.index) triangles += geometry.index.count / 3;
    else if (position) triangles += position.count / 3;
  });
  return { vertices, triangles: Math.round(triangles) };
}

async function loadAsset(
  packageBase: string,
  sceneManifest: SceneManifest,
  ref: { asset_id: string; manifest_uri: string },
): Promise<AssetLoadState> {
  const manifestUrl = resolvePackageUri(packageBase, ref.manifest_uri);
  const rawManifest = await fetchJson(manifestUrl, "ASSET_MANIFEST_MISSING");
  const asset = validateAssetManifest(rawManifest);
  if (asset.asset_id !== ref.asset_id) {
    throw new ViewerError("ASSET_ID_MISMATCH", `scene expects ${ref.asset_id}, manifest has ${asset.asset_id}`);
  }
  if (JSON.stringify(asset.coordinate_system) !== JSON.stringify(sceneManifest.coordinate_system)) {
    throw new ViewerError("COORDINATE_SYSTEM_MISMATCH", `${asset.asset_id} coordinate system differs from scene`);
  }
  const loadState: AssetLoadState = {
    assetId: asset.asset_id,
    name: asset.name ?? asset.asset_id,
    representationType: asset.representation_type,
    nativeFormat: asset.native_format,
    uri: asset.uri,
    status: "loaded",
    bytes: asset.bytes,
    sha256: asset.sha256,
  };
  if (!((asset.representation_type === "point_cloud" && asset.native_format === "ply") || (asset.representation_type === "mesh" && asset.native_format === "glb"))) {
    loadState.status = "unsupported";
    loadState.message = `UNSUPPORTED_REPRESENTATION: ${asset.representation_type}/${asset.native_format} is not rendered by Viewer v1`;
    addWarning(`${asset.asset_id}: ${loadState.message}`);
    createLayerCard(asset, loadState);
    return loadState;
  }

  const started = performance.now();
  const binaryUrl = resolvePackageUri(packageBase, asset.uri);
  const buffer = await fetchBinary(binaryUrl, asset.bytes);
  const digest = await sha256Hex(buffer);
  if (digest !== asset.sha256) {
    throw new ViewerError("ASSET_HASH_MISMATCH", `${asset.uri}: expected ${asset.sha256}, got ${digest}`);
  }

  if (asset.representation_type === "point_cloud") {
    const parsed = parsePointCloudPly(buffer);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(parsed.positions, 3));
    if (parsed.colors) {
      geometry.setAttribute("color", new THREE.BufferAttribute(parsed.colors, 3));
    }
    geometry.computeBoundingSphere();
    const material = new THREE.PointsMaterial({
      size: 0.12,
      sizeAttenuation: true,
      vertexColors: Boolean(parsed.colors),
      color: parsed.colors ? 0xffffff : 0x66ccff,
    });
    const points = new THREE.Points(geometry, material);
    points.name = asset.asset_id;
    scene.add(points);
    loadedObjects.push({ assetId: asset.asset_id, object: points, visible: true });
    renderableAssetIds.add(asset.asset_id);
    loadState.pointCount = parsed.vertexCount;
    state.hasPointCloud = true;
    loadState.loadMs = performance.now() - started;
    createLayerCard(asset, loadState, points);
  } else {
    const group = await parseGlb(buffer);
    group.name = asset.asset_id;
    group.traverse((object) => {
      const mesh = object as THREE.Mesh;
      if (mesh.isMesh) {
        mesh.material = new THREE.MeshStandardMaterial({
          vertexColors: Boolean((mesh.geometry as THREE.BufferGeometry).getAttribute("color")),
          color: 0xcfd8e3,
          roughness: 0.85,
          metalness: 0.0,
          side: THREE.DoubleSide,
        });
      }
    });
    const counts = countMeshTriangles(group);
    scene.add(group);
    loadedObjects.push({ assetId: asset.asset_id, object: group, visible: true });
    renderableAssetIds.add(asset.asset_id);
    loadState.vertexCount = counts.vertices;
    loadState.triangleCount = counts.triangles;
    state.hasMesh = true;
    loadState.loadMs = performance.now() - started;
    createLayerCard(asset, loadState, group);
  }
  return loadState;
}

let frameCount = 0;
let fpsWindowStart = 0;
let fpsMeasured = false;

function animate(now: number): void {
  requestAnimationFrame(animate);
  controls.update();
  if (fitPending) {
    fitPending = false;
    fitCameraToScene();
  }
  renderer.render(scene, camera);
  syncCameraState();
  if (state.coldLoadMs !== undefined && !fpsMeasured) {
    if (fpsWindowStart === 0) {
      fpsWindowStart = now;
      frameCount = 0;
    } else {
      frameCount += 1;
      const elapsed = now - fpsWindowStart;
      if (elapsed >= 1500) {
        state.fps = (frameCount * 1000) / elapsed;
        state.frameTimeMs = elapsed / frameCount;
        state.performanceReady = true;
        fpsMeasured = true;
        performanceContainer.innerHTML = metaGrid([
          ["Cold load", `${state.coldLoadMs.toFixed(1)} ms`],
          ["FPS (1.5s sample)", state.fps.toFixed(1)],
          ["Frame time", `${state.frameTimeMs.toFixed(2)} ms`],
          ["Viewport", `${renderer.domElement.width}×${renderer.domElement.height} @ ${renderer.getPixelRatio()}x`],
          ["WebGL2", state.webgl2 ? "yes" : "no"],
        ]);
      }
    }
  }
}

async function boot(): Promise<void> {
  setupRenderer();
  requestAnimationFrame(animate);
  const loadStart = performance.now();
  const params = new URLSearchParams(window.location.search);
  const packagePath = normalizePackageBase(params.get("package") ?? "/package/");
  state.packageBase = packagePath;
  const packageBase = new URL(packagePath, window.location.origin).toString();

  try {
    const scenePayload = await fetchJsonWithHash(resolvePackageUri(packageBase, "scene.json"), "SCENE_MANIFEST_MISSING");
    const sceneManifest = validateSceneManifest(scenePayload.value);
    const sceneManifestHash = scenePayload.sha256;
    state.sceneId = sceneManifest.scene_id;
    state.sceneName = sceneManifest.name;
    state.hasScene = true;
    renderSceneMeta(sceneManifest);

    const totalAssets = sceneManifest.assets.length;
    let loadedAssets = 0;
    state.progress = { loaded: 0, total: totalAssets, percent: 0 };
    for (const ref of sceneManifest.assets) {
      state.progress = {
        loaded: loadedAssets,
        total: totalAssets,
        currentAssetId: ref.asset_id,
        percent: totalAssets > 0 ? (loadedAssets / totalAssets) * 100 : 100,
      };
      sceneTitle.textContent = `Loading asset ${loadedAssets + 1}/${totalAssets}: ${ref.asset_id}…`;
      try {
        const assetState = await loadAsset(packageBase, sceneManifest, ref);
        state.assets.push(assetState);
      } catch (error) {
        const message = recordError(error);
        const fallback: AssetLoadState = {
          assetId: ref.asset_id,
          name: ref.asset_id,
          representationType: "unknown",
          nativeFormat: "unknown",
          uri: ref.manifest_uri,
          status: "error",
          message,
        };
        state.assets.push(fallback);
        const card = document.createElement("div");
        card.className = "layer";
        card.dataset.assetId = ref.asset_id;
        card.innerHTML = `<div class="layer-head"><strong>${escapeHtml(ref.asset_id)}</strong><span class="badge error">error</span></div><div class="meta">${escapeHtml(message)}</div>`;
        layersContainer.appendChild(card);
      }
      loadedAssets += 1;
      state.progress = {
        loaded: loadedAssets,
        total: totalAssets,
        percent: totalAssets > 0 ? (loadedAssets / totalAssets) * 100 : 100,
      };
    }

    const rawRuntimeScene = await fetchOptionalJson(resolvePackageUri(packageBase, "runtime-scene.json"));
    if (rawRuntimeScene === null) {
      state.runtimeScene = { status: "missing" };
      renderRuntimeSceneMeta(null);
    } else {
      const runtimeIssues = validateRuntimeSceneDocument(
        rawRuntimeScene,
        sceneManifest as unknown as Record<string, unknown>,
        runtimeSceneSchema as Record<string, unknown>,
      );
      if (runtimeIssues.length > 0) {
        throw new ViewerError(
          "RUNTIME_SCENE_INVALID",
          runtimeIssues.map((issue) => `${issue.code} ${issue.path}: ${issue.message}`).join("; "),
        );
      }
      const runtimeDocument = rawRuntimeScene as RuntimeSceneLike;
      const source = (rawRuntimeScene as { source: { scene_manifest_uri: string; scene_manifest_sha256: string; source_scene_id?: string } }).source;
      if (source.scene_manifest_uri !== "scene.json" || source.scene_manifest_sha256 !== sceneManifestHash) {
        throw new ViewerError("RUNTIME_SCENE_SOURCE_MISMATCH", "Runtime Scene must reference the exact scene.json bytes in this package.");
      }
      if (source.source_scene_id && source.source_scene_id !== sceneManifest.scene_id) {
        throw new ViewerError("RUNTIME_SCENE_ID_MISMATCH", "Runtime Scene source_scene_id differs from scene.json.");
      }
      const templates = new Map(loadedObjects.map((item) => [item.assetId, item.object]));
      const instantiated = instantiateRuntimeScene(runtimeDocument, templates);
      scene.add(instantiated.root);
      loadedObjects.splice(0, loadedObjects.length, ...instantiated.records.map((record) => ({
        assetId: record.assetId,
        object: record.object,
        visible: record.visible,
        objectId: record.objectId,
      })));
      applyStoredLayerDisplays();
      state.runtimeScene = {
        status: "loaded",
        sceneVersion: runtimeDocument.version.scene_version,
        objectCount: runtimeDocument.objects.length,
        scaleStatus: runtimeDocument.scale_status,
        upAxis: runtimeDocument.coordinate_system.up_axis,
      };
      renderRuntimeSceneMeta(runtimeDocument);
    }

    for (const record of loadedObjects) {
      record.object.visible = record.visible;
    }
    refreshRuntimeVisibilityUi();

    const gridBounds = sceneBounds(true);
    configureReferenceGrid({
      min: [gridBounds.min.x, gridBounds.min.y, gridBounds.min.z],
      max: [gridBounds.max.x, gridBounds.max.y, gridBounds.max.z],
    });

    for (const reportUri of sceneManifest.quality_report_uris) {
      try {
        const rawReport = await fetchJson(resolvePackageUri(packageBase, reportUri), "QUALITY_REPORT_MISSING");
        const report = validateQualityReport(rawReport);
        renderQualityReport(report);
        state.qualityReportCount += 1;
      } catch (error) {
        recordError(error);
      }
    }

    fitPending = true;
    state.coldLoadMs = performance.now() - loadStart;
    state.status = state.errors.length > 0 ? "error" : "ready";
    sceneTitle.textContent = `${sceneManifest.name} · ${sceneManifest.scene_id}`;
  } catch (error) {
    recordError(error);
    state.status = "error";
    state.coldLoadMs = performance.now() - loadStart;
    sceneTitle.textContent = "Scene package failed to load";
  }
}

mustElement<HTMLButtonElement>("fit-view").addEventListener("click", () => fitCameraToScene());
mustElement<HTMLInputElement>("toggle-grid").addEventListener("change", (event) => {
  setReferenceGridEnabled((event.currentTarget as HTMLInputElement).checked);
});
mustElement<HTMLButtonElement>("reset-camera").addEventListener("click", () => {
  camera.position.copy(initialCameraPosition);
  controls.target.copy(initialTarget);
  controls.update();
  syncCameraState();
});

void boot();
