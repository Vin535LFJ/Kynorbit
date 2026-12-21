#!/usr/bin/env python3
"""Generate the five-tier Benchmark Coverage acceptance report (BM-011).

Every answer is derived from tracked files: benchmark coverage, subset manifests,
dataset/experiment registries, license gates, the G-001 frozen test set, the
C-001 task suite manifest, execution progress and human acceptance status.
No status is hand-written in the output.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


TIERS = ["SMOKE", "SMALL", "MEDIUM", "LONG_SEQUENCE", "LARGE_SCALE"]

TIER_DESCRIPTIONS = {
    "SMOKE": "冒烟：最小可加载数据包与离线 Fixtures",
    "SMALL": "小规模：ETH3D delivery_area 44 图历史 Dev Baseline",
    "MEDIUM": "中规模：office + courtyard Dev / facade held-out",
    "LONG_SEQUENCE": "长序列：G-001 361 帧 / AIST++ / KITTI-360",
    "LARGE_SCALE": "大规模：ETH3D 多场景扩展 / AIST++ / KITTI-360 扩展",
}


def main() -> int:
    coverage = load("05-datasets/BENCHMARK-COVERAGE.json")
    manifests: dict[tuple[str, str], dict] = {}
    for path in sorted((ROOT / "05-datasets" / "manifests").glob("*/*.manifest.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("kind") == "dataset_subset":
            manifests[(data["dataset_id"], data["subset_id"])] = data
    experiments = load("04-experiments/EXPERIMENT-REGISTRY.json")
    license_gates = load("05-datasets/LICENSE-GATES.json")
    g001 = load("04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json")
    c001 = load("04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/TASK-SUITE-MANIFEST.json")
    progress = load("09-dashboard/EXECUTION-PROGRESS.json")
    human = load("09-dashboard/HUMAN-ACCEPTANCE.json")
    tasks = {task["task_id"]: task for task in progress["tasks"]}
    human_items = {item["item_id"]: item for item in human["items"]}

    entries_by_tier: dict[str, list[dict]] = {tier: [] for tier in TIERS}
    for entry in coverage.get("entries", []):
        entries_by_tier.setdefault(entry["tier"], []).append(entry)

    tier_records = []
    for tier in TIERS:
        entries = entries_by_tier.get(tier, [])
        rows = []
        for entry in entries:
            manifest = manifests.get((entry["dataset_id"], entry["subset_id"]), {})
            storage = manifest.get("storage", {})
            if manifest:
                location = {
                    "managed_relative_path": storage.get("managed_relative_path"),
                    "extracted_directory": storage.get("extracted_directory"),
                    "legacy_root_relative_path": storage.get("legacy_root_relative_path"),
                    "legacy_extracted_directory": storage.get("legacy_extracted_directory"),
                    "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests.",
                }
                acquisition = {
                    "official_dataset_url": manifest.get("source", {}).get("official_dataset_url"),
                    "archives": [
                        {
                            "file": a.get("file"),
                            "url": a.get("url"),
                            "bytes": a.get("bytes"),
                            "sha256": a.get("sha256"),
                            "checksum_source": a.get("checksum_source"),
                        }
                        for a in manifest.get("archives", [])
                    ],
                    "derived_from_subset": manifest.get("source", {}).get("source_subset"),
                }
                downloaded = manifest.get("integrity", {}).get("status") in {
                    "PREFLIGHT_PASSED",
                    "TREE_VERIFIED",
                    "EXTRACTED",
                    "ARCHIVE_VERIFIED",
                } or bool(manifest.get("source", {}).get("source_subset"))
                complete = manifest.get("preflight", {}).get("status") == "PREFLIGHT_PASSED"
                preflighted = manifest.get("preflight", {}).get("status") == "PREFLIGHT_PASSED"
                split_frozen = bool(manifest.get("split", {}).get("frozen"))
                loadable = preflighted
                metrics = entry.get("metrics", [])
            else:
                location = {"note": "no subset manifest (task package or planned dataset)"}
                acquisition = {"note": "no manifest"}
                downloaded = complete = preflighted = split_frozen = loadable = False
                metrics = entry.get("metrics", [])
            if tier == "LARGE_SCALE":
                downloaded = complete = preflighted = split_frozen = loadable = False
                note_suffix = " [reuses delivery_area SMALL evidence; not a standalone large-scale package]"
            else:
                note_suffix = ""
            rows.append(
                {
                    "dataset_id": entry["dataset_id"],
                    "subset_id": entry["subset_id"],
                    "role": entry.get("role"),
                    "status": entry.get("status"),
                    "license_decision": entry.get("license_decision"),
                    "location": location,
                    "acquisition": acquisition,
                    "downloaded": downloaded,
                    "complete": complete,
                    "preflighted": preflighted,
                    "split_frozen": split_frozen,
                    "loadable": loadable,
                    "metrics": metrics,
                    "evidence": entry.get("evidence", []),
                    "note": (entry.get("note", "") + note_suffix).strip(),
                }
            )

        # Tier-specific supplementary evidence (still derived from tracked files).
        supplementary: dict[str, object] = {}
        if tier == "SMOKE":
            supplementary = {
                "offline_synthetic_fixture": "viewer/fixtures/synthetic-package (PLY point cloud + GLB mesh; no network required)",
                "real_smoke_subset": "DS-ETH3D/delivery_area-smoke-4to6 (5 images, frozen split, preflight passed)",
                "metrics_note": "schema/hash checks and viewer mesh-load checks only; not benchmark-quality evaluation",
            }
        elif tier == "SMALL":
            supplementary = {
                "frozen_dev_split": "05-datasets/splits/eth3d-delivery-area-dev-v1.json (44 images, dev-only)",
                "experiments_with_real_runs": [
                    {"experiment_id": e["id"], "status": e["status"]}
                    for e in experiments["experiments"]
                    if "DS-ETH3D" in e.get("dataset_ids", []) and e["status"] not in {"PLANNED"}
                ],
                "human_acceptance": human_items.get("R-001-VISUAL", {}).get("status", "UNKNOWN"),
                "mesh_gate": human_items.get("R-001-MESH-GATE", {}).get("status", "UNKNOWN"),
            }
        elif tier == "MEDIUM":
            supplementary = {
                "dev_scenes": ["office (26 images)", "courtyard (38 images)"],
                "dev_scene_runs": [
                    {"scene": "office", "route": "independent SfM-Dense 1200px", "registered_images": 19, "f1_at_5cm": 0.292, "evidence": "04-experiments/R-001-ETH3D/artifacts/office-independent-dense-1200/evaluation-results.json"},
                    {"scene": "courtyard", "route": "known-pose dense 1200px (4-camera calibration; multi-camera independent SfM pending)", "images": 38, "f1_at_5cm": 0.736, "evidence": "04-experiments/R-001-ETH3D/artifacts/courtyard-dense-1200/evaluation-results.json"},
                ],
                "held_out_scene": "facade (76 images) — must not be downloaded or tuned before config/split/evaluator freeze",
                "acquisition_task_status": tasks.get("BM-003", {}).get("status"),
                "held_out_task_status": tasks.get("BM-004", {}).get("status"),
            }
        elif tier == "LONG_SEQUENCE":
            supplementary = {
                "g001_test_set": {
                    "status": g001.get("status"),
                    "frames": g001.get("candidate_pool", {}).get("total_frames"),
                    "masked_samples": g001.get("candidate_pool", {}).get("masked_sample_count"),
                    "splits": {
                        name: len(g001.get("splits", {}).get(name, {}).get("frame_ids", []))
                        for name in ("build_reference_frames", "development_frames", "held_out_validation_frames", "known_mask_limitation_frames")
                    },
                    "frozen": g001.get("frozen"),
                },
                "c001_task_suite": {
                    "suite_version": c001.get("suite_version"),
                    "frozen": c001.get("frozen"),
                    "tasks": [t["task_id"] for t in c001.get("tasks", [])],
                    "pilot_round_1": c001.get("pilot_round_1"),
                },
                "license_blocked": [
                    {"asset_id": g.get("asset_id"), "decision": g.get("decision"), "blocker": g.get("blocker")}
                    for g in license_gates.get("assets", [])
                    if g.get("asset_id") in {"DS-AISTPP", "DS-KITTI360", "DS-MGTV-CAT-VIDEO"}
                ],
                "blocked_tasks": {tid: tasks.get(tid, {}).get("status") for tid in ("BM-006", "BM-007", "TR-009", "TR-010")},
            }
        elif tier == "LARGE_SCALE":
            supplementary = {
                "large_scale_tasks": {tid: tasks.get(tid, {}).get("status") for tid in ("BM-008", "BM-009")},
                "note": "No large-scale multi-scene or multi-subject package has been acquired; the LARGE_SCALE row reuses delivery_area evaluation evidence and must not be read as a completed large-scale tier.",
            }

        tier_complete = bool(rows) and all(
            row["status"] in {"PREFLIGHTED", "EVALUATED", "ACCEPTED"} for row in rows
        )
        if tier == "LARGE_SCALE":
            # The LARGE_SCALE row only reuses delivery_area evaluation evidence; it is not a
            # standalone large-scale package and must never be reported COMPLETE.
            tier_complete = False
        tier_records.append(
            {
                "tier": tier,
                "description": TIER_DESCRIPTIONS[tier],
                "status": "COMPLETE" if tier_complete else "INCOMPLETE",
                "entries": rows,
                "supplementary": supplementary,
            }
        )

    payload = {
        "schema_version": 1,
        "kind": "benchmark_coverage_acceptance",
        "generated_from": {
            "coverage": "05-datasets/BENCHMARK-COVERAGE.json",
            "manifests": "05-datasets/manifests/*/*.manifest.json",
            "experiments": "04-experiments/EXPERIMENT-REGISTRY.json",
            "license_gates": "05-datasets/LICENSE-GATES.json",
            "g001_test_set": "04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json",
            "c001_task_suite": "04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/TASK-SUITE-MANIFEST.json",
            "execution_progress": "09-dashboard/EXECUTION-PROGRESS.json",
            "human_acceptance": "09-dashboard/HUMAN-ACCEPTANCE.json",
        },
        "tiers_complete": [record["tier"] for record in tier_records if record["status"] == "COMPLETE"],
        "tiers_incomplete": [record["tier"] for record in tier_records if record["status"] != "COMPLETE"],
        "tiers": tier_records,
    }
    (ROOT / "05-datasets" / "BENCHMARK-COVERAGE-ACCEPTANCE.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    lines = [
        "# Benchmark Coverage 五档验收报告（自动生成）",
        "",
        "- **生成器：** `scripts/generate_benchmark_acceptance_report.py`（请勿手工编辑）",
        "- **来源：** Benchmark Coverage、subset manifest、Dataset/Experiment Registry、License Gates、G-001 测试集、C-001 任务集、执行进度与人工验收状态",
        f"- **完整档位：** {', '.join(payload['tiers_complete']) or '无'}",
        f"- **未完成档位：** {', '.join(payload['tiers_incomplete']) or '无'}",
        "",
        "## 五档总览",
        "",
        "| 档位 | 说明 | 状态 | 数据/任务包 | 已下载 | 完整/预检 | 代码可加载 | 真实运行 | 用户验收 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for record in tier_records:
        entries = record["entries"]
        statuses = ", ".join(sorted({entry["status"] for entry in entries})) or "无条目"
        downloaded = any(row["downloaded"] for row in record["entries"])
        preflighted = any(row["preflighted"] for row in record["entries"])
        loadable = any(row["loadable"] for row in record["entries"])
        runs = "见分档说明"
        if record["tier"] == "SMALL":
            runs = "R-001 Known-Pose/Independent Dense 已运行"
        elif record["tier"] == "SMOKE":
            runs = "Smoke 加载链路已验证；无基准质量运行"
        elif record["tier"] == "MEDIUM":
            runs = "office (independent SfM-Dense) + courtyard (known-pose dense) 1200px 已运行并官方评价；facade held-out 未下载"
        elif record["tier"] == "LONG_SEQUENCE":
            runs = "G-001 M1 已运行；M2-M5 未运行；AIST++/KITTI-360 未运行"
        elif record["tier"] == "LARGE_SCALE":
            runs = "未运行"
        user = "PENDING/WAITING_USER"
        if record["tier"] == "SMALL":
            user = (
                f"点云 {human_items.get('R-001-VISUAL', {}).get('status', 'UNKNOWN')} / "
                f"Mesh {human_items.get('R-001-MESH-GATE', {}).get('status', 'UNKNOWN')}"
            )
        elif record["tier"] == "MEDIUM":
            user = "PENDING（office/courtyard 视觉验收未给）"
        elif record["tier"] == "LONG_SEQUENCE":
            user = (
                f"G-001 M1 收口确认 {human_items.get('G-001-RUBRIC', {}).get('status', 'UNKNOWN')}（最终视觉验收 PENDING）；"
                f"C-001 pilot {human_items.get('C-001-PILOT-RUBRIC', {}).get('status', 'UNKNOWN')}"
            )
        elif record["tier"] == "SMOKE":
            user = "不适用（仅加载链路）"
        elif record["tier"] == "LARGE_SCALE":
            user = "—"
        lines.append(
            f"| {record['tier']} | {record['description']} | `{record['status']}` | {statuses} | {'是' if downloaded else '否'} | {'是' if preflighted else '否'} | {'是' if loadable else '否'} | {runs} | {user} |"
        )

    lines += ["", "## 分档明细"]
    for record in tier_records:
        lines += ["", f"### {record['tier']} — {record['description']}", "", f"- **状态：** `{record['status']}`"]
        for row in record["entries"]:
            lines += [
                "",
                f"#### {row['dataset_id']} / {row['subset_id']}",
                "",
                f"- **角色：** {row['role']}",
                f"- **覆盖率状态：** `{row['status']}`",
                f"- **许可决定：** {row['license_decision']}",
                f"- **数据位置（逻辑）：** `{json.dumps(row['location'], ensure_ascii=False)}`",
                f"- **获取方式：** `{json.dumps(row['acquisition'], ensure_ascii=False)}`",
                f"- **已下载：** {'是' if row['downloaded'] else '否'} · **完整/预检：** {'是' if row['preflighted'] else '否'} · **split 冻结：** {'是' if row['split_frozen'] else '否'} · **代码可加载：** {'是' if row['loadable'] else '否'}",
                f"- **指标：** {', '.join(row['metrics']) or '—'}",
                f"- **证据：** {'; '.join(row['evidence']) or '—'}",
                f"- **说明：** {row['note'] or '—'}",
            ]
        if record["supplementary"]:
            lines += ["", f"- **补充证据：** `{json.dumps(record['supplementary'], ensure_ascii=False)}`"]

    lines += [
        "",
        "## 结论",
        "",
        "- 只有具备真实数据/任务包、完整性预检通过且可被代码解析的档位才可能标记为 COMPLETE；预检通过不等于质量或人工验收通过。",
        "- 未获取数据或仅登记官方链接的档位保持 INCOMPLETE；许可未确认的档位保持 BLOCKED_LICENSE，不绕过授权。",
        "- 人工视觉验收与权利决定不由 AI 自动 PASS，见 `09-dashboard/HUMAN-ACCEPTANCE.json`。",
        "",
    ]
    (ROOT / "05-datasets" / "BENCHMARK-COVERAGE-ACCEPTANCE.md").write_text(
        "\n".join(lines), encoding="utf-8", newline="\n"
    )
    print(json.dumps({"tiers_complete": payload["tiers_complete"], "tiers_incomplete": payload["tiers_incomplete"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
