#!/usr/bin/env python3
"""Generate the compact Markdown dashboard from canonical JSON registries and live status files."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def main() -> int:
    projects = load("03-projects/PROJECT-REGISTRY.json")
    experiments = load("04-experiments/EXPERIMENT-REGISTRY.json")
    datasets = load("05-datasets/DATASET-REGISTRY.json")
    progress = load("09-dashboard/EXECUTION-PROGRESS.json")
    coverage = load("05-datasets/BENCHMARK-COVERAGE.json")
    gpu_jobs = load("09-dashboard/GPU-JOB-STATUS.json")
    human = load("09-dashboard/HUMAN-ACCEPTANCE.json")

    lines = [
        "# Generated Kynorbit Dashboard",
        "",
        "> Generated from the canonical JSON registries and status files. Do not hand-edit this file.",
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

    # Execution progress (tasks and phases)
    tasks = progress["tasks"]
    phases = sorted(progress["phases"], key=lambda item: item["order"])
    done = sum(1 for task in tasks if task["status"] == "DONE")
    lines += [
        "",
        "## Execution progress",
        "",
        f"- Updated: `{progress.get('updated_at', '')}` · branch `{progress.get('branch', '')}` · plan `{progress.get('plan_ref', '')}`",
        f"- Tasks DONE: **{done}/{len(tasks)}** ({done / len(tasks) * 100:.1f}%)" if tasks else "- Tasks DONE: 0",
        "",
        "| Phase | Name | DONE / Total | Status counts |",
        "|---|---|---:|---|",
    ]
    for phase in phases:
        phase_tasks = [task for task in tasks if task["phase_id"] == phase["phase_id"]]
        phase_done = sum(1 for task in phase_tasks if task["status"] == "DONE")
        counts: dict[str, int] = {}
        for task in phase_tasks:
            counts[task["status"]] = counts.get(task["status"], 0) + 1
        summary = ", ".join(f"{key}={value}" for key, value in sorted(counts.items()))
        lines.append(f"| {phase['phase_id']} | {phase['name']} | {phase_done}/{len(phase_tasks)} | {summary} |")

    # Benchmark coverage (data / integrity / experiment / license status)
    lines += [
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

    # Data integrity / preflight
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

    # Human acceptance / rights decisions
    lines += [
        "",
        "## Human acceptance and rights decisions",
        "",
        "| Item | Scope | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in human.get("items", []):
        lines.append(f"| `{item['item_id']}` | {item['scope']} | `{item['status']}` | {item['evidence']} |")

    # GPU / heavy jobs (CI skip = not run)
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
        "This dashboard reports registry and tracked status state, not live GitHub state. Verify each actual checkout and remote before acting. A skipped CI job counts as NOT RUN.",
        "",
    ]
    (ROOT / "09-dashboard/PROJECT-OVERVIEW.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("Generated 09-dashboard/PROJECT-OVERVIEW.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
