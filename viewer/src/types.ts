import type { LayerDisplayState } from "./layer-display";
import type { ReferenceAxisDirections } from "./reference-axes";

export interface CoordinateSystem {
  frame_id: string;
  handedness: string;
  up_axis: string;
  unit: string;
}

export interface Conventions {
  transform_layout: string;
  pose_direction: string;
  quaternion_order: string;
  pixel_center: string;
}

export interface Rights {
  status: string;
  license: string;
  notes?: string;
}

export interface SceneAssetRef {
  asset_id: string;
  manifest_uri: string;
}

export interface SceneManifest {
  schema_version: number;
  kind: "scene";
  scene_id: string;
  name: string;
  description?: string;
  coordinate_system: CoordinateSystem;
  conventions: Conventions;
  assets: SceneAssetRef[];
  quality_report_uris: string[];
  source: {
    dataset_id: string;
    rights: Rights;
    source_run_id?: string;
    notes?: string;
  };
}

export interface DerivedFrom {
  source_uri: string;
  source_sha256: string;
  tool: string;
  tool_version: string;
  parameters: Record<string, unknown>;
}

export interface AssetManifest {
  schema_version: number;
  kind: "asset";
  asset_id: string;
  name?: string;
  representation_type: string;
  native_format: string;
  media_type?: string;
  uri: string;
  bytes: number;
  sha256: string;
  coordinate_system: CoordinateSystem;
  rights: Rights;
  provenance: {
    source_dataset_id: string;
    source_run_id?: string;
    pipeline: string;
    tool: string;
    tool_version: string;
    code_commit?: string;
  };
  is_derived?: boolean;
  derived_from?: DerivedFrom;
  notes?: string;
}

export interface QualityMetric {
  name: string;
  value: number | boolean | string | null;
  metric_family: string;
  representation_type: string;
  unit?: string;
  tolerance?: { value: number; unit: string };
  higher_is_better?: boolean;
  notes?: string;
}

export interface QualityReport {
  schema_version: number;
  kind: "quality";
  report_id: string;
  subject_asset_id: string;
  evaluated_representation: string;
  evaluation_method: { name: string; version: string; commit?: string };
  reference: { type: string; description?: string; source?: string };
  metrics: QualityMetric[];
  known_limitations: string[];
  automated_visual_review: string;
  human_acceptance: string;
  notes?: string;
}

export interface AssetLoadState {
  assetId: string;
  name: string;
  representationType: string;
  nativeFormat: string;
  uri: string;
  status: "loaded" | "unsupported" | "error";
  message?: string;
  bytes?: number;
  sha256?: string;
  loadMs?: number;
  vertexCount?: number;
  triangleCount?: number;
  pointCount?: number;
}

export interface ViewerState {
  status: "loading" | "ready" | "error";
  webgl2: boolean;
  packageBase: string;
  sceneId?: string;
  sceneName?: string;
  assets: AssetLoadState[];
  qualityReportCount: number;
  errors: string[];
  warnings: string[];
  coldLoadMs?: number;
  fps?: number;
  frameTimeMs?: number;
  renderer?: { width: number; height: number; pixelRatio: number };
  camera?: { position: [number, number, number]; target: [number, number, number] };
  controls?: { rotate: boolean; zoom: boolean; pan: boolean };
  performanceReady?: boolean;
  progress?: { loaded: number; total: number; currentAssetId?: string; percent: number };
  hasScene?: boolean;
  hasMesh?: boolean;
  hasPointCloud?: boolean;
  visibleObjectCount?: number;
  referenceGrid?: {
    enabled: boolean;
    isSceneAsset: false;
    countedInObjectCount: false;
    sizeMeters?: number;
    divisions?: number;
    cellSizeMeters?: number;
    position?: [number, number, number];
  };
  referenceAxes?: {
    visible: true;
    isSceneAsset: false;
    countedInObjectCount: false;
    context?: "Scene" | "Runtime";
    frameId?: string;
    upAxis?: string;
    labels: ["X", "Y", "Z"];
    screenDirections?: ReferenceAxisDirections;
  };
  layerDisplay?: Record<string, LayerDisplayState>;
  runtimeScene?: {
    status: "loaded" | "missing";
    sceneVersion?: string;
    objectCount?: number;
    scaleStatus?: string;
    upAxis?: string;
  };
}

export interface ReviewViewApi {
  views: string[];
  setView: (name: string) => void;
  setGrid: (enabled: boolean) => void;
}

declare global {
  interface Window {
    __KYNORBIT_STATE__?: ViewerState;
    __KYNORBIT_VIEW__?: ReviewViewApi;
  }
}
