#!/usr/bin/env python3
"""Validate Kynorbit program registries and required initialization files (stdlib only)."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md", "START_HERE.md", "AGENTS.md", "00-program/CHARTER.md",
    "00-program/SCOPE.md", "01-knowledge/TECHNOLOGY-MAP.md",
    "02-architecture/REFERENCE-ARCHITECTURE.md",
    "03-projects/PROJECT-REGISTRY.json", "03-projects/PROJECT-STATUS.json",
    "04-experiments/EXPERIMENT-REGISTRY.json", "05-datasets/DATASET-REGISTRY.json",
    "06-quality/ACCEPTANCE-GATES.md", "08-operations/AI-WORKFLOW.md",
]
errors: list[str] = []
checks: list[str] = []

def load_json(rel: str):
    p = ROOT / rel
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"JSON parse failed: {rel}: {exc}")
        return None

for rel in REQUIRED:
    if (ROOT / rel).is_file():
        checks.append(f"required file: {rel}")
    else:
        errors.append(f"missing required file: {rel}")

projects_doc = load_json("03-projects/PROJECT-REGISTRY.json")
project_status = load_json("03-projects/PROJECT-STATUS.json")
experiments_doc = load_json("04-experiments/EXPERIMENT-REGISTRY.json")
datasets_doc = load_json("05-datasets/DATASET-REGISTRY.json")

project_ids = set()
project_slugs = set()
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
    checks.append(f"project registry: {len(project_ids)} projects")

if project_status and projects_doc:
    if project_status.get("project_id") != projects_doc.get("program", {}).get("id"):
        errors.append("program status project_id does not match registry program.id")
    checks.append("program status mapping")

exp_ids = set()
dataset_ids = set()
if datasets_doc:
    for ds in datasets_doc.get("datasets", []):
        did = ds.get("id")
        if not did or did in dataset_ids:
            errors.append(f"missing or duplicate dataset id: {did}")
        dataset_ids.add(did)
    checks.append(f"dataset registry: {len(dataset_ids)} datasets")

if experiments_doc:
    for exp in experiments_doc.get("experiments", []):
        eid = exp.get("id")
        if not eid or eid in exp_ids:
            errors.append(f"missing or duplicate experiment id: {eid}")
        exp_ids.add(eid)
        owner = exp.get("coordinating_project")
        target = exp.get("target_project")
        if owner not in project_ids:
            errors.append(f"unknown coordinating_project {owner} in {eid}")
        if target not in project_ids:
            errors.append(f"unknown target_project {target} in {eid}")
        for did in exp.get("dataset_ids", []):
            if did not in dataset_ids:
                errors.append(f"unknown dataset {did} referenced by {eid}")
        acceptance = exp.get("acceptance_file")
        if acceptance and not (ROOT / "04-experiments" / acceptance).is_file():
            errors.append(f"missing acceptance file for {eid}: {acceptance}")
    checks.append(f"experiment registry: {len(exp_ids)} experiments")

# Validate all Markdown relative links (ignore anchors and external links).
import re
link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
md_count = 0
for md in ROOT.rglob("*.md"):
    md_count += 1
    text = md.read_text(encoding="utf-8")
    for target in link_re.findall(text):
        target = target.strip().split("#", 1)[0]
        if not target or target.startswith(("http://", "https://", "mailto:", "tel:")):
            continue
        # Ignore link destinations with optional title or URL-encoded spaces; resolve local path.
        target = target.replace("%20", " ")
        candidate = (md.parent / target).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"link escapes repository: {md.relative_to(ROOT)} -> {target}")
            continue
        if not candidate.exists():
            errors.append(f"broken local Markdown link: {md.relative_to(ROOT)} -> {target}")
checks.append(f"markdown files scanned: {md_count}")

print("KYNORBIT PROGRAM VALIDATION")
print("=" * 32)
for c in checks:
    print(f"PASS  {c}")
if errors:
    print("\nERRORS")
    for e in errors:
        print(f"FAIL  {e}")
    print(f"\nRESULT: FAIL ({len(errors)} errors)")
    sys.exit(1)
print("\nRESULT: PASS")
