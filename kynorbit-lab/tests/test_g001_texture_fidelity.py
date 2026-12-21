"""G-001 texture / pattern fidelity tests (ADR-0014).

Pure stdlib checks over the committed audit artifacts and decision records.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts"
M2B_AUDIT = ARTIFACTS / "m2" / "objects" / "texture_fidelity_audit.json"
M3A_AUDIT = ARTIFACTS / "m3" / "texture_fidelity_audit.json"
SCENE = ARTIFACTS / "m2" / "objects" / "scene_static.json"
TESTSET = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "RENDER-FIDELITY-TESTSET.json"
HUMAN = PROJECT_ROOT / "09-dashboard" / "HUMAN-ACCEPTANCE.json"
ADR = PROJECT_ROOT / "07-decisions" / "ADR" / "ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE.md"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class AdrTests(unittest.TestCase):
    def test_adr_0014_exists_and_is_accepted(self) -> None:
        text = ADR.read_text(encoding="utf-8")
        self.assertIn("ADR-0014", text)
        self.assertIn("ACCEPTED", text)
        self.assertIn("纹路", text)
        self.assertIn("真实参考", text)
        self.assertIn("texture_fidelity_audit", text)

    def test_texture_requirement_recorded_in_human_acceptance(self) -> None:
        human = load_json(HUMAN)
        item = next(x for x in human["items"] if x["item_id"] == "G-001-TEXTURE-REALISM")
        self.assertEqual("HARD_REQUIREMENT", item["status"])
        self.assertIn("real reference", item["decision"]["note"])
        follow = human["follow_up_decisions_2026_12_18"]
        self.assertEqual({"DEC-018", "DEC-019", "DEC-020"}, {d["decision_id"] for d in follow["decisions"]})


class M2BTextureAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audit = load_json(M2B_AUDIT)
        self.scene = load_json(SCENE)

    def test_all_observed_static_object_textures_are_real_build_frame_pixels(self) -> None:
        self.assertEqual("g001_m2b_texture_fidelity_audit", self.audit["kind"])
        self.assertEqual("ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE", self.audit["adr"])
        self.assertEqual(10, self.audit["objects_total"])
        self.assertEqual(10, self.audit["objects_exact_on_observed_mask"])
        self.assertTrue(self.audit["all_observed_textures_exact"])
        self.assertEqual(0, self.audit["max_abs_diff_overall"])
        for entry in self.audit["entries"]:
            self.assertTrue(entry["vs_canonical_build_frame_texture"]["exact_pixel_equal_on_observed_mask"], entry["object_id"])
            self.assertEqual(0, entry["vs_canonical_build_frame_texture"]["max_abs_diff"], entry["object_id"])
            self.assertTrue(entry["real_reference_pixels"], entry["object_id"])
            self.assertIn("inferred", entry["inferred_regions"])

    def test_audit_pixels_match_scene_manifest(self) -> None:
        scene_pixels = {obj["object_id"]: obj["provenance"]["mask_pixels"] for obj in self.scene["objects"]}
        audit_pixels = {entry["object_id"]: entry["observed_pixels"] for entry in self.audit["entries"]}
        self.assertEqual(scene_pixels, audit_pixels)
        self.assertEqual(1280 * 720, sum(audit_pixels.values()))


class M3ATextureAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audit = load_json(M3A_AUDIT)

    def test_build_frame_sprites_are_real_video_pixels(self) -> None:
        sprites = self.audit["build_sprites"]
        self.assertEqual(17, sprites["sprites_total"])
        self.assertEqual(17, sprites["sprites_exact_vs_source_frame"])
        self.assertTrue(sprites["all_sprites_exact"])
        for entry in sprites["entries"]:
            self.assertTrue(entry["vs_source_frame"]["exact_pixel_equal"], entry["sprite_uri"])
            self.assertTrue(entry["real_reference_pixels"])

    def test_cat_character_sheet_is_flagged_and_difference_quantified(self) -> None:
        section = self.audit["cat_character_vs_real_video_cat"]
        self.assertEqual("COLOUR_STATISTICS_ONLY_NOT_PATTERN_LEVEL", section["audit_level"])
        self.assertEqual(["front_sitting", "side_left_standing", "back_standing"], [v["view_id"] for v in section["views"]])
        for view in section["views"]:
            self.assertGreater(view["delta_e76_vs_real_video_cat_mean"], 0.0, view["view_id"])
            self.assertGreater(view["rgb_histogram_intersection_vs_real_video_cat"], 0.0)
            self.assertLessEqual(view["rgb_histogram_intersection_vs_real_video_cat"], 1.0)
            self.assertIn("reference_sheet_derived", view["texture_provenance"])
        self.assertGreaterEqual(len(section["limitations"]), 2)
        self.assertIn("ADR-0014", self.audit["conclusion"])
        self.assertGreaterEqual(len(self.audit["adr0014_rule_for_m3b_m4"]), 3)
        self.assertTrue((ARTIFACTS / "m3" / "cat_character" / "preview_sheet_vs_video_cat.jpg").is_file())


class FrozenDecisionTests(unittest.TestCase):
    def test_testset_dynamic_thresholds_frozen_and_m2a_gate_recorded(self) -> None:
        t = load_json(TESTSET)
        th = t["metrics"]["thresholds"]
        self.assertEqual(13.0, th["psnr_db"]["dynamic_subject"])
        self.assertEqual(0.399, th["ssim"]["dynamic_subject"])
        self.assertEqual(0.305, th["lpips"]["dynamic_subject"])
        self.assertEqual(23, th["psnr_db"]["full_frame"])
        self.assertEqual(30, th["psnr_db"]["static_background"])
        gate = t["m2_evaluations"]["m2a_static_background_layer"]["gate_decision"]
        self.assertEqual("ACCEPTED_ON_STATIC_BACKGROUND_THRESHOLDS_PLUS_VISUAL_CHECK", gate["decision"])
        self.assertEqual("MOVED_TO_M3_WITH_DYNAMIC_SUBJECT_AND_CAST_SHADOWS", gate["full_frame_psnr_assessment"])
        self.assertEqual("FROZEN", t["m3_evaluations"]["m3a_dynamic_subject_baseline"]["threshold_decision"]["decision"])
        self.assertEqual(2, len(t["metrics"]["thresholds_revision_history"]))


if __name__ == "__main__":
    unittest.main()
