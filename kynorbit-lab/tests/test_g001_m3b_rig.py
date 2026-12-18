"""TR-007 / G-001 M3-B tests: 2D skeletal cut-out rig, animation state machine, cast shadow sprites
and the dev rig-render evaluation (frozen protocol).

Pure stdlib checks over the committed artifacts.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
M3B = ARTIFACTS / "m3b"
BUILD_FRAMES = ["f_001", "f_003", "f_005", "f_007", "f_009", "f_011", "f_012", "f_015", "f_016", "f_027", "f_030"]
DEV_FRAMES = ["f_002", "f_006", "f_010", "f_014", "f_018", "f_022", "f_024", "f_028"]
STATES = {"idle", "walk", "pet", "roll"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class CharacterRigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rig = load_json(M3B / "rig" / "character_rig.json")

    def test_base_views_are_real_build_frame_pixels(self) -> None:
        self.assertEqual("g001_m3b_character_rig", self.rig["kind"])
        self.assertIn("2D skeletal cut-out rig", self.rig["representation"])
        views = self.rig["base_views"]
        self.assertEqual({"front_sitting", "side_standing"}, set(views))
        self.assertEqual("f_001", views["front_sitting"]["source_frame"])
        self.assertEqual("f_016", views["side_standing"]["source_frame"])
        for name, view in views.items():
            self.assertEqual("real_video_pixels_build_frame", view["texture_provenance"], name)
            self.assertIn(view["source_frame"], BUILD_FRAMES, name)
            self.assertTrue((ARTIFACTS / view["sprite_uri"]).is_file(), view["sprite_uri"])

    def test_sheet_fallback_views_are_marked_reference_sheet_derived(self) -> None:
        fallback = self.rig["sheet_fallback_views_not_used_by_clips"]
        self.assertGreaterEqual(len(fallback), 2)
        for view in fallback.values():
            self.assertEqual("reference_sheet_derived", view["texture_provenance"])

    def test_skeleton_hierarchy_bones_and_skinning_weights(self) -> None:
        for name, view in self.rig["base_views"].items():
            order = view["skeleton"]["joint_order"]
            joints = {j["name"]: j for j in view["skeleton"]["joints"]}
            self.assertEqual(len(order), len(joints), name)
            for joint_name in order:
                parent = joints[joint_name]["parent"]
                if parent is not None:
                    self.assertIn(parent, joints, f"{name}:{joint_name}")
                    self.assertLess(order.index(parent), order.index(joint_name), f"{name}:{joint_name}")
            self.assertEqual(len(order), len(view["skeleton"]["bones"]), name)
            mesh = view["mesh"]
            nx, ny = mesh["grid_cells"]
            self.assertEqual((nx + 1) * (ny + 1), len(mesh["vertices_px"]), name)
            self.assertEqual(2 * nx * ny, len(mesh["triangles"]), name)
            nv = len(mesh["vertices_px"])
            for tri in mesh["triangles"]:
                self.assertEqual(3, len(tri))
                self.assertTrue(all(0 <= i < nv for i in tri))
            weights = mesh["skinning"]["weights"]
            self.assertEqual(nv, len(weights), name)
            self.assertEqual(order, mesh["skinning"]["joint_order"], name)
            for row in weights:
                self.assertEqual(len(order), len(row))
                self.assertAlmostEqual(1.0, sum(row), places=2)
                self.assertLessEqual(sum(1 for w in row if w > 0), 2)

    def test_unobserved_parts_are_listed(self) -> None:
        joined = " ".join(self.rig["unobserved_or_inferred"]).lower()
        self.assertIn("inferred_pose", joined)
        self.assertIn("reference_sheet_derived", joined)


class AnimationStateMachineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clips = load_json(M3B / "rig" / "animation_clips.json")["clips"]
        self.machine = load_json(M3B / "rig" / "animation_state_machine.json")
        self.track = load_json(ARTIFACTS / "m3" / "dynamic" / "state_track.json")
        self.rig = load_json(M3B / "rig" / "character_rig.json")

    def test_four_triggerable_states_with_keyframed_loops(self) -> None:
        self.assertEqual(STATES, set(self.clips))
        for state, clip in self.clips.items():
            self.assertIn(clip["base_view"], self.rig["base_views"], state)
            times = [k["t"] for k in clip["keys"]]
            self.assertEqual(sorted(times), times, state)
            self.assertAlmostEqual(0.0, times[0], places=6)
            self.assertAlmostEqual(clip["duration_s"], times[-1], places=6)
            if clip["loop"]:
                self.assertEqual(clip["keys"][0]["angles"], clip["keys"][-1]["angles"], state)
                self.assertEqual(clip["keys"][0]["root_offset"], clip["keys"][-1]["root_offset"], state)
        # roll is a one-shot 80->10 deg roll-to-crouch clip with root_scale interpolation
        self.assertFalse(self.clips["roll"]["loop"])
        roll_keys = self.clips["roll"]["keys"]
        self.assertEqual(80.0, roll_keys[0]["angles"]["root"])
        self.assertEqual(10.0, roll_keys[-1]["angles"]["root"])
        self.assertEqual([1.0, 1.0], roll_keys[0]["root_scale"])
        self.assertEqual([1.32, 0.82], roll_keys[-1]["root_scale"])
        self.assertTrue(all("root_scale" in k for k in roll_keys))

    def test_state_machine_states_triggers_and_transitions(self) -> None:
        self.assertEqual(STATES, set(self.machine["states"]))
        self.assertEqual(STATES, set(self.machine["triggers"]))
        for state, transitions in self.machine["transitions"].items():
            self.assertIn(state, transitions)
            for target in transitions:
                self.assertIn(target, STATES)
        for state, info in self.machine["states"].items():
            self.assertEqual("real_video_pixels_build_frame", info["texture_provenance"], state)
            self.assertEqual(self.clips[state]["loop"], info["loop"], state)
        self.assertFalse(self.machine["states"]["roll"]["loop"])
        self.assertIn("inferred_pose", self.machine["states"]["roll"]["pose_status"])
        self.assertEqual("keyframed_pose_from_build_frame_sprite", self.machine["states"]["idle"]["pose_status"])

    def test_alignment_matches_reference_state_track(self) -> None:
        alignment = self.machine["alignment_to_reference_state_track"]
        self.assertEqual(len(self.track["intervals"]), len(alignment))
        for ref, aligned in zip(self.track["intervals"], alignment):
            self.assertEqual(ref["state"], aligned["state"])
            self.assertEqual(ref["start_sample"], aligned["reference_interval"]["start_sample"])
            self.assertEqual(ref["end_sample"], aligned["reference_interval"]["end_sample"])
            self.assertEqual(ref["start_timestamp_s"], aligned["reference_interval"]["start_timestamp_s"])
            self.assertEqual(ref["end_timestamp_s"], aligned["reference_interval"]["end_timestamp_s"])
            self.assertEqual(ref["sample_count"], len(aligned["samples"]))
            for sample in aligned["samples"]:
                self.assertEqual(aligned["state"], sample["state"])
                self.assertGreaterEqual(sample["clip_local_time_s"], 0.0)
                self.assertLess(sample["clip_local_time_s"], aligned["clip_duration_s"] + 1e-6)
        total = sum(len(a["samples"]) for a in alignment)
        self.assertEqual(30, total)


class CastShadowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = load_json(M3B / "rig" / "shadow" / "shadow_manifest.json")

    def test_shadow_sprites_from_build_frames_only(self) -> None:
        self.assertEqual("build_reference_frames only", self.manifest["source_split"])
        self.assertFalse(self.manifest["uses_dev_or_held_out_pixels"])
        self.assertEqual(11, self.manifest["sprites_count"])
        self.assertEqual(BUILD_FRAMES, [e["frame_id"] for e in self.manifest["sprites"]])
        for entry in self.manifest["sprites"]:
            path = M3B / entry["shadow_uri"]
            self.assertTrue(path.is_file(), entry["shadow_uri"])
            self.assertGreater(entry["shadow_pixels"], 0)
            self.assertLessEqual(entry["max_alpha"], 0.5001)
            self.assertLess(entry["mean_alpha"], 0.35)
            self.assertIn("observed", entry["provenance"])
            anchor = entry["anchor"]
            self.assertGreater(anchor["offset_shadow_center_y_over_cat_h"], 0.3)
            self.assertLess(anchor["offset_shadow_center_y_over_cat_h"], 0.6)
            self.assertGreater(anchor["shadow_h_over_cat_h"], 0.15)
            self.assertLess(anchor["shadow_h_over_cat_h"], 0.4)


class DevRigRenderEvalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.results = load_json(M3B / "dynamic_render" / "m3b_dev_results.json")
        self.summary = load_json(M3B / "m3b_scene_summary.json")

    def test_dev_only_and_held_out_not_evaluated(self) -> None:
        self.assertEqual("development_frames", self.results["split"])
        self.assertEqual(DEV_FRAMES, [f["frame_id"] for f in self.results["per_frame"]])
        self.assertIn("NOT evaluated", self.results["held_out"])
        self.assertIn("NOT evaluated", self.summary["held_out"])
        self.assertFalse(self.results["config"]["uses_dev_or_held_out_pixels_for_assets"])
        self.assertIn("contain", self.results["config"]["placement"])
        for frame in self.results["per_frame"]:
            self.assertIn(frame["state"], STATES)
            self.assertIn(frame["shadow_donor_frame"], BUILD_FRAMES)
            if frame["hand_donor_frame"] is not None:
                self.assertIn(frame["hand_donor_frame"], BUILD_FRAMES)
            self.assertTrue(frame["cat_placement"]["placed"])

    def test_threshold_check_uses_frozen_thresholds_and_reports_failures_honestly(self) -> None:
        frozen = self.results["thresholds_frozen"]
        self.assertEqual(23, frozen["psnr_db"]["full_frame"])
        self.assertEqual(30, frozen["psnr_db"]["static_background"])
        self.assertEqual(13.0, frozen["psnr_db"]["dynamic_subject"])
        self.assertEqual(0.399, frozen["ssim"]["dynamic_subject"])
        self.assertEqual(0.305, frozen["lpips"]["dynamic_subject"])
        check = self.results["threshold_check"]
        self.assertEqual(9, len(check))
        # full_frame passes all three frozen thresholds
        self.assertTrue(check["full_frame.psnr_db"]["passed"])
        self.assertTrue(check["full_frame.ssim"]["passed"])
        self.assertTrue(check["full_frame.lpips"]["passed"])
        # dynamic subject passes PSNR and LPIPS, fails SSIM (0.3930 < 0.399)
        self.assertTrue(check["dynamic_subject.psnr_db"]["passed"])
        self.assertFalse(check["dynamic_subject.ssim"]["passed"])
        self.assertTrue(check["dynamic_subject.lpips"]["passed"])
        # static background PSNR fails (29.49 < 30; rig silhouette spill + shadow in the static region)
        self.assertFalse(check["static_background.psnr_db"]["passed"])
        self.assertTrue(check["static_background.ssim"]["passed"])
        self.assertTrue(check["static_background.lpips"]["passed"])
        self.assertFalse(self.results["all_thresholds_passed"])
        failed = sorted(k for k, v in check.items() if not v["passed"])
        self.assertEqual(["dynamic_subject.ssim", "static_background.psnr_db"], failed)
        summary_eval = self.summary["dev_rig_render_eval"]
        self.assertFalse(summary_eval["all_thresholds_passed"])
        self.assertEqual(self.results["summary"], summary_eval["summary"])

    def test_summary_links_limitations_and_scope(self) -> None:
        self.assertEqual("g001-m3b-rig-animation-v1", self.summary["config_id"])
        self.assertEqual(11, self.summary["shadow"]["sprites_count"])
        self.assertEqual({"idle", "walk", "pet", "roll"}, set(self.summary["animation"]["states"]))
        self.assertEqual(6, len(self.summary["animation"]["alignment"]))
        self.assertEqual({"idle", "walk", "pet", "roll"}, {a["state"] for a in self.summary["animation"]["alignment"]})
        exp_root = ARTIFACTS.parent
        for rel in self.summary["previews"]:
            self.assertTrue((exp_root / rel).is_file(), rel)
        joined = " ".join(self.summary["limitations"]).lower()
        self.assertIn("2d cut-out rig", joined)
        self.assertIn("oracle placement", joined)
        self.assertIn("roll pose", joined)
        not_done = " ".join(self.summary["not_done"]).lower()
        self.assertIn("m4", not_done)
        self.assertIn("m5", not_done)


if __name__ == "__main__":
    unittest.main()
