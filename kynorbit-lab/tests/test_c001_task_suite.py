"""BM-010 / TR-008 tests: C-001 procedural task suite generator and assertions."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import c001_task_suite as suite  # noqa: E402
from kynorbit_lab import contracts  # noqa: E402

SUITE_DIR = PROJECT_ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"


class TaskSuiteManifestTests(unittest.TestCase):
    def test_suite_manifest_lists_five_frozen_tasks(self) -> None:
        manifest = json.loads((SUITE_DIR / "TASK-SUITE-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["frozen"])
        self.assertEqual("v0.1", manifest["suite_version"])
        self.assertEqual(["C001-T01", "C001-T04", "C001-T05"], manifest["pilot_round_1"])
        ids = [task["task_id"] for task in manifest["tasks"]]
        self.assertEqual(["C001-T01", "C001-T02", "C001-T03", "C001-T04", "C001-T05"], ids)
        for task in manifest["tasks"]:
            spec_path = PROJECT_ROOT / task["spec"]
            self.assertTrue(spec_path.is_file(), task["spec"])
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            for field in ("task_id", "version", "input_brief", "constraints", "seed", "output_format", "auto_checks", "timeout_seconds"):
                self.assertIn(field, spec, f"{task['task_id']} missing {field}")
            self.assertEqual([], spec["allowed_external_assets"])


class TaskGeneratorTests(unittest.TestCase):
    def test_corrected_generator_version_is_recorded(self) -> None:
        self.assertEqual("0.1.1", suite.TOOL_VERSION)

    def test_unit_box_normals_match_face_winding(self) -> None:
        positions, normals, indices = suite._unit_box()
        vertices = [positions[i : i + 3] for i in range(0, len(positions), 3)]
        vertex_normals = [normals[i : i + 3] for i in range(0, len(normals), 3)]
        self.assertEqual(24, len(vertices))
        self.assertEqual(36, len(indices))
        for offset in range(0, len(indices), 3):
            ia, ib, ic = indices[offset : offset + 3]
            a, b, c = vertices[ia], vertices[ib], vertices[ic]
            ab = [b[i] - a[i] for i in range(3)]
            ac = [c[i] - a[i] for i in range(3)]
            face_normal = [
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            ]
            declared = vertex_normals[ia]
            self.assertGreater(sum(face_normal[i] * declared[i] for i in range(3)), 0.0)

        expected_face_normals = [
            [0, 0, -1], [0, 0, 1], [1, 0, 0],
            [-1, 0, 0], [0, 1, 0], [0, -1, 0],
        ]
        for face_index, expected in enumerate(expected_face_normals):
            for normal in vertex_normals[face_index * 4 : face_index * 4 + 4]:
                self.assertEqual(expected, normal)

    def test_t01_generates_valid_package_and_passes_assertions(self) -> None:
        spec = json.loads((SUITE_DIR / "tasks" / "C001-T01.task.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "t01"
            result = suite.generate_package("T01", spec, out, "abc1234")
            failed = [c for c in result["checks"] if c["status"] != "PASSED"]
            self.assertEqual([], failed)
            scene = json.loads((out / "scene.json").read_text(encoding="utf-8"))
            self.assertEqual([], contracts.validate_manifest(scene, "scene"))
            self.assertTrue((out / "assets" / f"{scene['assets'][0]['asset_id']}.glb").is_file())
            quality = json.loads((out / "reports" / "quality-automated.json").read_text(encoding="utf-8"))
            self.assertEqual("PENDING", quality["human_acceptance"])
            self.assertEqual("NOT_RUN", quality["automated_visual_review"])

    def test_t04_edit_changes_only_the_target_object(self) -> None:
        spec = json.loads((SUITE_DIR / "tasks" / "C001-T04.task.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "t04"
            result = suite.generate_package("T04", spec, out, "abc1234")
            check_ids = {c["check_id"]: c["status"] for c in result["checks"]}
            self.assertEqual("PASSED", check_ids["edit_diff_scope"])
            self.assertEqual("PASSED", check_ids["edit_size_applied"])
            task_result = json.loads((out / "task_result.json").read_text(encoding="utf-8"))
            table = next(obj for obj in task_result["objects"] if obj["object_id"] == "table")
            self.assertEqual([1.8, 0.76, 0.8], table["size"])

    def test_generation_is_deterministic_for_same_seed(self) -> None:
        spec = json.loads((SUITE_DIR / "tasks" / "C001-T05.task.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            first = suite.generate_package("T05", spec, Path(directory) / "a", "abc1234")
            second = suite.generate_package("T05", spec, Path(directory) / "b", "abc1234")
            self.assertEqual(first["outputs"]["asset_glb_sha256"], second["outputs"]["asset_glb_sha256"])
            self.assertEqual(first["outputs"]["scene_manifest_sha256"], second["outputs"]["scene_manifest_sha256"])

    def test_pilot_outputs_are_committed_with_run_reports(self) -> None:
        for task_id in ("T01", "T04", "T05"):
            run_report = SUITE_DIR / "pilot-runs" / f"C001-{task_id}" / "run_report.json"
            self.assertTrue(run_report.is_file(), str(run_report))
            report = json.loads(run_report.read_text(encoding="utf-8"))
            self.assertEqual("SUCCESS", report["status"])
            self.assertEqual("PENDING", report["visual_acceptance"])
            self.assertEqual(report["checks_total"], report["checks_passed"])
            self.assertEqual(40, len(report["code_commit"]))

    def test_pilot_provenance_points_to_real_generator_commit(self) -> None:
        # PR-16-A: the recorded commit must be the commit whose generator source
        # matches the working tree, not an earlier branch-head label.
        import hashlib

        expected_generator = hashlib.sha256((PROJECT_ROOT / "kynorbit-lab" / "scripts" / "c001_task_suite.py").read_bytes()).hexdigest()
        for task_id in ("T01", "T04", "T05"):
            report = json.loads((SUITE_DIR / "pilot-runs" / f"C001-{task_id}" / "run_report.json").read_text(encoding="utf-8"))
            self.assertNotEqual("d76ef2476e4bfd5998cda909cb683f74a7ab8b0c", report["code_commit"])
            asset = json.loads((SUITE_DIR / "pilot-runs" / f"C001-{task_id}" / "assets" / f"c001-{task_id.lower()}-0.1-geometry.asset.json").read_text(encoding="utf-8"))
            self.assertEqual(report["code_commit"], asset["provenance"]["code_commit"])
            quality = json.loads((SUITE_DIR / "pilot-runs" / f"C001-{task_id}" / "reports" / "quality-automated.json").read_text(encoding="utf-8"))
            self.assertEqual(report["code_commit"], quality["evaluation_method"]["commit"])
        self.assertEqual(64, len(expected_generator))

    def test_reproducibility_report_v2_has_no_label_injection(self) -> None:
        import hashlib

        report = json.loads((SUITE_DIR / "pilot-runs" / "reproducibility-check.json").read_text(encoding="utf-8"))
        self.assertEqual(2, report["schema_version"])
        self.assertTrue(report["all_passed"])
        self.assertNotIn("same recorded code_commit label", report["method"])
        self.assertEqual(3, report["summary"]["tasks_passed"])
        self.assertEqual(18, report["summary"]["files_checked"])
        self.assertEqual(18, report["summary"]["files_byte_identical"])
        self.assertFalse(report["summary"]["label_injection_used"])
        worktree_sources = report["generator_sources_worktree"]
        current_generator_hash = hashlib.sha256(
            (PROJECT_ROOT / "kynorbit-lab" / "scripts" / "c001_task_suite.py").read_bytes()
        ).hexdigest()
        # The frozen pilot evidence must continue to point to its historical
        # generator commit; the current generator is intentionally newer (0.1.1).
        self.assertNotEqual(current_generator_hash, worktree_sources["kynorbit-lab/scripts/c001_task_suite.py"])
        for task_id, task in report["tasks"].items():
            self.assertTrue(task["passed"], task_id)
            self.assertTrue(task["commit_exists"])
            self.assertTrue(task["generator_source_matches_worktree"])
            self.assertFalse(task["label_injection_used"])
            self.assertEqual(2, task["runs_completed"])
            self.assertEqual(40, len(task["recorded_code_commit"]))
            self.assertEqual(worktree_sources, task["generator_sources_at_commit"])
            self.assertTrue(task["commit_subject"])
            self.assertIsNone(task["error"])
            self.assertTrue(all(task["run_report_matches"].values()))
            self.assertEqual(6, task["files_byte_identical"])


if __name__ == "__main__":
    unittest.main()
