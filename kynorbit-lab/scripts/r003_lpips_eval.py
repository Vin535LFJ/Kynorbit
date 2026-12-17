#!/usr/bin/env python3
"""Validation-only LPIPS (and PSNR/SSIM) re-check of an existing R-003 run (TR-003).

Loads the selected checkpoint of a completed run and evaluates ONLY the train and
validation splits. The held-out split is intentionally NOT evaluated: it was already
evaluated once for the frozen configuration (see TR-003-3DGS-CONTROLLED-RUN.md) and
must not be re-evaluated until a new configuration is frozen.

Runs in the WSL ``dl_gpu`` environment (torch, gsplat, lpips, torchvision).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_r003_3dgs as r3  # noqa: E402


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-width", type=int, default=800)
    parser.add_argument("--lpips-net", default="alex")
    parser.add_argument("--include-heldout", action="store_true", help="explicit user-requested re-evaluation of held-out with the same frozen configuration (adds LPIPS metric)")
    args = parser.parse_args()

    import lpips as lpips_lib
    import torchvision
    from importlib.metadata import version as pkg_version

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    data_root = args.data_root.resolve()
    cal_dir = data_root / "dslr_calibration_undistorted"
    image_dir = data_root / "images" / "dslr_images_undistorted"
    split = json.loads(args.split.read_text(encoding="utf-8"))
    train_names = [item["item_id"] for item in split["groups"]["dev"]]
    val_names = [item["item_id"] for item in split["groups"]["validation"]]
    held_names = [item["item_id"] for item in split["groups"]["held_out"]]

    cameras = r3.parse_cameras(cal_dir / "cameras.txt")
    all_images = r3.parse_images(cal_dir / "images.txt")
    camera0 = next(iter(cameras.values()))
    width = args.max_width
    height = int(round(width * camera0["height"] / camera0["width"]))
    fx, fy, cx, cy = camera0["params"]
    scale_x, scale_y = width / camera0["width"], height / camera0["height"]

    centers = np.stack([all_images[name]["center"] for name in train_names + val_names + held_names])
    center = centers.mean(axis=0)
    radius = float(np.linalg.norm(centers - center, axis=1).max())
    norm_scale = 1.0 / radius
    t_norm_inv = np.eye(4, dtype=np.float64)
    t_norm_inv[:3, :3] = np.eye(3) / norm_scale
    t_norm_inv[:3, 3] = center

    images = {}
    ks = {}
    eval_names = train_names + val_names + (held_names if args.include_heldout else [])
    for name in eval_names:
        entry = all_images[name]
        entry["viewmat_norm"] = entry["viewmat"] @ t_norm_inv
        entry["image"] = r3.load_image(image_dir / name, width, height)
        images[name] = entry
        ks[name] = torch.tensor(
            [[fx * scale_x, 0.0, cx * scale_x], [0.0, fy * scale_y, cy * scale_y], [0.0, 0.0, 1.0]],
            dtype=torch.float32,
        ).to(device)

    checkpoint_path = args.run_dir / "best_checkpoint.pt"
    checkpoint = torch.load(checkpoint_path, map_location="cpu")
    params = {key: checkpoint[key].detach().to(device) for key in ("means", "quats", "scales", "opacities", "colors")}

    lpips_net = lpips_lib.LPIPS(net=args.lpips_net, verbose=False).to(device).eval()

    def evaluate(names: list[str]) -> dict:
        per_view = {}
        with torch.no_grad():
            for name in names:
                viewmat = torch.from_numpy(images[name]["viewmat_norm"]).float().to(device)[None]
                K = ks[name][None]
                render, alpha, info = r3.rasterization(
                    params["means"], params["quats"], torch.exp(params["scales"]),
                    torch.sigmoid(params["opacities"]), torch.sigmoid(params["colors"]),
                    viewmat, K, width, height, sh_degree=None,
                )
                render_rgb = render[0].clamp(0, 1).permute(2, 0, 1).contiguous()
                target = images[name]["image"].to(device)
                mse = F.mse_loss(render_rgb, target).item()
                lpips_value = float(lpips_net(render_rgb[None] * 2.0 - 1.0, target[None] * 2.0 - 1.0).item())
                per_view[name] = {
                    "psnr": r3.psnr_value(mse),
                    "ssim": r3.ssim_torch(render_rgb, target).item(),
                    "lpips": lpips_value,
                }
        summary = {
            "views": len(per_view),
            "psnr_mean": float(np.mean([v["psnr"] for v in per_view.values()])),
            "ssim_mean": float(np.mean([v["ssim"] for v in per_view.values()])),
            "lpips_mean": float(np.mean([v["lpips"] for v in per_view.values()])),
            "per_view": per_view,
        }
        return summary

    result = {
        "schema_version": 1,
        "kind": "r003_lpips_validation_only",
        "experiment_id": "R-003",
        "run_id": args.run_dir.name,
        "status": "AUXILIARY_VALIDATION_ONLY_HELD_OUT_NOT_REEVALUATED",
        "checkpoint": {"path": str(checkpoint_path), "sha256": sha256_file(checkpoint_path), "selected_step": int(checkpoint.get("step", -1))},
        "split": {"path": str(args.split.resolve()), "sha256": sha256_file(args.split.resolve())},
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "torchvision": torchvision.__version__,
            "lpips": pkg_version("lpips"),
            "lpips_backbone": args.lpips_net,
            "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        },
        "protocol": "LPIPS (AlexNet) on full rendered frame at 800x533, RGB [-1,1], lower is better; PSNR/SSIM recomputed for consistency with the controlled run",
        "results": {"train": evaluate(train_names), "validation": evaluate(val_names)},
        "held_out": "NOT_EVALUATED: already evaluated once for the frozen configuration; do not re-evaluate until a new configuration is frozen",
    }
    if args.include_heldout:
        result["results"]["held_out"] = evaluate(held_names)
        result["status"] = "REEVALUATED_AT_USER_REQUEST_FROZEN_CONFIG_UNCHANGED_LPIPS_ADDED"
        result["held_out"] = "EVALUATED_AGAIN_AT_USER_REQUEST (2026-12-17): configuration/checkpoint unchanged; second held-out look adds only the LPIPS metric to the frozen-config evaluation; disclosed in TR-003-3DGS-CONTROLLED-RUN.md"
        result["reevaluation_note"] = "Held-out was first evaluated once on 2026-12-17 15:32 (PSNR/SSIM). At the user's explicit request (17:33) the same frozen checkpoint was re-evaluated to add LPIPS; no tuning or configuration change happened between the two evaluations."
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"train": {k: result["results"]["train"][k] for k in ("psnr_mean", "ssim_mean", "lpips_mean")}, "validation": {k: result["results"]["validation"][k] for k in ("psnr_mean", "ssim_mean", "lpips_mean")}}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
