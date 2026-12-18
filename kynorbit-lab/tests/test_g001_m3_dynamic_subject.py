"""TR-007 / G-001 M3-A tests: dynamic subject assets, heuristic state track and dev dynamic baseline.

Pure stdlib checks over the committed artifacts (no numpy / cv2 / torch needed in CI).
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
M3_DIR = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts" / "m3"
M2A_DEV = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts" / "m2" / "m2a_dev_results.json"

BUILD_FRAMES = ["f_001", "f_003", "f_005", "f_007", "f_009", "f_011", "f_012", "f_015", "f_016", "f_027", "f_030"]
DEV_FRAMES = ["f_002", "f_006", "f_010", "f_014", "f_018", "f_022", "f_024", "f_028"]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class CatCharacterAssetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.character = load_json(M3_DIR / "cat_character" / "cat_character.json")

    def test_three_turnaround_views_with_sprites(self) -> None:
        self.assertEqual("g001_m3a_cat_character_asset", self.character["kind"])
        self.assertEqual("cat_orange_white_kitten", self.character["character_id"])
        views = self.character["views"]
        self.assertEqual(["front_sitting", "side_left_standing", "back_standing"], [v["view_id"] for v in views])
        for view in views:
            sprite = M3_DIR / "cat_character" / view["sprite_uri"].split("/")[-1]
            self.assertTrue(sprite.is_file(), view["sprite_uri"])
            self.assertGreater(sprite.stat().st_size, 0)
            self.assertGreater(view["mask_pixels"], 50000)
            self.assertGreater(view["prompt"]["sam_iou_score"], 0.9)
            self.assertGreater(view["ground_line_y_in_sprite_px"], 0)
            self.assertIn("inferred", view["provenance"])

    def test_representation_and_limitations_are_honest(self) -> None:
        self.assertIn("not a 3D rigged mesh", self.character["representation"])
        self.assertIn("2D cut-out", " ".join(self.character["limitations"]))
        self.assertGreaterEqual(len(self.character["unobserved_or_inferred"]), 3)
        self.assertEqual("apache-2.0", self.character["segmentation_model"]["license"])


class BuildSpriteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = load_json(M3_DIR / "dynamic" / "dynamic_manifest.json")

    def test_sprites_only_from_build_frames(self) -> None:
        self.assertEqual("build_reference_frames only (11 frames)", self.manifest["source_split"])
        self.assertFalse(self.manifest["uses_dev_or_held_out_pixels"])
        self.assertEqual(17, self.manifest["sprite_count"])
        self.assertEqual(11, self.manifest["cat_sprites"])
        self.assertEqual(6, self.manifest["hand_sprites"])
        frames = {entry["frame_id"] for entry in self.manifest["sprites"]}
        self.assertTrue(frames.issubset(set(BUILD_FRAMES)))
        self.assertEqual(["f_007", "f_009", "f_011", "f_012", "f_015", "f_016"], self.manifest["frames_with_hand"])

    def test_every_sprite_file_exists_with_provenance(self) -> None:
        for entry in self.manifest["sprites"]:
            path = M3_DIR / entry["sprite_uri"]
            self.assertTrue(path.is_file(), entry["sprite_uri"])
            self.assertGreater(path.stat().st_size, 0)
            x0, y0, x1, y1 = entry["crop_bbox_xyxy_in_frame"]
            self.assertTrue(0 <= x0 < x1 <= 1280, entry["sprite_uri"])
            self.assertTrue(0 <= y0 < y1 <= 720, entry["sprite_uri"])
            self.assertLessEqual(entry["mask_pixels_cleaned"], entry["mask_pixels_raw"])
            self.assertGreater(entry["mask_pixels_cleaned"], 0)
            self.assertIn("view-dependent", entry["provenance"])


class StateTrackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.track = load_json(M3_DIR / "dynamic" / "state_track.json")

    def test_thirty_sampled_frames_with_monotonic_timestamps(self) -> None:
        frames = self.track["frames"]
        self.assertEqual(30, len(frames))
        self.assertEqual([f"f_{k:03d}" for k in range(1, 31)], [f["frame_id"] for f in frames])
        timestamps = [f["timestamp_s"] for f in frames]
        self.assertEqual(sorted(timestamps), timestamps)
        self.assertAlmostEqual(0.2083, timestamps[0], places=3)
        self.assertAlmostEqual(14.7083, timestamps[-1], places=3)
        for feat in frames:
            self.assertIn(feat["state"], {"idle", "walk", "pet", "roll"})
            self.assertTrue(feat["state_rule"])

    def test_intervals_cover_all_frames_and_status_is_heuristic(self) -> None:
        self.assertEqual("HEURISTIC_MASK_FEATURE_LABELS_NOT_GROUND_TRUTH", self.track["status"])
        self.assertEqual(30, sum(interval["sample_count"] for interval in self.track["intervals"]))
        self.assertEqual(sum(self.track["state_counts"].values()), 30)
        self.assertEqual({"idle": 9, "pet": 14, "roll": 3, "walk": 4}, self.track["state_counts"])
        self.assertGreaterEqual(len(self.track["caveats"]), 2)
        # the pet state requires a hand mask adjacent to the cat
        for feat in self.track["frames"]:
            if feat["state"] == "pet":
                self.assertTrue(feat["hand_present"])
                self.assertLessEqual(feat["hand_cat_gap_px"], 40.0)


class DynamicBaselineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.results = load_json(M3_DIR / "dynamic_baseline" / "m3a_dev_results.json")
        self.summary = load_json(M3_DIR / "m3a_scene_summary.json")
        self.m2a_dev = load_json(M2A_DEV)

    def test_dev_split_scored_and_held_out_not_evaluated(self) -> None:
        self.assertEqual("development_frames", self.results["split"])
        self.assertEqual(8, len(self.results["per_frame"]))
        self.assertEqual(DEV_FRAMES, [item["frame_id"] for item in self.results["per_frame"]])
        self.assertIn("NOT evaluated", self.results["held_out"])
        self.assertIn("NOT evaluated", self.summary["held_out"])
        self.assertFalse(self.results["config"]["uses_dev_or_held_out_pixels_for_assets"])
        for item in self.results["per_frame"]:
            self.assertIn(item["donor_build_frame"], BUILD_FRAMES)

    def test_two_variants_and_primary_silhouette_clipped(self) -> None:
        variants = self.results["variants"]
        self.assertEqual({"bbox_paste", "silhouette_clipped_paste"}, set(variants))
        self.assertEqual("silhouette_clipped_paste", self.results["primary_variant"])
        primary = variants["silhouette_clipped_paste"]["summary"]
        self.assertEqual(self.results["summary"], primary)
        # the silhouette-clipped primary keeps the M2-A static background PSNR unchanged
        self.assertAlmostEqual(self.m2a_dev["summary"]["static_background"]["psnr_db_mean"], primary["static_background"]["psnr_db_mean"], places=9)
        # the conservative bbox paste lowers the static metrics (donor silhouette spills outside the dev mask)
        self.assertLess(variants["bbox_paste"]["summary"]["static_background"]["psnr_db_mean"], primary["static_background"]["psnr_db_mean"])

    def test_dynamic_baseline_beats_background_only_on_psnr_and_lpips(self) -> None:
        primary_dyn = self.results["summary"]["dynamic_subject"]
        m2a_dyn = self.m2a_dev["summary"]["dynamic_subject"]
        self.assertGreater(primary_dyn["psnr_db_mean"], m2a_dyn["psnr_db_mean"])
        self.assertLess(primary_dyn["lpips_mean"], m2a_dyn["lpips_mean"])
        # SSIM is slightly below the background-only value (pose mismatch); documented as a limitation
        self.assertLess(primary_dyn["ssim_mean"], m2a_dyn["ssim_mean"])
        self.assertIn("pose", " ".join(self.results["limitations"]).lower())

    def test_dynamic_thresholds_frozen_and_baseline_passes(self) -> None:
        # DEC-019 resolved 2026-12-18: dynamic thresholds frozen from the M3-A dev baseline
        frozen = self.results["thresholds_frozen"]
        self.assertEqual(13.0, frozen["psnr_db"]["dynamic_subject"])
        self.assertEqual(0.399, frozen["ssim"]["dynamic_subject"])
        self.assertEqual(0.305, frozen["lpips"]["dynamic_subject"])
        proposal = self.results["proposed_dynamic_thresholds"]
        self.assertEqual("FROZEN_2026_12_18_USER_ACCEPTED", proposal["status"])
        self.assertEqual("silhouette_clipped_paste", proposal["basis_variant"])
        self.assertEqual({"psnr_db_min": 13.0, "ssim_min": 0.399, "lpips_max": 0.305}, proposal["dynamic_subject"])
        self.assertEqual({"decided_at": "2026-12-18", "decision": "FROZEN"}, proposal["threshold_decision"])
        self.assertEqual(proposal["dynamic_subject"], self.summary["dev_dynamic_baseline"]["proposed_dynamic_thresholds"]["dynamic_subject"])
        self.assertTrue(self.results["dynamic_thresholds_frozen"])
        self.assertEqual({"psnr_db_min": 13.0, "ssim_min": 0.399, "lpips_max": 0.305}, self.results["dynamic_thresholds_frozen_values"])
        self.assertTrue(self.results["dynamic_thresholds_passed"])
        self.assertTrue(all(v["passed"] for v in self.results["dynamic_threshold_check"].values()))
        self.assertTrue(self.summary["dev_dynamic_baseline"]["dynamic_thresholds_passed"])

    def test_summary_links_and_scope(self) -> None:
        self.assertEqual("g001-m3a-dynamic-subject-v1", self.summary["config_id"])
        self.assertEqual(["front_sitting", "side_left_standing", "back_standing"], self.summary["cat_character"]["views"])
        self.assertEqual(17, self.summary["build_sprites"]["sprite_count"])
        self.assertEqual(30, sum(self.summary["state_track"]["state_counts"].values()))
        joined = " ".join(self.summary["not_done"]).lower()
        self.assertIn("m3-b", joined)
        self.assertIn("m4", joined)
        self.assertIn("m5", joined)


if __name__ == "__main__":
    unittest.main()
