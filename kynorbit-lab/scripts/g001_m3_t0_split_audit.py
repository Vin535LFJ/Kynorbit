#!/usr/bin/env python3
"""G-001 M3-T0: 361-frame usage audit and independent validation split analysis.

Reads the frozen render-fidelity test set, the G-001 manifests/state track/evaluation
results and the runtime Scene Manifest to determine, for every one of the 361 video
frames, which frames were actually used in prior artifacts and which were never used.
Then evaluates whether remaining unused frames could form a temporally independent
validation set under +/-6 / +/-12 / +/-24 frame guard bands.

Stdlib only (no numpy / cv2 / torch). Deterministic output:
  04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3t0/frame_usage_audit.json

Does NOT edit RENDER-FIDELITY-TESTSET.json, does NOT freeze a new split, does NOT
change any thresholds or acceptance statuses, does NOT extract masks or run SAM/GPU.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
G001_DIR = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE"
ARTIFACTS = G001_DIR / "artifacts"
DEFAULT_OUTPUT = ARTIFACTS / "m3t0" / "frame_usage_audit.json"

FRAME_INTERVAL_S = 1.0 / 24.0
TOOL_CODE_COMMIT = "3d3914f6f029a3b1d776b123153872cd40e42319"  # commit that added this audit script
GUARD_BAND_FRAMES = (6, 12, 24)
MIN_HELD_OUT_FRAMES = 8
MIN_HELD_OUT_DURATION_S = 3.0

SPLIT_BY_STATUS = {
    "build_reference": "build",
    "development": "dev",
    "held_out_validation": "held_out",
    "known_mask_limitation": "mask_limited",
    "guard_band_excluded": "guard_band_excluded",
    "unused_not_sampled": "unsampled",
}


# ---------------------------------------------------------------------------
# Pure helpers (covered by kynorbit-lab/tests/test_g001_m3_t0_audit.py)
# ---------------------------------------------------------------------------


def frame_id_to_index(frame_id: str) -> int:
    """frame_006 -> 5 (1-based decode order to 0-based video frame index)."""
    return int(frame_id.split("_")[1]) - 1


def index_to_frame_id(index0: int) -> str:
    return f"frame_{index0 + 1:03d}"


def sample_id_to_index0(sample_id: str) -> int:
    """2 fps sample f_k = 0-based video frame index 5 + 12*(k-1)."""
    return 5 + 12 * (int(sample_id.split("_")[1]) - 1)


def nearest_used(index0: int, used_indices: list[int]) -> tuple[int | None, int | None]:
    """Return (distance_frames, nearest_used_index0); deterministic lower-index tie-break."""
    if not used_indices:
        return (None, None)
    best = min(used_indices, key=lambda u: (abs(u - index0), u))
    return (abs(best - index0), best)


def contiguous_runs(indices: list[int]) -> list[dict]:
    """Maximal runs of consecutive integer indices, sorted ascending."""
    ordered = sorted(set(indices))
    runs: list[dict] = []
    for index in ordered:
        if runs and index == runs[-1]["end_index0"] + 1:
            runs[-1]["end_index0"] = index
            runs[-1]["length_frames"] += 1
        else:
            runs.append({"start_index0": index, "end_index0": index, "length_frames": 1})
    return runs


def guard_band_analysis(total_frames: int, used_indices: list[int], guard_band_frames: int) -> dict:
    """Frames whose nearest-used distance is strictly greater than the guard band."""
    candidates: list[int] = []
    for index0 in range(total_frames):
        distance, _ = nearest_used(index0, used_indices)
        if distance is None or distance > guard_band_frames:
            candidates.append(index0)
    runs = contiguous_runs(candidates)
    max_frames = max((run["length_frames"] for run in runs), default=0)
    max_duration_s = round(max_frames * FRAME_INTERVAL_S, 6)
    meets_frames = max_frames >= MIN_HELD_OUT_FRAMES
    meets_duration = max_duration_s >= MIN_HELD_OUT_DURATION_S - 1e-9
    return {
        "guard_band_frames": guard_band_frames,
        "guard_band_seconds": round(guard_band_frames * FRAME_INTERVAL_S, 6),
        "candidate_count": len(candidates),
        "candidate_indices0": candidates,
        "contiguous_runs": runs,
        "max_contiguous_frames": max_frames,
        "max_contiguous_duration_s": max_duration_s,
        "meets_min_frames_8": meets_frames,
        "meets_min_duration_3s": meets_duration,
        "usable_held_out_set_formable": bool(meets_frames and meets_duration),
    }


def tags_for_frame(frame_id: str, tag_sets: dict[str, set[str]]) -> list[str]:
    """Sorted usage tags for one frame; frames in no tag set are tagged never_used."""
    tags = sorted(tag for tag, ids in tag_sets.items() if frame_id in ids)
    return tags if tags else ["never_used"]


# ---------------------------------------------------------------------------
# Audit builder
# ---------------------------------------------------------------------------


def relpath(path: Path) -> str:
    return path.relative_to(PROJECT_ROOT).as_posix()


def relpath_or_str(path: Path) -> str:
    try:
        return relpath(path)
    except ValueError:
        return str(path)


def _text_bytes(path: Path) -> bytes:
    """Read a text input with CRLF normalized to LF (Windows checkout may convert EOL)."""
    return path.read_bytes().replace(b"\r\n", b"\n")


class InputRecorder:
    def __init__(self) -> None:
        self.records: dict[str, dict] = {}
        self._cache: dict[str, dict] = {}

    def load_json(self, path: Path) -> dict:
        rel = relpath(path)
        raw = _text_bytes(path)
        self.records[rel] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        return json.loads(raw.decode("utf-8"))

    def record_file(self, path: Path) -> None:
        rel = relpath(path)
        raw = _text_bytes(path)
        self.records[rel] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def interval_record(run: dict) -> dict:
    start_index = run["start_index0"]
    end_index = run["end_index0"]
    length = run["length_frames"]
    return {
        "start_frame_id": index_to_frame_id(start_index),
        "end_frame_id": index_to_frame_id(end_index),
        "start_index0": start_index,
        "end_index0": end_index,
        "length_frames": length,
        "start_timestamp_s": round(start_index * FRAME_INTERVAL_S, 6),
        "end_timestamp_s": round(end_index * FRAME_INTERVAL_S, 6),
        "duration_s": round(length * FRAME_INTERVAL_S, 6),
    }


def build_audit() -> dict:
    rec = InputRecorder()
    testset_path = G001_DIR / "RENDER-FIDELITY-TESTSET.json"
    testset = rec.load_json(testset_path)

    paths = {
        "m1_masks": ARTIFACTS / "m1" / "masks" / "instance_masks.json",
        "m1_temporal": ARTIFACTS / "m1" / "temporal" / "temporal_consistency.json",
        "m1_registration": ARTIFACTS / "m1" / "registration" / "registration.json",
        "m1_pilot": ARTIFACTS / "m1" / "testset_pilot.json",
        "m2a_summary": ARTIFACTS / "m2" / "m2a_scene_summary.json",
        "m2a_dev": ARTIFACTS / "m2" / "m2a_dev_results.json",
        "m2a_heldout": ARTIFACTS / "m2" / "m2a_heldout_results.json",
        "m2b_dev": ARTIFACTS / "m2" / "objects" / "m2b_dev_results.json",
        "m2b_texture_audit": ARTIFACTS / "m2" / "objects" / "texture_fidelity_audit.json",
        "m3_dynamic_manifest": ARTIFACTS / "m3" / "dynamic" / "dynamic_manifest.json",
        "m3_state_track": ARTIFACTS / "m3" / "dynamic" / "state_track.json",
        "m3a_dev": ARTIFACTS / "m3" / "dynamic_baseline" / "m3a_dev_results.json",
        "m3_texture_audit": ARTIFACTS / "m3" / "texture_fidelity_audit.json",
        "m3b_rig": ARTIFACTS / "m3b" / "rig" / "character_rig.json",
        "m3b_shadow": ARTIFACTS / "m3b" / "rig" / "shadow" / "shadow_manifest.json",
        "m3b_dev": ARTIFACTS / "m3b" / "dynamic_render" / "m3b_dev_results.json",
        "runtime_scene": G001_DIR / "runtime" / "scene.json",
    }
    data = {key: rec.load_json(path) for key, path in paths.items()}

    scripts = [
        "g001_testset_pilot.py",
        "g001_m2_static_scene.py",
        "g001_m2_objects.py",
        "g001_m3_dynamic_subject.py",
        "g001_m3b_rig_animation.py",
        "g001_m4_runtime_assets.py",
        "g001_texture_fidelity_audit.py",
    ]
    for name in scripts:
        rec.record_file(PROJECT_ROOT / "kynorbit-lab" / "scripts" / name)

    frames = testset["frames"]
    if len(frames) != 361:
        raise ValueError(f"expected 361 frames in frozen test set, got {len(frames)}")
    all_frame_ids = [item["frame_id"] for item in frames]
    all_frame_id_set = set(all_frame_ids)
    by_frame_id = {item["frame_id"]: item for item in frames}

    # sample_id -> frame_id (all 30 sampled frames)
    sample_to_frame: dict[str, str] = {}
    for split_key in (
        "build_reference_frames",
        "development_frames",
        "held_out_validation_frames",
        "known_mask_limitation_frames",
    ):
        for item in testset["splits"][split_key]["items"]:
            sample_to_frame[item["sample_id"]] = item["frame_id"]
    if len(sample_to_frame) != 30:
        raise ValueError(f"expected 30 sampled frames, got {len(sample_to_frame)}")

    def map_samples(sample_ids: list[str]) -> list[str]:
        mapped: list[str] = []
        for sample_id in sample_ids:
            if sample_id not in sample_to_frame:
                raise ValueError(f"unknown sample_id {sample_id}")
            frame_id = sample_to_frame[sample_id]
            if frame_id not in mapped:
                mapped.append(frame_id)
        return mapped

    # ---- derive tag sets from actual artifact fields ----------------------
    m1_masks_samples = [item["frame_id"] for item in data["m1_masks"]["frames"]]
    m1_temporal_samples = [item["frame_id"] for item in data["m1_temporal"]["frames"]]
    m1_registration_samples = [item["frame_id"] for item in data["m1_registration"]["frames"]]
    state_track_samples = [item["frame_id"] for item in data["m3_state_track"]["frames"]]
    build_samples_summary = data["m2a_summary"]["config"]["texture_stats"]["build_frames"]
    build_samples_dev = data["m2a_dev"]["config"]["texture_stats"]["build_frames"]
    sprite_samples = [entry["frame_id"] for entry in data["m3_dynamic_manifest"]["sprites"]]
    shadow_samples = [entry["frame_id"] for entry in data["m3b_shadow"]["sprites"]]
    texture_audit_samples = [entry["frame_id"] for entry in data["m3_texture_audit"]["build_sprites"]["entries"]]
    rig_source_samples = [view["source_frame"] for view in data["m3b_rig"]["base_views"].values()]

    # Runtime flipbook uses the M3-B rig base views referenced by the runtime states,
    # plus the f_016 hand and shadow assets copied into runtime/assets/cat/.
    runtime_cat = data["runtime_scene"]["dynamic"]["cat"]
    runtime_base_views: list[str] = []
    for state_info in runtime_cat["states"].values():
        base_view = state_info["base_view"]
        if base_view not in runtime_base_views:
            runtime_base_views.append(base_view)
    runtime_source_samples: list[str] = []
    for base_view in runtime_base_views:
        source_frame = data["m3b_rig"]["base_views"][base_view]["source_frame"]
        if source_frame not in runtime_source_samples:
            runtime_source_samples.append(source_frame)
    if runtime_cat["source_cat_frame"] not in runtime_source_samples:
        runtime_source_samples.append(runtime_cat["source_cat_frame"])

    dev_samples_pilot = data["m1_pilot"]["dev_frames"]
    dev_samples_m2a = [item["frame_id"] for item in data["m2a_dev"]["per_frame"]]
    dev_samples_m2b = [item["frame_id"] for item in data["m2b_dev"]["per_frame"]]
    dev_samples_m3a = [item["frame_id"] for item in data["m3a_dev"]["per_frame"]]
    dev_samples_m3b = [item["frame_id"] for item in data["m3b_dev"]["per_frame"]]
    heldout_samples_m2a = [item["frame_id"] for item in data["m2a_heldout"]["per_frame"]]

    tag_sources: dict[str, list[dict]] = {}

    def add_source(tag: str, key: str, path: Path, field: str, frame_ids: list[str]) -> None:
        for frame_id in frame_ids:
            if frame_id not in all_frame_id_set:
                raise ValueError(f"{tag}: unknown frame_id {frame_id}")
        tag_sources.setdefault(tag, []).append(
            {
                "key": key,
                "source": relpath(path),
                "field": field,
                "count": len(frame_ids),
                "frame_ids": frame_ids,
            }
        )

    add_source("used_for_m1_masks", "m1_masks", paths["m1_masks"], "frames[].frame_id", map_samples(m1_masks_samples))
    add_source("used_for_m1_masks", "testset_masks", testset_path, "masks.per_sample keys", map_samples(sorted(testset["masks"]["per_sample"].keys())))
    add_source("used_for_m1_temporal", "m1_temporal", paths["m1_temporal"], "frames[].frame_id", map_samples(m1_temporal_samples))
    add_source("used_for_m1_registration", "m1_registration", paths["m1_registration"], "frames[].frame_id", map_samples(m1_registration_samples))
    add_source("used_for_state_track", "state_track", paths["m3_state_track"], "frames[].frame_id", map_samples(state_track_samples))
    add_source("used_for_state_track", "m3_state_track_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m3_dynamic_subject.py", "build_state_track(): loops k=1..30 over f_001..f_030 masks", map_samples(state_track_samples))
    add_source("used_for_static_texture", "m2a_summary", paths["m2a_summary"], "config.texture_stats.build_frames", map_samples(build_samples_summary))
    add_source("used_for_static_texture", "m2a_dev_results", paths["m2a_dev"], "config.texture_stats.build_frames", map_samples(build_samples_dev))
    add_source("used_for_static_texture", "m2a_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m2_static_scene.py", "main(): build_reference_frames -> build_canonical_background(build_frames)", map_samples(build_samples_summary))
    add_source("used_for_build_sprites", "m3_dynamic_manifest", paths["m3_dynamic_manifest"], "sprites[].frame_id", map_samples(sprite_samples))
    add_source("used_for_build_sprites", "m3_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m3_dynamic_subject.py", "extract_build_sprites(build_frames) from build_reference_frames", map_samples(sprite_samples))
    add_source("used_for_texture_audit", "m3_texture_audit", paths["m3_texture_audit"], "build_sprites.entries[].frame_id", map_samples(texture_audit_samples))
    add_source("used_for_texture_audit", "m2b_texture_audit", paths["m2b_texture_audit"], "real_reference = M2-A canonical static texture built from 11 build frames", map_samples(build_samples_summary))
    add_source("used_for_rig_texture", "m3b_rig", paths["m3b_rig"], "base_views.*.source_frame", map_samples(rig_source_samples))
    add_source("used_for_rig_texture", "m3b_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m3b_rig_animation.py", "BASE_VIEWS: front_sitting=f_001, side_standing=f_016", map_samples(rig_source_samples))
    add_source("used_for_shadow_texture", "m3b_shadow", paths["m3b_shadow"], "sprites[].frame_id", map_samples(shadow_samples))
    add_source("used_for_shadow_texture", "m3b_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m3b_rig_animation.py", "extract_shadow_sprites(build_frames) from build_reference_frames", map_samples(shadow_samples))
    add_source("used_for_runtime_flipbook", "runtime_scene", paths["runtime_scene"], "dynamic.cat.states.*.base_view -> character_rig.base_views.*.source_frame; dynamic.cat.source_cat_frame", map_samples(runtime_source_samples))
    add_source("used_for_runtime_flipbook", "m4_script", PROJECT_ROOT / "kynorbit-lab" / "scripts" / "g001_m4_runtime_assets.py", "build_cat_assets(): rig base views + f_016 hand/shadow", map_samples(runtime_source_samples))
    add_source("used_for_eval_dev", "m1_pilot", paths["m1_pilot"], "dev_frames[]", map_samples(dev_samples_pilot))
    add_source("used_for_eval_dev", "m2a_dev_results", paths["m2a_dev"], "per_frame[].frame_id", map_samples(dev_samples_m2a))
    add_source("used_for_eval_dev", "m2b_dev_results", paths["m2b_dev"], "per_frame[].frame_id", map_samples(dev_samples_m2b))
    add_source("used_for_eval_dev", "m3a_dev_results", paths["m3a_dev"], "per_frame[].frame_id", map_samples(dev_samples_m3a))
    add_source("used_for_eval_dev", "m3b_dev_results", paths["m3b_dev"], "per_frame[].frame_id", map_samples(dev_samples_m3b))
    add_source("used_for_eval_heldout_consumed", "m2a_heldout_results", paths["m2a_heldout"], "per_frame[].frame_id", map_samples(heldout_samples_m2a))
    add_source("used_for_eval_heldout_consumed", "m2a_summary", paths["m2a_summary"], "held_out_evaluation.single_evaluation_consumed", map_samples(heldout_samples_m2a))

    tag_sets: dict[str, set[str]] = {}
    for tag, sources in tag_sources.items():
        ids: set[str] = set()
        for src in sources:
            ids.update(src["frame_ids"])
        tag_sets[tag] = ids

    # Tag-to-source-key lookup for per-frame evidence keys.
    tag_evidence_keys: dict[str, list[str]] = {
        tag: sorted({src["key"] for src in sources}) for tag, sources in tag_sources.items()
    }

    # ---- frame table ------------------------------------------------------
    sampled_indices0 = sorted(testset["candidate_pool"]["masked_sample_indices0"])
    sampled_frame_ids = {index_to_frame_id(index0) for index0 in sampled_indices0}
    if len(sampled_indices0) != 30:
        raise ValueError("expected 30 masked sample indices")
    if sampled_frame_ids != {item["frame_id"] for item in testset["splits"]["build_reference_frames"]["items"] + testset["splits"]["development_frames"]["items"] + testset["splits"]["held_out_validation_frames"]["items"] + testset["splits"]["known_mask_limitation_frames"]["items"]}:
        raise ValueError("masked sample indices do not match the 30 split items")

    used_frame_ids: list[str] = []
    for frame_id in all_frame_ids:
        tags = tags_for_frame(frame_id, tag_sets)
        if tags != ["never_used"]:
            used_frame_ids.append(frame_id)
    used_indices = sorted(frame_id_to_index(frame_id) for frame_id in used_frame_ids)
    if len(used_indices) != 30:
        raise ValueError(f"expected 30 used frames, got {len(used_indices)}")
    if set(used_frame_ids) != sampled_frame_ids:
        raise ValueError("used frames differ from the 30 sampled frames; audit assumptions must be revisited")

    frame_table: list[dict] = []
    never_used_frame_ids: list[str] = []
    for item in sorted(frames, key=lambda f: f["frame_index0"]):
        frame_id = item["frame_id"]
        index0 = item["frame_index0"]
        tags = tags_for_frame(frame_id, tag_sets)
        if tags == ["never_used"]:
            never_used_frame_ids.append(frame_id)
        distance, nearest_index = nearest_used(index0, used_indices)
        evidence_keys = sorted({key for tag in tags for key in tag_evidence_keys.get(tag, [])})
        sample_id = next((sid for sid, fid in sample_to_frame.items() if fid == frame_id), None)
        frame_table.append(
            {
                "frame_id": frame_id,
                "frame_index0": index0,
                "timestamp_s": item["timestamp_s"],
                "split": SPLIT_BY_STATUS[item["status"]],
                "testset_status": item["status"],
                "sample_id": sample_id,
                "sampled_2fps": frame_id in sampled_frame_ids,
                "has_m1_mask": frame_id in sampled_frame_ids,
                "usage_tags": tags,
                "evidence_keys": evidence_keys,
                "nearest_used_distance_frames": distance,
                "nearest_used_frame_id": index_to_frame_id(nearest_index) if nearest_index is not None else None,
            }
        )

    split_counts = {split: sum(1 for f in frame_table if f["split"] == split) for split in ("build", "dev", "held_out", "mask_limited", "guard_band_excluded", "unsampled")}
    usage_tag_counts = {tag: len(ids) for tag, ids in sorted(tag_sets.items())}
    usage_tag_counts["never_used"] = len(never_used_frame_ids)

    # ---- split time intervals --------------------------------------------
    def split_block(split: str) -> dict:
        entries = [f for f in frame_table if f["split"] == split]
        indices = [f["frame_index0"] for f in entries]
        runs = [interval_record(run) for run in contiguous_runs(indices)]
        return {
            "count": len(entries),
            "frame_ids": [f["frame_id"] for f in entries],
            "sample_ids": [f["sample_id"] for f in entries],
            "frame_index0": indices,
            "timestamp_range_s": [min((f["timestamp_s"] for f in entries), default=None), max((f["timestamp_s"] for f in entries), default=None)],
            "contiguous_intervals": runs,
            "total_duration_s": round(len(entries) * FRAME_INTERVAL_S, 6),
        }

    split_time_intervals = {
        "build": split_block("build"),
        "dev": split_block("dev"),
        "held_out": split_block("held_out"),
        "mask_limited": split_block("mask_limited"),
    }

    # ---- nearest-used distance distribution and guard bands --------------
    distance_histogram: dict[str, int] = {}
    for entry in frame_table:
        key = str(entry["nearest_used_distance_frames"])
        distance_histogram[key] = distance_histogram.get(key, 0) + 1
    distances = [entry["nearest_used_distance_frames"] for entry in frame_table]
    max_distance = max(distances)
    max_distance_frame_ids = [entry["frame_id"] for entry in frame_table if entry["nearest_used_distance_frames"] == max_distance]

    bands: list[dict] = []
    band_by_frames: dict[int, dict] = {}
    for guard in GUARD_BAND_FRAMES:
        base = guard_band_analysis(len(frames), used_indices, guard)
        candidate_frame_ids = [index_to_frame_id(i) for i in base["candidate_indices0"]]
        intervals = [interval_record(run) for run in base["contiguous_runs"]]
        longest = max(intervals, key=lambda iv: (iv["length_frames"], -iv["start_index0"]), default=None)
        band = {
            "label": f"+/-{guard} frames (+/-{guard * FRAME_INTERVAL_S:.2f} s)",
            "guard_band_frames": guard,
            "guard_band_seconds": round(guard * FRAME_INTERVAL_S, 6),
            "candidate_count": base["candidate_count"],
            "candidate_frame_ids": candidate_frame_ids,
            "candidate_indices0": base["candidate_indices0"],
            "candidate_timestamps_s": [round(i * FRAME_INTERVAL_S, 6) for i in base["candidate_indices0"]],
            "contiguous_intervals": intervals,
            "longest_contiguous_interval": longest,
            "max_contiguous_frames": base["max_contiguous_frames"],
            "max_contiguous_duration_s": base["max_contiguous_duration_s"],
            "meets_min_frames_8": base["meets_min_frames_8"],
            "meets_min_duration_3s": base["meets_min_duration_3s"],
            "usable_held_out_set_formable": base["usable_held_out_set_formable"],
        }
        bands.append(band)
        band_by_frames[guard] = band

    never_used_indices = [frame_id_to_index(frame_id) for frame_id in never_used_frame_ids]
    never_runs = [interval_record(run) for run in contiguous_runs(never_used_indices)]
    longest_never_frames = max((run["length_frames"] for run in never_runs), default=0)
    longest_never_runs = [run for run in never_runs if run["length_frames"] == longest_never_frames]
    unfiltered_never_used = {
        "count": len(never_used_frame_ids),
        "contiguous_run_count": len(never_runs),
        "longest_contiguous_frames": longest_never_frames,
        "longest_contiguous_duration_s": round(longest_never_frames * FRAME_INTERVAL_S, 6),
        "longest_contiguous_run_count": len(longest_never_runs),
        "longest_contiguous_interval_example": longest_never_runs[0] if longest_never_runs else None,
        "note": "Never-used frames include guard_band_excluded and unsampled frames; every gap is adjacent to sampled frames used by M1 masks/temporal checks and the M3-A state track.",
    }

    usable_any_band = any(band["usable_held_out_set_formable"] for band in bands)
    guard_band_analysis_doc = {
        "used_set_definition": {
            "description": "Frames used for modeling, texturing, state track, tuning or evaluation in any prior G-001 artifact: build (11) + dev (8) + held-out consumed by M2-A (8) + mask-limited sampled (3) = 30 sampled 2fps frames. All 30 are used by M1 masks/temporal checks and the M3-A heuristic state track.",
            "frame_count": len(used_frame_ids),
            "frame_ids": used_frame_ids,
            "frame_index0": used_indices,
            "includes_state_track": True,
            "includes_held_out_consumed": True,
            "includes_mask_limited": True,
            "tags": sorted(tag_sets.keys()),
        },
        "frame_interval_s": round(FRAME_INTERVAL_S, 6),
        "nearest_used_distance": {
            "max_distance_frames": max_distance,
            "max_distance_frame_ids": max_distance_frame_ids,
            "mean_distance_frames": round(sum(distances) / len(distances), 6),
            "histogram_frames": dict(sorted(distance_histogram.items(), key=lambda kv: int(kv[0]))),
        },
        "bands": bands,
        "minimum_held_out_requirements": {
            "min_frames": MIN_HELD_OUT_FRAMES,
            "min_duration_s": MIN_HELD_OUT_DURATION_S,
            "rule": "candidate frames must be never used in any prior artifact and farther than the guard band from every used frame; a usable held-out set requires a contiguous candidate interval meeting both >=8 frames and >=3.0 s",
        },
        "unfiltered_never_used": unfiltered_never_used,
        "usable_held_out_set_formable": usable_any_band,
        "verdict": "NO: no guard band (+/-6, +/-12, +/-24 frames) yields a contiguous never-used candidate interval of >=8 frames / >=3 s. +/-6 has only frame_361 (1 frame, 0.0417 s, no M1 mask); +/-12 and +/-24 have 0 candidates.",
    }

    # ---- mask availability -------------------------------------------------
    masked_frame_ids = [index_to_frame_id(i) for i in sampled_indices0]
    candidate_frames_with_masks: dict[str, list[str]] = {}
    candidate_frames_without_masks: dict[str, list[str]] = {}
    for band in bands:
        key = str(band["guard_band_frames"])
        with_mask = [fid for fid in band["candidate_frame_ids"] if fid in sampled_frame_ids]
        without_mask = [fid for fid in band["candidate_frame_ids"] if fid not in sampled_frame_ids]
        candidate_frames_with_masks[key] = with_mask
        candidate_frames_without_masks[key] = without_mask
    any_candidate_without_mask = any(bool(v) for v in candidate_frames_without_masks.values())
    mask_availability = {
        "masked_sample_count": len(sampled_indices0),
        "masked_sample_indices0": sampled_indices0,
        "masked_frame_ids": masked_frame_ids,
        "masked_frame_count_in_never_used": len(set(masked_frame_ids) & set(never_used_frame_ids)),
        "candidate_frames_with_masks": candidate_frames_with_masks,
        "candidate_frames_without_masks": candidate_frames_without_masks,
        "new_mask_extraction_required": bool(any_candidate_without_mask or not usable_any_band),
        "mask_pipeline": {
            "source": relpath(paths["m1_masks"]),
            "field": "models / method",
            "models": data["m1_masks"]["models"],
            "note": "M1 masks exist only for the 30 sampled 2fps frames; new frames require the SAM/SegFormer pipeline on GPU plus manual mask review, then a new mask version/hash and split revision.",
        },
        "masks_frozen_with_split": bool(testset["leakage_policy"]["masks_and_preprocessing_frozen_with_split"]),
        "mask_limitations": testset["masks"]["limitations"],
        "sam_or_gpu_run_in_this_task": False,
        "dependency": "Only the 30 sampled 2fps frames have frozen M1 masks (artifacts/m1/masks/f_001..f_030*.png; f_021 improved in masks_v8). Candidate frames are unsampled and have no masks; extracting new masks needs the M1 SAM/SegFormer GPU pipeline (facebook/sam-vit-base + nvidia/segformer-b4-finetuned-ade-512-512) and review. Not run in M3-T0 (CPU only, no SAM/GPU).",
    }

    # ---- leakage risk ------------------------------------------------------
    held_out_ids = [item["frame_id"] for item in testset["splits"]["held_out_validation_frames"]["items"]]
    leakage_risk = {
        "old_held_out_frame_ids": held_out_ids,
        "old_held_out_consumed": bool(testset["m2_evaluations"]["m2a_static_background_layer"]["held_out"]["single_evaluation_consumed"]),
        "old_held_out_consumed_by": "M2-A static background layer, single held-out evaluation on 2026-12-18 (artifacts/m2/m2a_heldout_results.json; m2a_scene_summary.json held_out_evaluation.single_evaluation_consumed=true)",
        "reason_reuse_invalid": "The 8 held-out frames were evaluated once by M2-A and are also part of the 30-frame M1 mask/temporal set and M3-A heuristic state track; reusing them as a new validation set would be non-independent and a second evaluation of an already-consumed split.",
        "all_sampled_frames_used": True,
        "state_track_uses_all_30_samples": True,
        "unsampled_frames_adjacent_to_used": True,
        "max_nearest_used_distance_frames": max_distance,
        "temporal_independence_summary": "Every unused frame is at most 7 frames from a used sampled frame (nearest-used distance 1..6 inside the 12-frame sampling grid; frame_361 is 7 frames from frame_354). Under guard bands +/-6/12/24 frames, candidate counts are 1/0/0 and the longest candidate interval is 1 frame (0.0417 s); no temporally independent >=8-frame / >=3 s held-out set can be formed from this video.",
    }

    # ---- recommendation for DEC-023 ---------------------------------------
    recommendation = {
        "decision_id": "DEC-023",
        "status": "PENDING_USER_DECISION",
        "recommended_option": "B",
        "options": {
            "A": {
                "label": "Use unused frames in gap intervals of the same video with new masks",
                "viable_for_independent_held_out": False,
                "candidate_ranges": {str(band["guard_band_frames"]): band["candidate_frame_ids"] for band in bands},
                "longest_candidate_interval_frames": max(band["max_contiguous_frames"] for band in bands),
                "caveats": [
                    "No contiguous candidate interval outside +/-6/12/24 frames meets >=8 frames / >=3 s: +/-6 has only frame_361 (1 frame), +/-12 and +/-24 have none.",
                    "Even without a guard band, the longest never-used run is 11 frames (0.458 s) and every gap is bracketed by sampled frames used for M1 masks/temporal checks and the M3-A state track.",
                    "Same video, fixed camera, same lighting/appearance/action distribution; adjacent-frame appearance is highly correlated, so independence is weak at best.",
                    "Candidate frames have no M1 masks; new masks require SAM/SegFormer GPU extraction and review, and masks are frozen with the split.",
                    "Any such split would need a new run id, a new RENDER-FIDELITY-TESTSET.json revision, and pre-registered thresholds before evaluation; existing frozen thresholds must not be lowered.",
                ],
            },
            "B": {
                "label": "New video / independent sequence with rights review",
                "viable_for_independent_held_out": True,
                "requirements": [
                    "M3-T0-C: rights review and registration in DATASET-REGISTRY / LICENSE-GATES before any final acceptance use.",
                    "Provide a new video or independent sequence (not frames from scene_2082695772019712.mp4).",
                    "Extract frames, masks and reference images for the new sequence; record SHA-256s and mask provenance.",
                    "M3-T0-D: freeze the new build/dev/held-out split, masks, evaluation rules and thresholds (pre-registered before any evaluation; no lowering of existing frozen thresholds).",
                    "Update RENDER-FIDELITY-TESTSET.json in a new revision with a new run id; evaluate held-out once after config freeze.",
                ],
                "fallback_if_no_new_video": "If no new video/sequence can be provided, accept Dev-only reporting for M3-C/M3-D and label it as Dev-only; do not claim final quality acceptance.",
            },
        },
        "preregistration_requirements": [
            "Freeze new split frame IDs/timestamps, masks and hashes before any evaluation.",
            "Pre-register evaluation regions, metrics and thresholds for the new set before evaluating; do not lower any frozen threshold.",
            "Use a new run id and record input SHA-256s and commit.",
            "Evaluate held-out once after configuration freeze.",
        ],
        "constraints": [
            "M3-C/M3-D may report Dev results only until DEC-023 is decided and a new independent validation split is frozen.",
            "TR-007 stays PARTIAL.",
            "No frozen thresholds or acceptance statuses are changed by M3-T0.",
            "RENDER-FIDELITY-TESTSET.json is not edited and no new split is frozen by M3-T0.",
        ],
    }

    audit = {
        "schema_version": 1,
        "kind": "g001_m3_t0_frame_usage_audit",
        "project_id": "KYN-LAB",
        "experiment_id": "G-001",
        "task_ids": ["TR-007", "M3-T0", "M3-T0-A", "M3-T0-B"],
        "generated_by": {
            "script": "kynorbit-lab/scripts/g001_m3_t0_split_audit.py",
            "tool_code_commit": TOOL_CODE_COMMIT,
            "command": "python kynorbit-lab/scripts/g001_m3_t0_split_audit.py",
        },
        "stage": "M3-T0",
        "status": "AUDIT_COMPLETE_SPLIT_NOT_FROZEN",
        "frozen_test_set_modified": False,
        "new_split_frozen": False,
        "thresholds_changed": False,
        "source_video": {
            "path": testset["source_assets"]["video"]["path"],
            "sha256": testset["source_assets"]["video"]["sha256"],
            "frame_count": testset["source_assets"]["video"]["frame_count"],
            "fps": testset["source_assets"]["video"]["fps"],
            "frame_id_convention": testset["source_assets"]["video"]["frame_id_convention"],
        },
        "inputs": dict(sorted(rec.records.items())),
        "usage_tag_sources": tag_sources,
        "frame_table": frame_table,
        "summary": {
            "total_frames": len(frame_table),
            "sampled_frames": len(sampled_frame_ids),
            "used_frames": len(used_frame_ids),
            "never_used_frames": len(never_used_frame_ids),
            "split_counts": split_counts,
            "usage_tag_counts": usage_tag_counts,
            "used_frame_ids": used_frame_ids,
            "used_frame_indices0": used_indices,
            "used_time_range_s": [min(by_frame_id[fid]["timestamp_s"] for fid in used_frame_ids), max(by_frame_id[fid]["timestamp_s"] for fid in used_frame_ids)],
            "held_out_consumed_frame_ids": held_out_ids,
            "guard_band_excluded_count": split_counts["guard_band_excluded"],
            "unsampled_count": split_counts["unsampled"],
        },
        "split_time_intervals": split_time_intervals,
        "guard_band_analysis": guard_band_analysis_doc,
        "mask_availability": mask_availability,
        "leakage_risk": leakage_risk,
        "recommendation": recommendation,
        "not_done": [
            "No new split frozen; RENDER-FIDELITY-TESTSET.json not edited.",
            "No new frame masks extracted; SAM/GPU not run.",
            "No thresholds or acceptance statuses changed.",
            "No GPU jobs and no new data downloads in M3-T0.",
        ],
    }
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    audit = build_audit()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary = audit["summary"]
    bands = {band["guard_band_frames"]: band for band in audit["guard_band_analysis"]["bands"]}
    print(
        json.dumps(
            {
                "output": relpath_or_str(args.output),
                "total_frames": summary["total_frames"],
                "used_frames": summary["used_frames"],
                "never_used_frames": summary["never_used_frames"],
                "split_counts": summary["split_counts"],
                "guard_band_candidates": {str(g): bands[g]["candidate_count"] for g in sorted(bands)},
                "usable_held_out_set_formable": audit["guard_band_analysis"]["usable_held_out_set_formable"],
                "recommended_option": audit["recommendation"]["recommended_option"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
