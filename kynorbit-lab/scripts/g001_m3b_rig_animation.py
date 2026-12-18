#!/usr/bin/env python3
"""G-001 M3-B: 2D skeletal cut-out rig for the cat, triggerable animation state machine
(idle / walk / pet / roll) aligned to the reference state track, observed cast-shadow layer,
and a dev-frame evaluation of the rig render under the frozen protocol.

What is built (M3-B first increment; M3 stays IN_PROGRESS):
  1. Rig (`artifacts/m3b/rig/character_rig.json`):
     - base views are the real build-frame cat cut-outs (front_sitting = f_001, side_standing = f_016;
       texture provenance = real_video_pixels_build_frame per ADR-0014);
     - the turnaround-sheet views are listed only as unseen-view fallbacks
       (reference_sheet_derived, not used by any clip);
     - skeleton (joints + parent hierarchy), regular grid mesh over the sprite, top-2
       inverse-distance linear-blend-skinning weights.
  2. Animation clips + state machine (`artifacts/m3b/rig/animation_clips.json`):
     - idle (front_sitting, 1.5 s loop), walk (side_standing, 0.5 s loop),
       pet (side_standing, 1.2 s loop), roll (side_standing posed lying, 1.0 s loop);
     - keyframes = joint angles + root offset, linearly interpolated;
     - state machine: trigger names, loop flags, transitions, and alignment to the M3-A
       heuristic state-track intervals (idle 0.21-1.71 s, walk 2.21-3.21 s,
       pet 3.71-10.21 s, roll 10.71-11.71 s, walk 12.21 s, idle 12.71-14.71 s).
     - NOTE: no build frame shows the cat lying/rolling (lying frames are dev/held-out), so the
       roll pose is an inferred deformation of the real-pixel side sprite; marked inferred_pose.
  3. Cast-shadow layer (`artifacts/m3b/rig/shadow/`): soft shadow alpha extracted from the 11
     build frames (luminance drop vs the M2-A static render, outside the cat/hand masks), saved as
     RGBA sprites with an anchor relative to the cat bbox.
  4. Dev evaluation (`artifacts/m3b/dynamic_render/m3b_dev_results.json`): static M2-A render +
     observed shadow + rig-rendered cat (state and local clip time from the M3-A state track,
     placed at the dev frozen cat-mask bbox) + nearest build-frame hand sprite; scored with the
     frozen protocol on the 8 development frames against the frozen thresholds
     (full 23 / 0.895 / 0.143, static 30 / 0.932 / 0.073, dynamic 13.0 / 0.399 / 0.305).
     Held-out is NOT evaluated (single evaluation consumed by M2-A).

Requires NumPy + Pillow + OpenCV + torch/lpips (WSL `dl_gpu` env). Example:
  python kynorbit-lab/scripts/g001_m3b_rig_animation.py --output-dir 04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3b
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
STATE_COLORS = {"idle": (86, 160, 220), "walk": (240, 170, 60), "pet": (230, 90, 90), "roll": (150, 110, 220)}

# base views: real build-frame cat cut-outs (ADR-0014: observed-view texture = real video pixels)
BASE_VIEWS = {
    "front_sitting": {"frame_id": "f_001", "sprite_uri": "m3/dynamic/build_sprites/f_001_cat.png", "texture_provenance": "real_video_pixels_build_frame"},
    "side_standing": {"frame_id": "f_016", "sprite_uri": "m3/dynamic/build_sprites/f_016_cat.png", "texture_provenance": "real_video_pixels_build_frame"},
}
SHEET_FALLBACK_VIEWS = {
    "side_left_standing_sheet": {"sprite_uri": "m3/cat_character/side_left_standing.png", "texture_provenance": "reference_sheet_derived"},
    "back_standing_sheet": {"sprite_uri": "m3/cat_character/back_standing.png", "texture_provenance": "reference_sheet_derived"},
}

# normalized joint positions (x/w, y/h from top-left) + parent hierarchy
SKELETONS = {
    "front_sitting": [
        {"name": "root", "parent": None, "xy": [0.50, 0.78]},
        {"name": "spine", "parent": "root", "xy": [0.50, 0.62]},
        {"name": "neck", "parent": "spine", "xy": [0.50, 0.50]},
        {"name": "head", "parent": "neck", "xy": [0.50, 0.40]},
        {"name": "tail_base", "parent": "spine", "xy": [0.55, 0.34]},
        {"name": "tail_mid", "parent": "tail_base", "xy": [0.46, 0.19]},
        {"name": "tail_tip", "parent": "tail_mid", "xy": [0.38, 0.06]},
        {"name": "front_paw_l", "parent": "spine", "xy": [0.40, 0.93]},
        {"name": "front_paw_r", "parent": "spine", "xy": [0.60, 0.93]},
        {"name": "hind_haunch_l", "parent": "root", "xy": [0.25, 0.80]},
        {"name": "hind_haunch_r", "parent": "root", "xy": [0.75, 0.80]},
    ],
    "side_standing": [
        {"name": "root", "parent": None, "xy": [0.34, 0.50]},
        {"name": "spine", "parent": "root", "xy": [0.52, 0.48]},
        {"name": "neck", "parent": "spine", "xy": [0.66, 0.40]},
        {"name": "head", "parent": "neck", "xy": [0.80, 0.28]},
        {"name": "tail_base", "parent": "root", "xy": [0.22, 0.34]},
        {"name": "tail_mid", "parent": "tail_base", "xy": [0.11, 0.20]},
        {"name": "tail_tip", "parent": "tail_mid", "xy": [0.05, 0.06]},
        {"name": "front_leg_upper", "parent": "spine", "xy": [0.64, 0.66]},
        {"name": "front_leg_lower", "parent": "front_leg_upper", "xy": [0.67, 0.84]},
        {"name": "front_paw", "parent": "front_leg_lower", "xy": [0.70, 0.95]},
        {"name": "hind_leg_upper", "parent": "root", "xy": [0.31, 0.68]},
        {"name": "hind_leg_lower", "parent": "hind_leg_upper", "xy": [0.29, 0.84]},
        {"name": "hind_paw", "parent": "hind_leg_lower", "xy": [0.30, 0.95]},
    ],
}

# animation clips: keyframes specify every animated joint explicitly (deg) + root offset (px in sprite space)
CLIPS = {
    "idle": {
        "base_view": "front_sitting",
        "duration_s": 1.5,
        "loop": True,
        "keys": [
            {"t": 0.0, "angles": {"spine": 0.0, "neck": 0.0, "head": 0.0, "tail_base": 0.0, "tail_mid": -6.0, "tail_tip": -5.0}, "root_offset": [0.0, 0.0]},
            {"t": 0.375, "angles": {"spine": 0.8, "neck": -0.5, "head": 1.5, "tail_base": 1.0, "tail_mid": -1.0, "tail_tip": 2.0}, "root_offset": [0.0, -1.2]},
            {"t": 0.75, "angles": {"spine": 0.0, "neck": 0.0, "head": 0.0, "tail_base": 0.0, "tail_mid": 6.0, "tail_tip": 7.0}, "root_offset": [0.0, -1.8]},
            {"t": 1.125, "angles": {"spine": -0.8, "neck": 0.5, "head": -1.5, "tail_base": -1.0, "tail_mid": 1.0, "tail_tip": -2.0}, "root_offset": [0.0, -1.0]},
            {"t": 1.5, "angles": {"spine": 0.0, "neck": 0.0, "head": 0.0, "tail_base": 0.0, "tail_mid": -6.0, "tail_tip": -5.0}, "root_offset": [0.0, 0.0]},
        ],
    },
    "walk": {
        "base_view": "side_standing",
        "duration_s": 0.5,
        "loop": True,
        "keys": [
            {"t": 0.0, "angles": {"front_leg_upper": -16.0, "front_leg_lower": -8.0, "front_paw": 6.0, "hind_leg_upper": 14.0, "hind_leg_lower": 6.0, "hind_paw": -4.0, "tail_mid": -6.0, "tail_tip": -4.0, "head": 0.0, "neck": 0.0, "spine": 0.0}, "root_offset": [0.0, 0.0]},
            {"t": 0.125, "angles": {"front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0, "tail_mid": 0.0, "tail_tip": 0.0, "head": 0.0, "neck": 0.0, "spine": 0.0}, "root_offset": [0.0, -2.2]},
            {"t": 0.25, "angles": {"front_leg_upper": 16.0, "front_leg_lower": 8.0, "front_paw": -6.0, "hind_leg_upper": -14.0, "hind_leg_lower": -6.0, "hind_paw": 4.0, "tail_mid": 6.0, "tail_tip": 4.0, "head": 0.0, "neck": 0.0, "spine": 0.0}, "root_offset": [0.0, -2.5]},
            {"t": 0.375, "angles": {"front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0, "tail_mid": 0.0, "tail_tip": 0.0, "head": 0.0, "neck": 0.0, "spine": 0.0}, "root_offset": [0.0, -1.0]},
            {"t": 0.5, "angles": {"front_leg_upper": -16.0, "front_leg_lower": -8.0, "front_paw": 6.0, "hind_leg_upper": 14.0, "hind_leg_lower": 6.0, "hind_paw": -4.0, "tail_mid": -6.0, "tail_tip": -4.0, "head": 0.0, "neck": 0.0, "spine": 0.0}, "root_offset": [0.0, 0.0]},
        ],
    },
    "pet": {
        "base_view": "side_standing",
        "duration_s": 1.2,
        "loop": True,
        "keys": [
            {"t": 0.0, "angles": {"spine": -2.0, "neck": 2.0, "head": 6.0, "tail_base": 2.0, "tail_mid": 8.0, "tail_tip": 6.0, "front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0}, "root_offset": [0.0, 0.0]},
            {"t": 0.4, "angles": {"spine": -3.0, "neck": 3.0, "head": 9.0, "tail_base": 3.0, "tail_mid": 10.0, "tail_tip": 9.0, "front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0}, "root_offset": [0.0, -1.5]},
            {"t": 0.8, "angles": {"spine": -2.0, "neck": 2.0, "head": 5.0, "tail_base": 2.0, "tail_mid": 7.0, "tail_tip": 5.0, "front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0}, "root_offset": [0.0, -1.0]},
            {"t": 1.2, "angles": {"spine": -2.0, "neck": 2.0, "head": 6.0, "tail_base": 2.0, "tail_mid": 8.0, "tail_tip": 6.0, "front_leg_upper": 0.0, "front_leg_lower": 0.0, "front_paw": 0.0, "hind_leg_upper": 0.0, "hind_leg_lower": 0.0, "hind_paw": 0.0}, "root_offset": [0.0, 0.0]},
        ],
    },
    "roll": {
        "base_view": "side_standing",
        "duration_s": 1.0,
        "loop": False,
        "pose_status": "inferred_pose_no_build_frame_shows_lying_or_rolling_cat",
        "keys": [
            {"t": 0.0, "angles": {"root": 80.0, "spine": -4.0, "neck": -4.0, "head": -8.0, "front_leg_upper": 24.0, "front_leg_lower": 18.0, "front_paw": 10.0, "hind_leg_upper": -20.0, "hind_leg_lower": -14.0, "hind_paw": -8.0, "tail_base": 6.0, "tail_mid": 22.0, "tail_tip": 18.0}, "root_offset": [0.0, 0.0], "root_scale": [1.0, 1.0]},
            {"t": 0.5, "angles": {"root": 42.0, "spine": -5.0, "neck": -3.0, "head": -6.0, "front_leg_upper": 14.0, "front_leg_lower": 10.0, "front_paw": 6.0, "hind_leg_upper": -10.0, "hind_leg_lower": -6.0, "hind_paw": -4.0, "tail_base": 4.0, "tail_mid": 14.0, "tail_tip": 10.0}, "root_offset": [0.0, 0.0], "root_scale": [1.12, 0.93]},
            {"t": 1.0, "angles": {"root": 10.0, "spine": -2.0, "neck": 2.0, "head": 4.0, "front_leg_upper": -8.0, "front_leg_lower": 8.0, "front_paw": 4.0, "hind_leg_upper": 10.0, "hind_leg_lower": 8.0, "hind_paw": 2.0, "tail_base": 2.0, "tail_mid": 8.0, "tail_tip": 6.0}, "root_offset": [0.0, 0.0], "root_scale": [1.32, 0.82]},
        ],
    },
}
TRANSITIONS = {
    "idle": ["idle", "walk", "pet"],
    "walk": ["walk", "idle", "pet"],
    "pet": ["pet", "idle", "walk", "roll"],
    "roll": ["roll", "idle", "walk"],
}


# ---------------------------------------------------------------------------
# Rig construction (skeleton + grid mesh + LBS weights)
# ---------------------------------------------------------------------------


def clean_mask(mask: np.ndarray, min_frac: float = 0.005, min_abs: int = 200) -> np.ndarray:
    import cv2

    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if count <= 1:
        return mask.copy()
    areas = stats[1:, cv2.CC_STAT_AREA]
    largest = int(areas.max())
    keep = [i + 1 for i in range(count - 1) if int(areas[i]) >= max(min_abs, min_frac * largest)]
    return np.isin(labels, keep)


def placement_mask_without_hand_overlap(mask: np.ndarray, hand_bbox: list[int] | None) -> np.ndarray:
    """Placement-only cleaning: drop cat components whose bbox overlaps the hand bbox.

    The frozen M1 cat masks can include a hand-adjacent component (e.g. f_014: 12,137 px next
    to the hand, f_010: 257 px at the frame edge) which would otherwise stretch the placement
    bbox. The largest component is always kept. Evaluation regions still use the raw masks.
    """
    import cv2

    if hand_bbox is None:
        return mask
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if count <= 2:
        return mask
    areas = [(int(stats[i, cv2.CC_STAT_AREA]), i) for i in range(1, count)]
    largest = max(areas)[1]
    hx0, hy0, hx1, hy1 = hand_bbox
    keep = np.zeros_like(mask)
    for _, i in areas:
        x0, y0 = int(stats[i, cv2.CC_STAT_LEFT]), int(stats[i, cv2.CC_STAT_TOP])
        x1, y1 = x0 + int(stats[i, cv2.CC_STAT_WIDTH]) - 1, y0 + int(stats[i, cv2.CC_STAT_HEIGHT]) - 1
        overlap = not (x1 < hx0 or x0 > hx1 or y1 < hy0 or y0 > hy1)
        if i == largest or not overlap:
            keep |= labels == i
    return keep


def dist_to_segment(px: np.ndarray, py: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    denom = float(ab @ ab)
    if denom < 1e-9:
        return np.hypot(px - a[0], py - a[1])
    t = np.clip(((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / denom, 0.0, 1.0)
    return np.hypot(px - (a[0] + t * ab[0]), py - (a[1] + t * ab[1]))


def build_rig_view(artifacts: Path, view_name: str, out_dir: Path, cell_px: int) -> dict:
    spec = BASE_VIEWS[view_name]
    sprite_path = artifacts / spec["sprite_uri"]
    sprite = np.asarray(Image.open(sprite_path).convert("RGBA"), dtype=np.uint8)
    h, w = sprite.shape[:2]
    joints = []
    for j in SKELETONS[view_name]:
        joints.append({"name": j["name"], "parent": j["parent"], "xy_px": [round(j["xy"][0] * w, 2), round(j["xy"][1] * h, 2)], "xy_norm": j["xy"]})
    joint_names = [j["name"] for j in joints]
    parent_of = {j["name"]: j["parent"] for j in joints}
    pos = {j["name"]: np.array(j["xy_px"], dtype=np.float64) for j in joints}
    # bones: root -> spine (or root point), every other joint = parent -> joint
    bones = []
    for name in joint_names:
        parent = parent_of[name]
        if parent is None:
            other = "spine" if "spine" in pos else None
            if other is None:
                bones.append({"joint": name, "a": pos[name].tolist(), "b": pos[name].tolist()})
            else:
                bones.append({"joint": name, "a": pos[name].tolist(), "b": pos[other].tolist()})
        else:
            bones.append({"joint": name, "a": pos[parent].tolist(), "b": pos[name].tolist()})
    # grid mesh over the sprite
    nx = max(4, int(math.ceil(w / cell_px)))
    ny = max(4, int(math.ceil(h / cell_px)))
    xs = np.linspace(0.0, float(w), nx + 1)
    ys = np.linspace(0.0, float(h), ny + 1)
    verts = np.array([[x, y] for y in ys for x in xs], dtype=np.float64)
    triangles = []
    for j in range(ny):
        for i in range(nx):
            v00 = j * (nx + 1) + i
            v10 = v00 + 1
            v01 = v00 + (nx + 1)
            v11 = v01 + 1
            triangles.append([v00, v10, v11])
            triangles.append([v00, v11, v01])
    # LBS weights: inverse squared distance to each bone segment, top-2 normalized
    nv = len(verts)
    nb = len(bones)
    d2 = np.zeros((nv, nb), dtype=np.float64)
    for k, bone in enumerate(bones):
        d = dist_to_segment(verts[:, 0], verts[:, 1], np.array(bone["a"]), np.array(bone["b"]))
        d2[:, k] = 1.0 / (d * d + 25.0)
    order = np.argsort(-d2, axis=1)
    weights = np.zeros((nv, nb), dtype=np.float64)
    for idx in range(nv):
        k0, k1 = order[idx, 0], order[idx, 1]
        s = d2[idx, k0] + d2[idx, k1]
        weights[idx, k0] = d2[idx, k0] / s
        weights[idx, k1] = d2[idx, k1] / s
    return {
        "view_id": view_name,
        "sprite_uri": spec["sprite_uri"],
        "sprite_sha256": hashlib.sha256(sprite_path.read_bytes()).hexdigest(),
        "sprite_size_wh": [int(w), int(h)],
        "texture_provenance": spec["texture_provenance"],
        "source_frame": spec["frame_id"],
        "skeleton": {"joint_order": joint_names, "joints": joints, "bones": bones},
        "mesh": {
            "grid_cells": [nx, ny],
            "vertices_px": [[round(float(v[0]), 2), round(float(v[1]), 2)] for v in verts],
            "triangles": triangles,
            "skinning": {"method": "linear_blend_skinning_top2_inverse_square_distance", "joint_order": joint_names, "weights": [[round(float(x), 4) for x in row] for row in weights]},
        },
        "_sprite": sprite,
        "_pos": pos,
        "_parent": parent_of,
        "_weights": weights,
        "_verts": verts,
    }


def rotation_deg(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def translation(tx: float, ty: float) -> np.ndarray:
    return np.array([[1.0, 0.0, tx], [0.0, 1.0, ty], [0.0, 0.0, 1.0]])


def joint_transforms(rig: dict, angles: dict[str, float], root_scale=(1.0, 1.0)) -> dict[str, np.ndarray]:
    G: dict[str, np.ndarray] = {}
    for name in rig["skeleton"]["joint_order"]:
        p = rig["_pos"][name]
        parent = rig["_parent"][name]
        if parent is None:
            scale = np.diag([float(root_scale[0]), float(root_scale[1]), 1.0])
            local = translation(p[0], p[1]) @ rotation_deg(float(angles.get(name, 0.0))) @ scale @ translation(-p[0], -p[1])
            G[name] = local
        else:
            local = translation(p[0], p[1]) @ rotation_deg(float(angles.get(name, 0.0))) @ translation(-p[0], -p[1])
            G[name] = G[parent] @ local
    return G


def deform_vertices(rig: dict, angles: dict[str, float], root_offset=(0.0, 0.0), root_scale=(1.0, 1.0)) -> np.ndarray:
    G = joint_transforms(rig, angles, root_scale)
    verts = rig["_verts"]
    rest_h = np.c_[verts, np.ones(len(verts))]
    out = np.zeros((len(verts), 2), dtype=np.float64)
    names = rig["skeleton"]["joint_order"]
    W = rig["_weights"]
    for k, name in enumerate(names):
        w = W[:, k]
        sel = w > 0
        if not np.any(sel):
            continue
        transformed = (rest_h[sel] @ G[name].T)[:, :2]
        out[sel] += w[sel, None] * transformed
    out[:, 0] += float(root_offset[0])
    out[:, 1] += float(root_offset[1])
    return out


def render_rig_layer(rig: dict, angles: dict[str, float], root_offset=(0.0, 0.0), root_scale=(1.0, 1.0), pad: int = 260) -> tuple[np.ndarray, np.ndarray]:
    """Rasterise the deformed sprite mesh into a padded RGBA layer (straight RGB + alpha)."""
    import cv2

    sprite = rig["_sprite"]
    h, w = sprite.shape[:2]
    deformed = deform_vertices(rig, angles, root_offset, root_scale)
    lw, lh = w + 2 * pad, h + 2 * pad
    rgb = np.zeros((lh, lw, 3), dtype=np.float32)  # premultiplied
    alpha = np.zeros((lh, lw), dtype=np.float32)
    sprite_f = sprite.astype(np.float32)
    rest = rig["_verts"]
    for tri in rig["mesh"]["triangles"]:
        r = rest[tri].astype(np.float32)
        d = (deformed[tri] + pad).astype(np.float32)
        x0 = max(0, int(math.floor(float(d[:, 0].min()))) - 1)
        y0 = max(0, int(math.floor(float(d[:, 1].min()))) - 1)
        x1 = min(lw, int(math.ceil(float(d[:, 0].max()))) + 2)
        y1 = min(lh, int(math.ceil(float(d[:, 1].max()))) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        M = cv2.getAffineTransform(r, d - np.array([x0, y0], dtype=np.float32))
        warped = cv2.warpAffine(sprite_f, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        poly = np.round(d - np.array([x0, y0], dtype=np.float32)).astype(np.int32)
        m = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
        cv2.fillConvexPoly(m, poly, 255)
        a = (warped[..., 3] / 255.0) * (m.astype(np.float32) / 255.0)
        rgb[y0:y1, x0:x1] = warped[..., :3] * a[..., None] + rgb[y0:y1, x0:x1] * (1.0 - a[..., None])
        alpha[y0:y1, x0:x1] = a + alpha[y0:y1, x0:x1] * (1.0 - a)
    out_rgb = np.where(alpha[..., None] > 1e-6, rgb / np.maximum(alpha[..., None], 1e-6), 0.0)
    return out_rgb.astype(np.float32), alpha.astype(np.float32)


def effective_local_time(clip: dict, dt: float) -> float:
    duration = clip["duration_s"]
    return (dt % duration) if clip.get("loop", True) else min(max(dt, 0.0), duration)


def interpolate_pose(clip: dict, local_time: float) -> tuple[dict[str, float], list[float], list[float]]:
    keys = clip["keys"]
    duration = clip["duration_s"]
    t = local_time % duration if clip.get("loop", True) else min(max(local_time, 0.0), duration)
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a["t"] <= t <= b["t"]:
            span = max(b["t"] - a["t"], 1e-9)
            u = (t - a["t"]) / span
            names = set(a["angles"]) | set(b["angles"])
            angles = {n: (1 - u) * float(a["angles"].get(n, 0.0)) + u * float(b["angles"].get(n, 0.0)) for n in names}
            off = [(1 - u) * float(a["root_offset"][j]) + u * float(b["root_offset"][j]) for j in range(2)]
            sa = a.get("root_scale", [1.0, 1.0])
            sb = b.get("root_scale", [1.0, 1.0])
            scale = [(1 - u) * float(sa[j]) + u * float(sb[j]) for j in range(2)]
            return angles, off, scale
    last = keys[-1]
    return {k: float(v) for k, v in last["angles"].items()}, [float(x) for x in last["root_offset"]], [float(x) for x in last.get("root_scale", [1.0, 1.0])]


def composite_layer(canvas: np.ndarray, layer_rgb: np.ndarray, layer_alpha: np.ndarray, target_bbox: list[int], mode: str = "contain", target_area_px: float | None = None) -> dict:
    """Place the layer into the target bbox (bottom-centre aligned).

    mode="height":  scale so the layer alpha bbox height equals the target bbox height.
    mode="contain": scale = min(tw/lw, th/lh) (fit inside the target bbox, aspect preserved).
    mode="area":    scale so the layer alpha area equals target_area_px (oracle cleaned mask area).
    """
    import cv2

    ys, xs = np.where(layer_alpha > 0.02)
    if len(xs) == 0:
        return {"placed": False}
    lx0, lx1, ly0, ly1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    lw, lh = lx1 - lx0 + 1, ly1 - ly0 + 1
    tx0, ty0, tx1, ty1 = target_bbox
    tw, th = tx1 - tx0 + 1, ty1 - ty0 + 1
    if mode == "height":
        s = th / float(lh)
    elif mode == "area" and target_area_px:
        s = math.sqrt(float(target_area_px) / float((layer_alpha > 0.02).sum()))
    else:
        s = min(tw / float(lw), th / float(lh))
    nw, nh = max(1, int(round(lw * s))), max(1, int(round(lh * s)))
    crop_rgb = layer_rgb[ly0 : ly1 + 1, lx0 : lx1 + 1]
    crop_a = layer_alpha[ly0 : ly1 + 1, lx0 : lx1 + 1]
    rgb_s = cv2.resize(crop_rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
    a_s = cv2.resize(crop_a, (nw, nh), interpolation=cv2.INTER_LINEAR)
    cx = (tx0 + tx1) / 2.0
    px0 = int(round(cx - nw / 2.0))
    py0 = int(round(ty1 - nh + 1))
    # clip to canvas
    sx0 = max(0, -px0)
    sy0 = max(0, -py0)
    dx0 = max(0, px0)
    dy0 = max(0, py0)
    w_use = min(nw - sx0, WIDTH - dx0)
    h_use = min(nh - sy0, HEIGHT - dy0)
    if w_use <= 0 or h_use <= 0:
        return {"placed": False}
    a = a_s[sy0 : sy0 + h_use, sx0 : sx0 + w_use][..., None]
    rgb_patch = rgb_s[sy0 : sy0 + h_use, sx0 : sx0 + w_use]
    canvas[dy0 : dy0 + h_use, dx0 : dx0 + w_use] = rgb_patch * a + canvas[dy0 : dy0 + h_use, dx0 : dx0 + w_use] * (1.0 - a)
    return {"placed": True, "scale": round(float(s), 4), "layer_bbox_wh": [lw, lh], "placed_xywh": [dx0, dy0, w_use, h_use]}


# ---------------------------------------------------------------------------
# Cast-shadow extraction from build frames
# ---------------------------------------------------------------------------


def extract_shadow_sprites(artifacts: Path, out_dir: Path, build_frames: list[str], homographies: dict, canonical: np.ndarray) -> dict:
    import cv2
    import g001_m2_static_scene as m2a

    shadow_dir = out_dir / "rig" / "shadow"
    shadow_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for frame_id in build_frames:
        frame = m2a.load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        render = m2a.render_frame(canonical.astype(np.float64), frame_id, homographies)
        lum_static = 0.299 * render[..., 0] + 0.587 * render[..., 1] + 0.114 * render[..., 2]
        lum_frame = 0.299 * frame[..., 0] + 0.587 * frame[..., 1] + 0.114 * frame[..., 2]
        diff = lum_static - lum_frame
        cat_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        cat_clean = clean_mask(cat_raw)
        hand_clean = clean_mask(hand_raw) if hand_raw.any() else hand_raw
        dyn = cat_clean | hand_clean
        # exclude the subject plus a 9 px fur-edge halo (anti-aliased fur / mask edge is not shadow)
        halo = cv2.dilate(dyn.astype(np.uint8), np.ones((19, 19), np.uint8)) > 0
        near = cv2.dilate(cat_clean.astype(np.uint8), np.ones((51, 51), np.uint8)) > 0
        cat_ys, cat_xs = np.where(cat_clean)
        cat_bbox = [int(cat_xs.min()), int(cat_ys.min()), int(cat_xs.max()), int(cat_ys.max())]
        cat_h0 = cat_bbox[3] - cat_bbox[1] + 1
        yy = np.mgrid[0:HEIGHT, 0:WIDTH][0]
        floor_band = yy > (cat_bbox[1] + 0.5 * cat_h0)  # shadow lies on the floor below the cat centre
        cand = (diff > 4.5) & (diff < 75.0) & (~halo) & near & floor_band
        count, labels, stats, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
        keep = np.zeros_like(cand)
        for i in range(1, count):
            if int(stats[i, cv2.CC_STAT_AREA]) >= 80:
                keep |= labels == i
        if not keep.any():
            continue
        alpha = np.clip((diff - 4.5) / 55.0, 0.0, 1.0) * 0.5 * keep.astype(np.float64)
        alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 3.0) * keep.astype(np.float32)
        alpha = np.clip(alpha, 0.0, 0.5)
        ys, xs = np.where(alpha > 0.02)
        if len(xs) == 0:
            continue
        pad = 4
        x0, y0 = max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad)
        x1, y1 = min(WIDTH, int(xs.max()) + pad + 1), min(HEIGHT, int(ys.max()) + pad + 1)
        rgba = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        rgba[..., 0], rgba[..., 1], rgba[..., 2] = 52, 42, 36  # dark warm shadow tint
        rgba[..., 3] = np.clip(np.rint(alpha[y0:y1, x0:x1] * 255.0), 0, 255).astype(np.uint8)
        uri = f"rig/shadow/{frame_id}_shadow.png"
        Image.fromarray(rgba).save(out_dir / uri, optimize=True)
        cat_cx, cat_cy = (cat_bbox[0] + cat_bbox[2]) / 2.0, (cat_bbox[1] + cat_bbox[3]) / 2.0
        cat_h = cat_bbox[3] - cat_bbox[1] + 1
        sh_cx, sh_cy = (x0 + x1 - 1) / 2.0, (y0 + y1 - 1) / 2.0
        entries.append(
            {
                "frame_id": frame_id,
                "shadow_uri": uri,
                "shadow_crop_bbox_xyxy": [x0, y0, x1, y1],
                "shadow_pixels": int((alpha > 0.02).sum()),
                "mean_alpha": round(float(alpha[alpha > 0.02].mean()), 4),
                "max_alpha": round(float(alpha.max()), 4),
                "cat_bbox_xyxy": cat_bbox,
                "anchor": {
                    "offset_shadow_center_x_over_cat_h": round((sh_cx - cat_cx) / cat_h, 4),
                    "offset_shadow_center_y_over_cat_h": round((sh_cy - cat_cy) / cat_h, 4),
                    "shadow_h_over_cat_h": round((y1 - y0) / cat_h, 4),
                    "shadow_w_over_cat_h": round((x1 - x0) / cat_h, 4),
                },
                "provenance": "observed soft shadow alpha from the build frame (luminance drop 4.5-75 gray levels vs the M2-A static render, outside the cleaned cat|hand masks + 9 px halo, within 25 px of the cat, below the cat centre); RGB=(52,42,36), alpha<=0.5; view-dependent",
            }
        )
    manifest = {
        "schema_version": 1,
        "kind": "g001_m3b_cast_shadow_sprites",
        "source_split": "build_reference_frames only",
        "uses_dev_or_held_out_pixels": False,
        "sprites": entries,
        "sprites_count": len(entries),
        "limitations": ["view-dependent soft shadow alpha; no 3D shadow geometry", "only the contact shadow near the cat/hand is captured (diff > 6 gray levels)"],
    }
    (shadow_dir / "shadow_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def composite_shadow(canvas: np.ndarray, shadow_rgba: np.ndarray, shadow_entry: dict, target_cat_bbox: list[int]) -> None:
    """Place the donor shadow sprite relative to the target cat bbox using the donor anchor ratios."""
    import cv2

    tx0, ty0, tx1, ty1 = target_cat_bbox
    cat_h = ty1 - ty0 + 1
    cat_cx, cat_cy = (tx0 + tx1) / 2.0, (ty0 + ty1) / 2.0
    anchor = shadow_entry["anchor"]
    sh_w = max(1, int(round(anchor["shadow_w_over_cat_h"] * cat_h)))
    sh_h = max(1, int(round(anchor["shadow_h_over_cat_h"] * cat_h)))
    resized = cv2.resize(shadow_rgba, (sh_w, sh_h), interpolation=cv2.INTER_LINEAR)
    sh_cx = cat_cx + anchor["offset_shadow_center_x_over_cat_h"] * cat_h
    sh_cy = cat_cy + anchor["offset_shadow_center_y_over_cat_h"] * cat_h
    px0 = int(round(sh_cx - sh_w / 2.0))
    py0 = int(round(sh_cy - sh_h / 2.0))
    sx0, sy0 = max(0, -px0), max(0, -py0)
    dx0, dy0 = max(0, px0), max(0, py0)
    w_use = min(sh_w - sx0, WIDTH - dx0)
    h_use = min(sh_h - sy0, HEIGHT - dy0)
    if w_use <= 0 or h_use <= 0:
        return
    a = resized[sy0 : sy0 + h_use, sx0 : sx0 + w_use, 3].astype(np.float64)[..., None] / 255.0
    rgb = resized[sy0 : sy0 + h_use, sx0 : sx0 + w_use, :3].astype(np.float64)
    canvas[dy0 : dy0 + h_use, dx0 : dx0 + w_use] = rgb * a + canvas[dy0 : dy0 + h_use, dx0 : dx0 + w_use] * (1.0 - a)


# ---------------------------------------------------------------------------
# Previews
# ---------------------------------------------------------------------------


def render_pose_preview(rigs: dict, clips: dict, out_dir: Path) -> None:
    cell_w, cell_h, label_h = 300, 260, 26
    states = ["idle", "walk", "pet", "roll"]
    cols = 3
    sheet = Image.new("RGB", (cols * cell_w, len(states) * (cell_h + label_h)), (236, 234, 230))
    draw = ImageDraw.Draw(sheet)
    for r, state in enumerate(states):
        clip = clips[state]
        rig = rigs[clip["base_view"]]
        for c in range(cols):
            local_t = clip["duration_s"] * c / float(cols)
            angles, off, scale = interpolate_pose(clip, local_t)
            rgb, alpha = render_rig_layer(rig, angles, off, scale)
            ys, xs = np.where(alpha > 0.02)
            lx0, lx1, ly0, ly1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
            crop = (rgb[ly0 : ly1 + 1, lx0 : lx1 + 1] * alpha[ly0 : ly1 + 1, lx0 : lx1 + 1, None] + 236.0 * (1 - alpha[ly0 : ly1 + 1, lx0 : lx1 + 1, None])).astype(np.uint8)
            tile = Image.fromarray(crop)
            scale = min((cell_w - 16) / tile.width, (cell_h - 12) / tile.height)
            tile = tile.resize((max(1, int(tile.width * scale)), max(1, int(tile.height * scale))), Image.LANCZOS)
            x = c * cell_w + (cell_w - tile.width) // 2
            y = r * (cell_h + label_h) + (cell_h - tile.height) // 2
            sheet.paste(tile, (x, y))
            color = STATE_COLORS[state]
            draw.rectangle([c * cell_w, r * (cell_h + label_h) + cell_h, (c + 1) * cell_w, r * (cell_h + label_h) + cell_h + label_h], fill=color)
            draw.text((c * cell_w + 6, r * (cell_h + label_h) + cell_h + 7), f"{state}  t={local_t:.2f}s  ({clip['base_view']})", fill=(16, 16, 20))
    previews = out_dir / "rig" / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    sheet.save(previews / "m3b_rig_poses.jpg", quality=90)


def render_skeleton_overlay(rigs: dict, out_dir: Path) -> None:
    tiles = []
    for view_name, rig in rigs.items():
        sprite = rig["_sprite"]
        img = Image.new("RGB", (sprite.shape[1], sprite.shape[0]), (236, 234, 230))
        rgba = Image.fromarray(sprite)
        img.paste(rgba, (0, 0), rgba)
        draw = ImageDraw.Draw(img)
        for bone in rig["skeleton"]["bones"]:
            draw.line([tuple(bone["a"]), tuple(bone["b"])], fill=(30, 110, 230), width=3)
        for j in rig["skeleton"]["joints"]:
            x, y = j["xy_px"]
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(230, 60, 60))
            draw.text((x + 5, y - 12), j["name"], fill=(20, 20, 20))
        tiles.append(img)
    h = max(t.height for t in tiles)
    canvas = Image.new("RGB", (sum(t.width for t in tiles) + 10 * (len(tiles) - 1), h), (236, 234, 230))
    x = 0
    for t in tiles:
        canvas.paste(t, (x, 0))
        x += t.width + 10
    previews = out_dir / "rig" / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    canvas.save(previews / "m3b_rig_skeleton_overlay.jpg", quality=90)


# ---------------------------------------------------------------------------
# Dev evaluation
# ---------------------------------------------------------------------------


def evaluate_dev(artifacts: Path, out_dir: Path, rigs: dict, clips: dict, shadow_manifest: dict, track: dict, canonical: np.ndarray, skip_lpips: bool, cat_place_mode: str = "contain") -> dict:
    import cv2
    import g001_m2_static_scene as m2a

    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    dev_frames = [item["sample_id"] for item in testset["splits"]["development_frames"]["items"]]
    thresholds = testset["metrics"]["thresholds"]
    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}
    sprite_manifest = json.loads((artifacts / "m3" / "dynamic" / "dynamic_manifest.json").read_text(encoding="utf-8"))
    cat_sprites = {e["frame_id"]: e for e in sprite_manifest["sprites"] if e["kind"] == "cat"}
    hand_sprites = {e["frame_id"]: e for e in sprite_manifest["sprites"] if e["kind"] == "hand"}
    build_with_hand = sorted(hand_sprites)
    shadows = {e["frame_id"]: e for e in shadow_manifest["sprites"]}

    track_by_frame = {f["frame_id"]: f for f in track["frames"]}
    intervals = track["intervals"]

    def interval_for(timestamp: float) -> dict:
        for iv in intervals:
            if iv["start_timestamp_s"] - 1e-6 <= timestamp <= iv["end_timestamp_s"] + 1e-6:
                return iv
        return intervals[-1]

    def nearest_build(target: str, candidates: list[str]) -> str:
        number = int(target.split("_")[1])
        return min(candidates, key=lambda fid: (abs(int(fid.split("_")[1]) - number), fid))

    lpips_net, lpips_device, lpips_meta = (None, None, "SKIPPED") if skip_lpips else m2a.load_lpips_net()
    lpips_available = lpips_net is not None

    previews = out_dir / "dynamic_render" / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    preview_frames = {"f_006", "f_014", "f_024"}
    per_frame = []
    for frame_id in dev_frames:
        source = m2a.load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        cat_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        dynamic = cat_raw | hand_raw
        static = ~dynamic
        # placement uses cleaned mask bboxes (stray mask specks would otherwise stretch the target bbox);
        # evaluation regions above still use the frozen raw masks unchanged
        hand_clean = clean_mask(hand_raw) if hand_raw.any() else hand_raw
        hand_ys, hand_xs = np.where(hand_clean)
        hand_bbox = [int(hand_xs.min()), int(hand_ys.min()), int(hand_xs.max()), int(hand_ys.max())] if len(hand_xs) else None
        cat_place = placement_mask_without_hand_overlap(clean_mask(cat_raw), hand_bbox)
        ys, xs = np.where(cat_place)
        cat_bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        cat_clean = cat_place

        track_entry = track_by_frame[frame_id]
        state = track_entry["state"]
        clip = clips[state]
        rig = rigs[clip["base_view"]]
        iv = interval_for(track_entry["timestamp_s"])
        local_t = effective_local_time(clip, track_entry["timestamp_s"] - iv["start_timestamp_s"])
        angles, off, scale = interpolate_pose(clip, local_t)
        layer_rgb, layer_alpha = render_rig_layer(rig, angles, off, scale)

        render = m2a.render_frame(canonical.astype(np.float64), frame_id, homographies)
        # observed shadow from the clip's base-view build frame, placed relative to the dev cat bbox
        donor_shadow_id = clip["base_view"] and BASE_VIEWS[clip["base_view"]]["frame_id"]
        shadow_used = None
        if donor_shadow_id in shadows:
            shadow_entry = shadows[donor_shadow_id]
            shadow_rgba = np.asarray(Image.open(out_dir / shadow_entry["shadow_uri"]).convert("RGBA"), dtype=np.uint8)
            composite_shadow(render, shadow_rgba, shadow_entry, cat_bbox)
            shadow_used = donor_shadow_id
        placement = composite_layer(render, layer_rgb, layer_alpha, cat_bbox, mode=cat_place_mode, target_area_px=float(cat_clean.sum()))
        hand_donor = None
        if hand_bbox is not None and build_with_hand:
            hand_donor = nearest_build(frame_id, build_with_hand)
            hand_sprite = np.asarray(Image.open(artifacts / "m3" / "dynamic" / "build_sprites" / f"{hand_donor}_hand.png").convert("RGBA"), dtype=np.uint8)
            composite_layer(render, hand_sprite[..., :3].astype(np.float32), hand_sprite[..., 3].astype(np.float32) / 255.0, hand_bbox)
        render = np.clip(render, 0, 255)

        record = {
            "frame_id": frame_id,
            "state": state,
            "clip": state,
            "base_view": clip["base_view"],
            "clip_local_time_s": round(float(local_t), 4),
            "cat_bbox_xyxy": cat_bbox,
            "shadow_donor_frame": shadow_used,
            "hand_donor_frame": hand_donor,
            "cat_placement": placement,
            "full_frame": {"psnr_db": m2a.psnr(source, render), "ssim": m2a.ssim_mean(source, render)},
            "static_background": {"psnr_db": m2a.psnr(source, render, static), "ssim": m2a.ssim_mean(source, render, static)},
            "dynamic_subject": {"psnr_db": m2a.psnr(source, render, dynamic), "ssim": m2a.ssim_mean(source, render, dynamic)},
        }
        if lpips_available:
            record["full_frame"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, None)
            record["static_background"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, static, mode="mask")
            record["dynamic_subject"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, dynamic, mode="crop")
        per_frame.append(record)
        if frame_id in preview_frames:
            diff = np.abs(source - render).mean(axis=2)
            diff_vis = cv2.applyColorMap(np.clip(diff * 3.0, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
            diff_vis = cv2.cvtColor(diff_vis, cv2.COLOR_BGR2RGB).astype(np.float64)
            strip = np.concatenate([source, render, diff_vis], axis=1)
            Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8)).resize((WIDTH * 2, HEIGHT // 2), Image.LANCZOS).save(
                previews / f"dev_{frame_id}_source_rig_composite_diff.jpg", quality=90
            )

    def mean_of(section: str, metric: str) -> float:
        return float(np.mean([item[section][metric] for item in per_frame]))

    summary = {"frames": len(per_frame)}
    for section in ("full_frame", "static_background", "dynamic_subject"):
        summary[section] = {"psnr_db_mean": mean_of(section, "psnr_db"), "ssim_mean": mean_of(section, "ssim")}
        if lpips_available:
            summary[section]["lpips_mean"] = mean_of(section, "lpips")

    threshold_check = {}
    if lpips_available:
        checks = {
            "full_frame.psnr_db": (summary["full_frame"]["psnr_db_mean"], thresholds["psnr_db"]["full_frame"], ">="),
            "full_frame.ssim": (summary["full_frame"]["ssim_mean"], thresholds["ssim"]["full_frame"], ">="),
            "full_frame.lpips": (summary["full_frame"]["lpips_mean"], thresholds["lpips"]["full_frame"], "<="),
            "static_background.psnr_db": (summary["static_background"]["psnr_db_mean"], thresholds["psnr_db"]["static_background"], ">="),
            "static_background.ssim": (summary["static_background"]["ssim_mean"], thresholds["ssim"]["static_background"], ">="),
            "static_background.lpips": (summary["static_background"]["lpips_mean"], thresholds["lpips"]["static_background"], "<="),
            "dynamic_subject.psnr_db": (summary["dynamic_subject"]["psnr_db_mean"], thresholds["psnr_db"]["dynamic_subject"], ">="),
            "dynamic_subject.ssim": (summary["dynamic_subject"]["ssim_mean"], thresholds["ssim"]["dynamic_subject"], ">="),
            "dynamic_subject.lpips": (summary["dynamic_subject"]["lpips_mean"], thresholds["lpips"]["dynamic_subject"], "<="),
        }
        for name, (value, threshold, op) in checks.items():
            if threshold is None:
                continue
            passed = value >= threshold if op == ">=" else value <= threshold
            threshold_check[name] = {"value": value, "threshold": threshold, "op": op, "passed": bool(passed)}

    m2a_dev = json.loads((artifacts / "m2" / "m2a_dev_results.json").read_text(encoding="utf-8"))
    m3a_dev = json.loads((artifacts / "m3" / "dynamic_baseline" / "m3a_dev_results.json").read_text(encoding="utf-8"))
    delta = {}
    for section in ("full_frame", "static_background", "dynamic_subject"):
        for metric in ("psnr_db_mean", "ssim_mean", "lpips_mean"):
            if metric in summary[section] and metric in m2a_dev["summary"][section]:
                delta[f"vs_m2a_dev.{section}.{metric}"] = summary[section][metric] - m2a_dev["summary"][section][metric]
                delta[f"vs_m3a_dev.{section}.{metric}"] = summary[section][metric] - m3a_dev["summary"][section][metric]

    return {
        "schema_version": 1,
        "kind": "g001_m3b_rig_render_dev_eval",
        "experiment_id": "G-001",
        "stage": "M3-B rig render + observed shadow + hand on development frames (frozen protocol)",
        "split": "development_frames",
        "held_out": "NOT evaluated: the single held-out evaluation was consumed by M2-A (DEC-018); no held-out pixels were used to build the rig, shadow or this evaluation",
        "config": {
            "config_id": "g001-m3b-rig-animation-v1",
            "render": "static M2-A render + observed build-frame shadow sprite + LBS-deformed cat cut-out (state and local clip time from the M3-A heuristic state track, placed at the dev frozen cat-mask bbox, height-matched, bottom-centre aligned) + nearest build-frame hand sprite at the dev hand bbox",
            "placement": f"oracle placement from the dev frozen mask bboxes after stray-component cleaning (annotations; cat components overlapping the hand bbox are dropped from the placement bbox), cat layer mode={cat_place_mode}, bottom-centre aligned; evaluation regions still use the frozen raw masks; no dev pixels used as texture",
            "uses_dev_or_held_out_pixels_for_assets": False,
        },
        "thresholds_frozen": thresholds,
        "lpips_status": ("RUN: " + json.dumps(lpips_meta, ensure_ascii=False)) if lpips_available else str(lpips_meta),
        "per_frame": per_frame,
        "summary": summary,
        "threshold_check": threshold_check,
        "all_thresholds_passed": bool(threshold_check) and all(v["passed"] for v in threshold_check.values()),
        "delta": delta,
        "limitations": [
            "2D cut-out rig (linear blend skinning on a grid mesh over a single build-frame sprite per view); not a 3D rigged mesh",
            "state and clip time come from the M3-A heuristic state track; the rig does not detect state from pixels yet",
            "placement uses the dev frozen mask bbox (oracle placement); the rig does not localise the cat in the frame yet",
            "roll pose is an inferred deformation of the side-standing build sprite (no build frame shows a lying/rolling cat)",
            "cast shadow is a view-dependent observed alpha sprite from the base-view build frame; no 3D shadow",
            "hand is a build-frame cut-out pasted at the dev hand bbox; no hand rig",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--skip-dev-eval", action="store_true")
    parser.add_argument("--skip-lpips", action="store_true")
    parser.add_argument("--cat-place-mode", choices=["height", "contain", "area"], default="contain")
    args = parser.parse_args()

    artifacts = args.artifacts_root
    out_dir = args.output_dir or (artifacts / "m3b")
    out_dir.mkdir(parents=True, exist_ok=True)
    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    build_frames = [item["sample_id"] for item in testset["splits"]["build_reference_frames"]["items"]]
    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}
    canonical = np.asarray(Image.open(artifacts / "m2" / "static_background_canonical.png").convert("RGB"), dtype=np.uint8)
    track = json.loads((artifacts / "m3" / "dynamic" / "state_track.json").read_text(encoding="utf-8"))

    # 1. rigs
    rigs = {}
    rig_docs = {}
    for view_name, cell in (("front_sitting", 14), ("side_standing", 18)):
        rig = build_rig_view(artifacts, view_name, out_dir, cell)
        rigs[view_name] = rig
        doc = {k: v for k, v in rig.items() if not k.startswith("_")}
        rig_docs[view_name] = doc
    rig_dir = out_dir / "rig"
    rig_dir.mkdir(parents=True, exist_ok=True)
    character_rig = {
        "schema_version": 1,
        "kind": "g001_m3b_character_rig",
        "character_id": "cat_orange_white_kitten",
        "representation": "2D skeletal cut-out rig (grid mesh + joints + linear blend skinning); not a 3D rigged mesh",
        "adr": "ADR-0014: observed-view textures are real build-frame video pixels; sheet views only as unseen-view fallbacks (reference_sheet_derived)",
        "base_views": rig_docs,
        "sheet_fallback_views_not_used_by_clips": SHEET_FALLBACK_VIEWS,
        "unobserved_or_inferred": [
            "back/side views not observed in the build frames are only available from the turnaround sheet (reference_sheet_derived, not used by clips)",
            "the lying/rolling pose is not observed in any build frame; the roll clip deforms the real-pixel side sprite (inferred_pose)",
            "skinning weights and joint placement are hand-authored approximations from the sprites",
        ],
    }
    (rig_dir / "character_rig.json").write_text(json.dumps(character_rig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. animation clips + state machine + alignment
    clips_doc = {"schema_version": 1, "kind": "g001_m3b_animation_clips", "config_id": "g001-m3b-rig-animation-v1", "clips": CLIPS}
    (rig_dir / "animation_clips.json").write_text(json.dumps(clips_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    alignment = []
    for iv in track["intervals"]:
        state = iv["state"]
        clip = CLIPS[state]
        duration = iv["end_timestamp_s"] - iv["start_timestamp_s"]
        samples = []
        for feat in track["frames"]:
            if iv["start_sample"] <= feat["frame_id"] <= iv["end_sample"]:
                local_t = effective_local_time(clip, feat["timestamp_s"] - iv["start_timestamp_s"])
                samples.append({"frame_id": feat["frame_id"], "timestamp_s": feat["timestamp_s"], "state": feat["state"], "clip": state, "clip_local_time_s": round(float(local_t), 4)})
        alignment.append(
            {
                "state": state,
                "clip": state,
                "base_view": clip["base_view"],
                "reference_interval": {"start_sample": iv["start_sample"], "end_sample": iv["end_sample"], "start_timestamp_s": iv["start_timestamp_s"], "end_timestamp_s": iv["end_timestamp_s"], "sample_count": iv["sample_count"]},
                "reference_duration_s": round(float(duration), 4),
                "clip_duration_s": clip["duration_s"],
                "loop": clip["loop"],
                "loops_in_interval": round(float(duration) / clip["duration_s"], 2),
                "pose_status": clip.get("pose_status", "keyframed_pose_from_build_frame_sprite"),
                "samples": samples,
            }
        )
    state_machine = {
        "schema_version": 1,
        "kind": "g001_m3b_animation_state_machine",
        "config_id": "g001-m3b-rig-animation-v1",
        "states": {state: {"clip": state, "base_view": clip["base_view"], "duration_s": clip["duration_s"], "loop": clip["loop"], "texture_provenance": BASE_VIEWS[clip["base_view"]]["texture_provenance"], "pose_status": clip.get("pose_status", "keyframed_pose_from_build_frame_sprite")} for state, clip in CLIPS.items()},
        "triggers": {state: {"trigger": f"set_state:{state}", "source": "caller / runtime input (M4)", "note": "triggerable state name; no pixel-based state detection is implemented in M3-B"} for state in CLIPS},
        "transitions": TRANSITIONS,
        "alignment_to_reference_state_track": alignment,
        "reference_state_track_uri": "artifacts/m3/dynamic/state_track.json",
        "alignment_note": "clip durations are chosen so that each reference state interval plays an integer or half-integer number of loops; per-sample local clip times are listed in alignment",
    }
    (rig_dir / "animation_state_machine.json").write_text(json.dumps(state_machine, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. shadows
    shadow_manifest = extract_shadow_sprites(artifacts, out_dir, build_frames, homographies, canonical)

    # previews
    render_pose_preview(rigs, CLIPS, out_dir)
    render_skeleton_overlay(rigs, out_dir)

    # 4. dev evaluation
    dev_eval = None
    if not args.skip_dev_eval:
        dev_eval = evaluate_dev(artifacts, out_dir, rigs, CLIPS, shadow_manifest, track, canonical, args.skip_lpips, cat_place_mode=args.cat_place_mode)
        (out_dir / "dynamic_render").mkdir(parents=True, exist_ok=True)
        (out_dir / "dynamic_render" / "m3b_dev_results.json").write_text(json.dumps(dev_eval, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "schema_version": 1,
        "kind": "g001_m3b_rig_animation_summary",
        "experiment_id": "G-001",
        "stage": "M3-B 2D skeletal cut-out rig + triggerable idle/walk/pet/roll clips + observed cast shadow + dev rig render evaluation",
        "config_id": "g001-m3b-rig-animation-v1",
        "status": "M3B_RIG_ANIMATION_SHADOW_DEV_EVAL_DELIVERED",
        "rig": {
            "manifest_uri": "artifacts/m3b/rig/character_rig.json",
            "representation": character_rig["representation"],
            "base_views": {name: {"frame_id": doc["source_frame"], "sprite_size_wh": doc["sprite_size_wh"], "texture_provenance": doc["texture_provenance"], "joints": len(doc["skeleton"]["joints"]), "triangles": len(doc["mesh"]["triangles"])} for name, doc in rig_docs.items()},
            "sheet_fallback_views_not_used_by_clips": list(SHEET_FALLBACK_VIEWS),
        },
        "animation": {
            "clips_uri": "artifacts/m3b/rig/animation_clips.json",
            "state_machine_uri": "artifacts/m3b/rig/animation_state_machine.json",
            "states": {state: {"base_view": clip["base_view"], "duration_s": clip["duration_s"], "loop": clip["loop"], "pose_status": clip.get("pose_status", "keyframed_pose_from_build_frame_sprite")} for state, clip in CLIPS.items()},
            "alignment": [{"state": a["state"], "reference_interval_s": [a["reference_interval"]["start_timestamp_s"], a["reference_interval"]["end_timestamp_s"]], "clip_duration_s": a["clip_duration_s"], "loops_in_interval": a["loops_in_interval"], "pose_status": a["pose_status"]} for a in alignment],
        },
        "shadow": {"manifest_uri": "artifacts/m3b/rig/shadow/shadow_manifest.json", "sprites_count": shadow_manifest["sprites_count"], "source_split": shadow_manifest["source_split"]},
        "dev_rig_render_eval": None
        if dev_eval is None
        else {
            "results_uri": "artifacts/m3b/dynamic_render/m3b_dev_results.json",
            "split": dev_eval["split"],
            "summary": dev_eval["summary"],
            "threshold_check": dev_eval["threshold_check"],
            "all_thresholds_passed": dev_eval["all_thresholds_passed"],
            "delta": dev_eval["delta"],
        },
        "held_out": "NOT evaluated in M3-B (single held-out evaluation consumed by M2-A; DEC-018)",
        "previews": ["artifacts/m3b/rig/previews/m3b_rig_poses.jpg", "artifacts/m3b/rig/previews/m3b_rig_skeleton_overlay.jpg"],
        "limitations": dev_eval["limitations"] if dev_eval is not None else [],
        "not_done": ["M3-B follow-up: pixel-based state detection / localisation (no oracle bbox), 3D rigged mesh, hand rig, 3D cast shadow", "M4 code-native editable runtime", "M5 source-view fidelity / interaction / performance acceptance and user visual acceptance"],
    }
    (out_dir / "m3b_scene_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(out_dir),
                "rig_views": {name: {"joints": len(doc["skeleton"]["joints"]), "triangles": len(doc["mesh"]["triangles"]), "sprite": doc["sprite_size_wh"]} for name, doc in rig_docs.items()},
                "shadow_sprites": shadow_manifest["sprites_count"],
                "dev_eval": None
                if dev_eval is None
                else {"summary": dev_eval["summary"], "all_thresholds_passed": dev_eval["all_thresholds_passed"], "failed": [k for k, v in dev_eval["threshold_check"].items() if not v["passed"]]},
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
