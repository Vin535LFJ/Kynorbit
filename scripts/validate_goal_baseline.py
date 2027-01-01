#!/usr/bin/env python3
"""Validate the G01-G12 goal baseline and its canonical evidence references."""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "00-program" / "goal-baseline.json"
SCHEMA = ROOT / "schemas" / "goal-baseline.schema.json"
PROTOCOL = ROOT / "06-quality" / "evaluation-protocol-v1.0.json"

EXPECTED_GOALS = {f"G{i:02d}" for i in range(1, 13)}
EXPECTED_PHASES = {
    "phase_1": {"G01", "G03", "G04", "G09"},
    "phase_2": {"G05", "G06", "G07", "G08"},
    "phase_3": {"G02", "G10"},
    "phase_4": {"G11", "G12"},
}
EXPECTED_STATUSES = {
    "ACHIEVED",
    "PARTIAL",
    "IN_PROGRESS",
    "PLANNED",
    "BLOCKED",
    "DEFERRED",
    "UNVERIFIED",
}
EXPECTED_TASK_STATUSES = {
    "TODO",
    "READY",
    "IN_PROGRESS",
    "DONE",
    "BLOCKED",
    "DEFERRED",
}
EXPECTED_FAMILIES = {
    "point_cloud",
    "mesh",
    "gaussian_splatting",
    "camera_pose",
    "resource_and_runtime",
}
EXPECTED_WORKSPACE_CHAIN = [
    "project",
    "dataset",
    "task",
    "experiment",
    "run",
    "artifact",
    "review",
    "delivery",
]
EXPECTED_FOUNDATION_GOALS = {"G04", "G09", "G11", "G12"}
GUIDANCE_CATEGORIES = {
    "parallel_work_packages": "可并行工作包",
    "hard_dependency_sequences": "硬依赖序列",
    "route_decisions": "技术路线选择",
    "real_data_or_gpu_work": "真实数据或 GPU 工作",
    "owner_acceptance_or_authorization": "负责人验收或授权",
}
GATE_DIMENSION_LABELS = {
    "functional_acceptance": "功能验收",
    "data_correctness": "数据正确性",
    "quality_evaluation": "质量评价",
    "test_coverage": "测试覆盖",
    "runtime_evidence": "实际运行证据",
    "performance_and_resources": "性能和资源成本",
    "license_and_provenance": "许可与来源",
    "documentation_and_status_sync": "文档和状态同步",
    "known_limitations": "已知限制",
    "owner_decisions": "用户需要作出的决定",
}

errors: list[str] = []
checks: list[str] = []


