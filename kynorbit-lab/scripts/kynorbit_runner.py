#!/usr/bin/env python3
"""Kynorbit Runner v0 (PD-005).

Executes one allowlisted workflow described by a v1 Run Spec. The runner:

* validates the Run Spec against ``schemas/run-spec.schema.json`` plus semantics;
* accepts only workflow IDs present in :data:`WORKFLOWS` — there is no generic
  "run this command" path and no shell string interpolation;
* builds an **argv array** and calls :func:`subprocess.run` without ``shell=True``;
* refuses to reuse an existing run directory, so every run is new and auditable;
* writes a v1 Run Manifest plus stdout/stderr logs into the run directory;
* reports ``SUCCESS`` / ``PARTIAL`` / ``FAILED`` / ``BLOCKED`` honestly.

Workflow ``r001.scene-package`` is CPU/IO only; it starts no GPU job and therefore
does not take the GPU serialisation lock.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402

RUNNER_NAME = "kynorbit-runner"
RUNNER_VERSION = "0.1.0"
RUN_SPEC_KIND = "run_spec"


class RunnerError(RuntimeError):
    """Raised for pre-flight failures that must be recorded as BLOCKED."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sha256_file(path: Path) -> str:
    return contracts.sha256_file(path)


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def _artifact(run_dir: Path, relative: str) -> dict[str, Any]:
    path = run_dir / relative
    return {"uri": relative, "bytes": path.stat().st_size, "sha256": _sha256_file(path)}


# ---------------------------------------------------------------------------
# Allowlisted workflows
# ---------------------------------------------------------------------------


def _scene_package_argv(spec: dict[str, Any], run_dir: Path, context: dict[str, Any]) -> list[str]:
    argv = [
        sys.executable,
        str(ROOT / "kynorbit-lab" / "scripts" / "build_scene_package.py"),
        "--spec",
        str(context["scene_package_spec"]),
        "--package-root",
        spec["outputs"]["package_root"],
        "--code-commit",
        context["code_commit"],
        "--link-mode",
        str(spec.get("parameters", {}).get("link_mode", "copy")),
        "--report",
        str(run_dir / "build_result.json"),
    ]
    for name, value in sorted(spec.get("source_roots", {}).items()):
        argv.extend(["--source-root", f"{name}={value}"])
    if context.get("data_root"):
        argv.extend(["--data-root", str(context["data_root"])])
    for extra in context.get("extra_roots", []):
        argv.extend(["--extra-root", str(extra)])
    return argv


WORKFLOWS: dict[str, dict[str, Any]] = {
    "r001.scene-package": {
        "description": "Build a v1 scene package from a Scene Package Spec.",
        "build_argv": _scene_package_argv,
        "uses_gpu": False,
        "result_file": "build_result.json",
    }
}


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def load_run_spec(path: Path) -> dict[str, Any]:
    spec = contracts.load_json(path)
    errors = contracts.validate_manifest(spec, RUN_SPEC_KIND)
    if not errors:
        errors = contracts.validate_run_spec_semantics(spec)
    if errors:
        raise RunnerError("RUN_SPEC_INVALID " + "; ".join(errors))
    return spec


def detect_code_commit() -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return "0000000"
    return result.stdout.strip() or "0000000"


def run(spec_path: Path, runs_root: Path, *, data_root: Path | None, extra_roots: list[Path]) -> dict[str, Any]:
    started_at = _utc_now()
    spec = load_run_spec(spec_path)
    workflow_id = spec["workflow_id"]
    workflow = WORKFLOWS.get(workflow_id)
    if workflow is None:
        raise RunnerError(f"WORKFLOW_NOT_ALLOWLISTED {workflow_id}")

    run_dir = Path(runs_root).expanduser().resolve() / workflow_id / spec["run_id"]
    if run_dir.exists():
        raise RunnerError(f"RUN_DIRECTORY_EXISTS {run_dir}: every run must be new")

    scene_package_spec = ROOT / spec["scene_package_spec"]
    if not scene_package_spec.is_file():
        raise RunnerError(f"SCENE_PACKAGE_SPEC_MISSING {scene_package_spec}")

    run_dir.mkdir(parents=True, exist_ok=False)

    # Copy the Run Spec into the run directory so the run is self-describing.
    shutil.copy2(spec_path, run_dir / "run_spec.json")

    context = {
        "scene_package_spec": scene_package_spec,
        "code_commit": detect_code_commit(),
        "data_root": data_root,
        "extra_roots": extra_roots,
    }
    argv = workflow["build_argv"](spec, run_dir, context)

    stdout_path = run_dir / "runner.stdout.log"
    stderr_path = run_dir / "runner.stderr.log"
    with stdout_path.open("w", encoding="utf-8", newline="\n") as out, stderr_path.open(
        "w", encoding="utf-8", newline="\n"
    ) as err:
        out.write(f"# argv: {json.dumps(argv, ensure_ascii=False)}\n")
        out.flush()
        completed = subprocess.run(argv, cwd=ROOT, stdout=out, stderr=err, check=False)

    result_file = run_dir / workflow["result_file"]
    build_result: dict[str, Any] | None = None
    if result_file.is_file():
        build_result = contracts.load_json(result_file)

    if completed.returncode == 0 and build_result is not None and build_result.get("ok"):
        status = "SUCCESS"
        failure = None
    elif completed.returncode == 0:
        status = "PARTIAL"
        failure = {
            "stage": "build",
            "message": "Command exited 0 but the build result is missing or not ok.",
        }
    else:
        status = "FAILED"
        failure = {
            "stage": "build",
            "message": f"Command exited with code {completed.returncode}.",
        }

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "run",
        "run_id": spec["run_id"],
        "pipeline_id": workflow_id,
        "status": status,
        "started_at": started_at,
        "ended_at": _utc_now(),
        "code_commit": context["code_commit"],
        "tool": {"name": RUNNER_NAME, "version": RUNNER_VERSION},
        "config_hash": hashlib.sha256(
            json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "inputs": [_artifact(run_dir, "run_spec.json")],
        "outputs": [_artifact(run_dir, workflow["result_file"])] if result_file.is_file() else [],
        "environment": {
            "python": sys.version.split()[0],
            "platform": sys.platform,
            "argv": argv,
            "exit_code": completed.returncode,
            "uses_gpu": workflow["uses_gpu"],
            "data_root": str(data_root) if data_root else None,
        },
        "logs": ["runner.stdout.log", "runner.stderr.log"],
    }
    if failure is not None:
        manifest["failure"] = failure
    if spec.get("notes"):
        manifest["notes"] = spec["notes"]
    _write_json(run_dir / "run_manifest.json", manifest)

    manifest_errors = contracts.validate_manifest(manifest, "run")
    return {
        "ok": status == "SUCCESS" and not manifest_errors,
        "status": status,
        "workflow_id": workflow_id,
        "run_id": spec["run_id"],
        "run_dir": str(run_dir),
        "exit_code": completed.returncode,
        "package_root": spec["outputs"]["package_root"],
        "build_result": build_result,
        "run_manifest_errors": manifest_errors,
    }


