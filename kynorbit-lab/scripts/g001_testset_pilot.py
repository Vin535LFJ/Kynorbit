#!/usr/bin/env python3
"""G-001 Render Fidelity Test Set pilot (BM-005).

Runs a *background-plate-only* baseline on the frozen development frames and
computes PSNR / SSIM for the full frame, the static-background region and the
dynamic-subject region. The baseline render is the clean background plate
registered to the video frame (nearest registered homography from
``artifacts/m1/registration/registration.json``); it contains no cat or hand.

Requires NumPy + Pillow (run with the WSL ``dl_gpu`` environment on this
workstation). Outputs a JSON record that is committed as pilot evidence; the
frozen thresholds in ``RENDER-FIDELITY-TESTSET.json`` are derived from it.

This is an auxiliary pilot only: it is not an M2 render and not an acceptance
result.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

DEFAULT_ARTIFACTS = Path(__file__).resolve().parents[2] / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
DEV_FRAME_IDS = ["f_002", "f_006", "f_010", "f_014", "f_018", "f_022", "f_024", "f_028"]
REGISTERED_FRAME_IDS = ["f_001", "f_006", "f_012", "f_018", "f_024", "f_030"]


def load_rgb(path: Path, size: tuple[int, int] | None = None) -> np.ndarray:
    image = Image.open(path).convert("RGB")
    if size is not None and image.size != size:
        image = image.resize(size, Image.LANCZOS)
    return np.asarray(image, dtype=np.float64)


def load_mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def warp_homography(source: np.ndarray, homography: list[list[float]], out_shape: tuple[int, int]) -> np.ndarray:
    """Sample ``source`` at H^-1 * (x, y) with bilinear interpolation."""
    height, width = out_shape
    matrix = np.asarray(homography, dtype=np.float64)
    inverse = np.linalg.inv(matrix)
    ys, xs = np.meshgrid(np.arange(height), np.arange(width), indexing="ij")
    ones = np.ones_like(xs)
    coords = np.stack([xs, ys, ones], axis=-1).reshape(-1, 3) @ inverse.T
    src_x = coords[:, 0] / coords[:, 2]
    src_y = coords[:, 1] / coords[:, 2]
    src_h, src_w = source.shape[:2]
    x0 = np.floor(src_x).astype(np.int64)
    y0 = np.floor(src_y).astype(np.int64)
    x1 = np.clip(x0 + 1, 0, src_w - 1)
    y1 = np.clip(y0 + 1, 0, src_h - 1)
    x0 = np.clip(x0, 0, src_w - 1)
    y0 = np.clip(y0, 0, src_h - 1)
    wx = (src_x - np.floor(src_x))[:, None]
    wy = (src_y - np.floor(src_y))[:, None]
    top = source[y0, x0] * (1 - wx) + source[y0, x1] * wx
    bottom = source[y1, x0] * (1 - wx) + source[y1, x1] * wx
    sampled = top * (1 - wy) + bottom * wy
    return sampled.reshape(height, width, 3)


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


def nearest_registered(frame_id: str, homographies: dict[str, list[list[float]]]) -> str:
    number = int(frame_id.split("_")[1])
    registered = sorted(homographies, key=lambda key: int(key.split("_")[1]))
    return min(registered, key=lambda key: abs(int(key.split("_")[1]) - number))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dev-frames", nargs="*", default=DEV_FRAME_IDS)
    args = parser.parse_args()

    artifacts = args.artifacts_root
    registration = json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))
    homographies = {item["frame_id"]: item["matching"]["homography"] for item in registration["frames"]}
    plate_path = artifacts / "raw" / "reference" / "bg_2k.png"

    per_frame = []
    for frame_id in args.dev_frames:
        source_path = artifacts / "frames" / f"{frame_id}.jpg"
        source = load_rgb(source_path)
        height, width = source.shape[:2]
        plate = load_rgb(plate_path, (width, height))
        reference_key = nearest_registered(frame_id, homographies)
        render = warp_homography(plate, homographies[reference_key], (height, width))
        cat = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_cat.png")
        hand = load_mask(artifacts / "m1" / "masks" / f"{frame_id}_hand.png")
        dynamic = cat | hand
        static = ~dynamic
        record = {
            "frame_id": frame_id,
            "source": str(source_path),
            "homography_from_frame": reference_key,
            "dynamic_pixels": int(dynamic.sum()),
            "static_pixels": int(static.sum()),
            "full_frame": {
                "psnr_db": psnr(source, render),
                "ssim": ssim_mean(source, render),
            },
            "static_background": {
                "psnr_db": psnr(source, render, static),
                "ssim": ssim_mean(source, render, static),
            },
            "dynamic_subject": {
                "psnr_db": psnr(source, render, dynamic),
                "ssim": ssim_mean(source, render, dynamic),
            },
        }
        per_frame.append(record)

    def mean_of(section: str, metric: str) -> float:
        return float(np.mean([item[section][metric] for item in per_frame]))

    summary = {
        "frames": len(per_frame),
        "full_frame": {
            "psnr_db_mean": mean_of("full_frame", "psnr_db"),
            "ssim_mean": mean_of("full_frame", "ssim"),
        },
        "static_background": {
            "psnr_db_mean": mean_of("static_background", "psnr_db"),
            "ssim_mean": mean_of("static_background", "ssim"),
        },
        "dynamic_subject": {
            "psnr_db_mean": mean_of("dynamic_subject", "psnr_db"),
            "ssim_mean": mean_of("dynamic_subject", "ssim"),
        },
    }
    payload = {
        "schema_version": 1,
        "kind": "g001_testset_pilot",
        "experiment_id": "G-001",
        "purpose": "Pilot thresholds for the frozen render-fidelity test set (BM-005). Auxiliary baseline only; not an M2 render and not an acceptance result.",
        "baseline_render": "clean background plate bg_2k.png resized to 1280x720 and warped by the nearest registered frame homography (static background only; no cat, no hand)",
        "dev_frames": args.dev_frames,
        "metric_implementation": "NumPy PSNR and Gaussian-window SSIM (sigma=1.5, window radius 4) on RGB/ITU-R BT.601 luminance; dynamic region = cat mask OR hand mask; static region = complement",
        "lpips_status": "NOT_RUN: lpips / torchvision are not installed in the current environment and no LPIPS weights are cached",
        "per_frame": per_frame,
        "summary": summary,
        "proposed_threshold_rule": {
            "full_frame_psnr_db": "floor(summary.full_frame.psnr_db_mean) - 0.0 (candidate must at least match the background-only baseline)",
            "full_frame_ssim": "floor(summary.full_frame.ssim_mean * 1000) / 1000",
            "static_background_psnr_db": "floor(summary.static_background.psnr_db_mean) + 1.0 dB",
            "static_background_ssim": "floor((summary.static_background.ssim_mean + 0.01) * 1000) / 1000",
            "dynamic_subject": "NO_THRESHOLD_YET: requires a pilot with a real dynamic-subject baseline in M2/M3",
            "lpips": "PENDING_TOOL: fix after lpips is available; must not be lowered after final results",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
