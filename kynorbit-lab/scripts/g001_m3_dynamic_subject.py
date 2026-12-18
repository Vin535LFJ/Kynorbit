#!/usr/bin/env python3
"""G-001 M3-A: dynamic subject assets (cat character sheet cutouts, build-frame cat/hand sprites),
heuristic dynamic-state track and a dynamic baseline on the development frames.

Scope of M3-A (first dynamic-subject increment; M3 stays IN_PROGRESS):
  1. Cat character asset from the user-provided three-view turnaround sheet cat_2_2k.png:
     SAM ViT-Base (facebook/sam-vit-base, Apache-2.0) box+point prompts per view -> three RGBA
     view sprites (front sitting / left-facing side / back) + cat_character.json.
  2. Dynamic subject sprites from the 11 BUILD frames only: cat (and hand/forearm where present)
     RGBA cut-outs using the frozen M1 masks (stray components < 0.5% of the largest component
     and < 200 px removed), with per-sprite bbox / area / centroid / timestamp provenance.
  3. Heuristic dynamic-state track over the 30 sampled 2 fps frames (idle / walk / pet / roll)
     from mask features only (no pixel fitting): explicit rule strings per frame; intervals;
     labelled contact sheet for visual checking. Labels are heuristics, not ground truth.
  4. Dynamic baseline on the 8 development frames (frozen protocol, identical metric code to
     g001_testset_static_scene / g001_testset_pilot): static M2-A render + nearest BUILD-frame
     cat/hand sprites pasted at the dev frame's frozen mask bbox -> full_frame / static_background
     / dynamic_subject PSNR, SSIM, LPIPS. No dev or held-out pixels are used to build the assets.
     Dynamic thresholds: when the test set has frozen dynamic_subject thresholds (frozen on
     2026-12-18 from this baseline, DEC-019) the dev baseline is checked against them; otherwise
     the rounded baseline is recorded as PROPOSED only.
     Held-out is NOT evaluated (its single evaluation was consumed by M2-A).

Requires NumPy + Pillow + OpenCV + torch + transformers + lpips (WSL `dl_gpu` env). Example:
  python kynorbit-lab/scripts/g001_m3_dynamic_subject.py --output-dir 04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3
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
SAM_MODEL = "facebook/sam-vit-base"
SAM_SNAPSHOT = "70c1a07f894ebb5b307fd9eaaee97b9dfc16068f"
STATE_COLORS = {
    "idle": (86, 160, 220),
    "walk": (240, 170, 60),
    "pet": (230, 90, 90),
    "roll": (150, 110, 220),
}

# cat turnaround views: generous box prompt + interior point prompt in native 2944x1472 coordinates
CAT_VIEWS = [
    {"view_id": "front_sitting", "box_xyxy": [180, 150, 880, 1330], "point_xy": [520, 780], "pose_note": "front sitting view, tail raised behind the head"},
    {"view_id": "side_left_standing", "box_xyxy": [900, 150, 2130, 1330], "point_xy": [1450, 820], "pose_note": "left-facing standing side view, tail raised"},
    {"view_id": "back_standing", "box_xyxy": [2150, 150, 2880, 1300], "point_xy": [2480, 780], "pose_note": "back standing view, tail raised"},
]


# ---------------------------------------------------------------------------
# Mask utilities
# ---------------------------------------------------------------------------


def load_mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def clean_mask(mask: np.ndarray, min_frac: float = 0.005, min_abs: int = 200) -> tuple[np.ndarray, dict]:
    """Keep the main connected component(s) of a dynamic mask; drop stray specks.

    Keeps components with area >= max(min_abs, min_frac * largest_component_area). This removes
    small false positives (e.g. 137 px near the plant leaves in f_016) while keeping genuine
    detached body parts (e.g. 5,058 px in f_011, 12,137 px in f_014).
    """
    import cv2

    mask_u8 = mask.astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask_u8, 8)
    if count <= 1:
        return mask.copy(), {"components_total": 0, "components_kept": 0, "pixels_raw": int(mask.sum()), "pixels_cleaned": int(mask.sum()), "dropped_components": []}
    areas = stats[1:, cv2.CC_STAT_AREA]
    largest = int(areas.max())
    keep_ids = [i + 1 for i in range(count - 1) if int(areas[i]) >= max(min_abs, min_frac * largest)]
    cleaned = np.isin(labels, keep_ids)
    dropped = [
        {"area_px": int(areas[i]), "bbox_xywh": [int(stats[i + 1, cv2.CC_STAT_LEFT]), int(stats[i + 1, cv2.CC_STAT_TOP]), int(stats[i + 1, cv2.CC_STAT_WIDTH]), int(stats[i + 1, cv2.CC_STAT_HEIGHT])]}
        for i in range(count - 1)
        if (i + 1) not in keep_ids
    ]
    return cleaned, {"components_total": count - 1, "components_kept": len(keep_ids), "pixels_raw": int(mask.sum()), "pixels_cleaned": int(cleaned.sum()), "dropped_components": dropped}


def mask_features(mask: np.ndarray) -> dict:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return {"area_px": 0, "bbox_xyxy": None, "bbox_wh": None, "centroid_xy": None}
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    return {
        "area_px": int(mask.sum()),
        "bbox_xyxy": [x0, y0, x1, y1],
        "bbox_wh": [x1 - x0 + 1, y1 - y0 + 1],
        "centroid_xy": [round(float(xs.mean()), 2), round(float(ys.mean()), 2)],
    }


def bbox_gap(a: list[int] | None, b: list[int] | None) -> float | None:
    """Minimum axis-aligned gap in px between two xyxy bboxes (0 if overlapping)."""
    if a is None or b is None:
        return None
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
    return float(math.hypot(dx, dy))


# ---------------------------------------------------------------------------
# 1. Cat character asset from the turnaround sheet
# ---------------------------------------------------------------------------


def build_cat_character(artifacts: Path, out_dir: Path, reuse: bool = False) -> dict:
    character_dir = out_dir / "cat_character"
    character_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = character_dir / "cat_character.json"
    if reuse and manifest_path.is_file():
        return json.loads(manifest_path.read_text(encoding="utf-8"))

    import torch
    from transformers import SamModel, SamProcessor

    sheet_path = artifacts / "raw" / "reference" / "cat_2_2k.png"
    sheet = Image.open(sheet_path).convert("RGB")
    sheet_w, sheet_h = sheet.size
    sheet_rgb = np.asarray(sheet, dtype=np.uint8)
    model = SamModel.from_pretrained(SAM_MODEL).eval()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    processor = SamProcessor.from_pretrained(SAM_MODEL)

    views = []
    preview = sheet_rgb.astype(np.float32).copy()
    view_colors = {"front_sitting": (232, 84, 84), "side_left_standing": (76, 176, 96), "back_standing": (84, 118, 232)}
    for spec in CAT_VIEWS:
        inputs = processor(
            images=sheet,
            input_boxes=[[spec["box_xyxy"]]],
            input_points=[[[spec["point_xy"]]]],
            return_tensors="pt",
        )
        inputs = {k: (v.to(device) if hasattr(v, "to") else v) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = model(**inputs)
        masks = processor.image_processor.post_process_masks(
            outputs.pred_masks.cpu(), inputs["original_sizes"].cpu(), inputs["reshaped_input_sizes"].cpu()
        )[0]
        scores = outputs.iou_scores.cpu().numpy().reshape(-1)
        best = int(np.argmax(scores))
        mask = masks[0][best].numpy().astype(bool)
        ys, xs = np.where(mask)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
        pad = 6
        cx0, cy0, cx1, cy1 = max(0, x0 - pad), max(0, y0 - pad), min(sheet_w, x1 + pad + 1), min(sheet_h, y1 + pad + 1)
        rgba = np.zeros((cy1 - cy0, cx1 - cx0, 4), dtype=np.uint8)
        rgba[..., :3] = sheet_rgb[cy0:cy1, cx0:cx1]
        rgba[..., 3] = mask[cy0:cy1, cx0:cx1].astype(np.uint8) * 255
        sprite_uri = f"cat_character/{spec['view_id']}.png"
        Image.fromarray(rgba).save(character_dir / f"{spec['view_id']}.png", optimize=True)
        preview[mask] = sheet_rgb[mask] * 0.5 + np.array(view_colors[spec["view_id"]], dtype=np.float32) * 0.5
        views.append(
            {
                "view_id": spec["view_id"],
                "pose_note": spec["pose_note"],
                "sprite_uri": sprite_uri,
                "sprite_size_wh": [int(cx1 - cx0), int(cy1 - cy0)],
                "mask_bbox_in_sheet_xyxy": [x0, y0, x1, y1],
                "mask_pixels": int(mask.sum()),
                "ground_line_y_in_sprite_px": int(y1 - cy0),
                "prompt": {"box_xyxy_in_sheet": spec["box_xyxy"], "point_xy_in_sheet": spec["point_xy"], "sam_iou_score": round(float(scores[best]), 4)},
                "alpha_rule": "sprite alpha = SAM ViT-Base binary mask (box + point prompt); RGB = source sheet pixels; soft fur edges are hard alpha",
                "provenance": "observed from the user-provided cat_2_2k.png turnaround sheet; view labels are inferred from the depicted pose; no metric scale",
            }
        )
        print(f"cat character view {spec['view_id']}: score {scores[best]:.3f} bbox {[x0, y0, x1, y1]} area {int(mask.sum())}", flush=True)

    preview_img = Image.fromarray(np.clip(preview, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(preview_img)
    for view in views:
        x0, y0, x1, y1 = view["mask_bbox_in_sheet_xyxy"]
        color = view_colors[view["view_id"]]
        draw.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], outline=color, width=5)
        label = f"{view['view_id']} (SAM iou {view['prompt']['sam_iou_score']:.3f})"
        draw.rectangle([x0 - 8, max(0, y0 - 44), x0 + 10 * len(label) + 12, y0 - 8], fill=color)
        draw.text((x0, max(2, y0 - 38)), label, fill=(16, 16, 20))
    preview_img.resize((1400, int(1400 * sheet_h / sheet_w)), Image.LANCZOS).save(character_dir / "preview_cat_character_views.jpg", quality=88)
    character = {
        "schema_version": 1,
        "kind": "g001_m3a_cat_character_asset",
        "character_id": "cat_orange_white_kitten",
        "source_sheet": {"uri": "artifacts/raw/reference/cat_2_2k.png", "width": sheet_w, "height": sheet_h, "sha256": hashlib.sha256(sheet_path.read_bytes()).hexdigest()},
        "observed_traits": ["orange tabby with white chest and paws", "fluffy raised tail", "blue eyes", "pink nose", "short-legged kitten proportions"],
        "views": views,
        "representation": "three-view 2D cut-out turnaround sprites (view-dependent billboards); not a 3D rigged mesh",
        "relative_scale": {"note": "view heights in the sheet are consistent (front 1029 px, side 1027 px, back 1021 px); no absolute metric size is available"},
        "segmentation_model": {"name": "Segment Anything ViT-Base", "hf_repo": SAM_MODEL, "hf_snapshot": SAM_SNAPSHOT, "license": "apache-2.0"},
        "unobserved_or_inferred": [
            "unseen views between the three turnaround angles (e.g. 3/4 views, right side) are not observed",
            "back of the head / inner ears / belly underside are not visible in the front or side views",
            "view labels (front / left-facing side / back) are inferred from the depicted pose",
            "no rig, skeleton, blendshapes or animation states are built yet",
        ],
        "limitations": ["2D cut-outs, not a 3D character mesh", "hard binary alpha on fluffy fur edges", "no metric scale"],
    }
    manifest_path.write_text(json.dumps(character, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return character


# ---------------------------------------------------------------------------
# 2. Build-frame dynamic sprites
# ---------------------------------------------------------------------------


def extract_build_sprites(artifacts: Path, out_dir: Path, build_frames: list[str]) -> dict:
    import cv2

    sprites_dir = out_dir / "dynamic" / "build_sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for frame_id in build_frames:
        frame = np.asarray(Image.open(artifacts / "frames" / f"{frame_id}.jpg").convert("RGB"), dtype=np.uint8)
        index0 = 5 + 12 * (int(frame_id.split("_")[1]) - 1)
        timestamp = round(index0 / 24.0, 4)
        for kind in ("cat", "hand"):
            raw = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_{kind}.png")
            if not raw.any():
                continue
            cleaned, clean_info = clean_mask(raw)
            ys, xs = np.where(cleaned)
            x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
            pad = 2
            cx0, cy0, cx1, cy1 = max(0, x0 - pad), max(0, y0 - pad), min(WIDTH, x1 + pad + 1), min(HEIGHT, y1 + pad + 1)
            rgba = np.zeros((cy1 - cy0, cx1 - cx0, 4), dtype=np.uint8)
            rgba[..., :3] = frame[cy0:cy1, cx0:cx1]
            rgba[..., 3] = cleaned[cy0:cy1, cx0:cx1].astype(np.uint8) * 255
            uri = f"dynamic/build_sprites/{frame_id}_{kind}.png"
            Image.fromarray(rgba).save(out_dir / uri, optimize=True)
            feat = mask_features(cleaned)
            entries.append(
                {
                    "frame_id": frame_id,
                    "sample_timestamp_s": timestamp,
                    "kind": kind,
                    "sprite_uri": uri,
                    "sprite_size_wh": [int(cx1 - cx0), int(cy1 - cy0)],
                    "crop_bbox_xyxy_in_frame": [cx0, cy0, cx1, cy1],
                    "mask_bbox_xyxy_cleaned": feat["bbox_xyxy"],
                    "mask_pixels_raw": clean_info["pixels_raw"],
                    "mask_pixels_cleaned": clean_info["pixels_cleaned"],
                    "centroid_xy": feat["centroid_xy"],
                    "mask_cleaning": {"components_total": clean_info["components_total"], "components_kept": clean_info["components_kept"], "dropped_components": clean_info["dropped_components"]},
                    "provenance": "pixel cut-out from the build frame using the frozen M1 instance mask (stray components < max(200 px, 0.5% of largest) removed); alpha = cleaned mask; RGB = frame pixels; view-dependent",
                }
            )
    manifest = {
        "schema_version": 1,
        "kind": "g001_m3a_build_dynamic_sprites",
        "source_split": "build_reference_frames only (11 frames)",
        "uses_dev_or_held_out_pixels": False,
        "sprite_count": len(entries),
        "cat_sprites": sum(1 for e in entries if e["kind"] == "cat"),
        "hand_sprites": sum(1 for e in entries if e["kind"] == "hand"),
        "frames_with_hand": sorted({e["frame_id"] for e in entries if e["kind"] == "hand"}),
        "sprites": entries,
        "limitations": [
            "view-dependent 2D cut-outs from the source camera view; no 3D shape, rig or deformation",
            "hard binary alpha; soft fur edges and motion blur are cut at the mask boundary",
            "cast shadows of the cat/hand are not included",
        ],
    }
    (out_dir / "dynamic" / "dynamic_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


# ---------------------------------------------------------------------------
# 3. Heuristic dynamic-state track
# ---------------------------------------------------------------------------


def classify_state(feat: dict, prev: dict | None) -> tuple[str, str]:
    """Heuristic state rules from mask features only (explicit, not learned, not ground truth)."""
    if feat["hand_present"] and feat["hand_cat_gap_px"] is not None and feat["hand_cat_gap_px"] <= 40:
        return "pet", "hand mask present and adjacent to/overlapping the cat bbox (gap <= 40 px)"
    if feat["cat_area_px"] == 0:
        return "absent", "no cat mask"
    aspect = feat["cat_aspect_w_over_h"]
    height = feat["cat_bbox_wh"][1]
    area = feat["cat_area_px"]
    if aspect >= 1.45 and (height <= 320 or area >= 36000):
        return "roll", "wide low cat mask (aspect >= 1.45 and (bbox height <= 320 px or area >= 36000 px)): lying / rolling on the rug"
    if aspect <= 0.78 and area <= 30000:
        return "idle", "compact upright sitting silhouette (aspect <= 0.78 and area <= 30000 px)"
    if feat["cat_centroid_disp_px"] is not None and feat["cat_centroid_disp_px"] >= 12:
        return "walk", "no hand; cat centroid moved >= 12 px between consecutive 2 fps samples"
    return "idle", "no hand; non-lying silhouette with small displacement (fallback idle)"


def build_state_track(artifacts: Path, out_dir: Path) -> dict:
    frames = []
    prev = None
    for k in range(1, 31):
        frame_id = f"f_{k:03d}"
        index0 = 5 + 12 * (k - 1)
        timestamp = round(index0 / 24.0, 4)
        cat_raw = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand_raw = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        cat_clean, cat_clean_info = clean_mask(cat_raw)
        hand_clean, hand_clean_info = clean_mask(hand_raw) if hand_raw.any() else (hand_raw, {"pixels_raw": 0, "pixels_cleaned": 0, "components_total": 0, "components_kept": 0, "dropped_components": []})
        cf = mask_features(cat_clean)
        hf = mask_features(hand_clean)
        feat = {
            "frame_id": frame_id,
            "sample_index": k,
            "video_frame_index0": index0,
            "timestamp_s": timestamp,
            "cat_present": bool(cf["area_px"] > 0),
            "cat_area_px": cf["area_px"],
            "cat_bbox_xyxy": cf["bbox_xyxy"],
            "cat_bbox_wh": cf["bbox_wh"],
            "cat_centroid_xy": cf["centroid_xy"],
            "cat_aspect_w_over_h": round(cf["bbox_wh"][0] / cf["bbox_wh"][1], 3) if cf["bbox_wh"] else None,
            "hand_present": bool(hf["area_px"] > 0),
            "hand_area_px": hf["area_px"],
            "hand_bbox_xyxy": hf["bbox_xyxy"],
            "hand_cat_gap_px": round(bbox_gap(hf["bbox_xyxy"], cf["bbox_xyxy"]), 1) if hf["area_px"] > 0 and cf["area_px"] > 0 else None,
            "cat_centroid_disp_px": None,
            "mask_cleaning": {"cat": {"raw": cat_clean_info["pixels_raw"], "cleaned": cat_clean_info["pixels_cleaned"]}, "hand": {"raw": hand_clean_info["pixels_raw"], "cleaned": hand_clean_info["pixels_cleaned"]}},
            "mask_limited": frame_id in ("f_020", "f_021", "f_026"),
        }
        if prev is not None and prev["cat_centroid_xy"] and feat["cat_centroid_xy"]:
            dx = feat["cat_centroid_xy"][0] - prev["cat_centroid_xy"][0]
            dy = feat["cat_centroid_xy"][1] - prev["cat_centroid_xy"][1]
            feat["cat_centroid_disp_px"] = round(float(math.hypot(dx, dy)), 2)
            feat["cat_centroid_delta_xy"] = [round(dx, 2), round(dy, 2)]
        state, rule = classify_state(feat, prev)
        feat["state"] = state
        feat["state_rule"] = rule
        frames.append(feat)
        prev = feat

    intervals = []
    for feat in frames:
        if intervals and intervals[-1]["state"] == feat["state"]:
            intervals[-1]["end_sample"] = feat["frame_id"]
            intervals[-1]["end_timestamp_s"] = feat["timestamp_s"]
            intervals[-1]["sample_count"] += 1
        else:
            intervals.append(
                {
                    "state": feat["state"],
                    "start_sample": feat["frame_id"],
                    "end_sample": feat["frame_id"],
                    "start_timestamp_s": feat["timestamp_s"],
                    "end_timestamp_s": feat["timestamp_s"],
                    "sample_count": 1,
                }
            )
    track = {
        "schema_version": 1,
        "kind": "g001_m3a_dynamic_state_track",
        "status": "HEURISTIC_MASK_FEATURE_LABELS_NOT_GROUND_TRUTH",
        "rules": {
            "pet": "hand mask present and hand-cat bbox gap <= 40 px",
            "roll": "no hand; cat aspect w/h >= 1.45 and (bbox height <= 320 px or area >= 36000 px)",
            "idle": "no hand; aspect <= 0.78 and area <= 30000 px, or fallback with small displacement",
            "walk": "no hand; not roll/idle silhouette and cat centroid displacement >= 12 px between consecutive 2 fps samples",
        },
        "caveats": [
            "labels are heuristics computed from the frozen M1 instance masks, not human-verified ground truth",
            "mask-limited frames f_020 / f_021 / f_026 keep their known mask limitation; their labels are low confidence",
            "hand masks exist from f_006 to f_022 only; frames where a hand enters the frame but the mask is empty are labelled from the cat silhouette alone",
        ],
        "state_counts": {state: sum(1 for f in frames if f["state"] == state) for state in sorted({f["state"] for f in frames})},
        "intervals": intervals,
        "frames": frames,
    }
    (out_dir / "dynamic" / "state_track.json").write_text(json.dumps(track, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return track


def render_state_sheet(artifacts: Path, out_dir: Path, track: dict) -> None:
    """Labelled 6x5 contact sheet of the 30 sampled frames with state tags (visual checking aid)."""
    cell_w, cell_h, label_h = 320, 180, 30
    cols, rows = 6, 5
    sheet = Image.new("RGB", (cols * cell_w, rows * (cell_h + label_h)), (20, 22, 28))
    draw = ImageDraw.Draw(sheet)
    for i, feat in enumerate(track["frames"]):
        col, row = i % cols, i // cols
        x = col * cell_w
        y = row * (cell_h + label_h)
        frame = Image.open(artifacts / "frames" / f"{feat['frame_id']}.jpg").convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)
        sheet.paste(frame, (x, y))
        color = STATE_COLORS.get(feat["state"], (160, 160, 160))
        draw.rectangle([x, y + cell_h, x + cell_w, y + cell_h + label_h], fill=color)
        draw.text((x + 6, y + cell_h + 8), f"{feat['frame_id']}  {feat['timestamp_s']:.2f}s  state={feat['state']}  hand={'Y' if feat['hand_present'] else 'N'}", fill=(16, 16, 20))
    previews = out_dir / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    sheet.save(previews / "m3a_state_track_sheet.jpg", quality=88)


# ---------------------------------------------------------------------------
# 4. Dynamic baseline on the development frames (frozen protocol)
# ---------------------------------------------------------------------------


def paste_sprite(render: np.ndarray, sprite_rgba: np.ndarray, bbox_xyxy: list[int], clip_mask: np.ndarray | None = None) -> None:
    """Alpha-blend a sprite (resized to bbox_xyxy) into render.

    clip_mask=None  -> sprite's own alpha (donor silhouette): conservative bbox-paste baseline.
    clip_mask=mask  -> the target frame's frozen mask silhouette (oracle silhouette): the sprite
                       RGB is resampled into the target bbox and clipped to the target mask.
    """
    import cv2

    x0, y0, x1, y1 = bbox_xyxy
    w, h = x1 - x0 + 1, y1 - y0 + 1
    resized = cv2.resize(sprite_rgba, (w, h), interpolation=cv2.INTER_LINEAR)
    if clip_mask is None:
        alpha = resized[..., 3:4].astype(np.float64) / 255.0
    else:
        alpha = clip_mask[y0 : y1 + 1, x0 : x1 + 1].astype(np.float64)[..., None]
    rgb = resized[..., :3].astype(np.float64)
    region = render[y0 : y1 + 1, x0 : x1 + 1]
    render[y0 : y1 + 1, x0 : x1 + 1] = rgb * alpha + region * (1.0 - alpha)


def nearest_build_frame(target: str, candidates: list[str]) -> str:
    number = int(target.split("_")[1])
    return min(candidates, key=lambda fid: (abs(int(fid.split("_")[1]) - number), fid))


def evaluate_dynamic_baseline(artifacts: Path, out_dir: Path, canonical: np.ndarray, sprite_manifest: dict, skip_lpips: bool) -> dict:
    import g001_m2_static_scene as m2a

    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    dev_frames = [item["sample_id"] for item in testset["splits"]["development_frames"]["items"]]
    thresholds = testset["metrics"]["thresholds"]
    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}

    cat_sprites = {e["frame_id"]: e for e in sprite_manifest["sprites"] if e["kind"] == "cat"}
    hand_sprites = {e["frame_id"]: e for e in sprite_manifest["sprites"] if e["kind"] == "hand"}
    build_frames = sorted(cat_sprites)
    build_with_hand = sorted(hand_sprites)

    def load_sprite(entry: dict) -> np.ndarray:
        return np.asarray(Image.open(out_dir / entry["sprite_uri"]).convert("RGBA"), dtype=np.uint8)

    lpips_net, lpips_device, lpips_meta = (None, None, "SKIPPED") if skip_lpips else m2a.load_lpips_net()
    lpips_available = lpips_net is not None

    previews = out_dir / "dynamic_baseline" / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    preview_frames = {"f_006", "f_014", "f_024"}
    per_frame = []
    for frame_id in dev_frames:
        source = m2a.load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        cat_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand_raw = m2a.load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        dynamic = cat_raw | hand_raw
        static = ~dynamic
        cat_feat = mask_features(cat_raw)
        hand_feat = mask_features(hand_raw)
        donor = nearest_build_frame(frame_id, build_with_hand if hand_feat["area_px"] > 0 else build_frames)
        cat_sprite = load_sprite(cat_sprites[donor])
        hand_sprite = load_sprite(hand_sprites[donor]) if hand_feat["area_px"] > 0 and donor in hand_sprites else None
        base_render = m2a.render_frame(canonical.astype(np.float64), frame_id, homographies)

        variants = {}
        for variant_name in ("bbox_paste", "silhouette_clipped_paste"):
            render = base_render.copy()
            clip = None if variant_name == "bbox_paste" else cat_raw
            paste_sprite(render, cat_sprite, cat_feat["bbox_xyxy"], clip_mask=clip)
            if hand_feat["area_px"] > 0 and hand_sprite is not None:
                paste_sprite(render, hand_sprite, hand_feat["bbox_xyxy"], clip_mask=None if variant_name == "bbox_paste" else hand_raw)
            render = np.clip(render, 0, 255)
            vrec = {
                "full_frame": {"psnr_db": m2a.psnr(source, render), "ssim": m2a.ssim_mean(source, render)},
                "static_background": {"psnr_db": m2a.psnr(source, render, static), "ssim": m2a.ssim_mean(source, render, static)},
                "dynamic_subject": {"psnr_db": m2a.psnr(source, render, dynamic), "ssim": m2a.ssim_mean(source, render, dynamic)},
            }
            if lpips_available:
                vrec["full_frame"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, None)
                vrec["static_background"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, static, mode="mask")
                vrec["dynamic_subject"]["lpips"] = m2a.lpips_distance(lpips_net, lpips_device, source, render, dynamic, mode="crop")
            variants[variant_name] = vrec
            if variant_name == "bbox_paste" and frame_id in preview_frames:
                import cv2

                diff = np.abs(source - render).mean(axis=2)
                diff_vis = cv2.applyColorMap(np.clip(diff * 3.0, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
                diff_vis = cv2.cvtColor(diff_vis, cv2.COLOR_BGR2RGB).astype(np.float64)
                strip = np.concatenate([source, render, diff_vis], axis=1)
                Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8)).resize((WIDTH * 2, HEIGHT // 2), Image.LANCZOS).save(
                    previews / f"dev_{frame_id}_source_composite_diff.jpg", quality=90
                )
        record = {
            "frame_id": frame_id,
            "donor_build_frame": donor,
            "donor_frame_distance": abs(int(donor.split("_")[1]) - int(frame_id.split("_")[1])),
            "hand_present_in_dev_mask": bool(hand_feat["area_px"] > 0),
            "variants": variants,
        }
        per_frame.append(record)

    def mean_of(variant: str, section: str, metric: str) -> float:
        return float(np.mean([item["variants"][variant][section][metric] for item in per_frame]))

    variants_summary = {}
    for variant in ("bbox_paste", "silhouette_clipped_paste"):
        vs = {"frames": len(per_frame)}
        for section in ("full_frame", "static_background", "dynamic_subject"):
            vs[section] = {"psnr_db_mean": mean_of(variant, section, "psnr_db"), "ssim_mean": mean_of(variant, section, "ssim")}
            if lpips_available:
                vs[section]["lpips_mean"] = mean_of(variant, section, "lpips")
        variants_summary[variant] = vs
    primary = "silhouette_clipped_paste"
    summary = variants_summary[primary]

    m2a_dev = json.loads((artifacts / "m2" / "m2a_dev_results.json").read_text(encoding="utf-8"))
    delta = {}
    for variant in ("bbox_paste", "silhouette_clipped_paste"):
        delta[variant] = {}
        for section in ("full_frame", "static_background", "dynamic_subject"):
            for metric in ("psnr_db_mean", "ssim_mean", "lpips_mean"):
                if metric in variants_summary[variant][section] and metric in m2a_dev["summary"][section]:
                    delta[variant][f"{section}.{metric}"] = variants_summary[variant][section][metric] - m2a_dev["summary"][section][metric]

    # dynamic thresholds: frozen in the test set on 2026-12-18 (DEC-019) or still pending
    dynamic_frozen_values = {
        "psnr_db_min": thresholds["psnr_db"].get("dynamic_subject"),
        "ssim_min": thresholds["ssim"].get("dynamic_subject"),
        "lpips_max": thresholds["lpips"].get("dynamic_subject"),
    }
    dynamic_frozen = all(v is not None for v in dynamic_frozen_values.values())
    dynamic_threshold_check = None
    dynamic_thresholds_passed = None
    if dynamic_frozen:
        b = summary["dynamic_subject"]
        dynamic_threshold_check = {
            "dynamic_subject.psnr_db": {"value": b["psnr_db_mean"], "threshold": dynamic_frozen_values["psnr_db_min"], "op": ">=", "passed": bool(b["psnr_db_mean"] >= dynamic_frozen_values["psnr_db_min"])},
            "dynamic_subject.ssim": {"value": b["ssim_mean"], "threshold": dynamic_frozen_values["ssim_min"], "op": ">=", "passed": bool(b["ssim_mean"] >= dynamic_frozen_values["ssim_min"])},
            "dynamic_subject.lpips": {"value": b["lpips_mean"], "threshold": dynamic_frozen_values["lpips_max"], "op": "<=", "passed": bool(b["lpips_mean"] <= dynamic_frozen_values["lpips_max"])},
        }
        dynamic_thresholds_passed = all(v["passed"] for v in dynamic_threshold_check.values())

    proposed = None
    if lpips_available:
        b = variants_summary["silhouette_clipped_paste"]["dynamic_subject"]
        proposed = {
            "status": "FROZEN_2026_12_18_USER_ACCEPTED" if dynamic_frozen else "PROPOSED_NOT_FROZEN_PENDING_USER_CONFIRMATION",
            "basis_variant": primary,
            "rule": "rounded from the M3-A silhouette-clipped dynamic baseline on the 8 dev frames (PSNR floor to 0.5 dB, SSIM floor to 0.001, LPIPS ceil to 0.001), mirroring the M1 pilot threshold convention",
            "dynamic_subject": {
                "psnr_db_min": math.floor(b["psnr_db_mean"] * 2.0) / 2.0,
                "ssim_min": math.floor(b["ssim_mean"] * 1000.0) / 1000.0,
                "lpips_max": math.ceil(b["lpips_mean"] * 1000.0) / 1000.0,
            },
            "note": (
                "frozen in metrics.thresholds.dynamic_subject on 2026-12-18 (DEC-019, user accepted the proposal); the held-out split is still not re-evaluated"
                if dynamic_frozen
                else "not written into the frozen thresholds block; the frozen test set keeps dynamic thresholds pending until the user confirms"
            ),
            "threshold_decision": {"decided_at": "2026-12-18" if dynamic_frozen else None, "decision": "FROZEN" if dynamic_frozen else "PENDING"},
        }

    return {
        "schema_version": 1,
        "kind": "g001_m3a_dynamic_baseline_dev_eval",
        "experiment_id": "G-001",
        "stage": "M3-A dynamic baseline on development frames (frozen protocol)",
        "split": "development_frames",
        "held_out": "NOT evaluated: the single held-out evaluation was consumed by M2-A (DEC-018 open); no held-out pixels were used to build the sprites or this baseline",
        "config": {
            "config_id": "g001-m3a-dynamic-sprite-nearest-build-v1",
            "render": "static M2-A render (canonical static texture warped by nearest registered homography) + nearest build-frame cat sprite pasted at the dev frame's frozen cat mask bbox (+ hand sprite at the hand mask bbox where the dev mask has a hand); sprite resized to the target bbox; alpha blend",
            "donor_rule": "dev frame with hand mask -> nearest build frame that has a hand sprite; otherwise nearest build frame",
            "variants": "bbox_paste (donor silhouette alpha) and silhouette_clipped_paste (dev frozen mask silhouette alpha; primary)",
            "asset_split": "sprites from the 11 build frames only; dev frames contribute only their frozen mask bboxes for placement (annotations), no dev pixels",
            "uses_dev_or_held_out_pixels_for_assets": False,
        },
        "thresholds_frozen": thresholds,
        "lpips_status": ("RUN: " + json.dumps(lpips_meta, ensure_ascii=False)) if lpips_available else str(lpips_meta),
        "per_frame": per_frame,
        "variants": {
            "bbox_paste": {
                "description": "conservative baseline: sprite alpha = donor silhouette resized to the dev mask bbox; pasted pixels outside the dev dynamic mask land on the static background and lower static metrics",
                "summary": variants_summary["bbox_paste"],
                "delta_vs_m2a_dev": delta["bbox_paste"],
            },
            "silhouette_clipped_paste": {
                "description": "primary baseline: donor sprite RGB resampled into the dev mask bbox and clipped to the dev frame's frozen mask silhouette (oracle silhouette / placement, build-frame appearance only); static background stays exactly at the M2-A static render",
                "summary": variants_summary["silhouette_clipped_paste"],
                "delta_vs_m2a_dev": delta["silhouette_clipped_paste"],
            },
        },
        "primary_variant": primary,
        "summary": summary,
        "delta_vs_m2a_dev": delta[primary],
        "dynamic_thresholds_frozen": dynamic_frozen,
        "dynamic_thresholds_frozen_values": dynamic_frozen_values if dynamic_frozen else None,
        "dynamic_threshold_check": dynamic_threshold_check,
        "dynamic_thresholds_passed": dynamic_thresholds_passed,
        "proposed_dynamic_thresholds": proposed,
        "limitations": [
            "both variants paste a 2D cut-out from the nearest build frame; pose, viewpoint and scale mismatch with the dev frame are not corrected (no deformation, no 3D pose)",
            "the primary variant uses the dev frame's frozen mask silhouette as an oracle placement/clip, so it is an upper-bound appearance-transfer baseline, not an end-to-end M3 renderer",
            "sprites carry the donor frame's lighting and soft edges; cast shadows are not rendered",
            "the static part is the M2-A static-only background; residual static error contributes to full_frame metrics",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--reuse-character", action="store_true", help="reuse cat_character/cat_character.json if present")
    parser.add_argument("--skip-dev-eval", action="store_true")
    parser.add_argument("--skip-lpips", action="store_true")
    args = parser.parse_args()

    artifacts = args.artifacts_root
    out_dir = args.output_dir or (artifacts / "m3")
    out_dir.mkdir(parents=True, exist_ok=True)
    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    build_frames = [item["sample_id"] for item in testset["splits"]["build_reference_frames"]["items"]]
    canonical = np.asarray(Image.open(artifacts / "m2" / "static_background_canonical.png").convert("RGB"), dtype=np.uint8)

    character = build_cat_character(artifacts, out_dir, reuse=args.reuse_character)
    sprite_manifest = extract_build_sprites(artifacts, out_dir, build_frames)
    track = build_state_track(artifacts, out_dir)
    render_state_sheet(artifacts, out_dir, track)

    baseline = None
    if not args.skip_dev_eval:
        baseline = evaluate_dynamic_baseline(artifacts, out_dir, canonical, sprite_manifest, args.skip_lpips)
        (out_dir / "dynamic_baseline" / "m3a_dev_results.json").write_text(json.dumps(baseline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "schema_version": 1,
        "kind": "g001_m3a_dynamic_subject_summary",
        "experiment_id": "G-001",
        "stage": "M3-A dynamic subject assets (cat character turnaround cut-outs, build-frame cat/hand sprites, heuristic state track, dynamic baseline on dev)",
        "config_id": "g001-m3a-dynamic-subject-v1",
        "status": "M3A_DYNAMIC_SUBJECT_ASSETS_AND_DEV_BASELINE_READY",
        "cat_character": {"manifest_uri": "artifacts/m3/cat_character/cat_character.json", "views": [v["view_id"] for v in character["views"]], "representation": character["representation"]},
        "build_sprites": {"manifest_uri": "artifacts/m3/dynamic/dynamic_manifest.json", "sprite_count": sprite_manifest["sprite_count"], "cat_sprites": sprite_manifest["cat_sprites"], "hand_sprites": sprite_manifest["hand_sprites"], "frames_with_hand": sprite_manifest["frames_with_hand"], "source_split": sprite_manifest["source_split"]},
        "state_track": {"uri": "artifacts/m3/dynamic/state_track.json", "status": track["status"], "state_counts": track["state_counts"], "intervals": track["intervals"]},
        "dev_dynamic_baseline": None
        if baseline is None
        else {
            "results_uri": "artifacts/m3/dynamic_baseline/m3a_dev_results.json",
            "split": baseline["split"],
            "primary_variant": baseline["primary_variant"],
            "summary": baseline["summary"],
            "delta_vs_m2a_dev": baseline["delta_vs_m2a_dev"],
            "variants": {name: {"summary": v["summary"], "delta_vs_m2a_dev": v["delta_vs_m2a_dev"]} for name, v in baseline["variants"].items()},
            "dynamic_thresholds_frozen": baseline["dynamic_thresholds_frozen"],
            "dynamic_thresholds_frozen_values": baseline["dynamic_thresholds_frozen_values"],
            "dynamic_threshold_check": baseline["dynamic_threshold_check"],
            "dynamic_thresholds_passed": baseline["dynamic_thresholds_passed"],
            "proposed_dynamic_thresholds": baseline["proposed_dynamic_thresholds"],
        },
        "held_out": "NOT evaluated in M3-A (single held-out evaluation consumed by M2-A; DEC-018 open)",
        "limitations": [
            "cat character asset is three-view 2D cut-outs (view-dependent), not a rigged 3D mesh; no idle/walk/pet/roll animation states are authored yet",
            "cat/hand sprites are 2D cut-outs from the 11 build frames (view-dependent, hard alpha, no cast shadows)",
            "state labels are heuristics from mask features, not human-verified ground truth",
            "dynamic baseline pastes the nearest build-frame sprite at the dev mask bbox without pose/deformation correction; metrics are a baseline, not an M3 quality result",
            "no absolute metric scale (arbitrary scene units); focal planning assumption is ESTIMATED/ASSUMED",
        ],
        "not_done": [
            "M3-B: rigged / articulated cat character with triggerable idle / walk / pet / roll states aligned to the reference video key times",
            "M3-B: cast shadow layer for the dynamic subject",
            "M4 code-native editable runtime",
            "M5 source-view fidelity / interaction / performance acceptance and user visual acceptance",
        ],
    }
    (out_dir / "m3a_scene_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(out_dir),
                "cat_views": [v["view_id"] for v in character["views"]],
                "sprites": sprite_manifest["sprite_count"],
                "states": track["state_counts"],
                "baseline": None if baseline is None else baseline["summary"],
                "delta_vs_m2a_dev": None if baseline is None else baseline["delta_vs_m2a_dev"],
                "proposed_dynamic_thresholds": None if baseline is None else baseline["proposed_dynamic_thresholds"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
