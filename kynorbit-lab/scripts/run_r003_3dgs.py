#!/usr/bin/env python3
"""R-003 3DGS controlled run on ETH3D delivery_area with gsplat (TR-003).

Runs in the WSL ``dl_gpu`` environment (torch 2.5.1+cu121, gsplat 1.5.3, PIL, numpy).
It loads the official COLMAP calibration/poses and sparse points for delivery_area,
trains a fixed-size 3D Gaussian set (no densification) on the frozen train split,
selects the checkpoint on the validation split, and evaluates the held-out split
exactly once after training.

Outputs (outside Git):
    run_manifest.json, metrics.json, gaussian.ply, best_checkpoint.pt, previews/

This script never touches the held-out split during training or checkpoint selection.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

from kynorbit_lab.r003 import compute_train_scene_normalization, track_is_train_only

import gsplat
from gsplat import rasterization

TOOL_NAME = "kynorbit-r003-3dgs"
TOOL_VERSION = "0.1.0"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def quat_to_rot(q: np.ndarray) -> np.ndarray:
    w, x, y, z = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ],
        dtype=np.float64,
    )


def parse_cameras(path: Path) -> dict[int, dict]:
    cameras = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        camera_id = int(fields[0])
        model = fields[1]
        if model != "PINHOLE":
            raise ValueError(f"unsupported camera model {model}")
        cameras[camera_id] = {
            "width": int(fields[2]),
            "height": int(fields[3]),
            "params": [float(v) for v in fields[4:8]],
        }
    return cameras


def parse_images(path: Path) -> dict[str, dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    images = {}
    index = 0
    while index < len(lines):
        raw = lines[index].strip()
        index += 1
        if not raw or raw.startswith("#"):
            continue
        fields = raw.split()
        image_id = int(fields[0])
        q = np.array([float(v) for v in fields[1:5]])
        t = np.array([float(v) for v in fields[5:8]])
        camera_id = int(fields[8])
        name = Path(" ".join(fields[9:])).name
        rotation = quat_to_rot(q)
        viewmat = np.eye(4, dtype=np.float64)
        viewmat[:3, :3] = rotation
        viewmat[:3, 3] = t
        center = -rotation.T @ t
        images[name] = {"image_id": image_id, "camera_id": camera_id, "viewmat": viewmat, "center": center}
        if index < len(lines):
            index += 1
    return images


def parse_points3d(path: Path, *, train_image_ids: set[int]) -> tuple[np.ndarray, np.ndarray]:
    """Load only sparse points whose complete COLMAP track is inside the train split.

    The COLMAP sparse model may have been built using every image. Filtering
    complete tracks prevents validation/held-out observations from contributing
    to Gaussian initialization through point triangulation or color estimates.
    """
    xyz, rgb = [], []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 10:
            continue
        track_fields = fields[8:]
        if len(track_fields) % 2:
            raise ValueError(f"malformed COLMAP point track: {line}")
        track_image_ids = [int(track_fields[index]) for index in range(0, len(track_fields), 2)]
        if not track_is_train_only(track_image_ids, train_image_ids):
            continue
        xyz.append([float(fields[1]), float(fields[2]), float(fields[3])])
        rgb.append([float(fields[4]) / 255.0, float(fields[5]) / 255.0, float(fields[6]) / 255.0])
    if not xyz:
        raise ValueError("no COLMAP sparse points have tracks exclusively within the training split")
    return np.asarray(xyz, dtype=np.float64), np.asarray(rgb, dtype=np.float32)


def load_image(path: Path, target_w: int, target_h: int) -> torch.Tensor:
    image = Image.open(path).convert("RGB").resize((target_w, target_h), Image.LANCZOS)
    array = np.asarray(image, dtype=np.float32) / 255.0
    return torch.from_numpy(array).permute(2, 0, 1).contiguous()


def ssim_torch(img1: torch.Tensor, img2: torch.Tensor, window_size: int = 11, sigma: float = 1.5) -> torch.Tensor:
    coords = torch.arange(window_size, device=img1.device, dtype=img1.dtype) - window_size // 2
    g = torch.exp(-(coords**2) / (2 * sigma**2))
    g = g / g.sum()
    window = (g[:, None] * g[None, :]).expand(3, 1, window_size, window_size).contiguous()
    pad = window_size // 2
    mu1 = F.conv2d(img1.unsqueeze(0), window, padding=pad, groups=3)
    mu2 = F.conv2d(img2.unsqueeze(0), window, padding=pad, groups=3)
    sigma1_sq = F.conv2d(img1.unsqueeze(0) * img1.unsqueeze(0), window, padding=pad, groups=3) - mu1 * mu1
    sigma2_sq = F.conv2d(img2.unsqueeze(0) * img2.unsqueeze(0), window, padding=pad, groups=3) - mu2 * mu2
    sigma12 = F.conv2d(img1.unsqueeze(0) * img2.unsqueeze(0), window, padding=pad, groups=3) - mu1 * mu2
    c1, c2 = 0.01**2, 0.03**2
    ssim_map = ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / ((mu1 * mu1 + mu2 * mu2 + c1) * (sigma1_sq + sigma2_sq + c2))
    return ssim_map.mean()


def psnr_value(mse: float) -> float:
    if mse <= 0:
        return float("inf")
    return 10.0 * math.log10(1.0 / mse)


def write_gaussian_ply(path: Path, means, scales, quats, opacities, colors) -> None:
    means = means.detach().cpu().numpy().astype(np.float32)
    scales = scales.detach().cpu().numpy().astype(np.float32)
    quats = quats.detach().cpu().numpy().astype(np.float32)
    opacities = opacities.detach().cpu().numpy().astype(np.float32)
    colors = colors.detach().cpu().numpy().astype(np.float32)
    count = means.shape[0]
    header = (
        "ply\nformat binary_little_endian 1.0\n"
        f"element vertex {count}\n"
        "property float x\nproperty float y\nproperty float z\n"
        "property float nx\nproperty float ny\nproperty float nz\n"
        "property float f_dc_0\nproperty float f_dc_1\nproperty float f_dc_2\n"
        "property float opacity\n"
        "property float scale_0\nproperty float scale_1\nproperty float scale_2\n"
        "property float rot_0\nproperty float rot_1\nproperty float rot_2\nproperty float rot_3\n"
        "end_header\n"
    )
    zeros = np.zeros_like(means)
    records = np.concatenate([means, zeros, colors, opacities[:, None], scales, quats], axis=1).astype(np.float32)
    with path.open("wb") as handle:
        handle.write(header.encode("ascii"))
        handle.write(records.tobytes())


def load_lpips_net(device):
    """Return (net, meta) for LPIPS(AlexNet) evaluation, or (None, reason) when unavailable."""
    try:
        import torchvision  # noqa: F401
        import lpips as lpips_lib
        from importlib.metadata import version as pkg_version

        net = lpips_lib.LPIPS(net="alex", verbose=False).to(device).eval()
        meta = {
            "package": "lpips",
            "version": pkg_version("lpips"),
            "backbone": "alex",
            "input": "full rendered frame, RGB [-1,1], lower is better",
        }
        return net, meta
    except Exception as exc:  # pragma: no cover - environment dependent
        return None, f"UNAVAILABLE: {type(exc).__name__}: {exc}"


def evaluate_views(params, images, views, Ks_by_name, width, height, device, save_dir=None, prefix="", lpips_net=None):
    results = {}
    previews = []
    with torch.no_grad():
        for name in views:
            viewmat = torch.from_numpy(images[name]["viewmat_norm"]).float().to(device)[None]
            K = Ks_by_name[name][None]
            render, alpha, info = rasterization(
                params["means"], params["quats"], torch.exp(params["scales"]), torch.sigmoid(params["opacities"]), torch.sigmoid(params["colors"]),
                viewmat, K, width, height, sh_degree=None,
            )
            render = render[0].clamp(0, 1).permute(2, 0, 1).contiguous()
            target = images[name]["image"].to(device)
            mse = F.mse_loss(render, target).item()
            psnr = psnr_value(mse)
            ssim = ssim_torch(render, target).item()
            entry = {"psnr": psnr, "ssim": ssim}
            if lpips_net is not None:
                with torch.no_grad():
                    entry["lpips"] = float(lpips_net(render[None] * 2.0 - 1.0, target[None] * 2.0 - 1.0).item())
            results[name] = entry
            if save_dir is not None:
                save_dir.mkdir(parents=True, exist_ok=True)
                side = torch.cat([target, render], dim=2).cpu().permute(1, 2, 0).numpy()
                side = (side * 255).round().clip(0, 255).astype(np.uint8)
                out = save_dir / f"{prefix}{Path(name).stem}_compare.png"
                Image.fromarray(side).save(out)
                previews.append(str(out))
    return results, previews


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--max-width", type=int, default=800)
    parser.add_argument("--iterations", type=int, default=3000)
    parser.add_argument("--eval-every", type=int, default=500)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--lr-means", type=float, default=1.0e-3)
    parser.add_argument("--lr-scales", type=float, default=5.0e-3)
    parser.add_argument("--lr-quats", type=float, default=1.0e-3)
    parser.add_argument("--lr-opacities", type=float, default=5.0e-2)
    parser.add_argument("--lr-colors", type=float, default=2.5e-2)
    parser.add_argument("--init-scale-factor", type=float, default=0.8, help="initial gaussian scale = factor * mean nearest-neighbor distance (tuning uses validation split only)")
    parser.add_argument("--skip-heldout", action="store_true", help="tuning mode: skip held-out evaluation (held-out is evaluated once after config freeze)")
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda":
        raise SystemExit("CUDA is required for R-003 3DGS")
    lpips_net, lpips_meta = load_lpips_net(device)

    data_root = args.data_root.resolve()
    cal_dir = data_root / "dslr_calibration_undistorted"
    image_dir = data_root / "images" / "dslr_images_undistorted"
    split = json.loads(args.split.read_text(encoding="utf-8"))
    train_names = [item["item_id"] for item in split["groups"]["dev"]]
    val_names = [item["item_id"] for item in split["groups"]["validation"]]
    held_names = [item["item_id"] for item in split["groups"]["held_out"]]
    if not train_names or not val_names or not held_names:
        raise SystemExit("split must contain train/validation/held-out items")
    if set(train_names) & set(val_names) or set(train_names) & set(held_names) or set(val_names) & set(held_names):
        raise SystemExit("split groups are not disjoint")

    cameras = parse_cameras(cal_dir / "cameras.txt")
    all_images = parse_images(cal_dir / "images.txt")
    train_image_ids = {all_images[name]["image_id"] for name in train_names}
    points_xyz, points_rgb = parse_points3d(cal_dir / "points3D.txt", train_image_ids=train_image_ids)

    camera0 = next(iter(cameras.values()))
    width = args.max_width
    height = int(round(width * camera0["height"] / camera0["width"]))
    fx, fy, cx, cy = camera0["params"]
    scale_x, scale_y = width / camera0["width"], height / camera0["height"]

    # Train-only scene normalization. Validation/held-out cameras are transformed
    # with these frozen parameters and never contribute to their estimation.
    center_values, radius = compute_train_scene_normalization(
        {name: entry["center"] for name, entry in all_images.items()},
        train_names,
    )
    center = np.asarray(center_values, dtype=np.float64)
    norm_scale = 1.0 / radius
    t_norm_inv = np.eye(4, dtype=np.float64)
    t_norm_inv[:3, :3] = np.eye(3) / norm_scale
    t_norm_inv[:3, 3] = center

    images = {}
    Ks_by_name = {}
    # Training and checkpoint selection load only train/validation pixels.
    # Held-out pixels and normalized view matrices are materialized only after
    # the best checkpoint has been frozen below.
    for name in train_names + val_names:
        entry = all_images[name]
        viewmat_norm = entry["viewmat"] @ t_norm_inv
        entry["viewmat_norm"] = viewmat_norm
        entry["image"] = load_image(image_dir / name, width, height)
        images[name] = entry
        K = torch.tensor(
            [[fx * scale_x, 0.0, cx * scale_x], [0.0, fy * scale_y, cy * scale_y], [0.0, 0.0, 1.0]],
            dtype=torch.float32,
        )
        Ks_by_name[name] = K.to(device)

    # Drop sparse points far outside the camera-center ball (points3D outliers).
    keep = np.linalg.norm(points_xyz - center, axis=1) <= 2.5 * radius
    points_xyz = points_xyz[keep]
    points_rgb = points_rgb[keep]
    points_norm = (points_xyz - center) * norm_scale
    # Nearest-neighbor scale initialization on a random reference subset.
    rng = np.random.default_rng(args.seed)
    ref_idx = rng.choice(len(points_norm), size=min(1024, len(points_norm)), replace=False)
    ref = torch.from_numpy(points_norm[ref_idx]).float()
    pts = torch.from_numpy(points_norm).float()
    nn_dist = torch.cdist(pts, ref).min(dim=1).values
    mean_nn = float(nn_dist.mean())
    init_scale = float(min(max(mean_nn * args.init_scale_factor, 0.002), 0.05))

    params = {
        "means": torch.nn.Parameter(pts.to(device)),
        "quats": torch.nn.Parameter(torch.tensor([1.0, 0.0, 0.0, 0.0], device=device).repeat(len(pts), 1)),
        "scales": torch.nn.Parameter(torch.full((len(pts), 3), math.log(init_scale), device=device)),
        "opacities": torch.nn.Parameter(torch.full((len(pts),), 0.0, device=device)),
        "colors": torch.nn.Parameter(torch.from_numpy(points_rgb).float().to(device)),
    }
    optimizer = torch.optim.Adam(
        [
            {"params": [params["means"]], "lr": args.lr_means},
            {"params": [params["scales"]], "lr": args.lr_scales},
            {"params": [params["quats"]], "lr": args.lr_quats},
            {"params": [params["opacities"]], "lr": args.lr_opacities},
            {"params": [params["colors"]], "lr": args.lr_colors},
        ]
    )

    run_id = args.run_id or datetime.now(timezone.utc).strftime("r003-delivery-area-%Y%m%dT%H%M%SZ")
    run_dir = args.output_root.resolve() / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    log_lines = []

    def log(message: str) -> None:
        line = f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] {message}"
        print(line, flush=True)
        log_lines.append(line)

    log(f"run {run_id}: {len(pts)} gaussians, train={len(train_names)} val={len(val_names)} held_out={len(held_names)}, {width}x{height}, iters={args.iterations}")
    torch.cuda.reset_peak_memory_stats()
    started = time.time()
    best_val = -1.0
    best_state = None
    history = []
    loss_value = None
    for step in range(1, args.iterations + 1):
        optimizer.zero_grad(set_to_none=True)
        name = train_names[(step - 1) % len(train_names)]
        viewmat = torch.from_numpy(images[name]["viewmat_norm"]).float().to(device)[None]
        K = Ks_by_name[name][None]
        render, alpha, info = rasterization(
            params["means"], params["quats"], torch.exp(params["scales"]), torch.sigmoid(params["opacities"]), torch.sigmoid(params["colors"]),
            viewmat, K, width, height, sh_degree=None,
        )
        render_rgb = render[0].permute(2, 0, 1).contiguous()
        target = images[name]["image"].to(device)
        loss = F.l1_loss(render_rgb, target) + 0.2 * (1.0 - ssim_torch(render_rgb, target))
        loss.backward()
        optimizer.step()
        loss_value = float(loss.item())
        if step % 100 == 0 or step == 1:
            log(f"step {step}/{args.iterations} loss={loss_value:.4f}")
        if step % args.eval_every == 0 or step == args.iterations:
            val_results, _ = evaluate_views(params, images, val_names, Ks_by_name, width, height, device, lpips_net=lpips_net)
            val_psnr = float(np.mean([v["psnr"] for v in val_results.values()]))
            val_ssim = float(np.mean([v["ssim"] for v in val_results.values()]))
            history_entry = {"step": step, "loss": loss_value, "val_psnr": val_psnr, "val_ssim": val_ssim}
            if lpips_net is not None:
                history_entry["val_lpips"] = float(np.mean([v["lpips"] for v in val_results.values()]))
            history.append(history_entry)
            log(f"eval step {step}: val_psnr={val_psnr:.4f} val_ssim={val_ssim:.4f}")
            if val_psnr > best_val:
                best_val = val_psnr
                best_state = {key: value.detach().clone() for key, value in params.items()}
                best_step = step

    train_seconds = time.time() - started
    if best_state is None:
        best_state = {key: value.detach().clone() for key, value in params.items()}
        best_step = args.iterations
    for key in params:
        params[key].data.copy_(best_state[key])

    log(f"selected checkpoint at step {best_step} (val_psnr={best_val:.4f}); evaluating train/validation")
    train_results, _ = evaluate_views(params, images, train_names, Ks_by_name, width, height, device, lpips_net=lpips_net)
    val_results, _ = evaluate_views(params, images, val_names, Ks_by_name, width, height, device, lpips_net=lpips_net)
    held_results, previews = ({}, [])
    if not args.skip_heldout:
        # The held-out split is first materialized after training and checkpoint
        # selection are complete; it is evaluation-only.
        for name in held_names:
            entry = all_images[name]
            entry["viewmat_norm"] = entry["viewmat"] @ t_norm_inv
            entry["image"] = load_image(image_dir / name, width, height)
            images[name] = entry
            K = torch.tensor(
                [[fx * scale_x, 0.0, cx * scale_x], [0.0, fy * scale_y, cy * scale_y], [0.0, 0.0, 1.0]],
                dtype=torch.float32,
            )
            Ks_by_name[name] = K.to(device)
        log("held-out views loaded after checkpoint freeze; evaluation only")
        held_results, previews = evaluate_views(
            params, images, held_names, Ks_by_name, width, height, device, save_dir=run_dir / "previews", prefix="heldout_", lpips_net=lpips_net
        )
    summary = {}
    for group, results in (("train", train_results), ("validation", val_results), ("held_out", held_results)):
        if not results:
            continue
        summary[group] = {
            "views": len(results),
            "psnr_mean": float(np.mean([v["psnr"] for v in results.values()])),
            "ssim_mean": float(np.mean([v["ssim"] for v in results.values()])),
            "per_view": results,
        }
        if all("lpips" in v for v in results.values()):
            summary[group]["lpips_mean"] = float(np.mean([v["lpips"] for v in results.values()]))

    # FPS measurement at evaluation resolution.
    with torch.no_grad():
        name = val_names[0]
        viewmat = torch.from_numpy(images[name]["viewmat_norm"]).float().to(device)[None]
        K = Ks_by_name[name][None]
        colors_rgb = torch.sigmoid(params["colors"])
        for _ in range(5):
            rasterization(params["means"], params["quats"], torch.exp(params["scales"]), torch.sigmoid(params["opacities"]), colors_rgb, viewmat, K, width, height, sh_degree=None)
        torch.cuda.synchronize()
        t0 = time.time()
        frames = 50
        for _ in range(frames):
            rasterization(params["means"], params["quats"], torch.exp(params["scales"]), torch.sigmoid(params["opacities"]), colors_rgb, viewmat, K, width, height, sh_degree=None)
        torch.cuda.synchronize()
        fps = frames / (time.time() - t0)

    gaussian_path = run_dir / "gaussian.ply"
    write_gaussian_ply(
        gaussian_path,
        params["means"].detach(),
        torch.exp(params["scales"].detach()),
        F.normalize(params["quats"].detach(), dim=-1),
        torch.sigmoid(params["opacities"].detach()),
        torch.sigmoid(params["colors"].detach()),
    )
    checkpoint_path = run_dir / "best_checkpoint.pt"
    torch.save({"step": best_step, **{k: v.detach().cpu() for k, v in params.items()}}, checkpoint_path)

    manifest = {
        "schema_version": 1,
        "kind": "r003_3dgs_run",
        "experiment_id": "R-003",
        "run_id": run_id,
        "status": "TRAINED_EVALUATED_VISUAL_ACCEPTANCE_PENDING",
        "tool": {"name": TOOL_NAME, "version": TOOL_VERSION, "gspat_version": getattr(gsplat, "__version__", "1.5.3")},
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "torch_cuda": torch.version.cuda,
            "device": torch.cuda.get_device_name(0),
            "gpu_memory_mib": round(torch.cuda.get_device_properties(0).total_memory / (1024**2)),
        },
        "input": {
            "data_root": str(data_root),
            "dataset_id": "DS-ETH3D",
            "subset_id": "delivery_area",
            "calibration": "official dslr_calibration_undistorted (cameras.txt/images.txt/points3D.txt)",
            "calibration_sha256": {
                "cameras.txt": sha256_file(cal_dir / "cameras.txt"),
                "images.txt": sha256_file(cal_dir / "images.txt"),
                "points3D.txt": sha256_file(cal_dir / "points3D.txt"),
            },
            "split_file": str(args.split),
            "split_sha256": sha256_file(args.split),
            "train_views": len(train_names),
            "validation_views": len(val_names),
            "held_out_views": len(held_names),
            "resolution": [width, height],
            "normalization": {"center": center.tolist(), "radius": radius, "source_split": "dev/train only", "note": "world -> unit ball; validation and held-out camera viewmats transformed with train-only parameters"},
            "initialization_points": {"count": int(len(points_xyz)), "source": "COLMAP points with complete tracks exclusively inside dev/train image IDs"},
        },
        "config": {
            "iterations": args.iterations,
            "eval_every": args.eval_every,
            "seed": args.seed,
            "gaussians": len(pts),
            "densification": "NONE (fixed gaussian set initialized only from COLMAP points whose complete tracks are in dev/train)",
            "sh_degree": 0,
            "lr": {"means": args.lr_means, "scales": args.lr_scales, "quats": args.lr_quats, "opacities": args.lr_opacities, "colors": args.lr_colors},
            "loss": "L1 + 0.2*(1-SSIM)",
            "checkpoint_selection": "best validation PSNR (held-out pixels loaded only after checkpoint freeze)",
            "selected_step": best_step,
            "lpips_status": lpips_meta,
            "init_scale_factor": args.init_scale_factor,
            "init_scale": init_scale,
            "held_out_evaluated": not args.skip_heldout,
        },
        "results": summary,
        "history": history,
        "resources": {
            "train_seconds": round(train_seconds, 1),
            "peak_vram_mib": round(torch.cuda.max_memory_allocated() / (1024**2), 1),
            "render_fps_at_eval_resolution": round(fps, 2),
            "gaussian_ply_bytes": gaussian_path.stat().st_size,
            "gaussian_ply_sha256": sha256_file(gaussian_path),
            "checkpoint_sha256": sha256_file(checkpoint_path),
        },
        "limitations": [
            "Fixed gaussian count (no densification / pruning); baseline only.",
            "No LPIPS (lpips/torchvision not installed); PSNR and SSIM only.",
            "Gaussian rendering fidelity is not Mesh geometry accuracy.",
            "User visual acceptance remains PENDING; automated metrics are auxiliary.",
            "ETH3D data is CC BY-NC-SA 4.0 research-only; no commercial use.",
        ],
        "previews": previews,
    }
    (run_dir / "metrics.json").write_text(json.dumps({"run_id": run_id, "results": summary, "history": history}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (run_dir / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (run_dir / "train.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    if "held_out" in summary:
        log(f"done: held-out PSNR={summary['held_out']['psnr_mean']:.4f} SSIM={summary['held_out']['ssim_mean']:.4f}; run dir {run_dir}")
    else:
        log(f"done (tuning, held-out skipped): val PSNR={summary['validation']['psnr_mean']:.4f} SSIM={summary['validation']['ssim_mean']:.4f}; run dir {run_dir}")
    print(json.dumps({"run_dir": str(run_dir), "results": summary, "resources": manifest["resources"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
