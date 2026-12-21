"""TR-008-B tests: C-001 editability audit (GLB node identity vs task_result/manifest)."""
from __future__ import annotations

import json
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import c001_editability_audit as audit  # noqa: E402

SUITE_DIR = PROJECT_ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_DIR = SUITE_DIR / "pilot-runs"


class GlbParserTests(unittest.TestCase):
    def test_parse_committed_t01_glb_returns_gltf_json(self) -> None:
        path = PILOT_DIR / "C001-T01" / "assets" / "c001-t01-0.1-geometry.glb"
        gltf = audit.parse_glb_json(path)
        self.assertEqual("2.0", gltf["asset"]["version"])
        names = [node["name"] for node in gltf["nodes"]]
        self.assertEqual(13, len(names))
        self.assertIn("table", names)
        self.assertIn("floor", names)

    def test_parse_rejects_non_glb_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.glb"
            path.write_bytes(b"not a glb file")
            with self.assertRaises(ValueError):
                audit.parse_glb_json(path)

    def test_parse_rejects_truncated_glb(self) -> None:
        path = PILOT_DIR / "C001-T01" / "assets" / "c001-t01-0.1-geometry.glb"
        with tempfile.TemporaryDirectory() as directory:
            truncated = Path(directory) / "truncated.glb"
            truncated.write_bytes(path.read_bytes()[:24])
            with self.assertRaises(ValueError):
                audit.parse_glb_json(truncated)


def _rewrite_glb_json(path: Path, mutate) -> None:
    """Rewrite only the JSON chunk of a GLB, preserving the BIN chunk."""
    data = path.read_bytes()
    json_length = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_length])
    mutate(gltf)
    json_bytes = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    rest = data[20 + json_length :]
    total = 12 + 8 + len(json_bytes) + len(rest)
    path.write_bytes(
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(json_bytes), b"JSON")
        + json_bytes
        + rest
    )


