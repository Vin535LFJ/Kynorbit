#!/usr/bin/env python3
"""Generate the machine-readable five-tier Benchmark Coverage matrix from repository evidence.

Statuses are derived from tracked manifests, integrity reports, license gates, the dataset
registry and the experiment registry. Nothing is hard-coded as acquired or accepted.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402

TIERS = ["SMOKE", "SMALL", "MEDIUM", "LONG_SEQUENCE", "LARGE_SCALE"]
CAPABILITIES = ["A", "B", "C", "D", "E"]
STATUS_ORDER = [
    "NOT_PLANNED",
    "PLANNED",
    "SOURCE_LINKED",
    "ACQUIRED",
    "VERIFIED",
    "PREFLIGHTED",
    "EVALUATED",
    "ACCEPTED",
    "BLOCKED_LICENSE",
    "WAITING_USER",
]


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def now() -> str:
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def derive_status(
    benchmark: dict[str, Any],
    ref: dict[str, Any],
    manifest: dict[str, Any] | None,
    integrity_report: dict[str, Any] | None,
    gates: dict[str, Any] | None,
    registry_entry: dict[str, Any] | None,
    experiments: list[dict[str, Any]],
) -> tuple[str, list[str], str]:
    evidence: list[str] = []
    subset_id = ref["subset_id"]
    dataset_id = ref["dataset_id"]

    if gates is not None:
        evidence.append(f"05-datasets/LICENSE-GATES.json#{gates['asset_id']}")
        if gates["gates"].get("data") == "BLOCKED" or gates["decision"].startswith("BLOCKED"):
            return "BLOCKED_LICENSE", evidence, gates.get("blocker") or "license gate blocked"

    if registry_entry is not None and registry_entry.get("license_status") in {
        "LEGAL_REVIEW_REQUIRED",
        "RESTRICTED",
        "PROHIBITED",
    }:
        evidence.append("05-datasets/DATASET-REGISTRY.json")
        return "BLOCKED_LICENSE", evidence, f"registry license_status={registry_entry.get('license_status')}"

    if manifest is None:
        evidence.append(f"missing manifest for {dataset_id}/{subset_id}")
        return "NOT_PLANNED", evidence, "no subset manifest"

    evidence.append(f"05-datasets/manifests/{dataset_id}/{subset_id}.manifest.json")
    integrity_status = manifest.get("integrity", {}).get("status", "UNVERIFIED")
    preflight_status = manifest.get("preflight", {}).get("status", "NOT_RUN")

    derived = bool(manifest.get("source", {}).get("source_subset")) if manifest else False
    if integrity_report is not None:
        evidence.append(f"05-datasets/reports/{dataset_id}/{subset_id}.integrity.json")
        lifecycle = integrity_report.get("lifecycle_state")
        if lifecycle == "RESOLVABLE" and derived:
            return "PREFLIGHTED", evidence, "derived subset preflighted; parent experiment results do not transfer"
        if lifecycle == "RESOLVABLE":
            evaluated = [
                experiment
                for experiment in experiments
                if dataset_id in (experiment.get("dataset_ids") or [])
                and "EVALUATED" in str(experiment.get("status", "")).upper()
            ]
            if evaluated:
                evidence.extend(f"04-experiments/EXPERIMENT-REGISTRY.json#{item['id']}" for item in evaluated)
                if any("VISUAL_ACCEPTANCE_PENDING" in str(item.get("status", "")) for item in evaluated):
                    return "WAITING_USER", evidence, "numeric evaluation exists; human visual acceptance pending"
                return "EVALUATED", evidence, "experiment evaluated on this dataset"
            return "PREFLIGHTED", evidence, "integrity report lifecycle RESOLVABLE"
        if lifecycle in {"ARCHIVE_VERIFIED", "EXTRACTED", "TREE_VERIFIED"}:
            return "VERIFIED", evidence, f"integrity lifecycle {lifecycle}"
        if lifecycle == "FAILED":
            return "PLANNED", evidence, "integrity pipeline reported FAILED"

    if preflight_status.startswith("PREFLIGHT_PASSED"):
        return "PREFLIGHTED", evidence, f"manifest preflight {preflight_status}"
    if integrity_status in {"SOURCE_METADATA_CHECKED"}:
        return "SOURCE_LINKED", evidence, "official URL and expected bytes checked; not acquired"
    if integrity_status in {"LOCAL_HASH_PINNED", "PUBLISHED_CHECKSUM_VERIFIED", "ARCHIVE_TESTED", "EXTRACTED_TREE_VERIFIED"}:
        return "ACQUIRED", evidence, f"archives pinned ({integrity_status}) but preflight not run"
    return "PLANNED", evidence, "manifest exists without acquisition evidence"


def main() -> int:
    manifests: dict[tuple[str, str], dict[str, Any]] = {}
    for path in sorted((ROOT / "05-datasets" / "manifests").glob("*/*.manifest.json")):
        data = load(path)
        if data.get("kind") != "dataset_subset":
            continue
        manifests[(data.get("dataset_id", ""), data.get("subset_id", ""))] = data

    benchmarks: dict[str, dict[str, Any]] = {}
    for path in sorted((ROOT / "05-datasets" / "benchmarks").glob("*.benchmark.json")):
        data = load(path)
        errors = contracts.validate_manifest(data, "benchmark_definition") + contracts.validate_benchmark_semantics(data)
        if errors:
            raise SystemExit(f"invalid benchmark definition {path}: {errors}")
        benchmarks[data["tier"]] = data

    license_gates = {item["asset_id"]: item for item in load(ROOT / "05-datasets" / "LICENSE-GATES.json")["assets"]}
    registry = {item["id"]: item for item in load(ROOT / "05-datasets" / "DATASET-REGISTRY.json")["datasets"]}
    experiments = load(ROOT / "04-experiments" / "EXPERIMENT-REGISTRY.json")["experiments"]

    entries: list[dict[str, Any]] = []
    for tier in TIERS:
        benchmark = benchmarks.get(tier)
        if benchmark is None:
            entries.append(
                {
                    "tier": tier,
                    "benchmark_id": None,
                    "dataset_id": None,
                    "subset_id": None,
                    "status": "NOT_PLANNED",
                    "evidence": [],
                    "note": "no benchmark definition file",
                }
            )
            continue
        for ref in benchmark["dataset_refs"]:
            key = (ref["dataset_id"], ref["subset_id"])
            manifest = manifests.get(key)
            report_path = ROOT / "05-datasets" / "reports" / ref["dataset_id"] / f"{ref['subset_id']}.integrity.json"
            integrity_report = load(report_path) if report_path.is_file() else None
            gates = license_gates.get(ref["dataset_id"])
            status, evidence, note = derive_status(
                benchmark,
                ref,
                manifest,
                integrity_report,
                gates,
                registry.get(ref["dataset_id"]),
                experiments,
            )
            entries.append(
                {
                    "tier": tier,
                    "benchmark_id": benchmark["benchmark_id"],
                    "dataset_id": ref["dataset_id"],
                    "subset_id": ref["subset_id"],
                    "dataset_version": ref["dataset_version"],
                    "role": ref["role"],
                    "status": status,
                    "metrics": [metric["name"] for metric in benchmark["evaluation_protocol"]["metrics"]],
                    "pooling": benchmark["evaluation_protocol"]["pooling"],
                    "license_decision": gates["decision"] if gates else "UNKNOWN",
                    "evidence": evidence,
                    "note": note,
                }
            )

    capability_matrix = []
    for tier in TIERS:
        benchmark = benchmarks.get(tier)
        for capability in CAPABILITIES:
            tier_entries = [item for item in entries if item["tier"] == tier and item["dataset_id"]]
            declared = bool(benchmark and capability in benchmark["capabilities"])
            statuses = [item["status"] for item in tier_entries]
            if not declared:
                status = "NOT_PLANNED"
            elif not tier_entries:
                status = "NOT_PLANNED"
            elif all(item == "BLOCKED_LICENSE" for item in statuses):
                status = "BLOCKED_LICENSE"
            else:
                status = min(statuses, key=lambda value: STATUS_ORDER.index(value))
            capability_matrix.append(
                {
                    "tier": tier,
                    "capability": capability,
                    "declared_in_benchmark": declared,
                    "status": status,
                }
            )

    summary = {status: sum(1 for item in entries if item["status"] == status) for status in STATUS_ORDER}
    coverage = {
        "schema_version": 1,
        "kind": "benchmark_coverage",
        "generated_at": now(),
        "generator": "scripts/generate_benchmark_coverage.py",
        "status_vocabulary": STATUS_ORDER,
        "tiers": TIERS,
        "entries": entries,
        "capability_matrix": capability_matrix,
        "summary": summary,
    }
    (ROOT / "05-datasets" / "BENCHMARK-COVERAGE.json").write_text(
        json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    lines = [
        "# Benchmark Coverage Matrix（自动生成）",
        "",
        "- **生成器**：`scripts/generate_benchmark_coverage.py`（请勿手工编辑）",
        f"- **生成时间**：{coverage['generated_at']}",
        "- **状态来源**：subset manifest、Integrity Manifest、许可门禁、Dataset Registry、Experiment Registry",
        f"- **状态统计**：`{json.dumps(summary, ensure_ascii=False)}`",
        "",
        "## 档位 × 数据集",
        "",
        "| 档位 | Dataset / Subset | 角色 | 状态 | 许可决定 | 指标 | 证据 | 说明 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in entries:
        metrics = ", ".join(item.get("metrics", [])) or "-"
        evidence = "<br>".join(item.get("evidence", [])) or "-"
        lines.append(
            f"| {item['tier']} | {item.get('dataset_id') or '-'} / {item.get('subset_id') or '-'} | {item.get('role', '-')} | "
            f"`{item['status']}` | {item.get('license_decision', '-')} | {metrics} | {evidence} | {item.get('note', '-')} |"
        )
    lines.extend(["", "## 档位 × A–E 能力", "", "| 档位 | 能力 | 在 Benchmark 中声明 | 状态 |", "|---|---|---|---|"])
    for item in capability_matrix:
        lines.append(
            f"| {item['tier']} | {item['capability']} | {'是' if item['declared_in_benchmark'] else '否'} | `{item['status']}` |"
        )
    lines.extend(
        [
            "",
            "## 判定规则",
            "",
            "- `BLOCKED_LICENSE`：许可门禁或 Registry 许可状态阻断。",
            "- `WAITING_USER`：数值评价已完成，但用户视觉验收未给出。",
            "- `PREFLIGHTED` / `VERIFIED` / `ACQUIRED`：分别对应 Integrity Manifest 的 `RESOLVABLE`、中间生命周期、仅归档哈希固定。",
            "- `SOURCE_LINKED`：只核对了官方 URL 与预期字节数，尚未获取。",
            "- `PLANNED` / `NOT_PLANNED`：只有清单或完全没有登记。",
            "",
        ]
    )
    (ROOT / "05-datasets" / "BENCHMARK-COVERAGE.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    print(json.dumps({"entries": len(entries), "summary": summary}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
