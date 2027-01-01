#!/usr/bin/env python3
"""Validate Kynorbit program registries and required initialization files (stdlib only)."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md", "START_HERE.md", "AGENTS.md", "00-program/CHARTER.md",
    "00-program/SCOPE.md", "00-program/PROJECT-STRATEGY-v1.0.md",
    "00-program/ARCHITECTURE-BLUEPRINT-v0.2.md", "00-program/DELIVERY-ROADMAP-v1.0.md",
    "00-program/ACTIVE-BACKLOG.md", "00-program/DEVELOPMENT-WORKFLOW-v1.0.md",
    "00-program/PLAN-CHANGELOG.md", "00-program/GOAL-BASELINE-v1.0.md",
    "00-program/goal-baseline.json", "00-program/TECHNICAL-BENCHMARK-BASELINE-v1.0.md",
    "06-quality/evaluation-protocol-v1.0.json",
    "schemas/goal-baseline.schema.json", "schemas/evaluation-protocol.schema.json",
    "01-knowledge/INDEX.md",
    "01-knowledge/ENGINEERING-LESSONS.md", "01-knowledge/TECHNOLOGY-MAP.md",
    "02-architecture/REFERENCE-ARCHITECTURE.md",
    "03-projects/PROJECT-REGISTRY.json", "03-projects/PROJECT-STATUS.json",
    "04-experiments/EXPERIMENT-REGISTRY.json", "05-datasets/DATASET-REGISTRY.json",
    "06-quality/ACCEPTANCE-GATES.md", "08-operations/AI-WORKFLOW.md",
    "kynorbit-lab/README.md", "kynorbit-lab/START_HERE.md", "kynorbit-lab/AGENTS.md",
    "kynorbit-lab/PROJECT_STATUS.json", "kynorbit-lab/pyproject.toml",
    "kynorbit-lab/scripts/check_environment.py", "kynorbit-lab/scripts/download_eth3d.py",
    "kynorbit-lab/scripts/validate_r001_dataset.py",
    "kynorbit-lab/scripts/run_colmap_sparse.py",
    "kynorbit-lab/scripts/prepare_r001_ground_truth_mlp.py",
    "kynorbit-lab/scripts/run_r001_mvs.py",
    "kynorbit-lab/tests/test_download_eth3d.py",
    "kynorbit-lab/tests/test_validate_r001_dataset.py",
    "kynorbit-lab/tests/test_run_colmap_sparse.py",
    "kynorbit-lab/tests/test_prepare_r001_ground_truth_mlp.py",
    "kynorbit-lab/tests/test_run_r001_mvs.py",
    "kynorbit-lab/experiments/R-001-ETH3D/evaluator/Dockerfile",
    "kynorbit-lab/experiments/R-001-ETH3D/EXTERNAL-TOOLS.md",
]
errors: list[str] = []
checks: list[str] = []


def load_json(rel: str):
    path = ROOT / rel
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"JSON parse failed: {rel}: {exc}")
        return None


for rel in REQUIRED:
    if (ROOT / rel).is_file():
        checks.append(f"required file: {rel}")
    else:
        errors.append(f"missing required file: {rel}")

for retired in ("09-dashboard/EXECUTION-PROGRESS.json", "scripts/update_progress.py", "00-program/EXECUTION-TRACKER-v0.3.md"):
    if (ROOT / retired).exists():
        errors.append(f"retired execution tracker must not be used: {retired}")

projects_doc = load_json("03-projects/PROJECT-REGISTRY.json")
project_status = load_json("03-projects/PROJECT-STATUS.json")
lab_status = load_json("kynorbit-lab/PROJECT_STATUS.json")
experiments_doc = load_json("04-experiments/EXPERIMENT-REGISTRY.json")
datasets_doc = load_json("05-datasets/DATASET-REGISTRY.json")

project_ids: set[str] = set()
project_slugs: set[str] = set()
if projects_doc:
    for item in projects_doc.get("projects", []):
        pid = item.get("id")
        slug = item.get("repository")
        if not pid or pid in project_ids:
            errors.append(f"missing or duplicate project id: {pid}")
        project_ids.add(pid)
        if not slug or slug in project_slugs:
            errors.append(f"missing or duplicate repository slug: {slug}")
        project_slugs.add(slug)
        if item.get("lifecycle") in {"PLANNED", "DEFERRED"} and item.get("repository_url") is not None:
            errors.append(f"planned/deferred repo should not claim URL yet: {slug}")
        if item.get("repository_mode") == "MONOREPO_DIRECTORY":
            root_path = item.get("root_path")
            if not root_path or not (ROOT / root_path).is_dir():
                errors.append(f"monorepo project directory missing: {slug} -> {root_path}")
            if item.get("repository_url") is not None:
                errors.append(f"monorepo-staged project must not claim a standalone URL: {slug}")
    checks.append(f"project registry: {len(project_ids)} projects")

if project_status and projects_doc:
    if project_status.get("project_id") != projects_doc.get("program", {}).get("id"):
        errors.append("program status project_id does not match registry program.id")
    checks.append("program status mapping")

if lab_status:
    lab_record = next((p for p in (projects_doc or {}).get("projects", []) if p.get("id") == "KYN-LAB"), None)
    if lab_status.get("project_id") != "KYN-LAB":
        errors.append("Lab PROJECT_STATUS project_id must be KYN-LAB")
    if lab_record and lab_status.get("repository", {}).get("directory") != lab_record.get("root_path"):
        errors.append("Lab project status directory does not match the project registry")
    if lab_status.get("repository", {}).get("standalone_remote_created") is not False:
        errors.append("Lab standalone_remote_created must remain false until a real remote exists")
    checks.append("Lab project status mapping")

exp_ids: set[str] = set()
dataset_ids: set[str] = set()
if datasets_doc:
    for dataset in datasets_doc.get("datasets", []):
        did = dataset.get("id")
        if not did or did in dataset_ids:
            errors.append(f"missing or duplicate dataset id: {did}")
        dataset_ids.add(did)
    checks.append(f"dataset registry: {len(dataset_ids)} datasets")

if experiments_doc:
    for experiment in experiments_doc.get("experiments", []):
        eid = experiment.get("id")
        if not eid or eid in exp_ids:
            errors.append(f"missing or duplicate experiment id: {eid}")
        exp_ids.add(eid)
        owner = experiment.get("coordinating_project")
        target = experiment.get("target_project")
        if owner not in project_ids:
            errors.append(f"unknown coordinating_project {owner} in {eid}")
        if target not in project_ids:
            errors.append(f"unknown target_project {target} in {eid}")
        for did in experiment.get("dataset_ids", []):
            if did not in dataset_ids:
                errors.append(f"unknown dataset {did} referenced by {eid}")
        acceptance = experiment.get("acceptance_file")
        if acceptance and not (ROOT / "04-experiments" / acceptance).is_file():
            errors.append(f"missing acceptance file for {eid}: {acceptance}")
    checks.append(f"experiment registry: {len(exp_ids)} experiments")

if (ROOT / "templates/lab-repository").exists():
    errors.append("stale templates/lab-repository directory remains; use kynorbit-lab/")

# Validate all Markdown relative links (ignore anchors, external links and vendor/build directories).
import re
link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_MARKDOWN_DIRS = {".git", "node_modules", ".workbuddy-ai", "dist", "build", "__pycache__", ".venv", "venv"}
md_count = 0
for markdown in ROOT.rglob("*.md"):
    if any(part in SKIP_MARKDOWN_DIRS for part in markdown.relative_to(ROOT).parts):
        continue
    md_count += 1
    content = markdown.read_text(encoding="utf-8")
    for target in link_re.findall(content):
        target = target.strip().split("#", 1)[0]
        if not target or target.startswith(("http://", "https://", "mailto:", "tel:")):
            continue
        target = target.replace("%20", " ")
        candidate = (markdown.parent / target).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"link escapes repository: {markdown.relative_to(ROOT)} -> {target}")
            continue
        if not candidate.exists():
            errors.append(f"broken local Markdown link: {markdown.relative_to(ROOT)} -> {target}")
checks.append(f"markdown files scanned: {md_count}")

print("KYNORBIT PROGRAM VALIDATION")
print("=" * 32)
for check in checks:
    print(f"PASS  {check}")
if errors:
    print("\nERRORS")
    for error in errors:
        print(f"FAIL  {error}")
    print(f"\nRESULT: FAIL ({len(errors)} errors)")
    sys.exit(1)
print("\nRESULT: PASS")
