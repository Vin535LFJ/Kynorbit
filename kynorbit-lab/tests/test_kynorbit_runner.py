"""PD-005 tests: Runner v0 allowlist, argv-array execution and run manifests."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import kynorbit_runner as runner  # noqa: E402
from kynorbit_lab import contracts  # noqa: E402


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class AllowlistTests(unittest.TestCase):
    def test_only_scene_package_workflow_is_allowlisted(self) -> None:
        self.assertEqual({"r001.scene-package"}, set(runner.WORKFLOWS))
        self.assertFalse(runner.WORKFLOWS["r001.scene-package"]["uses_gpu"])

    def test_unknown_workflow_is_rejected_before_any_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "unknown-workflow-run",
                    "workflow_id": "shell.arbitrary-command",
                    "scene_package_spec": "04-experiments/R-001-ETH3D/scene-packages/independent-2400.spec.json",
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            with self.assertRaises(runner.RunnerError):
                runner.run(spec_path, tmp_path / "runs", data_root=None, extra_roots=[])

    def test_invalid_run_spec_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "bad-run",
                    "workflow_id": "r001.scene-package",
                    "scene_package_spec": "../escape/spec.json",
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            with self.assertRaises(runner.RunnerError) as ctx:
                runner.load_run_spec(spec_path)
            self.assertIn("RUN_SPEC_INVALID", str(ctx.exception))

    def test_argv_is_an_array_without_shell(self) -> None:
        spec = {
            "workflow_id": "r001.scene-package",
            "scene_package_spec": "04-experiments/R-001-ETH3D/scene-packages/independent-2400.spec.json",
            "source_roots": {"R001_RUN": "D:/runs", "R001_PREVIEW": "D:/preview"},
            "outputs": {"package_root": "D:/package"},
            "parameters": {"link_mode": "hardlink"},
        }
        argv = runner._scene_package_argv(
            spec,
            Path("D:/run-dir"),
            {"scene_package_spec": Path("D:/spec.json"), "code_commit": "abc1234", "data_root": Path("D:/data")},
        )
        self.assertIsInstance(argv, list)
        self.assertTrue(all(isinstance(item, str) for item in argv))
        self.assertIn("--source-root", argv)
        self.assertIn("R001_RUN=D:/runs", argv)
        self.assertIn("R001_PREVIEW=D:/preview", argv)
        self.assertIn("--link-mode", argv)
        self.assertIn("hardlink", argv)
        self.assertIn("--data-root", argv)


class BlockedRunTests(unittest.TestCase):
    def test_blocked_run_writes_valid_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "blocked-run",
                    "workflow_id": "r001.scene-package",
                    "scene_package_spec": "missing/spec.json",
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            result = runner.write_blocked_run(
                spec_path, tmp_path / "runs", "SCENE_PACKAGE_SPEC_MISSING missing/spec.json", data_root=None
            )
            self.assertEqual("BLOCKED", result["status"])
            self.assertEqual([], result["run_manifest_errors"])
            manifest = json.loads((Path(result["run_dir"]) / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual("BLOCKED", manifest["status"])
            self.assertEqual("preflight", manifest["failure"]["stage"])
            self.assertEqual([], contracts.validate_manifest(manifest, "run"))

    def test_existing_run_directory_is_never_reused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "duplicate-run",
                    "workflow_id": "r001.scene-package",
                    "scene_package_spec": "04-experiments/R-001-ETH3D/scene-packages/independent-2400.spec.json",
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            runs_root = tmp_path / "runs"
            first = runner.write_blocked_run(spec_path, runs_root, "first", data_root=None)
            self.assertEqual("BLOCKED", first["status"])
            second = runner.write_blocked_run(spec_path, runs_root, "second", data_root=None)
            self.assertIn("RUN_DIRECTORY_EXISTS", second["error"])


class EndToEndRunnerTests(unittest.TestCase):
    """Runs the real builder through the runner on synthetic sources."""

    def _sources(self, root: Path) -> None:
        (root / "input").mkdir(parents=True, exist_ok=True)
        (root / "dense").mkdir(parents=True, exist_ok=True)
        (root / "preview").mkdir(parents=True, exist_ok=True)
        (root / "evidence").mkdir(parents=True, exist_ok=True)
        (root / "input" / "cameras.txt").write_text("1 PINHOLE 100 100 50 50 50 50\n", encoding="utf-8")
        (root / "dense" / "meshed.ply").write_bytes(b"ply\nformat ascii 1.0\nend_header\n")
        (root / "preview" / "mesh-preview.glb").write_bytes(b"glTF\x02\x00\x00\x00preview")
        (root / "evidence" / "results.json").write_text(json.dumps({"metrics": {}}), encoding="utf-8")

    def test_runner_builds_a_package_and_writes_a_run_manifest(self) -> None:
        fixture = PROJECT_ROOT / "schemas" / "fixtures" / "valid" / "scene-package-spec.valid.json"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_root = tmp_path / "run"
            self._sources(source_root)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "runner-e2e-run",
                    "workflow_id": "r001.scene-package",
                    "scene_package_spec": str(fixture.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    "source_roots": {"FIXTURE_RUN": str(source_root)},
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            result = runner.run(spec_path, tmp_path / "runs", data_root=None, extra_roots=[])
            self.assertTrue(result["ok"], result)
            self.assertEqual("SUCCESS", result["status"])
            self.assertEqual(0, result["exit_code"])
            self.assertEqual([], result["run_manifest_errors"])
            manifest = json.loads((Path(result["run_dir"]) / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual("SUCCESS", manifest["status"])
            self.assertEqual("r001.scene-package", manifest["pipeline_id"])
            self.assertEqual(1, len(manifest["inputs"]))
            self.assertEqual(1, len(manifest["outputs"]))
            self.assertIn("runner.stdout.log", manifest["logs"])
            self.assertFalse(manifest["environment"]["uses_gpu"])
            package_validation = contracts.validate_scene_package(tmp_path / "package")
            self.assertTrue(package_validation["ok"], package_validation)

    def test_failed_build_is_recorded_as_failed(self) -> None:
        fixture = PROJECT_ROOT / "schemas" / "fixtures" / "valid" / "scene-package-spec.valid.json"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spec_path = tmp_path / "run_spec.json"
            write_json(
                spec_path,
                {
                    "schema_version": 1,
                    "kind": "run_spec",
                    "run_id": "runner-failed-run",
                    "workflow_id": "r001.scene-package",
                    "scene_package_spec": str(fixture.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    "outputs": {"package_root": str(tmp_path / "package")},
                },
            )
            result = runner.run(spec_path, tmp_path / "runs", data_root=None, extra_roots=[])
            self.assertFalse(result["ok"])
            self.assertEqual("FAILED", result["status"])
            manifest = json.loads((Path(result["run_dir"]) / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual("FAILED", manifest["status"])
            self.assertEqual("build", manifest["failure"]["stage"])


class CliTests(unittest.TestCase):
    def test_runs_root_inside_git_is_refused(self) -> None:
        completed = subprocess.run(
            [
                sys.executable,
                str(PROJECT_ROOT / "kynorbit-lab" / "scripts" / "kynorbit_runner.py"),
                "--run-spec",
                str(PROJECT_ROOT / "schemas" / "fixtures" / "valid" / "run-spec.valid.json"),
                "--runs-root",
                str(PROJECT_ROOT / "runs"),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(1, completed.returncode)
        self.assertIn("RUNS_ROOT_INSIDE_GIT", completed.stdout)


if __name__ == "__main__":
    unittest.main()
