#!/usr/bin/env python3
"""Generate the compact dashboard from canonical registries and evidence files."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def main() -> int:
    projects = load("03-projects/PROJECT-REGISTRY.json")
    experiments = load("04-experiments/EXPERIMENT-REGISTRY.json")
    datasets = load("05-datasets/DATASET-REGISTRY.json")
    coverage = load("05-datasets/BENCHMARK-COVERAGE.json")
    gpu_jobs = load("09-dashboard/GPU-JOB-STATUS.json")
    human = load("09-dashboard/HUMAN-ACCEPTANCE.json")
    project_status = load("03-projects/PROJECT-STATUS.json")

    lines = [
        "# Generated Kynorbit Dashboard",
        "",
        "> Generated from canonical registries and evidence/status files. Do not hand-edit.",
        "",
        "## Projects",
        "",
        "| ID | Project | Repository | Lifecycle | Role |",
        "|---|---|---|---|---|",
    ]
    for p in projects["projects"]:
        lines.append(f"| `{p['id']}` | {p['name']} | `{p['repository']}` | `{p['lifecycle']}` | {p['role']} |")

    lines += ["", "## Experiments", "", "| ID | Name | Status | Target | Datasets |", "|---|---|---|---|---|"]
    for e in experiments["experiments"]:
        lines.append(
            f"| `{e['id']}` | {e['name']} | `{e['status']}` | `{e['target_project']}` | {', '.join(e['dataset_ids']) or '—'} |"
        )

    lines += ["", "## Datasets", "", "| ID | Name | Download | License |", "|---|---|---|---|"]
    for d in datasets["datasets"]:
        lines.append(f"| `{d['id']}` | {d['name']} | `{d['download_status']}` | `{d['license_status']}` |")

    lines += [
        "",
        "## Active delivery",
        "",
        "- Stage and Gate: [00-program/DELIVERY-ROADMAP-v1.0.md](../00-program/DELIVERY-ROADMAP-v1.0.md)",
        "- Executable tasks: [00-program/ACTIVE-BACKLOG.md](../00-program/ACTIVE-BACKLOG.md)",
        "- Planning changes: [00-program/PLAN-CHANGELOG.md](../00-program/PLAN-CHANGELOG.md)",
        "",
        "## Benchmark coverage",
        "",
        "| Tier | Dataset / Subset | Role | Status | License decision | Evidence |",
        "|---|---|---|---|---|---|",
    ]
    for entry in coverage.get("entries", []):
        evidence = "; ".join(entry.get("evidence", [])) or "—"
        lines.append(
            f"| {entry.get('tier', '')} | `{entry.get('dataset_id', '')}/{entry.get('subset_id', '')}` | {entry.get('role', '')} | `{entry.get('status', '')}` | {entry.get('license_decision', '')} | {evidence} |"
        )

    lines += [
        "",
        "## Data integrity and preflight",
        "",
        "| Dataset / Subset | Version | Integrity | Preflight | Split frozen | Integrity report |",
        "|---|---|---|---|---|---|",
    ]
    manifest_paths = sorted((ROOT / "05-datasets" / "manifests").glob("*/*.manifest.json"))
    for path in manifest_paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("kind") != "dataset_subset":
            continue
        integrity = data.get("integrity", {})
        preflight = data.get("preflight", {})
        split = data.get("split", {})
        report = integrity.get("integrity_manifest_uri") or integrity.get("tree_manifest_uri") or "—"
        lines.append(
            f"| `{data.get('dataset_id', '')}/{data.get('subset_id', '')}` | {data.get('dataset_version', '')} | `{integrity.get('status', 'UNKNOWN')}` | `{preflight.get('status', 'NOT_RUN')}` | {split.get('frozen', False)} | {report} |"
        )

    lines += [
        "",
        "## Human acceptance and rights decisions",
        "",
        "| Item | Scope | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in human.get("items", []):
        lines.append(f"| `{item['item_id']}` | {item['scope']} | `{item['status']}` | {item['evidence']} |")

    lines += [
        "",
        "## GPU / heavy jobs",
        "",
        "| Job | Kind | CI status | Local status | Evidence |",
        "|---|---|---|---|---|",
    ]
    for job in gpu_jobs.get("jobs", []):
        lines.append(
            f"| `{job['job_id']}` | {job['kind']} | {job['ci_status']} | {job['local_status']} | {job['evidence']} |"
        )

    lines += [
        "",
        "## Program warning",
        "",
        "This dashboard summarizes tracked registries and evidence; it is not a live GitHub view. A skipped CI/GPU job counts as NOT RUN. Verify current branch, commit, PR and Actions before acting.",
        "",
    ]
    (ROOT / "09-dashboard/PROJECT-OVERVIEW.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    dashboard = project_status.get("delivery_dashboard")
    if dashboard:
        dashboard_path = ROOT / "docs/data/project-dashboard.json"
        dashboard_path.parent.mkdir(parents=True, exist_ok=True)
        dashboard_path.write_text(json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print("Generated docs/data/project-dashboard.json")
    print("Generated 09-dashboard/PROJECT-OVERVIEW.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