def check(condition: bool, message: str) -> None:
    if condition:
        checks.append(message)
    else:
        errors.append(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - exercised by malformed input
        errors.append(f"JSON parse failed: {path.relative_to(ROOT)}: {exc}")
        return {}
    if not isinstance(value, dict):
        errors.append(f"JSON root must be an object: {path.relative_to(ROOT)}")
        return {}
    return value


def require_path(rel: str, label: str) -> None:
    if not isinstance(rel, str) or not rel or "://" in rel or rel.startswith("#"):
        errors.append(f"{label} is not a repository-relative path: {rel!r}")
        return
    check((ROOT / rel).exists(), f"{label} exists: {rel}")


def unique(items: list[Any], label: str) -> None:
    check(len(items) == len(set(items)), f"{label} are unique")


def validate_schema_shape(schema: dict[str, Any], baseline: dict[str, Any]) -> None:
    check(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "Schema uses JSON Schema 2020-12")
    check(schema.get("type") == "object" and schema.get("additionalProperties") is False, "Goal schema is a closed object contract")
    required = set(schema.get("required", []))
    check(required == set(baseline), "Goal baseline keys exactly match schema required keys")
    props = schema.get("properties", {})
    check(props.get("schema_version", {}).get("const") == 1, "Goal schema fixes schema_version=1")
    check(props.get("kind", {}).get("const") == "goal_baseline", "Goal schema fixes kind=goal_baseline")


def validate_goals(baseline: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    goals = baseline.get("goals", [])
    goal_by_id = {g.get("id"): g for g in goals if isinstance(g, dict)}
    check(len(goals) == 12, "Goal baseline has exactly 12 goals")
    check(set(goal_by_id) == EXPECTED_GOALS, "Goal IDs are exactly G01-G12")
    unique([g.get("id") for g in goals], "Goal IDs")
    check(set(baseline.get("status_vocabulary", [])) == EXPECTED_STATUSES, "Goal status vocabulary matches the approved seven classes")

    for gid, goal in goal_by_id.items():
        check(goal.get("status") in EXPECTED_STATUSES, f"{gid} uses an approved status")
        check(isinstance(goal.get("maturity"), int) and 0 <= goal["maturity"] <= 5, f"{gid} maturity is in 0-5")
        for field in (
            "maturity_rationale",
            "definition",
            "user_problem",
            "expected_capabilities",
            "current_implementation",
            "evidence",
            "gaps",
            "acceptance_criteria",
            "risks",
            "data_license_risks",
            "next_step",
        ):
            check(bool(goal.get(field)), f"{gid} has non-empty {field}")
        for rel in goal.get("evidence", []):
            require_path(rel, f"{gid} evidence")

    check(goal_by_id.get("G10", {}).get("status") == "ACHIEVED", "G10 remains ACHIEVED only in its VS001 scope")
    check("VS001" in " ".join(goal_by_id.get("G10", {}).get("current_implementation", [])), "G10 achievement names its VS001 scope")
    for gid in ("G01", "G03", "G04", "G09"):
        check(goal_by_id.get(gid, {}).get("status") == "PARTIAL", f"{gid} remains PARTIAL")

    lines = baseline.get("lines", [])
    check(len(lines) == 4, "Goal baseline has four lines")
    unique([line.get("id") for line in lines], "Line IDs")
    line_goals = [gid for line in lines for gid in line.get("goals", [])]
    check(len(line_goals) == 12 and set(line_goals) == EXPECTED_GOALS, "Four lines cover G01-G12 exactly once")
    for line in lines:
        for gid in line.get("goals", []):
            check(goal_by_id.get(gid, {}).get("line") == line.get("id"), f"{gid} line matches its goal record")

    tasks = baseline.get("first_phase_backlog", [])
    task_by_id = {task.get("id"): task for task in tasks if isinstance(task, dict)}
    unique([task.get("id") for task in tasks], "Backlog task IDs")
    for task in tasks:
        tid = str(task.get("id", ""))
        check(bool(re.fullmatch(r"G(?:0[1-9]|1[0-2])-\d{2}", tid)), f"{tid} follows goal-task ID syntax")
        check(task.get("status") in EXPECTED_TASK_STATUSES, f"{tid} uses an approved task status")
        check(task.get("priority") in {"P0", "P1", "P2"}, f"{tid} uses an approved priority")
        for field in ("title", "prerequisites", "work", "outputs", "tests", "acceptance_criteria"):
            check(bool(task.get(field)), f"{tid} has non-empty {field}")
        for gid in task.get("goal_ids", []):
            check(gid in goal_by_id, f"{tid} references existing goal {gid}")
        for dependency in task.get("dependencies", []):
            check(dependency in task_by_id, f"{tid} dependency exists: {dependency}")

    for gid, goal in goal_by_id.items():
        for task_id in goal.get("next_task_ids", []):
            check(task_id in task_by_id, f"{gid} next task exists: {task_id}")
            if task_id in task_by_id:
                check(gid in task_by_id[task_id].get("goal_ids", []), f"{task_id} belongs to {gid}")
            check(
                str(task_id) in str(goal.get("next_step", "")),
                f"{gid} next_step names canonical task {task_id}",
            )

    for stage in baseline.get("stages", []):
        sid = stage.get("id")
        check(sid in EXPECTED_PHASES, f"Stage {sid} is an approved goal phase")
        check(set(stage.get("goals", [])) == EXPECTED_PHASES.get(sid, set()), f"{sid} maps to its approved goals")
        check(stage.get("gate_status") == "NOT_PASSED", f"{sid} does not claim a passed Gate")
        check(bool(stage.get("gate_criteria")) and bool(stage.get("exit_decision")), f"{sid} declares criteria and exit decision")
        dimensions = stage.get("gate_dimensions", {})
        check(
            isinstance(dimensions, dict) and set(dimensions) == set(GATE_DIMENSION_LABELS),
            f"{sid} declares exactly the ten required Gate dimensions",
        )
        for key in GATE_DIMENSION_LABELS:
            value = dimensions.get(key) if isinstance(dimensions, dict) else None
            check(isinstance(value, str) and bool(value.strip()), f"{sid} Gate dimension is non-empty: {key}")
        for field in ("risks", "cross_stage_constraints", "parallel_research_tasks"):
            value = stage.get(field)
            check(
                isinstance(value, list)
                and bool(value)
                and all(isinstance(item, str) and bool(item.strip()) for item in value),
                f"{sid} has non-empty {field}",
            )
    return goal_by_id, task_by_id


def validate_dependencies(baseline: dict[str, Any], goal_by_id: dict[str, dict[str, Any]]) -> None:
    dependencies = baseline.get("goal_dependencies", [])
    pairs = [(d.get("from"), d.get("to")) for d in dependencies if isinstance(d, dict)]
    check(len(dependencies) == 39, "Goal dependency graph contains the approved 39 edges")
    unique(pairs, "Goal dependency edges")
    adjacency: dict[str, set[str]] = defaultdict(set)
    incoming: dict[str, set[str]] = defaultdict(set)
    for dep in dependencies:
        src, dst = dep.get("from"), dep.get("to")
        check(src in goal_by_id and dst in goal_by_id, f"Dependency endpoints exist: {src}->{dst}")
        check(src != dst, f"Dependency is not a self-loop: {src}")
        check(bool(dep.get("reason")) and bool(dep.get("kind")), f"Dependency has kind/reason: {src}->{dst}")
        if src in goal_by_id and dst in goal_by_id:
            adjacency[src].add(dst)
            incoming[dst].add(src)

    for gid, goal in goal_by_id.items():
        declared = set(goal.get("depends_on", []))
        check(declared == incoming.get(gid, set()), f"{gid} depends_on matches dependency graph")

    indegree = {gid: len(incoming.get(gid, set())) for gid in EXPECTED_GOALS}
    queue = deque(gid for gid, degree in indegree.items() if degree == 0)
    visited: list[str] = []
    while queue:
        current = queue.popleft()
        visited.append(current)
        for target in adjacency.get(current, set()):
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
    check(len(visited) == len(EXPECTED_GOALS), "Goal dependency graph is acyclic")

    summary = (ROOT / "00-program" / "GOAL-BASELINE-v1.0.md").read_text(encoding="utf-8")
    match = re.search(
        r"按被依赖目标汇总如下：\n\n\| 目标 \| 直接前置目标 \|\n\|---\|---\|\n"
        r"((?:\| G\d{2} \|.*\|\n?)+)",
        summary,
    )
    check(match is not None, "Goal baseline Markdown dependency summary table is present")
    if match:
        actual_summary: dict[str, set[str]] = {}
        for row in match.group(1).strip().splitlines():
            cells = [cell.strip() for cell in row.strip("|").split("|")]
            if len(cells) == 2:
                actual_summary[cells[0]] = set() if cells[1] == "无" else set(re.findall(r"G\d{2}", cells[1]))
        expected_summary = {
            gid: set(goal.get("depends_on", []))
            for gid, goal in goal_by_id.items()
        }
        check(actual_summary == expected_summary, "Goal baseline Markdown dependency summary matches the canonical graph")


def validate_dependency_guidance(
    baseline: dict[str, Any],
    goal_by_id: dict[str, dict[str, Any]],
) -> None:
    guidance = baseline.get("dependency_guidance", {})
    check(isinstance(guidance, dict), "Dependency guidance is an object")
    if not isinstance(guidance, dict):
        return

    foundation = guidance.get("foundation_goals", [])
    check(
        isinstance(foundation, list)
        and len(foundation) == len(set(foundation))
        and set(foundation) == EXPECTED_FOUNDATION_GOALS,
        "Dependency guidance identifies G04/G09/G11/G12 as foundation goals",
    )
    seen_ids: set[str] = set()
    covered_goals: set[str] = set()
    for category in GUIDANCE_CATEGORIES:
        items = guidance.get(category)
        check(isinstance(items, list) and bool(items), f"Dependency guidance category is non-empty: {category}")
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                check(False, f"{category} guidance item is an object")
                continue
            item_id = item.get("id")
            goals = item.get("goals", [])
            description = item.get("description")
            check(isinstance(item_id, str) and bool(item_id.strip()), f"{category} guidance item has an id")
            check(item_id not in seen_ids, f"Dependency guidance item id is globally unique: {item_id}")
            if isinstance(item_id, str):
                seen_ids.add(item_id)
            check(
                isinstance(goals, list)
                and bool(goals)
                and len(goals) == len(set(goals))
                and all(goal in goal_by_id for goal in goals),
                f"{item_id} references unique existing goals",
            )
            check(isinstance(description, str) and bool(description.strip()), f"{item_id} has a description")
            if isinstance(goals, list):
                covered_goals.update(goal for goal in goals if goal in goal_by_id)
    check(covered_goals == EXPECTED_GOALS, "Dependency guidance covers G01-G12 across its work categories")

    route_goals = {
        goal
        for item in guidance.get("route_decisions", [])
        if isinstance(item, dict)
        for goal in item.get("goals", [])
    }
    check({"G05", "G08"}.issubset(route_goals), "Route decisions explicitly cover reconstruction and 3DGS choices")
    resource_goals = {
        goal
        for item in guidance.get("real_data_or_gpu_work", [])
        if isinstance(item, dict)
        for goal in item.get("goals", [])
    }
    check({"G05", "G06", "G07", "G08"}.issubset(resource_goals), "Real-data/GPU guidance covers G05-G08")
    owner_goals = {
        goal
        for item in guidance.get("owner_acceptance_or_authorization", [])
        if isinstance(item, dict)
        for goal in item.get("goals", [])
    }
    check(
        {"G05", "G08", "G10"}.issubset(owner_goals),
        "Owner acceptance/authorization guidance covers new runs and real end-to-end delivery",
    )


def validate_audit_branch_state(baseline: dict[str, Any]) -> None:
    snapshot = baseline.get("audit_snapshot", {})
    state = snapshot.get("branch_state_at_baseline", {})
    check(isinstance(state, dict), "Audit snapshot records branch state at baseline")
    if not isinstance(state, dict):
        return
    baseline_commit = snapshot.get("baseline_master_commit")
    check(state.get("local_branch") == "master", "Baseline audit was recorded on local master")
    check(state.get("head") == baseline_commit, "Baseline branch HEAD matches the audited master commit")
    check(state.get("origin_master") == baseline_commit, "Baseline origin/master matches the audited master commit")
    remote_branches = state.get("remote_branches", [])
    check(
        isinstance(remote_branches, list)
        and len(remote_branches) == len(set(remote_branches))
        and "master" in remote_branches,
        "Baseline remote branch inventory is unique and includes master",
    )
    check(state.get("ahead") == 0, "Baseline local master is not ahead of origin/master")
    check(state.get("behind") == 0, "Baseline local master is not behind origin/master")
    check(state.get("tracked_worktree") in {"CLEAN", "DIRTY"}, "Baseline tracked worktree state is classified")
    check(
        isinstance(state.get("worktree_note"), str) and bool(state["worktree_note"].strip()),
        "Baseline branch snapshot records a worktree note",
    )


def markdown_section(text: str, heading: str) -> str:
    match = re.search(
        rf"(?ms)^{re.escape(heading)}.*?(?=^##\s|\Z)",
        text,
    )
    return match.group(0) if match else ""


def validate_markdown_sync(
    baseline: dict[str, Any],
    goal_by_id: dict[str, dict[str, Any]],
) -> None:
    summary = (ROOT / "00-program" / "GOAL-BASELINE-v1.0.md").read_text(encoding="utf-8")

    table_match = re.search(
        r"(?m)^\| 目标 \| 状态 \| 成熟度 \| 已有实现与证据 \| 主要差距 \| 下一任务 \|$"
        r"\n^\|(?:\s*---:?\s*\|){6}$"
        r"\n((?:^\| \*\*G\d{2} .*\|$\n?)+)",
        summary,
    )
    check(table_match is not None, "Goal baseline Markdown status matrix is present")
    if table_match:
        actual_next_steps: dict[str, str] = {}
        for row in table_match.group(1).strip().splitlines():
            cells = [cell.strip() for cell in row.strip("|").split("|")]
            if len(cells) == 6:
                goal_match = re.match(r"\*\*(G\d{2})\b", cells[0])
                if goal_match:
                    actual_next_steps[goal_match.group(1)] = cells[5]
        expected_next_steps = {
            gid: goal.get("next_step", "")
            for gid, goal in goal_by_id.items()
        }
        check(
            actual_next_steps == expected_next_steps,
            "Goal baseline Markdown next-step column exactly matches JSON next_step values",
        )

    section_4 = markdown_section(summary, "## 4.")
    check(bool(section_4), "Goal baseline Markdown section 4 dependency guidance is present")
    if section_4:
        lines = section_4.splitlines()
        guidance_rows: list[tuple[str, str, tuple[str, ...], str]] = []
        for index, line in enumerate(lines):
            if line.strip() != "| 类别 | ID | 目标 | 说明 |":
                continue
            if index + 1 >= len(lines) or not re.fullmatch(r"\|(?:\s*---\s*\|){4}", lines[index + 1].strip()):
                continue
            for row in lines[index + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = [cell.strip() for cell in row.strip("|").split("|")]
                if len(cells) == 4:
                    guidance_rows.append(
                        (cells[0], cells[1], tuple(re.findall(r"G\d{2}", cells[2])), cells[3])
                    )
            break
        foundation_rows = [
            row for row in guidance_rows if row[1] == "foundation_goals"
        ]
        check(
            len(foundation_rows) == 1 and foundation_rows[0][0] == "基础目标",
            "Dependency guidance Markdown declares one foundation_goals row",
        )
        if foundation_rows:
            actual_foundation = set(foundation_rows[0][2])
            expected_foundation = set(baseline.get("dependency_guidance", {}).get("foundation_goals", []))
            check(
                actual_foundation == expected_foundation,
                "Dependency guidance Markdown foundation goals match JSON",
            )
            check(
                bool(foundation_rows[0][3]),
                "Dependency guidance Markdown foundation row has an explanation",
            )
        actual_guidance: dict[str, list[tuple[str, tuple[str, ...], str]]] = defaultdict(list)
        for category_label, item_id, goals, description in guidance_rows:
            if item_id == "foundation_goals":
                continue
            actual_guidance[category_label].append((item_id, tuple(sorted(goals)), description))
        expected_guidance: dict[str, list[tuple[str, tuple[str, ...], str]]] = {}
        for category, label in GUIDANCE_CATEGORIES.items():
            expected_guidance[label] = [
                (
                    item.get("id", ""),
                    tuple(sorted(item.get("goals", []))),
                    item.get("description", ""),
                )
                for item in baseline.get("dependency_guidance", {}).get(category, [])
            ]
        check(
            dict(actual_guidance) == expected_guidance,
            "Dependency guidance Markdown table exactly matches JSON guidance",
        )

    stage_header_matches: list[tuple[int, str]] = []
    for match in re.finditer(r"(?m)^####\s+.*$", summary):
        phase_match = re.search(r"(phase_[1-4])", match.group(0))
        if phase_match:
            stage_header_matches.append((match.start(), phase_match.group(1)))
    stage_blocks: dict[str, str] = {}
    for index, (start, phase_id) in enumerate(stage_header_matches):
        end = stage_header_matches[index + 1][0] if index + 1 < len(stage_header_matches) else len(summary)
        block = summary[start:end]
        first_line_end = block.find("\n")
        first_line_length = first_line_end if first_line_end >= 0 else len(block)
        next_heading = re.search(r"(?m)^#{1,3}\s", block[first_line_length:])
        if next_heading:
            block = block[:first_line_length + next_heading.start()]
        stage_blocks[phase_id] = block
    check(
        set(stage_blocks) == set(EXPECTED_PHASES),
        "Goal baseline Markdown contains one Gate detail block per overall phase",
    )
    for stage in baseline.get("stages", []):
        sid = stage.get("id", "")
        block = stage_blocks.get(sid, "")
        check(bool(block), f"Goal baseline Markdown Gate detail block exists: {sid}")
        if not block:
            continue
        dimensions = stage.get("gate_dimensions", {})
        block_lines = block.splitlines()
        dimension_rows: dict[str, str] = {}
        for index, line in enumerate(block_lines):
            if line.strip() != "| Gate 维度 | 出口要求与当前边界 |":
                continue
            if index + 1 >= len(block_lines) or not re.fullmatch(
                r"\|(?:\s*---:?\s*\|){2}",
                block_lines[index + 1].strip(),
            ):
                continue
            for row in block_lines[index + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = [cell.strip() for cell in row.strip("|").split("|")]
                if len(cells) == 2:
                    dimension_rows[cells[0]] = cells[1]
            break
        expected_dimensions = {
            label: dimensions.get(key, "") if isinstance(dimensions, dict) else ""
            for key, label in GATE_DIMENSION_LABELS.items()
        }
        check(
            dimension_rows == expected_dimensions,
            f"{sid} Markdown ten-dimension Gate table exactly matches JSON",
        )

        def markdown_bullets(heading: str) -> list[str]:
            for line_index, line in enumerate(block_lines):
                if line.strip() != heading:
                    continue
                cursor = line_index + 1
                while cursor < len(block_lines) and not block_lines[cursor].strip():
                    cursor += 1
                bullets: list[str] = []
                while cursor < len(block_lines):
                    bullet = re.fullmatch(r"-\s+(.+)", block_lines[cursor].strip())
                    if not bullet:
                        break
                    bullets.append(bullet.group(1).strip())
                    cursor += 1
                return bullets
            return []

        for field, heading in (
            ("risks", "**阶段风险**"),
            ("cross_stage_constraints", "**跨阶段约束**"),
            ("parallel_research_tasks", "**可并行研究任务**"),
        ):
            check(
                markdown_bullets(heading) == stage.get(field, []),
                f"{sid} Markdown {field} list exactly matches JSON",
            )


def validate_workspace_and_space(
    baseline: dict[str, Any],
    task_by_id: dict[str, dict[str, Any]],
) -> None:
    workspace = baseline.get("project_workspace_model", {})
    entity_types = workspace.get("entity_types", [])
    entity_ids = [entity.get("id") for entity in entity_types]
    check(entity_ids == EXPECTED_WORKSPACE_CHAIN, "Project workspace defines the eight entities in lifecycle order")

    relations = {(r.get("from"), r.get("to")) for r in workspace.get("relations", [])}
    expected_edges = {
        ("project", "dataset"),
        ("project", "task"),
        ("dataset", "experiment"),
        ("task", "experiment"),
        ("experiment", "run"),
        ("run", "artifact"),
        ("artifact", "review"),
        ("review", "delivery"),
    }
    check(relations == expected_edges, "Project workspace relations cover the approved eight edges")

    project_registry = load_json(ROOT / "03-projects" / "PROJECT-REGISTRY.json")
    dataset_registry = load_json(ROOT / "05-datasets" / "DATASET-REGISTRY.json")
    experiment_registry = load_json(ROOT / "04-experiments" / "EXPERIMENT-REGISTRY.json")
    human = load_json(ROOT / "09-dashboard" / "HUMAN-ACCEPTANCE.json")
    project_ids = {item.get("id") for item in project_registry.get("projects", [])}
    if project_registry.get("program", {}).get("id"):
        project_ids.add(project_registry["program"]["id"])
    dataset_ids = {item.get("id") for item in dataset_registry.get("datasets", [])}
    experiment_ids = {item.get("id") for item in experiment_registry.get("experiments", [])}
    human_ids = {item.get("item_id") for item in human.get("items", [])}
    backlog_text = (ROOT / "00-program" / "ACTIVE-BACKLOG.md").read_text(encoding="utf-8")

    traces = workspace.get("current_traces", [])
    check(bool(traces), "Project workspace has at least one real trace")
    for trace in traces:
        tid = trace.get("trace_id", "<missing>")
        check(trace.get("project") in project_ids, f"{tid} project reference exists")
        check(trace.get("dataset") in dataset_ids, f"{tid} dataset reference exists")
        check(trace.get("task") in task_by_id or str(trace.get("task")) in backlog_text, f"{tid} task reference exists")
        check(trace.get("experiment") in experiment_ids, f"{tid} experiment reference exists")
        check(trace.get("review") in human_ids, f"{tid} review reference exists")
        for key in ("run_refs", "artifact_refs"):
            refs = trace.get(key, [])
            check(bool(refs), f"{tid} declares {key}")
            for rel in refs:
                require_path(rel, f"{tid} {key}")
        require_path("00-program/DELIVERY-ROADMAP-v1.0.md", f"{tid} delivery source")

    spatial = baseline.get("spatial_contract_audit", {})
    conventions = spatial.get("conventions", {})
    check(conventions.get("handedness") == "right_handed", "Spatial audit fixes right-handed coordinates")
    check(conventions.get("runtime_up_axis") == "+Y" and conventions.get("runtime_unit") == "m", "Spatial audit fixes +Y and metres")
    check(conventions.get("matrix_serialization") == "row_major" and conventions.get("quaternion_serialization") == "wxyz", "Spatial audit fixes matrix/quaternion serialization")
    check(conventions.get("implicit_axis_or_unit_conversion") is False, "Spatial audit forbids implicit axis/unit conversion")
    capabilities = spatial.get("capabilities", [])
    check(len({c.get("id") for c in capabilities}) == len(capabilities), "Spatial capability IDs are unique")
    for capability in capabilities:
        if capability.get("status") == "IMPLEMENTED_AND_TESTED":
            check(bool(capability.get("evidence")), f"Spatial capability {capability.get('id')} cites evidence")
            for rel in capability.get("evidence", []):
                require_path(rel, f"Spatial capability {capability.get('id')}")
        else:
            check(bool(capability.get("gap_task")), f"Spatial gap {capability.get('id')} names a task")


def validate_protocol_and_references(baseline: dict[str, Any]) -> None:
    protocol = load_json(PROTOCOL)
    check(protocol.get("schema_version") == 1 and protocol.get("kind") == "evaluation_protocol", "Evaluation protocol identity is valid")
    check(protocol.get("changes_existing_gates") is False, "Evaluation protocol does not change existing Gates")
    check(protocol.get("execution_authorized") is False, "Evaluation protocol does not authorize execution")
    check(protocol.get("gpu_or_weight_actions_authorized") is False, "Evaluation protocol does not authorize GPU/weights")
    families = {item.get("id"): item for item in protocol.get("representation_families", [])}
    check(set(families) == EXPECTED_FAMILIES, "Evaluation protocol defines the five representation families")
    mesh_metrics = set(families.get("mesh", {}).get("metrics", []))
    check("F1" not in mesh_metrics, "Point-cloud F1 is not assigned to Mesh")
    check("PSNR" not in mesh_metrics and "SSIM" not in mesh_metrics, "Gaussian image metrics are not assigned to Mesh")
    routes = protocol.get("route_protocols", [])
    check(len(routes) == 3, "Evaluation protocol defines R-001, R-002 and R-003 routes")
    route_by_id = {r.get("route_id"): r for r in routes}
    check(set(route_by_id) == {"R-001-COLMAP", "R-002-DA3-VGGT", "R-003-3DGS"}, "Evaluation route IDs are canonical")
    for route_id, route in route_by_id.items():
        declared_families = route.get("metric_families", [])
        check(
            len(declared_families) == len(set(declared_families))
            and set(declared_families).issubset(families),
            f"{route_id} metric families are unique and defined by the representation protocol",
        )
    check("NOT_RUN" in route_by_id.get("R-002-DA3-VGGT", {}).get("status", ""), "R-002 remains preflight-only and not run")
    check("CORRECTED_RUN_PENDING" in route_by_id.get("R-003-3DGS", {}).get("status", ""), "R-003 corrected run remains pending")
    for rel in protocol.get("evidence_refs", []):
        require_path(rel, "Evaluation protocol evidence")

    for key, rel in baseline.get("benchmark_references", {}).items():
        require_path(rel, f"Benchmark reference {key}")
    for key, rel in baseline.get("governance", {}).get("single_sources", {}).items():
        require_path(rel, f"Governance source {key}")

    benchmarks = baseline.get("technical_benchmarks", [])
    check(len({item.get("id") for item in benchmarks}) == len(benchmarks), "Technical benchmark IDs are unique")
    check({"colmap", "vggt", "vggt-omega", "gsplat"}.issubset({item.get("id") for item in benchmarks}), "Core reconstruction/rendering benchmarks are represented")
    for benchmark in benchmarks:
        bid = benchmark.get("id", "<missing>")
        check(bool(benchmark.get("official_urls")), f"Benchmark {bid} has official sources")
        check(bool(benchmark.get("queried_at")), f"Benchmark {bid} records query date")
        check(bool(benchmark.get("not_assumed")), f"Benchmark {bid} records non-assumptions")
        for rel in benchmark.get("evidence", []):
            require_path(rel, f"Benchmark {bid} evidence")

    historical = baseline.get("audit_snapshot", {}).get("historical_project_state", {})
    check("PASSED" in historical.get("stage_2", ""), "Audit snapshot preserves existing Stage 2 Gate scope")
    check(historical.get("vs2_04", "").startswith("ACCEPTED"), "Audit snapshot keeps VS2-04 ACCEPTED")
    check(historical.get("r_001_visual") == "PARTIAL", "Audit snapshot keeps R-001 visual acceptance PARTIAL")
    check(historical.get("vs2_05") == "DEFERRED", "Audit snapshot keeps VS2-05 DEFERRED")


def main() -> int:
    schema = load_json(SCHEMA)
    baseline = load_json(BASELINE)
    if not schema or not baseline:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    validate_schema_shape(schema, baseline)
    check(baseline.get("schema_version") == 1, "Goal baseline schema_version is 1")
    check(baseline.get("kind") == "goal_baseline", "Goal baseline kind is goal_baseline")
    check(baseline.get("status") == "ACTIVE_BASELINE", "Goal baseline is active")
    goal_by_id, task_by_id = validate_goals(baseline)
    validate_dependencies(baseline, goal_by_id)
    validate_dependency_guidance(baseline, goal_by_id)
    validate_audit_branch_state(baseline)
    validate_markdown_sync(baseline, goal_by_id)
    validate_workspace_and_space(baseline, task_by_id)
    validate_protocol_and_references(baseline)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Goal baseline validation: FAIL ({len(errors)} errors)", file=sys.stderr)
        return 1
    print(
        "Goal baseline validation: PASS "
        f"({len(checks)} checks, 12 goals, {len(baseline.get('goal_dependencies', []))} dependencies, "
        f"{len(baseline.get('first_phase_backlog', []))} first-phase tasks)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
