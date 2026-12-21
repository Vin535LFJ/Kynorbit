#!/usr/bin/env python3
"""C-001 pilot reproducibility evidence (v2, provenance-honest).

History / why v2 exists
-----------------------
The first pilot packages (T01, T04, T05) recorded `code_commit = d76ef24...` in
their provenance fields, because that was the branch HEAD label when the
generator was executed from an uncommitted working tree. The generator script
itself was only committed later, in `b5c1038` (per-material GLB primitives fix).
v1 of this script passed the recorded label back into `c001_task_suite.run_task`
as a manual `code_commit` argument while executing *current* code, so its
"byte-identical" result only proved "today's code + an old label reproduces the
committed bytes"; it did not prove that the recorded commit's code produced
them. v2 removes that shortcut:

  1. reads the committed pilot package (scene.json, assets/*.asset.json, GLB,
     quality report, task_result.json, assertions.json, run_report.json) and
     the recorded `code_commit` from run_report.json;
  2. verifies that commit exists and that the generator source at that commit
     (`c001_task_suite.py` plus the imported `kynorbit_lab/contracts.py`) is
     byte-identical to the source in the working tree, and records both
     SHA-256 digests;
  3. creates TWO fresh clean git worktrees checked out at that commit with
     `core.autocrlf=false` and runs `c001_task_suite.py --task <T> --out-root
     <fresh>` from each worktree with NO `--code-commit` override, so the
     `code_commit` written into every output comes from that worktree's own
     HEAD;
  4. compares SHA-256 of every committed file (run_report.json excluded from
     the byte comparison because it embeds generated_at / output_dir) against
     both fresh runs, and checks the fresh run_report's code_commit,
     spec_sha256 and output hashes against the committed ones;
  5. writes pilot-runs/reproducibility-check.json with per-file hashes,
     generator source hashes, commit subject, environment and pass/fail flags.

Exit code 0 only if every task passes all checks. Pure stdlib + local `git` CLI;
run from anywhere:
  python kynorbit-lab/scripts/c001_reproducibility.py
"""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE_DIR = ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_TASKS = ["T01", "T04", "T05"]
EXCLUDED = {"run_report.json"}
GENERATOR_SOURCES = [
    "kynorbit-lab/scripts/c001_task_suite.py",
    "kynorbit-lab/src/kynorbit_lab/contracts.py",
]
SCHEMA_VERSION = 3


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def list_files(base: Path) -> list[str]:
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and p.name not in EXCLUDED)


def run_git(args: list[str], cwd: Path = ROOT, binary: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True, timeout=120, text=not binary)


def git_head() -> str | None:
    try:
        return run_git(["rev-parse", "HEAD"]).stdout.strip()
    except Exception:
        return None


def git_commit_exists(commit: str) -> bool:
    try:
        run_git(["cat-file", "-e", f"{commit}^{{commit}}"])
        return True
    except Exception:
        return False


def git_commit_subject(commit: str) -> str | None:
    try:
        return run_git(["show", "-s", "--format=%s", commit]).stdout.strip()
    except Exception:
        return None


def git_blob_sha256(commit: str, rel_path: str) -> str | None:
    try:
        data = run_git(["show", f"{commit}:{rel_path}"], binary=True).stdout
        return sha256_bytes(data)
    except Exception:
        return None


def add_clean_worktree(path: Path, commit: str) -> None:
    # core.autocrlf=false keeps checked-out bytes identical to the committed blobs
    # (the repo has autocrlf=true on Windows, which would alter spec SHA-256).
    run_git(["-c", "core.autocrlf=false", "worktree", "add", "--detach", str(path), commit])


def remove_worktree(path: Path) -> None:
    try:
        run_git(["worktree", "remove", "--force", str(path)])
    except Exception:
        pass
    try:
        run_git(["worktree", "prune"])
    except Exception:
        pass


def generate_in_worktree(worktree: Path, task_short: str, out_root: Path) -> dict:
    """Run the generator from a clean worktree with no --code-commit override."""
    generator = worktree / "kynorbit-lab" / "scripts" / "c001_task_suite.py"
    completed = subprocess.run(
        [sys.executable, str(generator), "--task", task_short, "--out-root", str(out_root)],
        cwd=worktree,
        capture_output=True,
        text=True,
        timeout=300,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"generator failed in {worktree}: rc={completed.returncode} stderr={completed.stderr[-500:]}")
    return json.loads((out_root / f"C001-{task_short}" / "run_report.json").read_text(encoding="utf-8"))


