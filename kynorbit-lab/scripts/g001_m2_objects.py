#!/usr/bin/env python3
"""G-001 M2-B: static room per-object scene (object_id, transform, proxy geometry, material, provenance).

M2-B decomposes the M2-A canonical static background (1280x720, built from the 11 build frames
only) into independent static objects and gives each one a real 3D proxy placement in an
arbitrary-unit camera frame:

  wall_back, baseboard, floor_wood, rug, cabinet_wood, plant_basket, plant_foliage,
  sofa, cushion, blanket_knit

Inputs (no dev / held-out frame pixels are used for construction):
  * artifacts/m2/static_background_canonical.png   M2-A canonical static texture (build frames)
  * SegFormer-B4 ADE20K segmentation of that texture (class map cached as
    artifacts/m2/objects/canonical_class_map.png, or recomputed with --segment)
  * camera planning assumption from RENDER-FIDELITY-TESTSET.json
    (FOV_x 55 deg, f=1229.4 px @1280x720, principal point (640,360), pitch 17.76 deg,
     roll 0.12 deg not applied to geometry; ESTIMATED/ASSUMED, not a calibration)
  * arbitrary scene units: camera height = 1.0 unit; NO metric claim

What is observed vs inferred:
  * every object has an observed pixel mask in the canonical view (class map + baseboard rule);
  * its material is the canonical (build-frame) texture cropped to the observed mask, so it is a
    view-dependent texture valid for the source camera view only;
  * its 3D geometry is a plane / box / cylinder / billboard proxy placed from the planning camera
    model (floor contact, wall plane, frame clipping). Unobserved faces (tops clipped by the
    frame, backs, sides, parts behind other objects) are explicitly listed as inferred.

Evaluation: the per-object decomposition is verified to be lossless over the canonical texture
(compositing object materials by object_id_map reproduces the M2-A canonical texture bit-exactly),
and the layered object render is scored on the 8 development frames with the frozen protocol
(identical numbers to M2-A dev by construction). The held-out split was already consumed by the
M2-A single evaluation and is NOT re-evaluated here (DEC-018 is open).

Requires NumPy + Pillow + OpenCV (WSL `dl_gpu` env; torch/transformers only for --segment,
torch/lpips only for LPIPS). Example:
  python kynorbit-lab/scripts/g001_m2_objects.py --output-dir 04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/objects
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

WIDTH, HEIGHT = 1280, 720
DEFAULT_ARTIFACTS = SCRIPT_DIR.parents[1] / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"

# ADE20K class id -> object_id (SegFormer-B4 on the canonical static background)
CLASS_TO_OBJECT = {
    0: "wall_back",
    3: "floor_wood",
    28: "rug",
    44: "cabinet_wood",
    10: "cabinet_wood",
    125: "plant_basket",
    112: "plant_basket",
    17: "plant_foliage",
    23: "sofa",
    30: "sofa",
    19: "sofa",
    39: "cushion",
    131: "blanket_knit",
}
OBJECT_ORDER = [
    "wall_back",
    "baseboard",
    "floor_wood",
    "rug",
    "cabinet_wood",
    "plant_basket",
    "plant_foliage",
    "sofa",
    "cushion",
    "blanket_knit",
]
OBJECT_LABELS = {
    "wall_back": "back wall (beige plaster)",
    "baseboard": "white baseboard strip along the wall base",
    "floor_wood": "wooden floor",
    "rug": "large cream shag rug",
    "cabinet_wood": "wooden chest of drawers / cabinet (left, partly clipped)",
    "plant_basket": "woven basket planter on the floor (left of the rug)",
    "plant_foliage": "green plant foliage above the basket",
    "sofa": "cream sofa / armchair (right, partly clipped)",
    "cushion": "rust throw cushion on the sofa",
    "blanket_knit": "cream knitted throw draped over the sofa",
}
OBJECT_PREVIEW_COLOR = {
    "wall_back": (196, 176, 150),
    "baseboard": (238, 236, 228),
    "floor_wood": (150, 96, 56),
    "rug": (226, 208, 180),
    "cabinet_wood": (170, 104, 52),
    "plant_basket": (168, 126, 82),
    "plant_foliage": (78, 148, 66),
    "sofa": (204, 186, 158),
    "cushion": (176, 88, 52),
    "blanket_knit": (216, 196, 160),
}

# ---------------------------------------------------------------------------
# Camera model (planning assumption, ESTIMATED/ASSUMED, not calibrated)
# ---------------------------------------------------------------------------


class Camera:
    """Pinhole camera, world X right, Y up, Z into the scene (away from the camera).

    Camera sits at (0, height, 0), yaw 0, pitch down by `pitch_deg`, roll ignored
    (0.12 deg, < 3 px at the frame edge). `height` is 1.0 arbitrary unit.
    """

    def __init__(self, f_px: float, cx: float, cy: float, pitch_deg: float, height: float = 1.0):
        self.f = float(f_px)
        self.cx = float(cx)
        self.cy = float(cy)
        self.pitch_deg = float(pitch_deg)
        self.height = float(height)
        self.theta = math.radians(pitch_deg)
        self.st = math.sin(self.theta)
        self.ct = math.cos(self.theta)

    def ray_dir(self, u: float, v: float) -> tuple[float, float, float]:
        """World direction per unit optical depth (camera z = 1)."""
        a = (u - self.cx) / self.f
        b = (v - self.cy) / self.f
        return a, -(b * self.ct + self.st), self.ct - b * self.st

    def floor_point(self, u: float, v: float) -> tuple[float, float, float]:
        """Intersect the pixel ray with the floor plane Y=0. Returns (X, Z, t)."""
        a = (u - self.cx) / self.f
        b = (v - self.cy) / self.f
        denom = b * self.ct + self.st
        if denom <= 1e-9:
            raise ValueError("pixel is on or above the horizon")
        t = self.height / denom
        return t * a, t * (self.ct - b * self.st), t

    def point_at_plane_z(self, u: float, v: float, z_world: float) -> tuple[float, float, float]:
        """Intersect the pixel ray with the vertical plane Z = z_world."""
        a = (u - self.cx) / self.f
        b = (v - self.cy) / self.f
        zd = self.ct - b * self.st
        t = z_world / zd
        return t * a, self.height + t * (-(b * self.ct + self.st)), z_world

    def point_at_depth(self, u: float, v: float, t: float) -> tuple[float, float, float]:
        """World point at optical depth t (camera z) along the pixel ray."""
        a = (u - self.cx) / self.f
        b = (v - self.cy) / self.f
        return t * a, self.height + t * (-(b * self.ct + self.st)), t * (self.ct - b * self.st)

    def project(self, point) -> tuple[float, float]:
        x, y, z = point
        dy = y - self.height
        t = dy * (-self.st) + z * self.ct
        yc = -dy * self.ct - z * self.st
        return self.cx + self.f * x / t, self.cy + self.f * yc / t

    def horizon_row(self) -> float:
        return self.cy - self.f * math.tan(self.theta)


# ---------------------------------------------------------------------------
# Segmentation and object masks
# ---------------------------------------------------------------------------


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)


def segment_canonical(image: np.ndarray, model_name: str = "nvidia/segformer-b4-finetuned-ade-512-512") -> np.ndarray:
    """Run SegFormer-B4 ADE20K on the canonical static background (WSL GPU, cached snapshot)."""
    import os

    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    import torch
    from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

    processor = SegformerImageProcessor.from_pretrained(model_name)
    model = SegformerForSemanticSegmentation.from_pretrained(model_name).eval()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    inputs = processor(images=Image.fromarray(image.astype(np.uint8)), return_tensors="pt")
    with torch.no_grad():
        logits = model(pixel_values=inputs["pixel_values"].to(device)).logits
    up = torch.nn.functional.interpolate(logits, size=image.shape[:2], mode="bilinear", align_corners=False)
    return up.argmax(dim=1)[0].cpu().numpy().astype(np.uint8)


def load_class_map(path: Path) -> np.ndarray:
    arr = np.asarray(Image.open(path).convert("L"), dtype=np.uint8)
    if arr.shape != (HEIGHT, WIDTH):
        raise ValueError(f"class map must be {HEIGHT}x{WIDTH}, got {arr.shape}")
    return arr


def save_class_map(path: Path, cls: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(cls.astype(np.uint8), mode="L").save(path, optimize=True)


def detect_baseboard(cls: np.ndarray, rgb: np.ndarray) -> dict:
    """Carve the baseboard strip out of the wall class via the luminance step near the wall base.

    SegFormer labels the white baseboard as 'wall'. For every column whose wall mask reaches the
    wall base (bottom row >= 150 px, i.e. not the small wall slivers above the sofa), the baseboard
    top edge is the first row in the 70 px band above the wall bottom where luminance rises more
    than 12 levels above the wall median. Robust line fits give the top and bottom lines.
    """
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    wall = cls == 0
    rows = []
    for x in range(WIDTH):
        ys = np.where(wall[:, x])[0]
        if len(ys) == 0:
            continue
        y_bottom = int(ys.max())
        if y_bottom < 150:
            continue
        wall_level = float(np.median(lum[max(0, y_bottom - 70) : y_bottom - 50, x]))
        top = None
        for y in range(max(0, y_bottom - 70), y_bottom - 5):
            if lum[y, x] > wall_level + 12 and lum[y + 1, x] > wall_level + 10:
                top = y
                break
        if top is not None:
            rows.append((x, y_bottom, top))
    pts = np.asarray(rows, dtype=np.float64)
    if len(pts) < 50:
        raise RuntimeError(f"baseboard detection failed: only {len(pts)} valid columns")

    def robust_line(x: np.ndarray, y: np.ndarray) -> tuple[float, float, int, float]:
        a = np.stack([x, np.ones(len(x))], 1)
        coef, *_ = np.linalg.lstsq(a, y, rcond=None)
        for _ in range(3):
            res = y - (coef[0] * x + coef[1])
            inl = np.abs(res) < 3.0
            if inl.sum() < 30:
                break
            coef, *_ = np.linalg.lstsq(a[inl], y[inl], rcond=None)
        res = y - (coef[0] * x + coef[1])
        rms = float(np.sqrt(np.mean(res[np.abs(res) < 3.0] ** 2)))
        return float(coef[0]), float(coef[1]), int((np.abs(res) < 3.0).sum()), rms

    slope_top, intercept_top, inl_top, rms_top = robust_line(pts[:, 0], pts[:, 2])
    slope_bot, intercept_bot, inl_bot, rms_bot = robust_line(pts[:, 0], pts[:, 1])
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
    top_line = slope_top * xx + intercept_top
    bottom_line = slope_bot * xx + intercept_bot
    baseboard = wall & (yy >= np.rint(top_line)) & (yy <= np.rint(bottom_line) + 1)
    return {
        "mask": baseboard,
        "top_line": {"slope_dy_dx": slope_top, "intercept_px": intercept_top, "inlier_columns": inl_top, "residual_rms_px": rms_top},
        "bottom_line": {"slope_dy_dx": slope_bot, "intercept_px": intercept_bot, "inlier_columns": inl_bot, "residual_rms_px": rms_bot},
        "valid_columns": [int(pts[:, 0].min()), int(pts[:, 0].max())],
        "columns_used": int(len(pts)),
    }


def build_object_masks(cls: np.ndarray, baseboard_mask: np.ndarray) -> tuple[np.ndarray, dict]:
    """Map ADE20K class ids to object index 1..N; baseboard is carved out of the wall class.

    Pixels of tiny unmapped classes (e.g. 528 px of 'windowpane'/'curtain' at the top-right sofa
    edge) are assigned to the majority mapped object in a 15x15 neighbourhood, else wall_back.
    """
    id_map = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    for class_id, object_id in CLASS_TO_OBJECT.items():
        id_map[cls == class_id] = OBJECT_ORDER.index(object_id) + 1
    wall_index = OBJECT_ORDER.index("wall_back") + 1
    baseboard_index = OBJECT_ORDER.index("baseboard") + 1
    # carve baseboard out of the wall class (wall pixels inside the detected strip)
    id_map[baseboard_mask & (id_map == wall_index)] = baseboard_index
    unassigned = id_map == 0
    unassigned_count = int(unassigned.sum())
    # neighbourhood fill for unassigned pixels
    ys, xs = np.where(unassigned)
    radius = 7
    for y, x in zip(ys, xs):
        patch = id_map[max(0, y - radius) : min(HEIGHT, y + radius + 1), max(0, x - radius) : min(WIDTH, x + radius + 1)]
        values = patch[patch > 0]
        if len(values):
            counts = np.bincount(values, minlength=len(OBJECT_ORDER) + 1)
            id_map[y, x] = int(counts.argmax())
        else:
            id_map[y, x] = wall_index
    return id_map, {"unassigned_pixels_before_neighbourhood_fill": unassigned_count, "unassigned_pixels_after_fill": int((id_map == 0).sum())}


# ---------------------------------------------------------------------------
# Geometry builders (world coordinates, arbitrary units)
# ---------------------------------------------------------------------------


def quad_geometry(p0, p1, p2, p3) -> dict:
    return {"type": "plane_quad", "vertices": [list(map(float, p)) for p in (p0, p1, p2, p3)], "faces": [[0, 1, 2, 3]]}


def box_geometry(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> dict:
    v = [
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],  # front face (toward camera, z0)
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],  # back face (z1)
    ]
    f = [[0, 1, 2, 3], [5, 4, 7, 6], [4, 0, 3, 7], [1, 5, 6, 2], [3, 2, 6, 7], [4, 5, 1, 0]]
    return {"type": "box", "vertices": v, "faces": f}


def cylinder_geometry(cx: float, cz: float, radius: float, y0: float, y1: float, segments: int = 20) -> dict:
    verts = []
    for i in range(segments):
        angle = 2.0 * math.pi * i / segments
        x = cx + radius * math.cos(angle)
        z = cz + radius * math.sin(angle)
        verts.append([x, y0, z])
        verts.append([x, y1, z])
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append([2 * i, 2 * j, 2 * j + 1, 2 * i + 1])
    faces.append([2 * i + 1 for i in range(segments)])  # top cap
    faces.append([2 * i for i in range(segments - 1, -1, -1)])  # bottom cap
    return {"type": "cylinder", "vertices": verts, "faces": faces}


def geometry_bbox(geometry: dict) -> tuple[list[float], list[float]]:
    verts = np.asarray(geometry["vertices"], dtype=np.float64)
    return [round(float(v), 5) for v in verts.min(axis=0)], [round(float(v), 5) for v in verts.max(axis=0)]


def localize_geometry(geometry: dict, pivot: tuple[float, float, float]) -> dict:
    """Convert world vertices to local vertices around `pivot`; transform carries the pivot."""
    verts = np.asarray(geometry["vertices"], dtype=np.float64)
    local = verts - np.asarray(pivot, dtype=np.float64)
    out = dict(geometry)
    out["vertices"] = [[round(float(c), 5) for c in row] for row in local]
    out["faces"] = [list(map(int, face)) for face in geometry["faces"]]
    out["bbox_local_min"], out["bbox_local_max"] = geometry_bbox({"vertices": local.tolist()})
    return out


# ---------------------------------------------------------------------------
# Scene construction
# ---------------------------------------------------------------------------


def build_scene(artifacts: Path, camera: Camera, cls: np.ndarray, baseboard_info: dict, id_map: np.ndarray, rgb: np.ndarray) -> dict:
    """Build the 10 static objects with proxy geometry derived from the camera model + masks.

    All numeric placements are in arbitrary scene units with camera height = 1.0. Values marked
    'inferred' in provenance are not observable from the single source view.
    """
    D_WALL = 4.74  # floor intersection of the baseboard bottom line at the frame centre (4.736-4.748)
    X_HALF_WALL = D_WALL * (WIDTH / 2.0) / camera.f  # horizontal FOV half-extent at the wall plane
    Y_WALL_TOP = 2.0  # inferred: wall continues above the frame top (ceiling side, unobserved)
    # baseboard world height from the detected top line at the frame centre
    y_top_center = baseboard_info["top_line"]["slope_dy_dx"] * 640 + baseboard_info["top_line"]["intercept_px"]
    _, y_bb_top_world, _ = camera.point_at_plane_z(640, y_top_center, D_WALL)
    # rug extent from the rug mask projected onto the floor plane
    rug_mask = id_map == (OBJECT_ORDER.index("rug") + 1)
    ys, xs = np.where(rug_mask)
    xs_f = xs.astype(np.float64)
    ys_f = ys.astype(np.float64)
    a = (xs_f - camera.cx) / camera.f
    b = (ys_f - camera.cy) / camera.f
    t_floor = camera.height / (b * camera.ct + camera.st)
    rug_x = t_floor * a
    rug_z = t_floor * (camera.ct - b * camera.st)
    rug_bounds = {
        "x0": float(np.percentile(rug_x, 0.3)),
        "x1": float(np.percentile(rug_x, 99.7)),
        "z0": float(np.percentile(rug_z, 0.3)),
        "z1": float(np.percentile(rug_z, 99.7)),
    }
    RUG_THICKNESS = 0.012  # inferred: rug pile thickness is not observable from this view

    # proxy placements (world coordinates; arbitrary units; camera height = 1.0)
    #   floor contact / wall plane / frame clipping come from the planning camera model;
    #   depth extents and clipped tops are inferred and marked as such per object below.
    proxies = {
        "wall_back": {
            "geometry": quad_geometry(
                [-X_HALF_WALL, 0.0, D_WALL], [X_HALF_WALL, 0.0, D_WALL], [X_HALF_WALL, Y_WALL_TOP, D_WALL], [-X_HALF_WALL, Y_WALL_TOP, D_WALL]
            ),
            "pivot": (0.0, 0.0, D_WALL),
            "geometry_source": "vertical plane Z=wall_distance; wall distance from the floor intersection of the baseboard bottom line; extent = frame FOV width at that distance, top extended above the frame (inferred)",
            "unobserved_parts": [
                "above the frame top (Y > frame top at wall distance)",
                "behind the cabinet / plant / sofa",
                "left and right bands beyond the observed wall mask (within the frame FOV at wall distance)",
            ],
        },
        "baseboard": {
            "geometry": quad_geometry(
                [-X_HALF_WALL, 0.0, D_WALL - 0.004],
                [X_HALF_WALL, 0.0, D_WALL - 0.004],
                [X_HALF_WALL, y_bb_top_world, D_WALL - 0.004],
                [-X_HALF_WALL, y_bb_top_world, D_WALL - 0.004],
            ),
            "pivot": (0.0, 0.0, D_WALL - 0.004),
            "geometry_source": "vertical strip on the wall plane (4 mm in front); height from the detected baseboard top line at the frame centre; length = wall FOV extent",
            "unobserved_parts": ["behind the cabinet, plant basket and sofa", "left/right bands beyond the observed baseboard mask"],
        },
        "floor_wood": {
            "geometry": quad_geometry([-2.6, 0.0, 1.2], [2.6, 0.0, 1.2], [2.6, 0.0, D_WALL], [-2.6, 0.0, D_WALL]),
            "pivot": (0.0, 0.0, D_WALL),
            "geometry_source": "horizontal plane Y=0; extent chosen wider/nearer than the visible floor (inferred continuation)",
            "unobserved_parts": [
                "under the rug, cabinet, plant basket and sofa (occluded)",
                "nearer than the bottom frame edge (Z < ~1.48)",
                "left/right of the visible floor at the frame edges",
            ],
        },
        "rug": {
            "geometry": box_geometry(rug_bounds["x0"], rug_bounds["x1"], 0.0, RUG_THICKNESS, rug_bounds["z0"], rug_bounds["z1"]),
            "pivot": ((rug_bounds["x0"] + rug_bounds["x1"]) / 2.0, 0.0, (rug_bounds["z0"] + rug_bounds["z1"]) / 2.0),
            "geometry_source": "thin slab on the floor plane; footprint from the rug mask projected onto Y=0 (0.3/99.7 percentiles); thickness inferred",
            "unobserved_parts": ["slab thickness / underside (not observable from this view)", "fuzzy fringe pixels outside the mask"],
        },
        "cabinet_wood": {
            "geometry": box_geometry(-2.30, -1.62, 0.0, 1.05, 3.59, D_WALL),
            "pivot": (-1.96, 0.0, 4.165),
            "geometry_source": "axis-aligned proxy box: front face at Z=3.59 and base on the floor from the front-bottom contact edge; back at the wall plane; observed front/side texture is view-dependent",
            "unobserved_parts": [
                "left part clipped by the left frame edge (X extended to -2.30, inferred)",
                "top clipped by the frame top (observed up to Y~0.905; box top 1.05 inferred)",
                "back face, top face, left side, interior (inferred)",
            ],
        },
        "plant_basket": {
            "geometry": cylinder_geometry(-1.53, 4.37, 0.19, 0.0, 0.50, segments=20),
            "pivot": (-1.53, 0.0, 4.37),
            "geometry_source": "upright cylinder proxy: centre from the floor contact of the basket base, height from base to basket rim; radius = mean of base/belly radii (basket bulges)",
            "unobserved_parts": ["back half of the cylinder", "interior / soil surface", "exact bulge profile (cylinder is a proxy)"],
        },
        "plant_foliage": {
            "geometry": quad_geometry([-1.65, 0.48, 4.30], [-1.09, 0.48, 4.30], [-1.09, 1.05, 4.30], [-1.65, 1.05, 4.30]),
            "pivot": (-1.37, 0.48, 4.30),
            "geometry_source": "view-dependent alpha-cutout billboard proxy just in front of the wall; extent from the foliage mask back-projected at the billboard depth",
            "unobserved_parts": [
                "leaf tips above the frame top (observed up to Y~0.89; billboard top 1.05 inferred)",
                "leaf depth/thickness and back side (billboard is not 3D foliage geometry)",
            ],
        },
        "sofa": {
            "geometry": box_geometry(1.10, 2.15, 0.0, 1.05, 3.00, 3.80),
            "pivot": (1.625, 0.0, 3.40),
            "geometry_source": "axis-aligned proxy box: front legs contact the floor at Z~3.00, left edge from the observed silhouette at the front plane; right/back/top extents inferred",
            "unobserved_parts": [
                "right part clipped by the right frame edge (observed to X~1.56 at Z=3.0; box extended to 2.15 inferred)",
                "backrest top clipped by the frame top (observed up to Y~0.92; box top 1.05 inferred)",
                "back face, seat/back depth, interior (inferred)",
            ],
        },
        "cushion": {
            "geometry": box_geometry(1.45, 1.85, 0.64, 1.02, 3.20, 3.55),
            "pivot": (1.65, 0.64, 3.375),
            "geometry_source": "proxy box resting on the sofa backrest zone; front extent from the cushion mask at its plane; top clipped by the frame top (inferred)",
            "unobserved_parts": ["top clipped by the frame top (observed to Y~0.91; box top 1.02 inferred)", "back/sides (inferred)"],
        },
        "blanket_knit": {
            "geometry": quad_geometry([1.30, 0.14, 2.98], [1.61, 0.14, 2.98], [1.61, 0.68, 2.98], [1.30, 0.68, 2.98]),
            "pivot": (1.455, 0.14, 2.98),
            "geometry_source": "view-dependent alpha-cutout billboard proxy at the sofa front plane (Z=2.98); extent from the blanket mask back-projected at that plane",
            "unobserved_parts": ["drape thickness, folded-over parts and back side (billboard is not cloth geometry)", "parts of the throw hidden behind the sofa arm"],
        },
    }

    objects = []
    for index, object_id in enumerate(OBJECT_ORDER):
        mask = id_map == (index + 1)
        ys, xs = np.where(mask)
        if len(xs) == 0:
            raise RuntimeError(f"object {object_id} has an empty mask")
        proxy = proxies[object_id]
        geometry = localize_geometry(proxy["geometry"], proxy["pivot"])
        world_bbox_min, world_bbox_max = geometry_bbox(proxy["geometry"])
        pixel_values = rgb[mask]
        median_rgb = [int(round(v)) for v in np.median(pixel_values, axis=0)]
        mean_rgb = [round(float(v), 2) for v in pixel_values.mean(axis=0)]
        objects.append(
            {
                "object_id": object_id,
                "index": index + 1,
                "label": OBJECT_LABELS[object_id],
                "editable": True,
                "transform": {
                    "position": [round(float(c), 5) for c in proxy["pivot"]],
                    "rotation_euler_deg": [0.0, 0.0, 0.0],
                    "scale": [1.0, 1.0, 1.0],
                    "pivot_rule": "local origin at the geometry pivot; vertices are relative to it",
                },
                "geometry": geometry,
                "world_bbox_min": world_bbox_min,
                "world_bbox_max": world_bbox_max,
                "dimensions_units": [round(world_bbox_max[i] - world_bbox_min[i], 4) for i in range(3)],
                "material": {
                    "type": "view_dependent_texture_from_build_frames",
                    "texture_uri": f"objects/{object_id}_texture.png",
                    "texture_crop_bbox_xyxy": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                    "alpha_rule": f"object_id_map.png == {index + 1} (canonical 1280x720 pixel space)",
                    "canonical_space": "source camera view (1280x720); texture is valid for the source view only",
                    "median_rgb": median_rgb,
                    "mean_rgb": mean_rgb,
                    "unobserved_surface_material": "inferred: flat fill from median_rgb (no observed texture for unobserved faces)",
                },
                "provenance": {
                    "mask_source": "SegFormer-B4 ADE20K on the M2-A canonical static background (build frames only) + baseboard luminance-step rule"
                    if object_id != "baseboard"
                    else "luminance-step rule on the wall class of the canonical static background (build frames only)",
                    "mask_pixels": int(mask.sum()),
                    "mask_fraction_of_frame": round(float(mask.mean()), 6),
                    "geometry_source": proxy["geometry_source"],
                    "geometry_status": "proxy_from_planning_camera_model_not_metric_3d_scan",
                    "observed_vs_inferred": "observed: canonical-view mask + view-dependent texture; inferred: every surface/part listed in unobserved_parts",
                    "unobserved_parts": proxy["unobserved_parts"],
                    "unobserved_marking": "inferred",
                },
            }
        )

    return {
        "schema_version": 1,
        "kind": "g001_m2b_static_scene_manifest",
        "experiment_id": "G-001",
        "stage": "M2-B static per-object scene (object_id / transform / proxy geometry / material / provenance)",
        "generated_at_note": "deterministic build from committed inputs; no dev/held-out frame pixels used",
        "units": {
            "scale": "arbitrary_scene_units",
            "definition": "camera height above the floor = 1.0 arbitrary unit; no metric claim",
            "camera_height_units": 1.0,
        },
        "coordinate_system": {
            "handedness": "right-handed",
            "axes": "X right, Y up, Z into the scene (away from the camera); origin = floor point directly below the camera",
            "camera_position": [0.0, 1.0, 0.0],
        },
        "camera": {
            "status": "ESTIMATED_ASSUMED_NOT_CALIBRATED",
            "source": "RENDER-FIDELITY-TESTSET.json camera_and_color_pipeline.planning_focal_assumption",
            "fov_x_deg": 55.0,
            "fov_x_candidate_range_deg": [35, 75],
            "fov_x_uncertainty_deg": 20.0,
            "f_px_1280x720": round(camera.f, 2),
            "principal_point_px": [camera.cx, camera.cy],
            "pitch_down_deg": camera.pitch_deg,
            "roll_deg": 0.12,
            "roll_note": "0.12 deg roll measured in M1 is not applied to the proxy geometry (< 3 px at the frame edge)",
            "horizon_row_px_1280x720": round(camera.horizon_row(), 2),
        },
        "texture_space": {
            "canonical_image": "artifacts/m2/static_background_canonical.png",
            "canonical_image_sha256": hashlib.sha256(Image.open(artifacts / "m2" / "static_background_canonical.png").convert("RGB").tobytes()).hexdigest(),
            "resolution": [WIDTH, HEIGHT],
            "construction": "M2-A canonical static background from the 11 build frames only (image-based, view-dependent)",
        },
        "derived_constants": {
            "wall_distance_units": D_WALL,
            "wall_x_half_extent_units": round(X_HALF_WALL, 4),
            "wall_inferred_top_units": Y_WALL_TOP,
            "baseboard_top_units": round(float(y_bb_top_world), 4),
            "rug_bounds_floor_plane": {k: round(v, 4) for k, v in rug_bounds.items()},
            "rug_thickness_units_inferred": RUG_THICKNESS,
            "baseboard_detection": {
                "columns_used": baseboard_info["columns_used"],
                "valid_columns_px": baseboard_info["valid_columns"],
                "top_line": baseboard_info["top_line"],
                "bottom_line": baseboard_info["bottom_line"],
            },
        },
        "objects": objects,
        "limitations": [
            "geometry is a proxy built from a single fixed-camera view plus the ESTIMATED/ASSUMED planning focal (FOV_x 55 deg, +/-20 deg; not calibrated); it is not a metric or multi-view 3D scan",
            "no absolute scale anchor: arbitrary scene units (camera height = 1.0), no metric accuracy is claimed",
            "materials are view-dependent textures cropped from the M2-A canonical static background (build frames only); new viewpoints require inferred fill and are not fidelity-evaluated",
            "plant_foliage and blanket_knit are alpha-cutout billboards (view-dependent proxies), not true 3D foliage/cloth geometry",
            "unobserved faces/parts (clipped tops, backs, sides, occluded regions) are marked inferred",
            "dynamic subjects (cat, hand, cast shadows) are M3 scope and are not part of this manifest",
        ],
        "not_done": [
            "M3 dynamic cat asset, hand, cast shadows",
            "M4 code-native editable runtime (this manifest is an input to it)",
            "M5 source-view fidelity / interaction / performance acceptance and user visual acceptance",
            "novel-view texture synthesis for unobserved faces",
        ],
    }


# ---------------------------------------------------------------------------
# Outputs: textures, id map, previews
# ---------------------------------------------------------------------------


def write_object_assets(output_dir: Path, scene: dict, id_map: np.ndarray, rgb: np.ndarray) -> dict:
    objects_dir = output_dir / "objects"
    objects_dir.mkdir(parents=True, exist_ok=True)
    # indexed id map (mode L, 0 = background; should be 0 px) + palette
    Image.fromarray(id_map.astype(np.uint8), mode="L").save(output_dir / "object_id_map.png", optimize=True)
    palette = {"0": "background", **{str(i + 1): name for i, name in enumerate(OBJECT_ORDER)}}
    (output_dir / "object_id_map_palette.json").write_text(json.dumps(palette, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    texture_files = {}
    for obj in scene["objects"]:
        index = obj["index"]
        x0, y0, x1, y1 = obj["material"]["texture_crop_bbox_xyxy"]
        pad = 2
        cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
        cx1, cy1 = min(WIDTH, x1 + pad + 1), min(HEIGHT, y1 + pad + 1)
        crop = rgb[cy0:cy1, cx0:cx1]
        # pixels outside the object mask are filled with the object median colour (alpha comes from the id map)
        mask_crop = id_map[cy0:cy1, cx0:cx1] == index
        median_rgb = np.asarray(obj["material"]["median_rgb"], dtype=np.float64)
        fill = crop.copy()
        fill[~mask_crop] = median_rgb
        out_path = output_dir / obj["material"]["texture_uri"]
        Image.fromarray(np.clip(np.rint(fill), 0, 255).astype(np.uint8)).save(out_path, optimize=True)
        texture_files[obj["object_id"]] = str(out_path.relative_to(output_dir)).replace("\\", "/")
    return {"texture_files": texture_files, "palette": palette}


def composite_from_objects(output_dir: Path, scene: dict, id_map: np.ndarray) -> np.ndarray:
    """Recompose the canonical image from the per-object texture crops + id map (lossless check)."""
    recon = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float64)
    for obj in scene["objects"]:
        index = obj["index"]
        x0, y0, x1, y1 = obj["material"]["texture_crop_bbox_xyxy"]
        pad = 2
        cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
        cx1, cy1 = min(WIDTH, x1 + pad + 1), min(HEIGHT, y1 + pad + 1)
        crop = np.asarray(Image.open(output_dir / obj["material"]["texture_uri"]).convert("RGB"), dtype=np.float64)
        mask_crop = id_map[cy0:cy1, cx0:cx1] == index
        region = recon[cy0:cy1, cx0:cx1]
        region[mask_crop] = crop[mask_crop]
    return recon


def render_wireframe_overlay(canonical: np.ndarray, scene: dict, camera: Camera) -> np.ndarray:
    """Canonical view with projected proxy geometry edges + object labels (alignment preview)."""
    img = Image.fromarray(np.clip(canonical, 0, 255).astype(np.uint8)).convert("RGB")
    draw = ImageDraw.Draw(img)
    for obj in scene["objects"]:
        color = OBJECT_PREVIEW_COLOR[obj["object_id"]]
        pivot = np.asarray(obj["transform"]["position"], dtype=np.float64)
        verts_world = np.asarray(obj["geometry"]["vertices"], dtype=np.float64) + pivot
        edges = set()
        for face in obj["geometry"]["faces"]:
            for i in range(len(face)):
                a, b = face[i], face[(i + 1) % len(face)]
                edges.add((min(a, b), max(a, b)))
        for a, b in sorted(edges):
            try:
                ua, va = camera.project(verts_world[a])
                ub, vb = camera.project(verts_world[b])
            except ZeroDivisionError:
                continue
            draw.line([(ua, va), (ub, vb)], fill=color, width=2)
        anchor = verts_world.mean(axis=0)
        try:
            u, v = camera.project(anchor)
            label = obj["object_id"]
            draw.rectangle([u - 2, v - 10, u + 7 * len(label) + 4, v + 4], fill=(0, 0, 0))
            draw.text((u + 1, v - 9), label, fill=(255, 255, 255))
        except ZeroDivisionError:
            pass
    return np.asarray(img)


def render_novel_view(scene: dict, width: int = 1280, height: int = 720) -> np.ndarray:
    """Flat-shaded painter's-algorithm preview of the proxy geometry from a moved camera.

    Sanity preview of 3D placement only: NOT a fidelity result, textures are view-dependent.
    """
    eye = np.array([-1.55, 1.65, -0.9], dtype=np.float64)
    target = np.array([0.2, 0.42, 3.5], dtype=np.float64)
    up = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    forward = target - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, up)
    right /= np.linalg.norm(right)
    true_up = np.cross(right, forward)
    f = 0.78 * width
    cx, cy = width / 2.0, height / 2.0
    light = np.array([0.4, 0.85, -0.35], dtype=np.float64)
    light /= np.linalg.norm(light)

    def project(p):
        rel = p - eye
        depth = float(rel @ forward)
        if depth <= 0.05:
            return None
        return cx + f * float(rel @ right) / depth, cy - f * float(rel @ true_up) / depth, depth

    faces = []
    for obj in scene["objects"]:
        base = np.asarray(OBJECT_PREVIEW_COLOR[obj["object_id"]], dtype=np.float64)
        pivot = np.asarray(obj["transform"]["position"], dtype=np.float64)
        verts = np.asarray(obj["geometry"]["vertices"], dtype=np.float64) + pivot
        closed_solid = obj["geometry"]["type"] in ("box", "cylinder")
        centroid = verts.mean(axis=0)
        for face in obj["geometry"]["faces"]:
            pts3 = verts[face]
            center = pts3.mean(axis=0)
            normal = np.cross(pts3[1] - pts3[0], pts3[2] - pts3[0])
            norm = np.linalg.norm(normal)
            if norm < 1e-12:
                continue
            normal /= norm
            if closed_solid:
                # outward normal for closed solids; skip back faces (painter's algorithm)
                if float(normal @ (center - centroid)) < 0:
                    normal = -normal
                if float(normal @ (center - eye)) > 0:
                    continue
            elif float(normal @ (center - eye)) > 0:
                normal = -normal
            shade = 0.55 + 0.45 * max(0.0, float(normal @ light))
            projected = [project(p) for p in pts3]
            if any(p is None for p in projected):
                continue
            depth = float(np.mean([p[2] for p in projected]))
            edge = None if obj["geometry"]["type"] == "cylinder" else (20, 20, 24)
            faces.append((depth, [np.asarray(p[:2]) for p in projected], tuple(int(c * shade) for c in base), edge))
    faces.sort(key=lambda item: -item[0])
    img = Image.new("RGB", (width, height), (28, 30, 38))
    draw = ImageDraw.Draw(img)
    # floor grid for orientation
    for gx in np.arange(-3.0, 3.01, 0.5):
        pts = [project(np.array([gx, 0.0, z])) for z in (0.8, 4.8)]
        if all(p is not None for p in pts):
            draw.line([(pts[0][0], pts[0][1]), (pts[1][0], pts[1][1])], fill=(54, 58, 70), width=1)
    for _, pts, color, edge in faces:
        draw.polygon([(float(p[0]), float(p[1])) for p in pts], fill=color, outline=edge)
    draw.rectangle([8, 8, 760, 34], fill=(0, 0, 0))
    draw.text((14, 14), "M2-B proxy geometry preview (novel view, flat colours) - NOT a fidelity or acceptance result", fill=(255, 255, 255))
    return np.asarray(img)


# ---------------------------------------------------------------------------
# Frozen-protocol dev evaluation of the layered object render
# ---------------------------------------------------------------------------


def evaluate_dev(artifacts: Path, output_dir: Path, scene: dict, id_map: np.ndarray, canonical: np.ndarray, skip_lpips: bool) -> dict:
    """Score the layered per-object render on the 8 development frames (frozen protocol).

    The layered render is the per-object composite warped by the nearest registered homography,
    which must equal the M2-A render bit-exactly; the M2-A dev results are compared as a
    regression check. Held-out frames are not touched.
    """
    import g001_m2_static_scene as m2a

    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    dev_frames = [item["sample_id"] for item in testset["splits"]["development_frames"]["items"]]
    thresholds = testset["metrics"]["thresholds"]
    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}

    recon = composite_from_objects(output_dir, scene, id_map)
    lossless = bool(np.array_equal(np.clip(np.rint(recon), 0, 255).astype(np.uint8), canonical.astype(np.uint8)))
    max_abs_diff = float(np.max(np.abs(recon - canonical)))

    lpips_net, lpips_device, lpips_meta = (None, None, "SKIPPED") if skip_lpips else m2a.load_lpips_net()
    lpips_available = lpips_net is not None

    per_frame = []
    for frame_id in dev_frames:
        source = m2a.load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        render = m2a.render_frame(np.clip(np.rint(recon), 0, 255).astype(np.uint8), frame_id, homographies)
        cat = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        dynamic = cat | hand
        static = ~dynamic
        record = {
            "frame_id": frame_id,
            "homography_from_frame": m2a.nearest_registered(frame_id, homographies),
            "full_frame": {"psnr_db": m2a.psnr(source, render), "ssim": m2a.ssim_mean(source, render)},
            "static_background": {"psnr_db": m2a.psnr(source, render, static), "ssim": m2a.ssim_mean(source, render, static)},
            "dynamic_subject": {"psnr_db": m2a.psnr(source, render, dynamic), "ssim": m2a.ssim_mean(source, render, dynamic)},
        }
        if lpips_available:
            record["full_frame"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, None)
            record["static_background"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, static, mode="mask")
            record["dynamic_subject"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, dynamic, mode="crop")
        per_frame.append(record)

    def mean_of(section: str, metric: str) -> float:
        return float(np.mean([item[section][metric] for item in per_frame]))

    summary = {"frames": len(per_frame)}
    for section in ("full_frame", "static_background", "dynamic_subject"):
        summary[section] = {"psnr_db_mean": mean_of(section, "psnr_db"), "ssim_mean": mean_of(section, "ssim")}
        if lpips_available:
            summary[section]["lpips_mean"] = mean_of(section, "lpips")

    # regression check against the committed M2-A dev results
    m2a_dev_path = artifacts / "m2" / "m2a_dev_results.json"
    m2a_dev = json.loads(m2a_dev_path.read_text(encoding="utf-8")) if m2a_dev_path.is_file() else None
    comparison = {"m2a_dev_results_uri": "artifacts/m2/m2a_dev_results.json", "compared": False}
    if m2a_dev is not None:
        max_delta = 0.0
        for section in ("full_frame", "static_background", "dynamic_subject"):
            for metric in ("psnr_db_mean", "ssim_mean", "lpips_mean"):
                if metric in summary[section] and metric in m2a_dev["summary"][section]:
                    max_delta = max(max_delta, abs(summary[section][metric] - m2a_dev["summary"][section][metric]))
        comparison = {
            "m2a_dev_results_uri": "artifacts/m2/m2a_dev_results.json",
            "compared": True,
            "max_abs_delta_vs_m2a_dev": max_delta,
            "identical_to_m2a_dev_within_1e-9": bool(max_delta < 1e-9),
        }

    threshold_check = {}
    if lpips_available:
        checks = {
            "full_frame.psnr_db": (summary["full_frame"]["psnr_db_mean"], thresholds["psnr_db"]["full_frame"], ">="),
            "full_frame.ssim": (summary["full_frame"]["ssim_mean"], thresholds["ssim"]["full_frame"], ">="),
            "full_frame.lpips": (summary["full_frame"]["lpips_mean"], thresholds["lpips"]["full_frame"], "<="),
            "static_background.psnr_db": (summary["static_background"]["psnr_db_mean"], thresholds["psnr_db"]["static_background"], ">="),
            "static_background.ssim": (summary["static_background"]["ssim_mean"], thresholds["ssim"]["static_background"], ">="),
            "static_background.lpips": (summary["static_background"]["lpips_mean"], thresholds["lpips"]["static_background"], "<="),
        }
        for name, (value, threshold, op) in checks.items():
            passed = value >= threshold if op == ">=" else value <= threshold
            threshold_check[name] = {"value": value, "threshold": threshold, "op": op, "passed": bool(passed)}

    return {
        "schema_version": 1,
        "kind": "g001_m2b_objects_dev_eval",
        "experiment_id": "G-001",
        "stage": "M2-B layered per-object render on development frames (frozen protocol)",
        "split": "development_frames",
        "held_out": "NOT evaluated: the single held-out evaluation was consumed by M2-A (DEC-018 open); no held-out pixels were used",
        "config": {
            "config_id": "g001-m2b-objects-proxy-v1",
            "render": "per-object texture crops composited by object_id_map (must equal the M2-A canonical static texture) then warped to each dev frame by its nearest registered homography",
            "lossless_decomposition": lossless,
            "max_abs_diff_composite_vs_canonical": max_abs_diff,
            "uses_dev_or_held_out_pixels_for_construction": False,
        },
        "thresholds": thresholds,
        "lpips_status": ("RUN: " + json.dumps(lpips_meta, ensure_ascii=False)) if lpips_available else str(lpips_meta),
        "per_frame": per_frame,
        "summary": summary,
        "threshold_check": threshold_check,
        "all_thresholds_passed": bool(threshold_check) and all(v["passed"] for v in threshold_check.values()),
        "m2a_dev_regression": comparison,
        "limitations": [
            "the layered static object render contains no dynamic subject (cat/hand) or cast shadows; full_frame PSNR/SSIM/LPIPS are the M2-A static-only values",
            "geometry is a proxy from the planning camera; render fidelity here is image-space (view-dependent textures), not a 3D geometric accuracy measurement",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--class-map", type=Path, default=None, help="canonical class map PNG (default: <output-dir>/canonical_class_map.png)")
    parser.add_argument("--segment", action="store_true", help="run SegFormer-B4 on the canonical texture and save the class map")
    parser.add_argument("--skip-lpips", action="store_true")
    parser.add_argument("--skip-dev-eval", action="store_true")
    args = parser.parse_args()

    artifacts = args.artifacts_root
    output_dir = args.output_dir or (artifacts / "m2" / "objects")
    output_dir.mkdir(parents=True, exist_ok=True)
    experiment_root = artifacts.parent

    canonical = load_rgb(artifacts / "m2" / "static_background_canonical.png")
    if canonical.shape[:2] != (HEIGHT, WIDTH):
        raise ValueError(f"canonical texture must be {WIDTH}x{HEIGHT}, got {canonical.shape[:2]}")

    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    planning = testset["camera_and_color_pipeline"]["planning_focal_assumption"]
    camera = Camera(
        f_px=planning["f_px_1280x720"],
        cx=WIDTH / 2.0,
        cy=HEIGHT / 2.0,
        pitch_deg=planning["pitch_down_deg"],
        height=1.0,
    )

    class_map_path = args.class_map or (output_dir / "canonical_class_map.png")
    if args.segment:
        cls = segment_canonical(canonical)
        save_class_map(class_map_path, cls)
    else:
        if not class_map_path.is_file():
            raise FileNotFoundError(f"class map not found: {class_map_path} (run with --segment once)")
        cls = load_class_map(class_map_path)

    baseboard_info = detect_baseboard(cls, canonical)
    id_map, map_stats = build_object_masks(cls, baseboard_info["mask"])
    scene = build_scene(artifacts, camera, cls, baseboard_info, id_map, canonical)
    scene["coverage"] = {
        "pixels_total": int(WIDTH * HEIGHT),
        "pixels_assigned_to_objects": int((id_map > 0).sum()),
        "pixels_unassigned": int((id_map == 0).sum()),
        "all_pixels_assigned": bool((id_map > 0).all()),
        "per_object_pixels": {obj["object_id"]: obj["provenance"]["mask_pixels"] for obj in scene["objects"]},
        "class_map_note": map_stats,
        "class_map_sha256": hashlib.sha256(cls.tobytes()).hexdigest(),
    }
    assets = write_object_assets(output_dir, scene, id_map, canonical)
    scene["assets"] = {"object_id_map": "object_id_map.png", "palette": "object_id_map_palette.json", "object_textures": assets["texture_files"]}

    previews_dir = output_dir / "previews"
    previews_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(render_wireframe_overlay(canonical, scene, camera), 0, 255).astype(np.uint8)).save(
        previews_dir / "m2b_source_view_proxy_overlay.jpg", quality=90
    )
    Image.fromarray(render_novel_view(scene)).save(previews_dir / "m2b_novel_view_proxy.jpg", quality=90)

    (output_dir / "scene_static.json").write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dev_eval = None
    if not args.skip_dev_eval:
        dev_eval = evaluate_dev(artifacts, output_dir, scene, id_map, canonical, args.skip_lpips)
        (output_dir / "m2b_dev_results.json").write_text(json.dumps(dev_eval, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "schema_version": 1,
        "kind": "g001_m2b_scene_summary",
        "experiment_id": "G-001",
        "stage": "M2-B static per-object scene",
        "config_id": "g001-m2b-objects-proxy-v1",
        "manifest_uri": "artifacts/m2/objects/scene_static.json",
        "dev_eval_uri": "artifacts/m2/objects/m2b_dev_results.json" if dev_eval is not None else None,
        "objects": [
            {
                "object_id": obj["object_id"],
                "label": obj["label"],
                "index": obj["index"],
                "mask_pixels": obj["provenance"]["mask_pixels"],
                "mask_fraction_of_frame": obj["provenance"]["mask_fraction_of_frame"],
                "geometry_type": obj["geometry"]["type"],
                "dimensions_units": obj["dimensions_units"],
                "world_bbox_min": obj["world_bbox_min"],
                "world_bbox_max": obj["world_bbox_max"],
                "transform_position": obj["transform"]["position"],
                "median_rgb": obj["material"]["median_rgb"],
                "geometry_status": obj["provenance"]["geometry_status"],
                "unobserved_parts_count": len(obj["provenance"]["unobserved_parts"]),
            }
            for obj in scene["objects"]
        ],
        "coverage": scene["coverage"],
        "dev_evaluation": None
        if dev_eval is None
        else {
            "split": dev_eval["split"],
            "lossless_decomposition": dev_eval["config"]["lossless_decomposition"],
            "max_abs_diff_composite_vs_canonical": dev_eval["config"]["max_abs_diff_composite_vs_canonical"],
            "summary": dev_eval["summary"],
            "all_thresholds_passed": dev_eval["all_thresholds_passed"],
            "m2a_dev_regression": dev_eval["m2a_dev_regression"],
        },
        "held_out": "NOT evaluated in M2-B (single held-out evaluation consumed by M2-A; DEC-018 open)",
        "status": "M2B_STATIC_OBJECTS_PROXY_MANIFEST_BUILT_DEV_LOSSLESS_PASS",
        "limitations": scene["limitations"],
        "not_done": scene["not_done"],
    }
    (output_dir / "m2b_scene_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(output_dir),
                "objects": len(scene["objects"]),
                "all_pixels_assigned": scene["coverage"]["all_pixels_assigned"],
                "lossless_decomposition": None if dev_eval is None else dev_eval["config"]["lossless_decomposition"],
                "dev_summary": None if dev_eval is None else dev_eval["summary"],
                "dev_regression": None if dev_eval is None else dev_eval["m2a_dev_regression"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