class RealPilotAuditTests(unittest.TestCase):
    def test_all_three_pilot_tasks_match_object_identity_and_manifests(self) -> None:
        for task_id, expected_count in (("C001-T01", 13), ("C001-T04", 13), ("C001-T05", 16)):
            with self.subTest(task_id=task_id):
                result = audit.audit_task(SUITE_DIR, task_id)
                self.assertTrue(result["passed"], task_id)
                self.assertEqual(task_id, result["task_id"])
                self.assertEqual(expected_count, result["object_count"]["glb_nodes"])
                self.assertEqual(expected_count, result["object_count"]["task_result_objects"])
                self.assertEqual(expected_count, result["object_count"]["expected"])
                self.assertTrue(result["object_count"]["matches_expected"])
                self.assertTrue(result["identity"]["exact_set_match"])
                self.assertEqual([], result["identity"]["missing_in_glb"])
                self.assertEqual([], result["identity"]["extra_in_glb"])
                self.assertEqual([], result["glb"]["duplicate_node_names"])
                self.assertEqual([], result["task_result"]["duplicate_object_ids"])
                self.assertEqual([], result["identity"]["category_mismatches"])
                self.assertEqual([], result["identity"]["transform_mismatches"])
                self.assertTrue(result["manifests"]["consistent"], result["manifests"]["errors"])
                self.assertTrue(result["manifests"]["checks"]["asset_sha256_matches_file"])
                self.assertTrue(result["manifests"]["checks"]["scene_sha256_matches_task_result"])
                self.assertTrue(all(c["passed"] for c in result["checks"]))

    def test_categories_are_recorded_per_object(self) -> None:
        t01 = audit.audit_task(SUITE_DIR, "C001-T01")
        self.assertEqual({"structure": 5, "door": 1, "window": 2, "furniture": 5}, t01["categories"])
        t05 = audit.audit_task(SUITE_DIR, "C001-T05")
        self.assertEqual(
            {"structure": 5, "door": 1, "window": 2, "furniture": 5, "prop": 3},
            t05["categories"],
        )
        per_object = {item["object_id"]: item["category"] for item in t01["per_object"]}
        self.assertEqual(13, len(per_object))
        self.assertEqual("furniture", per_object["table"])
        self.assertEqual("structure", per_object["floor"])
        self.assertEqual("prop", {i["object_id"]: i["category"] for i in t05["per_object"]}["prop_plant"])

    def test_audit_detects_renamed_glb_node(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            suite_dir = Path(directory)
            package = suite_dir / "pilot-runs" / "C001-T01"
            package.parent.mkdir(parents=True)
            shutil.copytree(PILOT_DIR / "C001-T01", package)
            glb = package / "assets" / "c001-t01-0.1-geometry.glb"

            def rename(gltf: dict) -> None:
                for node in gltf["nodes"]:
                    if node["name"] == "table":
                        node["name"] = "table_renamed"

            _rewrite_glb_json(glb, rename)
            result = audit.audit_task(suite_dir, "C001-T01")
            self.assertFalse(result["passed"])
            self.assertFalse(result["identity"]["exact_set_match"])
            self.assertEqual(["table"], result["identity"]["missing_in_glb"])
            self.assertEqual(["table_renamed"], result["identity"]["extra_in_glb"])

    def test_audit_detects_duplicate_glb_node(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            suite_dir = Path(directory)
            package = suite_dir / "pilot-runs" / "C001-T01"
            package.parent.mkdir(parents=True)
            shutil.copytree(PILOT_DIR / "C001-T01", package)
            glb = package / "assets" / "c001-t01-0.1-geometry.glb"

            def duplicate(gltf: dict) -> None:
                for node in gltf["nodes"]:
                    if node["name"] == "sofa":
                        node["name"] = "table"

            _rewrite_glb_json(glb, duplicate)
            result = audit.audit_task(suite_dir, "C001-T01")
            self.assertFalse(result["passed"])
            self.assertEqual(["table"], result["glb"]["duplicate_node_names"])
            self.assertEqual(["sofa"], result["identity"]["missing_in_glb"])
            self.assertFalse(result["identity"]["exact_set_match"])


class EditabilityReportTests(unittest.TestCase):
    def test_t04_edit_check_targets_only_table(self) -> None:
        result = audit.audit_task(SUITE_DIR, "C001-T04")
        edit_check = result["edit_check"]
        self.assertIsNotNone(edit_check)
        self.assertEqual("table", edit_check["target_object_id"])
        self.assertEqual(["table"], edit_check["changed_object_ids"])
        self.assertTrue(edit_check["only_target_changed"])
        self.assertTrue(edit_check["target_size_applied"])
        self.assertTrue(edit_check["target_color_applied"])
        self.assertTrue(result["passed"])

    def test_t01_has_no_edit_check(self) -> None:
        self.assertIsNone(audit.audit_task(SUITE_DIR, "C001-T01")["edit_check"])

    def test_report_has_provenance_and_passes_for_all_tasks(self) -> None:
        report = audit.build_report(SUITE_DIR)
        self.assertEqual(1, report["schema_version"])
        self.assertEqual("c001_editability_audit", report["kind"])
        self.assertEqual("KYN-LAB", report["project_id"])
        self.assertEqual("C-001", report["experiment_id"])
        self.assertIn("TR-008", report["task_ids"])
        self.assertTrue(report["all_passed"])
        self.assertEqual(3, report["summary"]["tasks_checked"])
        self.assertEqual(3, report["summary"]["tasks_passed"])
        self.assertEqual({"C001-T01": 13, "C001-T04": 13, "C001-T05": 16}, report["summary"]["object_counts"])
        self.assertEqual(40, len(report["tool"]["code_commit"]))
        self.assertEqual(audit.DEFAULT_TOOL_CODE_COMMIT, report["tool"]["code_commit"])
        self.assertEqual(audit.PILOT_PACKAGE_CODE_COMMIT, report["tool"]["pilot_package_code_commit"])
        self.assertNotEqual(report["tool"]["code_commit"], report["tool"]["pilot_package_code_commit"])

    def test_main_writes_deterministic_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "audit.json"
            rc = audit.main(["--out", str(out)])
            self.assertEqual(0, rc)
            first = out.read_text(encoding="utf-8")
            rc = audit.main(["--out", str(out)])
            self.assertEqual(0, rc)
            self.assertEqual(first, out.read_text(encoding="utf-8"))
            data = json.loads(first)
            self.assertTrue(data["all_passed"])
            self.assertEqual(3, data["summary"]["tasks_passed"])

    def test_committed_report_matches_regenerated_report(self) -> None:
        committed = json.loads((PILOT_DIR / "editability-audit.json").read_text(encoding="utf-8"))
        self.assertEqual(audit.build_report(SUITE_DIR), committed)


if __name__ == "__main__":
    unittest.main()