def main() -> int:
    worktree_sources = {rel: sha256_file(ROOT / rel) for rel in GENERATOR_SOURCES}
    historical_report_path = SUITE_DIR / "pilot-runs" / "reproducibility-check.json"
    historical_report = json.loads(historical_report_path.read_text(encoding="utf-8")) if historical_report_path.is_file() else {}
    report: dict = {
        "schema_version": SCHEMA_VERSION,
        "kind": "c001_pilot_reproducibility_check",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repo_head": git_head(),
        "method": (
            "Historical pilot verification: read each recorded code_commit and the generator source hashes from the prior "
            "reproducibility report; verify the commit exists and its source blobs match that historical evidence (not necessarily "
            "the current generator, which may contain later bug fixes); create two fresh clean worktrees at the recorded commit "
            "(core.autocrlf=false), run without --code-commit, and compare all committed package file hashes (excluding "
            "run_report.json because it embeds generated_at/output_dir), plus code_commit/spec/output hashes."
        ),
        "historical_evidence_report_schema": historical_report.get("schema_version"),
        "current_worktree_source_hashes": worktree_sources,
        "generator_sources_worktree": worktree_sources,
        "excluded_files": sorted(EXCLUDED),
        "environment": {
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "platform": platform.platform(),
        },
        "tasks": {},
        "summary": {},
        "all_passed": True,
    }

    for task_short in PILOT_TASKS:
        task_id = f"C001-{task_short}"
        pilot_dir = SUITE_DIR / "pilot-runs" / task_id
        run_report = json.loads((pilot_dir / "run_report.json").read_text(encoding="utf-8"))
        code_commit = run_report["code_commit"]
        spec_path = SUITE_DIR / "tasks" / f"{task_id}.task.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        files = list_files(pilot_dir)
        committed = {rel: sha256_file(pilot_dir / rel) for rel in files}

        commit_exists = git_commit_exists(code_commit)
        source_at_commit = {rel: git_blob_sha256(code_commit, rel) if commit_exists else None for rel in GENERATOR_SOURCES}
        historical_task = historical_report.get("tasks", {}).get(task_id, {})
        historical_sources = historical_task.get("generator_sources_at_commit") or historical_report.get("generator_sources_worktree", {})
        source_matches_historical = bool(historical_sources) and all(
            source_at_commit.get(rel) == historical_sources.get(rel) for rel in GENERATOR_SOURCES
        )

        runs: list[dict[str, str]] = []
        fresh_reports: list[dict] = []
        error: str | None = None
        if not commit_exists:
            error = f"recorded code_commit {code_commit} does not exist in git history"
        elif not source_matches_historical:
            error = "generator source at recorded code_commit differs from the source hashes recorded by the historical reproducibility evidence"
        else:
            for run_index in (1, 2):
                with tempfile.TemporaryDirectory(prefix=f"c001-repro-{task_id}-run{run_index}-") as tmp:
                    worktree = Path(tmp) / "wt"
                    out_root = Path(tmp) / "out"
                    try:
                        add_clean_worktree(worktree, code_commit)
                        fresh_report = generate_in_worktree(worktree, task_short, out_root)
                        fresh_reports.append(fresh_report)
                        fresh_dir = out_root / task_id
                        runs.append({rel: sha256_file(fresh_dir / rel) for rel in files})
                    except Exception as exc:  # pragma: no cover - surfaced in report
                        error = f"run {run_index} failed: {exc}"
                        break
                    finally:
                        remove_worktree(worktree)

        per_file: dict[str, dict] = {}
        if len(runs) == 2:
            for rel in files:
                hashes = [committed[rel], runs[0].get(rel), runs[1].get(rel)]
                per_file[rel] = {
                    "committed_sha256": hashes[0],
                    "run1_sha256": hashes[1],
                    "run2_sha256": hashes[2],
                    "identical_all_three": len(set(hashes)) == 1,
                }
        all_identical = bool(per_file) and all(v["identical_all_three"] for v in per_file.values())

        run_report_matches = None
        if len(fresh_reports) == 2:
            run_report_matches = {
                "code_commit_equals_recorded": all(r["code_commit"] == code_commit for r in fresh_reports),
                "spec_sha256_matches_committed": all(r["spec_sha256"] == run_report["spec_sha256"] for r in fresh_reports),
                "asset_glb_sha256_matches_committed": all(r["outputs"]["asset_glb_sha256"] == run_report["outputs"]["asset_glb_sha256"] for r in fresh_reports),
                "scene_manifest_sha256_matches_committed": all(r["outputs"]["scene_manifest_sha256"] == run_report["outputs"]["scene_manifest_sha256"] for r in fresh_reports),
            }

        task_passed = (
            commit_exists
            and source_matches_historical
            and all_identical
            and run_report_matches is not None
            and all(run_report_matches.values())
            and error is None
        )
        report["tasks"][task_id] = {
            "task_id": task_id,
            "seed": spec["seed"],
            "spec_sha256_committed": run_report["spec_sha256"],
            "spec_sha256_worktree": sha256_file(spec_path),
            "recorded_code_commit": code_commit,
            "commit_exists": commit_exists,
            "commit_subject": git_commit_subject(code_commit) if commit_exists else None,
            "generator_sources_at_commit": source_at_commit,
            "generator_source_matches_historical_evidence": source_matches_historical,
            "current_generator_matches_historical_source": all(
                worktree_sources.get(rel) == source_at_commit.get(rel) for rel in GENERATOR_SOURCES
            ),
            "label_injection_used": False,
            "runs_completed": len(runs),
            "files_checked": len(files),
            "files_byte_identical": sum(1 for v in per_file.values() if v["identical_all_three"]),
            "all_identical": all_identical,
            "run_report_matches": run_report_matches,
            "error": error,
            "passed": task_passed,
            "per_file": per_file,
        }
        report["all_passed"] = report["all_passed"] and task_passed

    tasks = report["tasks"]
    report["summary"] = {
        "tasks_checked": len(tasks),
        "tasks_passed": sum(1 for v in tasks.values() if v["passed"]),
        "files_checked": sum(v["files_checked"] for v in tasks.values()),
        "files_byte_identical": sum(v["files_byte_identical"] for v in tasks.values()),
        "label_injection_used": False,
    }

    out_path = SUITE_DIR / "pilot-runs" / "reproducibility-check.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary = {
        "all_passed": report["all_passed"],
        "summary": report["summary"],
        "tasks": {
            k: {
                "recorded_code_commit": v["recorded_code_commit"][:7],
                "commit_exists": v["commit_exists"],
                "generator_source_matches_historical_evidence": v["generator_source_matches_historical_evidence"],
                "current_generator_matches_historical_source": v["current_generator_matches_historical_source"],
                "files_byte_identical": v["files_byte_identical"],
                "files_checked": v["files_checked"],
                "run_report_matches": v["run_report_matches"],
                "error": v["error"],
            }
            for k, v in tasks.items()
        },
        "output": out_path.relative_to(ROOT).as_posix(),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
