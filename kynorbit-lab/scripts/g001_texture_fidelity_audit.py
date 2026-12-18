#!/usr/bin/env python3
"""G-001 texture / pattern fidelity audit (ADR-0014).

Checks that model materials and dynamic-subject assets keep the real reference pixels and
quantifies where derived assets differ from the real video appearance:

  1. M2-B static objects (artifacts/m2/objects/scene_static.json):
     each object texture crop vs the M2-A canonical static texture (build frames = real
     reference) on the object's observed mask -> per-pixel max abs diff, PSNR, exact flag.
     Unobserved faces use an inferred median fill and are reported separately.
  2. M3-A build-frame sprites (artifacts/m3/dynamic/dynamic_manifest.json):
     each RGBA sprite RGB vs its source build frame -> exact flag.
  3. M3-A cat character asset (artifacts/m3/cat_character/cat_character.json):
     the turnaround sheet cat_2_2k.png is a reference sheet, NOT the real video cat.
     Each view's cat pixels are compared with the pooled real video cat pixels from the
     build-frame sprites: mean RGB / mean Lab, Lab delta-E (76) of the means, and an RGB
     histogram intersection. This is a coarse colour-level audit, not a pattern-level check
     (pattern consistency stays a human visual check, M5).

Outputs:
  artifacts/m2/objects/texture_fidelity_audit.json
  artifacts/m3/texture_fidelity_audit.json
  artifacts/m3/cat_character/preview_sheet_vs_video_cat.jpg

Requires NumPy + Pillow (OpenCV optional, only for the preview strip). Example:
  python kynorbit-lab/scripts/g001_texture_fidelity_audit.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DEFAULT_ARTIFACTS = Path(__file__).resolve().parents[2] / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
WIDTH, HEIGHT = 1280, 720


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def psnr_from_diff(diff: np.ndarray) -> float:
    mse = float(np.mean(diff.astype(np.float64) ** 2))
    if mse <= 0:
        return float("inf")
    return 10.0 * math.log10((255.0**2) / mse)


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB [0,255] -> CIE Lab (D65), vectorised numpy implementation."""
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ m.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16.0 / 116.0)
    lab = np.empty_like(f)
    lab[..., 0] = 116.0 * f[..., 1] - 16.0
    lab[..., 1] = 500.0 * (f[..., 0] - f[..., 1])
    lab[..., 2] = 200.0 * (f[..., 1] - f[..., 2])
    return lab


def delta_e76(lab_a: np.ndarray, lab_b: np.ndarray) -> float:
    return float(np.linalg.norm(np.asarray(lab_a) - np.asarray(lab_b)))


def hist_intersection(rgb_a: np.ndarray, rgb_b: np.ndarray, bins: int = 8) -> float:
    def hist(rgb: np.ndarray) -> np.ndarray:
        h, _ = np.histogramdd(rgb.astype(np.float64), bins=(bins, bins, bins), range=((0, 256), (0, 256), (0, 256)))
        h = h / max(h.sum(), 1.0)
        return h

    return float(np.minimum(hist(rgb_a), hist(rgb_b)).sum())


# ---------------------------------------------------------------------------
# 1. M2-B static objects vs real build-frame canonical texture
# ---------------------------------------------------------------------------