def write_blocked_run(
    spec_path: Path, runs_root: Path, message: str, *, data_root: Path | None
) -> dict[str, Any]:
    """Record a BLOCKED run when pre-flight checks fail before any command runs."""
    started_at = _utc_now()
    try:
        spec = contracts.load_json(spec_path)
        run_id = str(spec.get("run_id", "unknown-run"))
        workflow_id = str(spec.get("workflow_id", "unknown-workflow"))
    except Exception:  # pragma: no cover - defensive
        run_id, workflow_id = "unknown-run", "unknown-workflow"
    run_dir = Path(runs_root).expanduser().resolve() / workflow_id / run_id
    if run_dir.exists():
        return {
            "ok": False,
            "status": "BLOCKED",
            "workflow_id": workflow_id,
            "run_id": run_id,
            "run_dir": str(run_dir),
            "error": f"RUN_DIRECTORY_EXISTS {run_dir}: every run must be new",
            "run_manifest_errors": [],
        }
    run_dir.mkdir(parents=True, exist_ok=False)
    if Path(spec_path).is_file():
        shutil.copy2(spec_path, run_dir / "run_spec.json")
    (run_dir / "runner.stderr.log").write_text(message + "\n", encoding="utf-8", newline="\n")
    (run_dir / "runner.stdout.log").write_text("", encoding="utf-8", newline="\n")

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "run",
        "run_id": run_id,
        "pipeline_id": workflow_id,
        "status": "BLOCKED",
        "started_at": started_at,
        "ended_at": _utc_now(),
        "code_commit": detect_code_commit(),
        "tool": {"name": RUNNER_NAME, "version": RUNNER_VERSION},
        "config_hash": hashlib.sha256(message.encode("utf-8")).hexdigest(),
        "inputs": [_artifact(run_dir, "run_spec.json")] if (run_dir / "run_spec.json").is_file() else [],
        "outputs": [],
        "environment": {
            "python": sys.version.split()[0],
            "platform": sys.platform,
            "data_root": str(data_root) if data_root else None,
        },
        "logs": ["runner.stdout.log", "runner.stderr.log"],
        "failure": {"stage": "preflight", "message": message},
    }
    _write_json(run_dir / "run_manifest.json", manifest)
    return {
        "ok": False,
        "status": "BLOCKED",
        "workflow_id": workflow_id,
        "run_id": run_id,
        "run_dir": str(run_dir),
        "error": message,
        "run_manifest_errors": contracts.validate_manifest(manifest, "run"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-spec", type=Path, required=True)
    parser.add_argument("--runs-root", type=Path, required=True, help="Directory outside the Git worktree.")
    parser.add_argument("--data-root", type=Path, help="Dataset Resolver data root.")
    parser.add_argument("--extra-root", action="append", default=[], type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    if args.runs_root.resolve() == ROOT or ROOT in args.runs_root.resolve().parents:
        print(json.dumps({"ok": False, "error": f"RUNS_ROOT_INSIDE_GIT {args.runs_root}"}, ensure_ascii=False, indent=2))
        return 1

    try:
        result = run(args.run_spec, args.runs_root, data_root=args.data_root, extra_roots=args.extra_root)
    except RunnerError as exc:
        result = write_blocked_run(args.run_spec, args.runs_root, str(exc), data_root=args.data_root)

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    print(payload)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload + "\n", encoding="utf-8", newline="\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
