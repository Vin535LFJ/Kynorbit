#!/usr/bin/env python3
"""G-001 M2-A: static scene (canonical background layer + camera) construction and frozen-protocol evaluation.

M2-A builds the static room background **only from the 11 build frames** of the frozen
render-fidelity test set (BM-005):
  1. each build frame is warped into the canonical 1280x720 plate space with the inverse of
     its nearest registered homography (artifacts/m1/registration/registration.json);
  2. the dynamic (cat | hand) mask of that frame is warped the same way, and pixels covered
     by the dynamic subject are excluded from the per-pixel mean;
  3. the canonical static texture is the per-pixel mean over the remaining build frames;
     canonical pixels that are dynamic in every build frame (13,372 px, 1.45%) fall back to
     the clean reference plate bg_2k.png resized to 1280x720;
  4. rendering a frame = warping the canonical texture by the nearest registered homography
     (the same alignment rule as the BM-005 pilot). No blur, no colour transform, no
     per-frame fitting; the configuration is frozen before any held-out frame is scored.

Camera: fixed-camera planning assumption recorded in RENDER-FIDELITY-TESTSET.json
(FOV_x 55 deg, f~1229 px @1280x720, principal point (640,360), roll 0.12 deg) — the
background layer is an image-based / view-dependent layer, not a metric 3D mesh.

Metrics are the exact frozen protocol from kynorbit-lab/scripts/g001_testset_pilot.py:
PSNR, Gaussian-window SSIM (sigma=1.5) and LPIPS (AlexNet, lpips 0.1.4) on full_frame,
static_background and dynamic_subject.

Requires NumPy + Pillow + OpenCV + torch + lpips (WSL `dl_gpu` env). Example:
  python kynorbit-lab/scripts/g001_m2_static_scene.py --split dev
  python kynorbit-lab/scripts/g001_m2_static_scene.py --split held_out --write-frozen-config
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

DEFAULT_ARTIFACTS = Path(__file__).resolve().parents[2] / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
WIDTH, HEIGHT = 1280, 720


def load_rgb(path: Path, size: tuple[int, int] | None = None) -> np.ndarray:
    image = Image.open(path).convert("RGB")
    if size is not None and image.size != size:
        image = image.resize(size, Image.LANCZOS)
    return np.asarray(image, dtype=np.float64)


def load_mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def warp_perspective(image: np.ndarray, matrix: np.ndarray, inverse_map: bool, nearest: bool = False, border: str = "replicate") -> np.ndarray:
    import cv2

    flags = cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR
    if inverse_map:
        flags |= cv2.WARP_INVERSE_MAP
    border_mode = cv2.BORDER_CONSTANT if border == "constant" else cv2.BORDER_REPLICATE
    return cv2.warpPerspective(
        image, np.asarray(matrix, dtype=np.float64), (WIDTH, HEIGHT), flags=flags, borderMode=border_mode, borderValue=0
    )


def gaussian_blur(image: np.ndarray, sigma: float = 1.5) -> np.ndarray:
    radius = max(1, int(math.ceil(3 * sigma)))
    xs = np.arange(-radius, radius + 1, dtype=np.float64)
    kernel = np.exp(-(xs**2) / (2 * sigma**2))
    kernel /= kernel.sum()
    height, width = image.shape
    padded = np.pad(image, ((0, 0), (radius, radius)), mode="reflect")
    blurred_x = np.zeros_like(image)
    for offset, weight in enumerate(kernel):
        blurred_x += weight * padded[:, offset : offset + width]
    padded = np.pad(blurred_x, ((radius, radius), (0, 0)), mode="reflect")
    blurred = np.zeros_like(image)
    for offset, weight in enumerate(kernel):
        blurred += weight * padded[offset : offset + height, :]
    return blurred


def ssim_map(reference: np.ndarray, candidate: np.ndarray) -> np.ndarray:
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mu_x = gaussian_blur(reference)
    mu_y = gaussian_blur(candidate)
    sigma_x2 = gaussian_blur(reference * reference) - mu_x * mu_x
    sigma_y2 = gaussian_blur(candidate * candidate) - mu_y * mu_y
    sigma_xy = gaussian_blur(reference * candidate) - mu_x * mu_y
    numerator = (2 * mu_x * mu_y + c1) * (2 * sigma_xy + c2)
    denominator = (mu_x**2 + mu_y**2 + c1) * (sigma_x2 + sigma_y2 + c2)
    return numerator / denominator


def psnr(reference: np.ndarray, candidate: np.ndarray, mask: np.ndarray | None = None) -> float:
    diff = reference - candidate
    if mask is not None:
        diff = diff[mask]
    mse = float(np.mean(diff * diff))
    if mse <= 0:
        return float("inf")
    return 10.0 * math.log10((255.0**2) / mse)


def ssim_mean(reference: np.ndarray, candidate: np.ndarray, mask: np.ndarray | None = None) -> float:
    lum_ref = 0.299 * reference[..., 0] + 0.587 * reference[..., 1] + 0.114 * reference[..., 2]
    lum_cand = 0.299 * candidate[..., 0] + 0.587 * candidate[..., 1] + 0.114 * candidate[..., 2]
    values = ssim_map(lum_ref, lum_cand)
    if mask is not None:
        values = values[mask]
    return float(np.mean(values))


def load_lpips_net():
    try:
        import torch
        import torchvision
        import lpips as lpips_lib
        from importlib.metadata import version as pkg_version
    except Exception as exc:  # pragma: no cover - environment dependent
        return None, None, f"UNAVAILABLE: {type(exc).__name__}: {exc}"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net = lpips_lib.LPIPS(net="alex", verbose=False).to(device).eval()
    meta = {
        "package": "lpips",
        "package_version": pkg_version("lpips"),
        "backbone": "alex (torchvision AlexNet ImageNet weights)",
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "device": device,
        "input_range": "RGB [-1, 1]; full_frame = whole frame, static_background = dynamic pixels set to black in both images, dynamic_subject = bounding-box crop around cat|hand mask (pad 8 px); lower is better",
    }
    return net, device, meta


def region_crop(image: np.ndarray, mask: np.ndarray, pad: int = 8) -> np.ndarray:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return image
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(image.shape[0], int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(image.shape[1], int(xs.max()) + 1 + pad)
    return image[y0:y1, x0:x1]


def apply_region_mask(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    return image * mask[..., None].astype(np.float64)


def lpips_distance(net, device: str, reference: np.ndarray, candidate: np.ndarray, mask: np.ndarray | None = None, mode: str = "mask") -> float:
    import torch

    if mask is None:
        ref, cand = reference, candidate
    elif mode == "crop":
        ref, cand = region_crop(reference, mask), region_crop(candidate, mask)
    else:
        ref, cand = apply_region_mask(reference, mask), apply_region_mask(candidate, mask)
    ref_t = torch.from_numpy(np.ascontiguousarray(ref)).float().permute(2, 0, 1).unsqueeze(0).to(device) / 127.5 - 1.0
    cand_t = torch.from_numpy(np.ascontiguousarray(cand)).float().permute(2, 0, 1).unsqueeze(0).to(device) / 127.5 - 1.0
    with torch.no_grad():
        value = net(ref_t, cand_t)
    return float(value.item())


def nearest_registered(frame_id: str, homographies: dict[str, list[list[float]]]) -> str:
    number = int(frame_id.split("_")[1])
    registered = sorted(homographies, key=lambda key: int(key.split("_")[1]))
    return min(registered, key=lambda key: abs(int(key.split("_")[1]) - number))


def build_canonical_background(artifacts: Path, build_frames: list[str], homographies: dict) -> tuple[np.ndarray, dict]:
    plate = load_rgb(artifacts / "raw" / "reference" / "bg_2k.png", (WIDTH, HEIGHT))
    stack = np.full((len(build_frames), HEIGHT, WIDTH, 3), np.nan, dtype=np.float64)
    for index, frame_id in enumerate(build_frames):
        source = load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        cat = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        static = ~(cat | hand)
        matrix = np.asarray(homographies[nearest_registered(frame_id, homographies)], dtype=np.float64)
        canonical = warp_perspective(source, matrix, inverse_map=True)
        static_canonical = warp_perspective(static.astype(np.uint8), matrix, inverse_map=True, nearest=True, border="constant") > 0
        canonical[~static_canonical] = np.nan
        stack[index] = canonical
    with np.errstate(all="ignore"):
        mean = np.nanmean(stack, axis=0)
    valid_counts = np.sum(~np.isnan(stack[..., 0]), axis=0)
    missing = np.isnan(mean[..., 0])
    mean[missing] = plate[missing]
    texture = np.clip(np.rint(mean), 0, 255).astype(np.uint8)
    stats = {
        "build_frames": build_frames,
        "canonical_size": [WIDTH, HEIGHT],
        "pixels_filled_from_clean_plate": int(missing.sum()),
        "filled_fraction": float(missing.mean()),
        "valid_frames_per_pixel_min": int(valid_counts.min()),
        "valid_frames_per_pixel_median": float(np.median(valid_counts)),
    }
    return texture, stats


def render_frame(texture: np.ndarray, frame_id: str, homographies: dict) -> np.ndarray:
    matrix = np.asarray(homographies[nearest_registered(frame_id, homographies)], dtype=np.float64)
    return warp_perspective(texture.astype(np.float64), matrix, inverse_map=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--split", choices=["dev", "held_out"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--texture-out", type=Path, default=None, help="write canonical background PNG here")
    parser.add_argument("--previews-dir", type=Path, default=None)
    parser.add_argument("--max-previews", type=int, default=3)
    parser.add_argument("--skip-lpips", action="store_true")
    args = parser.parse_args()

    artifacts = args.artifacts_root
    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    splits = testset["splits"]
    build_frames = [item["sample_id"] for item in splits["build_reference_frames"]["items"]]
    key = "development_frames" if args.split == "dev" else "held_out_validation_frames"
    frames = [item["sample_id"] for item in splits[key]["items"]]
    thresholds = testset["metrics"]["thresholds"]

    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}

    texture, texture_stats = build_canonical_background(artifacts, build_frames, homographies)
    texture_sha256 = hashlib.sha256(texture.tobytes()).hexdigest()
    if args.texture_out is not None:
        args.texture_out.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(texture).save(args.texture_out, optimize=True)

    lpips_net, lpips_device, lpips_meta = load_lpips_net() if not args.skip_lpips else (None, None, "SKIPPED")
    lpips_available = lpips_net is not None

    per_frame = []
    if args.previews_dir is not None:
        args.previews_dir.mkdir(parents=True, exist_ok=True)
    for index, frame_id in enumerate(frames):
        source = load_rgb(artifacts / "frames" / f"{frame_id}.jpg")
        render = render_frame(texture, frame_id, homographies)
        cat = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        dynamic = cat | hand
        static = ~dynamic
        record = {
            "frame_id": frame_id,
            "homography_from_frame": nearest_registered(frame_id, homographies),
            "dynamic_pixels": int(dynamic.sum()),
            "static_pixels": int(static.sum()),
            "full_frame": {"psnr_db": psnr(source, render), "ssim": ssim_mean(source, render)},
            "static_background": {"psnr_db": psnr(source, render, static), "ssim": ssim_mean(source, render, static)},
            "dynamic_subject": {"psnr_db": psnr(source, render, dynamic), "ssim": ssim_mean(source, render, dynamic)},
        }
        if lpips_available:
            record["full_frame"]["lpips"] = lpips_distance(lpips_net, lpips_device, source, render, None)
            record["static_background"]["lpips"] = lpips_distance(lpips_net, lpips_device, source, render, static, mode="mask")
            record["dynamic_subject"]["lpips"] = lpips_distance(lpips_net, lpips_device, source, render, dynamic, mode="crop")
        per_frame.append(record)
        if args.previews_dir is not None and index < args.max_previews:
            import cv2

            diff = np.abs(source - render).mean(axis=2)
            diff_vis = cv2.applyColorMap(np.clip(diff * 3.0, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
            diff_vis = cv2.cvtColor(diff_vis, cv2.COLOR_BGR2RGB)
            overlay = source.copy()
            overlay[static] = 0.5 * source[static] + 0.5 * render[static]
            strip = np.concatenate([source, render, overlay, diff_vis.astype(np.float64)], axis=1)
            Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8)).resize((WIDTH * 2, HEIGHT // 2), Image.LANCZOS).save(
                args.previews_dir / f"{args.split}_{frame_id}_source_render_overlay_diff.jpg", quality=90
            )

    def mean_of(section: str, metric: str) -> float:
        return float(np.mean([item[section][metric] for item in per_frame]))

    summary = {
        "frames": len(per_frame),
        "full_frame": {"psnr_db_mean": mean_of("full_frame", "psnr_db"), "ssim_mean": mean_of("full_frame", "ssim")},
        "static_background": {"psnr_db_mean": mean_of("static_background", "psnr_db"), "ssim_mean": mean_of("static_background", "ssim")},
        "dynamic_subject": {"psnr_db_mean": mean_of("dynamic_subject", "psnr_db"), "ssim_mean": mean_of("dynamic_subject", "ssim")},
    }
    if lpips_available:
        for section in ("full_frame", "static_background", "dynamic_subject"):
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
        }
        for name, (value, threshold, op) in checks.items():
            passed = value >= threshold if op == ">=" else value <= threshold
            threshold_check[name] = {"value": value, "threshold": threshold, "op": op, "passed": bool(passed)}

    config = {
        "config_id": "g001-m2a-static-bg-mean-nearest-v1",
        "method": "canonical static background texture = per-pixel mean over build frames' static (non-cat, non-hand) pixels after inverse-homography warp to canonical 1280x720 plate space; never-static pixels filled from clean plate bg_2k.png; render = warp texture by nearest registered frame homography; no blur, no colour transform, no per-frame fitting",
        "alignment_rule": "nearest registered homography from artifacts/m1/registration/registration.json",
        "texture_sha256_uint8_rgb": texture_sha256,
        "texture_stats": texture_stats,
        "camera": testset["camera_and_color_pipeline"].get("planning_focal_assumption", {}),
        "layer_type": "image_based_background_view_dependent_not_metric_mesh",
        "dynamic_subject_included": False,
        "uses_dev_or_held_out_pixels_for_construction": False,
    }
    payload = {
        "schema_version": 1,
        "kind": "g001_m2_static_scene_eval",
        "experiment_id": "G-001",
        "stage": "M2-A_static_background_layer",
        "split": args.split,
        "config": config,
        "thresholds": thresholds,
        "metric_implementation": "identical to kynorbit-lab/scripts/g001_testset_pilot.py (PSNR, Gaussian-window SSIM sigma=1.5, LPIPS AlexNet)",
        "lpips_status": ("RUN: " + json.dumps(lpips_meta, ensure_ascii=False)) if lpips_available else str(lpips_meta),
        "per_frame": per_frame,
        "summary": summary,
        "threshold_check": threshold_check,
        "all_thresholds_passed": bool(threshold_check) and all(v["passed"] for v in threshold_check.values()),
        "limitations": [
            "background layer is an image-based view-dependent layer built from build frames, not per-object 3D geometry/material (M2-B not started)",
            "dynamic subject (cat, hand) and their cast shadows are not rendered; static_background includes shadow pixels, which dominates residual error on shadow-heavy frames",
            "camera focal length is an ESTIMATED/ASSUMED planning value, not a calibration",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "summary": summary, "threshold_check": threshold_check, "all_passed": payload["all_thresholds_passed"], "texture_sha256": texture_sha256}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