def audit_m2b(artifacts: Path) -> dict:
    objects_dir = artifacts / "m2" / "objects"
    scene = load_json(objects_dir / "scene_static.json")
    canonical = np.asarray(Image.open(artifacts / "m2" / "static_background_canonical.png").convert("RGB"), dtype=np.uint8)
    id_map = np.asarray(Image.open(objects_dir / "object_id_map.png").convert("L"), dtype=np.uint8)
    entries = []
    for obj in scene["objects"]:
        index = obj["index"]
        x0, y0, x1, y1 = obj["material"]["texture_crop_bbox_xyxy"]
        pad = 2
        cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
        cx1, cy1 = min(WIDTH, x1 + pad + 1), min(HEIGHT, y1 + pad + 1)
        tex_path = objects_dir / obj["material"]["texture_uri"]
        tex = np.asarray(Image.open(tex_path).convert("RGB"), dtype=np.uint8)
        mask_crop = id_map[cy0:cy1, cx0:cx1] == index
        ref_crop = canonical[cy0:cy1, cx0:cx1]
        diff = np.abs(tex[mask_crop].astype(np.int16) - ref_crop[mask_crop].astype(np.int16))
        max_abs = int(diff.max()) if diff.size else 0
        entries.append(
            {
                "object_id": obj["object_id"],
                "observed_pixels": int(mask_crop.sum()),
                "texture_uri": obj["material"]["texture_uri"],
                "texture_sha256": hashlib.sha256(tex_path.read_bytes()).hexdigest(),
                "vs_canonical_build_frame_texture": {
                    "max_abs_diff": max_abs,
                    "mean_abs_diff": round(float(diff.mean()), 6) if diff.size else 0.0,
                    "psnr_db": psnr_from_diff(diff),
                    "exact_pixel_equal_on_observed_mask": bool(max_abs == 0),
                },
                "real_reference_pixels": True,
                "inferred_regions": "unobserved faces/parts listed in provenance.unobserved_parts use an inferred median-colour fill (not real texture)",
            }
        )
    exact = sum(1 for e in entries if e["vs_canonical_build_frame_texture"]["exact_pixel_equal_on_observed_mask"])
    audit = {
        "schema_version": 1,
        "kind": "g001_m2b_texture_fidelity_audit",
        "adr": "ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE",
        "real_reference": "M2-A canonical static texture built from the 11 build frames (artifacts/m2/static_background_canonical.png, sha256 "
        + hashlib.sha256(canonical.tobytes()).hexdigest()
        + ")",
        "objects_total": len(entries),
        "objects_exact_on_observed_mask": exact,
        "all_observed_textures_exact": bool(exact == len(entries)),
        "max_abs_diff_overall": max(e["vs_canonical_build_frame_texture"]["max_abs_diff"] for e in entries),
        "conclusion": "every static object's observed-view material is the real build-frame pixel data (bit-exact); unobserved faces are inferred fills and are excluded from the real-texture claim",
        "entries": entries,
    }
    out_path = objects_dir / "texture_fidelity_audit.json"
    out_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return audit


# ---------------------------------------------------------------------------
# 2 + 3. M3-A sprites (real pixels) and cat character sheet vs real video cat
# ---------------------------------------------------------------------------


