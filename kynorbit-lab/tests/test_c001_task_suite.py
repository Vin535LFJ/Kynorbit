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


if __name__ == "__main__":
    unittest.main()
