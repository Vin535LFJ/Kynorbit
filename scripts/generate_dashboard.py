#!/usr/bin/env python3
"""Generate a compact Markdown dashboard from canonical JSON registries."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
projects = json.loads((ROOT / "03-projects/PROJECT-REGISTRY.json").read_text(encoding="utf-8"))
experiments = json.loads((ROOT / "04-experiments/EXPERIMENT-REGISTRY.json").read_text(encoding="utf-8"))
datasets = json.loads((ROOT / "05-datasets/DATASET-REGISTRY.json").read_text(encoding="utf-8"))
lines = ["# Generated Kynorbit Dashboard", "", "> Generated from the canonical JSON registries. Do not hand-edit this file.", "", "## Projects", "", "| ID | Project | Repository | Lifecycle | Role |", "|---|---|---|---|---|"]
for p in projects["projects"]:
    lines.append(f"| `{p['id']}` | {p['name']} | `{p['repository']}` | `{p['lifecycle']}` | {p['role']} |")
lines += ["", "## Experiments", "", "| ID | Name | Status | Target | Datasets |", "|---|---|---|---|---|"]
for e in experiments["experiments"]:
    lines.append(f"| `{e['id']}` | {e['name']} | `{e['status']}` | `{e['target_project']}` | {', '.join(e['dataset_ids']) or '—'} |")
lines += ["", "## Datasets", "", "| ID | Name | Download | License |", "|---|---|---|---|"]
for d in datasets["datasets"]:
    lines.append(f"| `{d['id']}` | {d['name']} | `{d['download_status']}` | `{d['license_status']}` |")
lines += ["", "## Program warning", "", "This dashboard reports registry state, not live GitHub state. Verify each actual checkout and remote before acting.", ""]
(ROOT / "09-dashboard/PROJECT-OVERVIEW.md").write_text("\n".join(lines), encoding="utf-8")
print("Generated 09-dashboard/PROJECT-OVERVIEW.md")
