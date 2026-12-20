"""TR-007 / G-001 M3-T0 tests: 361-frame usage audit and independent split analysis.

Pure stdlib checks: pure helper functions on a synthetic small fixture, plus validation of the
committed audit artifact. No numpy / cv2 / torch needed.
"""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = PROJECT_ROOT / "kynorbit-lab" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import g001_m3_t0_split_audit as audit  # noqa: E402

G001 = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE"
TESTSET = G001 / "RENDER-FIDELITY-TESTSET.json"
AUDIT_JSON = G001 / "artifacts" / "m3t0" / "frame_usage_audit.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class PureHelperTests(unittest.TestCase):
    def test_frame_id_index_roundtrip_and_sample_grid(self) -> None:
        self.assertEqual(0, audit.frame_id_to_index("frame_001"))
        self.assertEqual(360, audit.frame_id_to_index("frame_361"))
        self.assertEqual("frame_361", audit.index_to_frame_id(360))
        self.assertEqual(5, audit.sample_id_to_index0("f_001"))
        self.assertEqual(17, audit.sample_id_to_index0("f_002"))
        self.assertEqual(353, audit.sample_id_to_index0("f_030"))

    def test_nearest_used_distance_and_tie_break(self) -> None:
        self.assertEqual((0, 5), audit.nearest_used(5, [5, 12]))
        self.assertEqual((2, 5), audit.nearest_used(3, [12, 5]))
        self.assertEqual((1, 5), audit.nearest_used(6, [5, 12]))
        self.assertEqual((1, 5), audit.nearest_used(6, [12, 5]))
        # equidistant -> lower index wins deterministically
        self.assertEqual((3, 2), audit.nearest_used(5, [2, 8]))
        self.assertEqual((None, None), audit.nearest_used(0, []))

    def test_contiguous_runs_on_synthetic_fixture(self) -> None:
        runs = audit.contiguous_runs([1, 2, 3, 5, 7, 8, 3])
        self.assertEqual(
            [
                {"start_index0": 1, "end_index0": 3, "length_frames": 3},
                {"start_index0": 5, "end_index0": 5, "length_frames": 1},
                {"start_index0": 7, "end_index0": 8, "length_frames": 2},
            ],
            runs,
        )
        self.assertEqual([], audit.contiguous_runs([]))

    def test_guard_band_analysis_on_synthetic_fixture(self) -> None:
        # 20 frames, used at indices 5 and 12.
        result = audit.guard_band_analysis(20, [5, 12], 2)
        self.assertEqual(10, result["candidate_count"])
        self.assertEqual([0, 1, 2, 8, 9, 15, 16, 17, 18, 19], result["candidate_indices0"])
        self.assertEqual(5, result["max_contiguous_frames"])
        self.assertEqual(3, len(result["contiguous_runs"]))
        self.assertFalse(result["meets_min_frames_8"])
        self.assertFalse(result["meets_min_duration_3s"])
        self.assertFalse(result["usable_held_out_set_formable"])

        wider = audit.guard_band_analysis(20, [5, 12], 3)
        self.assertEqual(6, wider["candidate_count"])
        self.assertEqual([0, 1, 16, 17, 18, 19], wider["candidate_indices0"])
        self.assertEqual(4, wider["max_contiguous_frames"])

        # Large contiguous gap can satisfy the minimum requirements.
        big = audit.guard_band_analysis(100, [10, 90], 6)
        self.assertTrue(big["meets_min_frames_8"])
        self.assertFalse(big["meets_min_duration_3s"])
        self.assertFalse(big["usable_held_out_set_formable"])

    def test_tags_for_frame_mapping(self) -> None:
        tag_sets = {
            "used_for_state_track": {"frame_002", "frame_003"},
            "used_for_eval_dev": {"frame_002"},
        }
        self.assertEqual(
            ["used_for_eval_dev", "used_for_state_track"],
            audit.tags_for_frame("frame_002", tag_sets),
        )
        self.assertEqual(["used_for_state_track"], audit.tags_for_frame("frame_003", tag_sets))
        self.assertEqual(["never_used"], audit.tags_for_frame("frame_004", tag_sets))


class CommittedAuditArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = load_json(AUDIT_JSON)
        cls.testset = load_json(TESTSET)

    def test_identity_and_non_mutation_flags(self) -> None:
        a = self.audit
        self.assertEqual(1, a["schema_version"])
        self.assertEqual("KYN-LAB", a["project_id"])
        self.assertEqual("G-001", a["experiment_id"])
        self.assertIn("TR-007", a["task_ids"])
        self.assertIn("M3-T0", a["task_ids"])
        self.assertFalse(a["frozen_test_set_modified"])
        self.assertFalse(a["new_split_frozen"])
        self.assertFalse(a["thresholds_changed"])
        self.assertEqual("DEC-023", a["recommendation"]["decision_id"])
        self.assertEqual("PENDING_USER_DECISION", a["recommendation"]["status"])
        self.assertEqual("kynorbit-lab/scripts/g001_m3_t0_split_audit.py", a["generated_by"]["script"])
        self.assertEqual(40, len(a["generated_by"]["tool_code_commit"]))
        self.assertEqual("python kynorbit-lab/scripts/g001_m3_t0_split_audit.py", a["generated_by"]["command"])

    def test_inputs_are_traceable_and_match_current_files(self) -> None:
        inputs = self.audit["inputs"]
        self.assertIn("04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json", inputs)
        for rel, meta in inputs.items():
            path = PROJECT_ROOT / rel
            self.assertTrue(path.is_file(), rel)
            data = path.read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(len(data), meta["bytes"], rel)
            self.assertEqual(hashlib.sha256(data).hexdigest(), meta["sha256"], rel)

    def test_frozen_testset_unchanged_and_still_frozen(self) -> None:
        t = self.testset
        self.assertEqual("FROZEN", t["status"])
        self.assertTrue(t["frozen"])
        self.assertEqual(361, len(t["frames"]))
        self.assertEqual(30, t["candidate_pool"]["masked_sample_count"])
        self.assertEqual(11, len(t["splits"]["build_reference_frames"]["items"]))
        self.assertEqual(8, len(t["splits"]["development_frames"]["items"]))
        self.assertEqual(8, len(t["splits"]["held_out_validation_frames"]["items"]))
        self.assertEqual(3, len(t["splits"]["known_mask_limitation_frames"]["items"]))
        # The audit must record the same testset hash as the current frozen file.
        recorded = self.audit["inputs"]["04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json"]["sha256"]
        actual = hashlib.sha256(TESTSET.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        self.assertEqual(recorded, actual)

    def test_frame_table_covers_all_361_frames(self) -> None:
        frames = self.audit["frame_table"]
        self.assertEqual(361, len(frames))
        self.assertEqual([f"frame_{i:03d}" for i in range(1, 362)], [f["frame_id"] for f in frames])
        self.assertEqual(list(range(361)), [f["frame_index0"] for f in frames])
        for i, entry in enumerate(frames):
            self.assertAlmostEqual(i / 24.0, entry["timestamp_s"], places=6)
            self.assertTrue(entry["usage_tags"], entry["frame_id"])
            self.assertEqual(i == 0 or entry["frame_index0"] == frames[i - 1]["frame_index0"] + 1, True)

    def test_summary_counts_and_used_set(self) -> None:
        summary = self.audit["summary"]
        self.assertEqual(361, summary["total_frames"])
        self.assertEqual(30, summary["sampled_frames"])
        self.assertEqual(30, summary["used_frames"])
        self.assertEqual(331, summary["never_used_frames"])
        self.assertEqual(
            {"build": 11, "dev": 8, "held_out": 8, "mask_limited": 3, "guard_band_excluded": 96, "unsampled": 235},
            summary["split_counts"],
        )
        self.assertEqual(30, len(summary["used_frame_ids"]))
        self.assertEqual(331, summary["usage_tag_counts"]["never_used"])
        self.assertEqual(30, summary["usage_tag_counts"]["used_for_state_track"])
        self.assertEqual(30, summary["usage_tag_counts"]["used_for_m1_masks"])
        self.assertEqual(11, summary["usage_tag_counts"]["used_for_static_texture"])
        self.assertEqual(8, summary["usage_tag_counts"]["used_for_eval_dev"])
        self.assertEqual(8, summary["usage_tag_counts"]["used_for_eval_heldout_consumed"])
        # Every sampled frame is used; every non-sampled frame is never_used.
        for entry in self.audit["frame_table"]:
            if entry["sampled_2fps"]:
                self.assertNotIn("never_used", entry["usage_tags"], entry["frame_id"])
            else:
                self.assertEqual(["never_used"], entry["usage_tags"], entry["frame_id"])

    def test_split_time_intervals(self) -> None:
        intervals = self.audit["split_time_intervals"]
        for key, count in (("build", 11), ("dev", 8), ("held_out", 8), ("mask_limited", 3)):
            self.assertEqual(count, len(intervals[key]["frame_ids"]), key)
            self.assertEqual(count, len(intervals[key]["contiguous_intervals"]), key)
            self.assertEqual(round(count / 24.0, 6), round(sum(iv["length_frames"] for iv in intervals[key]["contiguous_intervals"]) / 24.0, 6), key)

    def test_guard_band_results_are_honest(self) -> None:
        analysis = self.audit["guard_band_analysis"]
        self.assertEqual(7, analysis["nearest_used_distance"]["max_distance_frames"])
        self.assertEqual(["frame_361"], analysis["nearest_used_distance"]["max_distance_frame_ids"])
        bands = {band["guard_band_frames"]: band for band in analysis["bands"]}
        self.assertEqual({6, 12, 24}, set(bands))
        self.assertEqual(1, bands[6]["candidate_count"])
        self.assertEqual(["frame_361"], bands[6]["candidate_frame_ids"])
        self.assertEqual(1, bands[6]["max_contiguous_frames"])
        self.assertEqual(0, bands[12]["candidate_count"])
        self.assertEqual(0, bands[24]["candidate_count"])
        for band in bands.values():
            self.assertFalse(band["meets_min_frames_8"])
            self.assertFalse(band["meets_min_duration_3s"])
            self.assertFalse(band["usable_held_out_set_formable"])
        self.assertFalse(analysis["usable_held_out_set_formable"])
        self.assertEqual(331, analysis["unfiltered_never_used"]["count"])
        self.assertEqual(11, analysis["unfiltered_never_used"]["longest_contiguous_frames"])

    def test_mask_availability_and_recommendation(self) -> None:
        masks = self.audit["mask_availability"]
        self.assertEqual(30, masks["masked_sample_count"])
        self.assertEqual(0, masks["masked_frame_count_in_never_used"])
        self.assertEqual({"6": [], "12": [], "24": []}, masks["candidate_frames_with_masks"])
        self.assertTrue(masks["new_mask_extraction_required"])
        self.assertFalse(masks["sam_or_gpu_run_in_this_task"])
        rec = self.audit["recommendation"]
        self.assertEqual("B", rec["recommended_option"])
        self.assertFalse(rec["options"]["A"]["viable_for_independent_held_out"])
        self.assertTrue(rec["options"]["B"]["viable_for_independent_held_out"])
        self.assertEqual("PENDING_USER_DECISION", rec["status"])

    def test_usage_tag_sources_cite_actual_fields(self) -> None:
        sources = self.audit["usage_tag_sources"]
        for tag in ("used_for_static_texture", "used_for_state_track", "used_for_rig_texture", "used_for_runtime_flipbook", "used_for_eval_dev", "used_for_eval_heldout_consumed"):
            self.assertIn(tag, sources, tag)
            self.assertTrue(sources[tag], tag)
            for src in sources[tag]:
                self.assertIn("source", src)
                self.assertIn("field", src)
                self.assertTrue((PROJECT_ROOT / src["source"]).is_file(), src["source"])
        self.assertEqual(
            ["frame_006", "frame_030", "frame_054", "frame_078", "frame_102", "frame_126", "frame_138", "frame_174", "frame_186", "frame_318", "frame_354"],
            sources["used_for_static_texture"][0]["frame_ids"],
        )


if __name__ == "__main__":
    unittest.main()
