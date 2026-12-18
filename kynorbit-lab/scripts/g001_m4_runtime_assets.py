#!/usr/bin/env python3
"""G-001 M4-A: build the code-native runtime assets and Scene Manifest from M2-B/M3-B artifacts.

Outputs (under 04-experiments/G-001-VIDEO-GAME-SCENE/runtime/):
  assets/static/<object_id>.png      RGBA cut-outs of the 10 editable static objects
  assets/cat/<state>_<frame>.png     pre-rendered flipbook frames of the M3-B rig (4 states x 6 frames)
  assets/cat/hand_f016.png           real build-frame hand cut-out
  assets/cat/shadow_f016.png         observed build-frame shadow sprite
  scene.json                         Scene Manifest (objects, camera presets, dynamic states, provenance)

The runtime does not generate/stylise textures: every pixel comes from the M2-A build-frame canonical
texture or the M3-B build-frame sprites (ADR-0014). Requires NumPy + Pillow + OpenCV (WSL dl_gpu).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

DEFAULT_ARTIFACTS = Path(__file__).resolve().parents[2] / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
FLIPBOOK_FRAMES = 6


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crop_rgba(rgba: np.ndarray, pad: int = 1) -> tuple[np.ndarray, list[int]]:
    alpha = rgba[..., 3]
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        return rgba, [0, 0, rgba.shape[1] - 1, rgba.shape[0] - 1]
    x0, x1 = max(0, int(xs.min()) - pad), min(rgba.shape[1], int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(rgba.shape[0], int(ys.max()) + pad + 1)
    return rgba[y0:y1, x0:x1], [x0, y0, x1 - 1, y1 - 1]


def build_static_assets(artifacts: Path, runtime_dir: Path, scene_src: dict) -> list[dict]:
    out = runtime_dir / "assets" / "static"
    out.mkdir(parents=True, exist_ok=True)
    id_map = np.asarray(Image.open(artifacts / "m2" / "objects" / "object_id_map.png").convert("L"), dtype=np.uint8)
    entries = []
    for obj in scene_src["objects"]:
        index = obj["index"]
        x0, y0, x1, y1 = obj["material"]["texture_crop_bbox_xyxy"]
        pad = 2
        cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
        cx1, cy1 = min(1280, x1 + pad + 1), min(720, y1 + pad + 1)
        tex = np.asarray(Image.open(artifacts / "m2" / "objects" / obj["material"]["texture_uri"]).convert("RGB"), dtype=np.uint8)
        rgba = np.zeros((cy1 - cy0, cx1 - cx0, 4), dtype=np.uint8)
        rgba[..., :3] = tex
        rgba[..., 3] = (id_map[cy0:cy1, cx0:cx1] == index).astype(np.uint8) * 255
        cropped, local_bbox = crop_rgba(rgba)
        uri = f"assets/static/{obj['object_id']}.png"
        Image.fromarray(cropped).save(runtime_dir / uri, optimize=True)
        entries.append(
            {
                "object_id": obj["object_id"],
                "label": obj["label"],
                "editable": True,
                "asset_uri": uri,
                "asset_sha256": sha256(runtime_dir / uri),
                "asset_size_wh": [int(cropped.shape[1]), int(cropped.shape[0])],
                "source_crop_bbox_xyxy": [cx0 + local_bbox[0], cy0 + local_bbox[1], cx0 + local_bbox[2], cy0 + local_bbox[3]],
                "transform": obj["transform"],
                "geometry_type": obj["geometry"]["type"],
                "geometry_ref": f"artifacts/m2/objects/scene_static.json#objects/{obj['object_id']}/geometry",
                "material": {
                    "type": obj["material"]["type"],
                    "alpha_rule": obj["material"]["alpha_rule"],
                    "median_rgb": obj["material"]["median_rgb"],
                    "default_is_real_build_frame_pixels": True,
                },
                "provenance": obj["provenance"],
            }
        )
    return entries


def build_cat_assets(artifacts: Path, runtime_dir: Path) -> dict:
    import g001_m3b_rig_animation as m3b

    out = runtime_dir / "assets" / "cat"
    out.mkdir(parents=True, exist_ok=True)
    experiment_root = artifacts.parent
    testset = json.loads((experiment_root / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    build_frames = [item["sample_id"] for item in testset["splits"]["build_reference_frames"]["items"]]
    homographies = {
        item["frame_id"]: item["matching"]["homography"]
        for item in json.loads((artifacts / "m1" / "registration" / "registration.json").read_text(encoding="utf-8"))["frames"]
    }
    canonical = np.asarray(Image.open(artifacts / "m2" / "static_background_canonical.png").convert("RGB"), dtype=np.uint8)
    clips = json.loads((artifacts / "m3b" / "rig" / "animation_clips.json").read_text(encoding="utf-8"))["clips"]
    rigs = {name: m3b.build_rig_view(artifacts, name, artifacts / "m3b", cell) for name, cell in (("front_sitting", 14), ("side_standing", 18))}
    states = {}
    for state, clip in clips.items():
        rig = rigs[clip["base_view"]]
        frames = []
        for i in range(FLIPBOOK_FRAMES):
            local_t = clip["duration_s"] * i / float(FLIPBOOK_FRAMES)
            angles, off, root_scale = m3b.interpolate_pose(clip, local_t)
            rgb, alpha = m3b.render_rig_layer(rig, angles, off, root_scale)
            rgba = np.zeros((*alpha.shape, 4), dtype=np.uint8)
            rgba[..., :3] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
            rgba[..., 3] = np.clip(np.rint(alpha * 255.0), 0, 255).astype(np.uint8)
            cropped, _ = crop_rgba(rgba)
            uri = f"assets/cat/{state}_{i:02d}.png"
            Image.fromarray(cropped).save(runtime_dir / uri, optimize=True)
            frames.append({"t_s": round(local_t, 4), "uri": uri, "sha256": sha256(runtime_dir / uri)})
        states[state] = {
            "base_view": clip["base_view"],
            "duration_s": clip["duration_s"],
            "loop": clip["loop"],
            "texture_provenance": m3b.BASE_VIEWS[clip["base_view"]]["texture_provenance"],
            "pose_status": clip.get("pose_status", "keyframed_pose_from_build_frame_sprite"),
            "frames": frames,
            "frame_count": len(frames),
        }
    # hand + shadow used by the M3-B dev renderer
    hand_src = artifacts / "m3" / "dynamic" / "build_sprites" / "f_016_hand.png"
    hand_dst = runtime_dir / "assets" / "cat" / "hand_f016.png"
    shutil.copyfile(hand_src, hand_dst)
    shadow_src = artifacts / "m3b" / "rig" / "shadow" / "f_016_shadow.png"
    shadow_dst = runtime_dir / "assets" / "cat" / "shadow_f016.png"
    shutil.copyfile(shadow_src, shadow_dst)
    shadow_manifest = json.loads((artifacts / "m3b" / "rig" / "shadow" / "shadow_manifest.json").read_text(encoding="utf-8"))
    shadow_entry = next(e for e in shadow_manifest["sprites"] if e["frame_id"] == "f_016")
    return {
        "character_id": "cat_orange_white_kitten",
        "representation": "2D cut-out rig flipbook (pre-rendered LBS keyframes from M3-B); not a 3D rigged mesh",
        "states": states,
        "hand": {
            "asset_uri": "assets/cat/hand_f016.png",
            "asset_sha256": sha256(hand_dst),
            "texture_provenance": "real_video_pixels_build_frame (f_016)",
            "source_window_bbox_xyxy": [860, 160, 1280, 375],
            "note": "hand is a view-dependent cut-out, not a rig; placement uses the source-window bbox",
        },
        "shadow": {
            "asset_uri": "assets/cat/shadow_f016.png",
            "asset_sha256": sha256(shadow_dst),
            "texture_provenance": "observed_shadow_alpha_build_frame (f_016)",
            "anchor": shadow_entry["anchor"],
            "cat_bbox_xyxy": shadow_entry["cat_bbox_xyxy"],
        },
        "source_cat_bbox_xyxy": [699, 290, 975, 552],
        "source_cat_frame": "f_016",
        "trigger_rule": "caller sets state name: idle | walk | pet | roll (M3-B state machine; no pixel-based detection)",
        "unobserved_or_inferred": [
            "roll pose is inferred (no build frame shows a lying/rolling cat)",
            "unseen views use reference-sheet-derived cut-outs only (not used in the flipbooks)",
            "flipbook frames are pre-rendered LBS deformations of real build-frame pixels; no stylised texture replacement",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifacts-root", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--runtime-dir", type=Path, default=None)
    args = parser.parse_args()
    artifacts = args.artifacts_root
    runtime_dir = args.runtime_dir or artifacts.parent / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)

    scene_src = json.loads((artifacts / "m2" / "objects" / "scene_static.json").read_text(encoding="utf-8"))
    testset = json.loads((artifacts.parent / "RENDER-FIDELITY-TESTSET.json").read_text(encoding="utf-8"))
    planning = testset["camera_and_color_pipeline"]["planning_focal_assumption"]

    objects = build_static_assets(artifacts, runtime_dir, scene_src)
    cat = build_cat_assets(artifacts, runtime_dir)

    scene = {
        "schema_version": 1,
        "kind": "scene",
        "scene_id": "g001-cat-living-room",
        "name": "G-001 cat living room (M4-A code-native editable runtime)",
        "experiment_id": "G-001",
        "stage": "M4-A",
        "units": {"scale": "arbitrary_scene_units", "camera_height": 1.0, "metric_claim": False},
        "coordinate_system": {
            "handedness": "right-handed",
            "axes": "X right, Y up, Z into the scene (M2-B); runtime canvas is the source image plane 1280x720",
            "origin": "floor point directly below the camera",
        },
        "camera_presets": [
            {
                "preset_id": "source_camera",
                "status": "ESTIMATED_ASSUMED_NOT_CALIBRATED",
                "resolution": [1280, 720],
                "fov_x_deg": planning["fov_x_deg"],
                "f_px": planning["f_px_1280x720"],
                "principal_point_px": [640, 360],
                "pitch_down_deg": planning["pitch_down_deg"],
            },
            {"preset_id": "overview", "description": "2D labelled layout / pan-zoom view; not a metric 3D camera preset"},
        ],
        "objects": objects,
        "dynamic": {"cat": cat},
        "quality_refs": [
            "artifacts/m2/m2a_scene_summary.json",
            "artifacts/m2/objects/scene_static.json",
            "artifacts/m2/objects/texture_fidelity_audit.json",
            "artifacts/m3/m3a_scene_summary.json",
            "artifacts/m3/texture_fidelity_audit.json",
            "artifacts/m3b/m3b_scene_summary.json",
            "artifacts/m3b/dynamic_render/m3b_dev_results.json",
        ],
        "rights": {"status": "RIGHTS_NOT_INDEPENDENTLY_VERIFIED", "note": "user permitted repository upload / expert discussion only; no commercial use"},
        "adr0014": {
            "rule": "default materials are real build-frame pixels; stylised / procedural / generative replacement is not allowed on observed surfaces",
            "runtime_enforcement": "colour override is an explicit NON_REAL override, shown in the UI and recorded in the edit history; 'restore real texture' removes it",
            "audit_refs": ["artifacts/m2/objects/texture_fidelity_audit.json", "artifacts/m3/texture_fidelity_audit.json"],
        },
        "limitations": [
            "M4-A runtime is a 2D canvas compositor over the source-view image plane, not a Three.js/WebGL2 3D runtime",
            "M2-B geometry is proxy geometry from the planning camera; no metric 3D accuracy claim",
            "camera 'roaming' is 2D pan/zoom with source/overview presets, not true 3D free-view rendering",
            "flipbook animations are pre-rendered 2D rig frames; the runtime cannot re-skin arbitrary new poses",
            "hand is a cut-out pasted at the source-window bbox; roll pose is inferred",
        ],
        "not_done": ["Three.js/WebGL2 3D runtime", "M5 source-view fidelity / interaction / performance acceptance and user visual acceptance"],
    }
    (runtime_dir / "scene.json").write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "scene_uri": str(runtime_dir / "scene.json"),
                "objects": len(objects),
                "cat_states": {state: info["frame_count"] for state, info in cat["states"].items()},
                "assets": sum(1 for _ in (runtime_dir / "assets").rglob("*.png")),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
