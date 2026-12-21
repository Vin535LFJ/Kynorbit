#!/usr/bin/env python3
"""Update execution progress: regenerate the Markdown tracker and print phase/total progress."""
from __future__ import annotations

import argparse
import json
from collections import Counter, OrderedDict
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESS_JSON = ROOT / "09-dashboard" / "EXECUTION-PROGRESS.json"
TRACKER_MD = ROOT / "00-program" / "EXECUTION-TRACKER-v0.3.md"

DONE_STATES = {"DONE"}
ACTIVE_STATES = {"IN_PROGRESS", "PARTIAL"}
BLOCKED_STATES = {"BLOCKED", "BLOCKED_LICENSE", "WAITING_USER", "DEFERRED"}


def render(progress: dict) -> str:
    tasks = progress["tasks"]
    phases = sorted(progress["phases"], key=lambda item: item["order"])
    counts = Counter(task["status"] for task in tasks)
    total = len(tasks)
    done = sum(1 for task in tasks if task["status"] in DONE_STATES)
    active = sum(1 for task in tasks if task["status"] in ACTIVE_STATES)
    ready = counts.get("READY", 0)
    blocked = sum(1 for task in tasks if task["status"] in BLOCKED_STATES)
    pct = (done / total * 100.0) if total else 0.0

    lines = [
        "# Kynorbit 执行进度看板 v0.3",
        "",
        "- **自动生成文件**：由 `scripts/update_progress.py` 根据 `09-dashboard/EXECUTION-PROGRESS.json` 生成，请勿手工改写状态。",
        f"- **更新时间**：{progress.get('updated_at', '')}",
        f"- **执行分支**：`{progress.get('branch', '')}`（基线 master `{progress.get('base_master', '')[:7]}`）",
        f"- **计划文件**：[EXECUTION-PLAN-v0.3.md](EXECUTION-PLAN-v0.3.md)；任务基线：[IMPLEMENTATION-BACKLOG-v0.2.md](IMPLEMENTATION-BACKLOG-v0.2.md)",
        "",
        "## 总体进度",
        "",
        f"- 任务总数：**{total}**",
        f"- 已完成 DONE：**{done}**（{pct:.1f}%）",
        f"- 进行中/部分完成：**{active}**",
        f"- 就绪待执行 READY：**{ready}**",
        f"- 阻塞/等待用户/延后：**{blocked}**",
        f"- 状态分布：`{dict(sorted(counts.items()))}`",
        "",
        "## 分阶段进度",
        "",
        "| 阶段 | 名称 | 完成/总数 | 进度 | 状态分布 |",
        "|---|---|---:|---:|---|",
    ]
    for phase in phases:
        phase_tasks = [task for task in tasks if task["phase_id"] == phase["phase_id"]]
        phase_done = sum(1 for task in phase_tasks if task["status"] in DONE_STATES)
        phase_counts = Counter(task["status"] for task in phase_tasks)
        phase_pct = (phase_done / len(phase_tasks) * 100.0) if phase_tasks else 0.0
        lines.append(
            f"| {phase['phase_id']} | {phase['name']} | {phase_done}/{len(phase_tasks)} | {phase_pct:.0f}% | `{dict(sorted(phase_counts.items()))}` |"
        )

    lines.extend(["", "## 任务明细", "", "| 阶段 | Task ID | 任务 | 状态 | 证据 | 备注 |", "|---|---|---|---|---|---|"])
    for phase in phases:
        for task in [item for item in tasks if item["phase_id"] == phase["phase_id"]]:
            evidence = "; ".join(task.get("evidence", [])) or "-"
            notes = (task.get("notes") or "-").replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| {task['phase_id']} | {task['task_id']} | {task['title']} | `{task['status']}` | {evidence} | {notes} |"
            )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", default=None, help="Task ID to update")
    parser.add_argument("--status", default=None, help="New status")
    parser.add_argument("--evidence", action="append", default=None, help="Evidence entry (repeatable)")
    parser.add_argument("--note", default=None, help="Replace notes")
    parser.add_argument("--append-note", default=None, help="Append to notes")
    args = parser.parse_args()

    progress = json.loads(PROGRESS_JSON.read_text(encoding="utf-8"))
    if args.task:
        task = next((item for item in progress["tasks"] if item["task_id"] == args.task), None)
        if task is None:
            raise SystemExit(f"unknown task: {args.task}")
        if args.status:
            task["status"] = args.status
        if args.evidence:
            for entry in args.evidence:
                if entry not in task["evidence"]:
                    task["evidence"].append(entry)
        if args.note is not None:
            task["notes"] = args.note
        if args.append_note:
            task["notes"] = (task.get("notes", "") + " " + args.append_note).strip()

    progress["updated_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
    PROGRESS_JSON.write_text(json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    TRACKER_MD.write_text(render(progress), encoding="utf-8", newline="\n")

    tasks = progress["tasks"]
    done = sum(1 for task in tasks if task["status"] == "DONE")
    print(f"overall: {done}/{len(tasks)} DONE ({done / len(tasks) * 100:.1f}%)")
    for phase in sorted(progress["phases"], key=lambda item: item["order"]):
        phase_tasks = [task for task in tasks if task["phase_id"] == phase["phase_id"]]
        phase_done = sum(1 for task in phase_tasks if task["status"] == "DONE")
        print(f"  {phase['phase_id']}: {phase_done}/{len(phase_tasks)} DONE - {phase['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
