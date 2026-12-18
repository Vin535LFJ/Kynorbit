#!/usr/bin/env python3
"""C-001 pilot reproducibility evidence (rework for rubric dimension `reproducibility`).

For each first-round pilot task (T01, T04, T05) this script:
  1. reads the committed pilot package (scene.json, assets/*.asset.json, GLB, quality report,
     task_result.json, assertions.json) and the recorded code_commit from run_report.json;
  2. regenerates the package **twice** into fresh temporary directories with the frozen task
     spec + seed (using the same recorded code_commit label so provenance fields match);
  3. compares byte-for-byte SHA-256 of every committed file (excluding run_report.json, which
     embeds a timestamp) against both regenerated copies;
  4. writes pilot-runs/reproducibility-check.json with per-file hashes and pass/fail flags.

Exit code 0 only if every file of every task matches the committed pilot package byte-for-byte
in both fresh runs. Pure stdlib; run from anywhere:
  python kynorbit-lab/scripts/c001_reproducibility.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "scripts"))
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

import c001_task_suite as suite  # noqa: E402

SUITE_DIR = ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_TASKS = ["T01", "T04", "T05"]
EXCLUDED = {"run_report.json"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def list_files(base: Path) -> list[str]:
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and p.name not in EXCLUDED)


def git_head() -> str | None:
    try:
        import subprocess

        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True, timeout=5).stdout.strip()
    except Exception:
        return None


def main() -> int:
    report: dict = {
        "schema_version": 1,
        "kind": "c001_pilot_reproducibility_check",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repo_head": git_head(),
        "method": "regenerate each pilot task twice into fresh temp dirs from frozen task spec + seed via c001_task_suite.run_task (same recorded code_commit label); compare SHA-256 byte-for-byte with committed pilot package (run_report.json excluded: it embeds generated_at)",
        "excluded_files": sorted(EXCLUDED),
        "tasks": {},
        "all_passed": True,
    }
    for task_id in PILOT_TASKS:
        pilot_dir = SUITE_DIR / "pilot-runs" / f"C001-{task_id}"
        run_report = json.loads((pilot_dir / "run_report.json").read_text(encoding="utf-8"))
        code_commit = run_report["code_commit"]
        spec_path = SUITE_DIR / "tasks" / f"C001-{task_id}.task.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        files = list_files(pilot_dir)
        committed = {rel: sha256_file(pilot_dir / rel) for rel in files}

        runs = []
        with tempfile.TemporaryDirectory() as tmp:
            for run_index in (1, 2):
                out = Path(tmp) / f"run{run_index}" / f"C001-{task_id}"
                suite.run_task(task_id, out, SUITE_DIR, code_commit)
                runs.append({rel: sha256_file(out / rel) for rel in files})

        per_file = {}
        for rel in files:
            hashes = [committed[rel], runs[0].get(rel), runs[1].get(rel)]
            per_file[rel] = {
                "committed_sha256": hashes[0],
                "run1_sha256": hashes[1],
                "run2_sha256": hashes[2],
                "identical_all_three": len(set(hashes)) == 1,
            }
        all_identical = all(v["identical_all_three"] for v in per_file.values())
        report["tasks"][f"C001-{task_id}"] = {
            "task_id": f"C001-{task_id}",
            "seed": spec["seed"],
            "spec_sha256": sha256_file(spec_path),
            "recorded_code_commit": code_commit,
            "files_checked": len(files),
            "files_byte_identical": sum(1 for v in per_file.values() if v["identical_all_three"]),
            "all_identical": all_identical,
            "outputs_hashes_match_run_report": {
                "asset_glb_sha256": runs[0].get("assets/" + Path(run_report["outputs"]["asset_glb"]).name) == run_report["outputs"]["asset_glb_sha256"],
                "scene_manifest_sha256": runs[0].get("scene.json") == run_report["outputs"]["scene_manifest_sha256"],
            },
            "per_file": per_file,
        }
        report["all_passed"] = report["all_passed"] and all_identical

    out_path = SUITE_DIR / "pilot-runs" / "reproducibility-check.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary = {
        "all_passed": report["all_passed"],
        "tasks": {k: {"files_checked": v["files_checked"], "files_byte_identical": v["files_byte_identical"], "all_identical": v["all_identical"]} for k, v in report["tasks"].items()},
        "output": out_path.relative_to(ROOT).as_posix(),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