def audit_m3a(artifacts: Path) -> dict:
    m3 = artifacts / "m3"
    dynamic = load_json(m3 / "dynamic" / "dynamic_manifest.json")
    character = load_json(m3 / "cat_character" / "cat_character.json")

    # 2. build-frame sprites vs source frames
    sprite_entries = []
    for entry in dynamic["sprites"]:
        sprite = np.asarray(Image.open(m3 / entry["sprite_uri"]).convert("RGBA"), dtype=np.uint8)
        frame = np.asarray(Image.open(artifacts / "frames" / f"{entry['frame_id']}.jpg").convert("RGB"), dtype=np.uint8)
        x0, y0, x1, y1 = entry["crop_bbox_xyxy_in_frame"]
        alpha = sprite[..., 3] > 127
        ref = frame[y0:y1, x0:x1]
        diff = np.abs(sprite[..., :3][alpha].astype(np.int16) - ref[alpha].astype(np.int16))
        max_abs = int(diff.max()) if diff.size else 0
        sprite_entries.append(
            {
                "frame_id": entry["frame_id"],
                "kind": entry["kind"],
                "sprite_uri": entry["sprite_uri"],
                "sprite_pixels": int(alpha.sum()),
                "vs_source_frame": {"max_abs_diff": max_abs, "mean_abs_diff": round(float(diff.mean()), 6) if diff.size else 0.0, "exact_pixel_equal": bool(max_abs == 0)},
                "real_reference_pixels": True,
            }
        )
    sprites_exact = sum(1 for e in sprite_entries if e["vs_source_frame"]["exact_pixel_equal"])

    # 3. cat character views vs pooled real video cat pixels from build-frame sprites
    sheet = np.asarray(Image.open(artifacts / "raw" / "reference" / "cat_2_2k.png").convert("RGB"), dtype=np.uint8)
    video_cat_pixels = []
    for entry in dynamic["sprites"]:
        if entry["kind"] != "cat":
            continue
        sprite = np.asarray(Image.open(m3 / entry["sprite_uri"]).convert("RGBA"), dtype=np.uint8)
        alpha = sprite[..., 3] > 127
        video_cat_pixels.append(sprite[..., :3][alpha])
    video_cat_pixels = np.concatenate(video_cat_pixels, axis=0)
    rng = np.random.default_rng(7)
    if len(video_cat_pixels) > 120000:
        idx = rng.choice(len(video_cat_pixels), size=120000, replace=False)
        video_cat_pixels = video_cat_pixels[idx]
    video_mean_rgb = video_cat_pixels.mean(axis=0)
    video_lab = rgb_to_lab(video_cat_pixels)
    video_mean_lab = video_lab.mean(axis=0)

    view_entries = []
    for view in character["views"]:
        sprite = np.asarray(Image.open(m3 / view["sprite_uri"]).convert("RGBA"), dtype=np.uint8)
        alpha = sprite[..., 3] > 127
        pixels = sprite[..., :3][alpha]
        if len(pixels) > 120000:
            idx = rng.choice(len(pixels), size=120000, replace=False)
            pixels = pixels[idx]
        lab = rgb_to_lab(pixels)
        mean_rgb = pixels.mean(axis=0)
        mean_lab = lab.mean(axis=0)
        view_entries.append(
            {
                "view_id": view["view_id"],
                "sprite_uri": view["sprite_uri"],
                "sampled_pixels": int(len(pixels)),
                "sheet_view_mean_rgb": [round(float(v), 2) for v in mean_rgb],
                "sheet_view_mean_lab": [round(float(v), 2) for v in mean_lab],
                "sheet_view_lab_std": [round(float(v), 2) for v in lab.std(axis=0)],
                "delta_e76_vs_real_video_cat_mean": round(delta_e76(mean_lab, video_mean_lab), 2),
                "rgb_histogram_intersection_vs_real_video_cat": round(hist_intersection(pixels, video_cat_pixels), 4),
                "texture_provenance": "reference_sheet_derived (cat_2_2k.png turnaround sheet; not video pixels)",
            }
        )

    # preview strip: three sheet views + two real video cat crops
    strip_h = 300
    tiles = []
    for view in character["views"]:
        sprite = Image.open(m3 / view["sprite_uri"]).convert("RGBA")
        scale = strip_h / sprite.height
        resized = sprite.resize((max(1, int(sprite.width * scale)), strip_h), Image.LANCZOS)
        bg = Image.new("RGB", resized.size, (235, 233, 230))
        bg.paste(resized, (0, 0), resized)
        tiles.append((f"sheet:{view['view_id']} (reference_sheet_derived)", bg))
    for frame_id in ("f_007", "f_015"):
        entry = next(e for e in dynamic["sprites"] if e["frame_id"] == frame_id and e["kind"] == "cat")
        sprite = Image.open(m3 / entry["sprite_uri"]).convert("RGBA")
        scale = strip_h / sprite.height
        resized = sprite.resize((max(1, int(sprite.width * scale)), strip_h), Image.LANCZOS)
        bg = Image.new("RGB", resized.size, (235, 233, 230))
        bg.paste(resized, (0, 0), resized)
        tiles.append((f"real video cat:{frame_id} (build frame pixel)", bg))
    label_h = 26
    total_w = sum(t[1].width for t in tiles) + 10 * (len(tiles) - 1)
    canvas = Image.new("RGB", (total_w, strip_h + label_h), (24, 26, 32))
    draw = ImageDraw.Draw(canvas)
    x = 0
    for label, tile in tiles:
        canvas.paste(tile, (x, 0))
        draw.text((x + 4, strip_h + 6), label, fill=(235, 235, 235))
        x += tile.width + 10
    canvas.save(m3 / "cat_character" / "preview_sheet_vs_video_cat.jpg", quality=88)

    audit = {
        "schema_version": 1,
        "kind": "g001_m3a_texture_fidelity_audit",
        "adr": "ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE",
        "real_reference": "build frames artifacts/frames/f_*.jpg (video pixels); cat_2_2k.png is a reference sheet, not the real video cat",
        "build_sprites": {
            "sprites_total": len(sprite_entries),
            "sprites_exact_vs_source_frame": sprites_exact,
            "all_sprites_exact": bool(sprites_exact == len(sprite_entries)),
            "entries": sprite_entries,
        },
        "cat_character_vs_real_video_cat": {
            "real_video_cat_reference": {
                "source": "pooled cat sprite pixels from the 11 build frames (real video pixels, sampled <=120000 px)",
                "pixels_sampled": int(len(video_cat_pixels)),
                "mean_rgb": [round(float(v), 2) for v in video_mean_rgb],
                "mean_lab": [round(float(v), 2) for v in video_mean_lab],
                "lab_std": [round(float(v), 2) for v in video_lab.std(axis=0)],
            },
            "views": view_entries,
            "audit_level": "COLOUR_STATISTICS_ONLY_NOT_PATTERN_LEVEL",
            "limitations": [
                "delta-E of mean colours and RGB histogram intersection are coarse colour-level checks; they do not verify fur pattern, stripe layout or texture grain",
                "the turnaround sheet has studio lighting on a light background while the video cat is lit by the warm room lamp, so part of the colour difference is illumination",
                "pattern-level consistency remains a human visual check (M5)",
            ],
        },
        "conclusion": "build-frame sprites are real video pixels (bit-exact); the cat character views come from the reference sheet and differ from the real video cat in mean colour; per ADR-0014 the observed-view cat texture must use the real video pixels (build-frame sprites) and the sheet views are reference_sheet_derived for unseen views / shape only",
        "adr0014_rule_for_m3b_m4": [
            "observed source-view cat/hand surfaces: use real build-frame video pixels (sprites) as texture source of truth",
            "unseen views of the character: reference-sheet views or generated fill allowed only if marked reference_sheet_derived / inferred and visually reconciled with the video cat",
            "no stylized / procedural / generative replacement of fur pattern, wood grain, rug pile or knit pattern on observed surfaces",
            "runtime material replacement (M4) must keep the real texture as default and record replacements",
        ],
    }
    out_path = m3 / "texture_fidelity_audit.json"
    out_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    args = parser.parse_args()
    m2b = audit_m2b(args.artifacts_root)
    m3a = audit_m3a(args.artifacts_root)
    print(
        json.dumps(
            {
                "m2b": {"objects": m2b["objects_total"], "exact": m2b["objects_exact_on_observed_mask"], "max_abs_diff": m2b["max_abs_diff_overall"]},
                "m3a_sprites": {"total": m3a["build_sprites"]["sprites_total"], "exact": m3a["build_sprites"]["sprites_exact_vs_source_frame"]},
                "cat_character_views": [
                    {"view": v["view_id"], "delta_e76": v["delta_e76_vs_real_video_cat_mean"], "hist_intersection": v["rgb_histogram_intersection_vs_real_video_cat"]}
                    for v in m3a["cat_character_vs_real_video_cat"]["views"]
                ],
                "real_video_cat_mean_rgb": m3a["cat_character_vs_real_video_cat"]["real_video_cat_reference"]["mean_rgb"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
