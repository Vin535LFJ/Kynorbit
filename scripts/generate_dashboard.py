#!/usr/bin/env python3
"""Build the Kynorbit public project portal from canonical registries and curated explanations.

Dynamic identity/status/rights data comes from project registries and status files.
Human-readable explanations live in docs/data/portal-content.json. This script is offline,
deterministic, and intentionally does not call the GitHub API.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OWNER_REPO = "Vin535LFJ/Kynorbit"
PAGES = {
    "index.html": ("home", "Kynorbit 项目门户", "认识 Kynorbit：AI 原生三维世界创造、真实世界重建、场景组织与交互体验平台。"),
    "strategy.html": ("strategy", "项目目标与战略", "Kynorbit 的使命、长期愿景、A–E 能力版图和产品价值。"),
    "roadmap.html": ("roadmap", "总体路线与阶段", "Kynorbit 的长期能力路线、Stage 0–4 交付阶段、目标与 Gate。"),
    "architecture.html": ("architecture", "系统架构", "Kynorbit 六层逻辑架构、端到端数据流和核心数据契约。"),
    "experiments.html": ("experiments", "实验地图", "七个专业实验的问题、技术路线、数据许可、结果、限制和下一 Gate。"),
    "projects.html": ("projects", "项目组合", "Kynorbit Program 与各专业子项目的职责、生命周期和依赖。"),
    "delivery.html": ("delivery", "当前交付工作台", "Vertical Slice 001：从 ETH3D 真实场景到 Scene Package、Runtime Scene 和 Viewer。"),
    "glossary.html": ("glossary", "术语与新手指南", "理解 SfM、MVS、3DGS、Scene Package、Runtime Scene、Quality Report 等概念。"),
}


def git_head_info() -> dict[str, Any]:
    """Record the offline build HEAD (not a live GitHub API call)."""
    info: dict[str, Any] = {
        "commit": None,
        "branch": None,
        "note": "生成器离线记录的构建时 Git HEAD；PR 合并后由 master CI/Pages 重新生成。它不是实时 GitHub 状态，Pages 部署身份另见 docs/data/site-build.json。",
    }
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=10)
        branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=10)
        if commit.returncode == 0 and commit.stdout.strip():
            info["commit"] = commit.stdout.strip()
        if branch.returncode == 0 and branch.stdout.strip():
            info["branch"] = branch.stdout.strip()
    except Exception:
        pass
    return info


def read_json(relative: str) -> dict[str, Any]:
    path = ROOT / relative
    if not path.is_file():
        raise RuntimeError(f"Required source file is missing: {relative}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise RuntimeError(f"Invalid JSON in {relative}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError(f"Expected JSON object in {relative}")
    return value


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise RuntimeError(f"Required source file is missing: {relative}")
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str, check: bool) -> bool:
    text = text.replace("\r\n", "\n")
    if check:
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            print(f"STALE generated file: {path.relative_to(ROOT)}")
            return False
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Generated {path.relative_to(ROOT)}")
    return True


def github_file(path: str) -> str:
    return f"https://github.com/{OWNER_REPO}/blob/master/{path}"


def parse_backlog_tasks(backlog: str, prefix: str = "VS2-") -> list[dict[str, str]]:
    tasks: list[dict[str, str]] = []
    for raw in backlog.splitlines():
        if not raw.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
        if len(cells) < 5 or not cells[0].startswith(prefix):
            continue
        task_id, title, status_text, dependency, criteria = cells[:5]
        token = re.split(r"[\s—(（]", status_text, maxsplit=1)[0].upper()
        status = token if token in {
            "DONE", "IN_PROGRESS", "WAITING_USER", "BLOCKED", "READY", "DEFERRED", "PARTIAL", "REJECTED"
        } else "UNKNOWN"
        tasks.append({
            "id": task_id,
            "title": title,
            "status": status,
            "status_text": status_text,
            "dependency": dependency,
            "acceptance": criteria,
        })
    return tasks


def stage_status(stage_id: str, current_phase: str, overall: str, roadmap: str, backlog: str) -> tuple[str, str]:
    current_phase = current_phase.upper()
    overall = overall.upper()
    if stage_id == "Stage 0":
        section = roadmap.split("### Stage 0", 1)[-1].split("### Stage 1", 1)[0]
        if "状态：DONE" in section or "状态：**DONE**" in section or "出口：RT-004" in section:
            return "DONE", "路线图记录 RT-004 合并与 CI 完成。"
        return "UNKNOWN", "路线图没有提供明确的 Stage 0 状态。"
    if stage_id == "Stage 1":
        section = roadmap.split("### Stage 1", 1)[-1].split("### Stage 2", 1)[0]
        if "Gate" in section and "PASS" in section:
            return "DONE", "Stage 1 Gate 已通过；范围仅限 VS001 研究型只读审查切片。"
        return "IN_PROGRESS", "尚未从路线图中识别到 Stage 1 Gate PASS。"
    if stage_id == "Stage 2":
        tasks = parse_backlog_tasks(backlog)
        vs204 = next((t for t in tasks if t["id"] == "VS2-04"), None)
        pending_user = any(t["id"] == "VS2-04" and t["status"] == "WAITING_USER" for t in tasks)
        if "STAGE_2_GATE_PASSED" in overall:
            return "DONE", "Stage 2 Gate 已通过（PASSED）：VS2-04 审查任务完成，第 4、5 项已知限制正式接受并保留 PARTIAL；仅覆盖 VS001 非商业只读审查切片，R-001 仍为 PARTIAL。"
        if pending_user:
            return "IN_PROGRESS", "VS2-01/02/03 已交付；VS2-04 正等待项目负责人独立视觉验收。"
        if vs204 and vs204["status"] == "PARTIAL":
            return "IN_PROGRESS", "VS2-01/02/03 已交付；VS2-04 人工验收已记录为 PARTIAL（2026-12-27）；Stage 2 Gate 尚未通过。"
        if "STAGE_2" in current_phase:
            return "IN_PROGRESS", "项目状态文件将当前阶段指向 Stage 2；VS2-04 人工验收已记录，Stage 2 Gate 尚未通过。"
        return "UNKNOWN", "项目状态与活动 Backlog 未能确认 Stage 2。"
    if stage_id == "Stage 3":
        if "STAGE_3_GATE_PASSED" in overall:
            return "DONE", "项目状态记录 Stage 3 Gate 已通过。"
        if "STAGE_3" in current_phase:
            return "IN_PROGRESS", "项目当前阶段字段指向 Stage 3。"
        return "PLANNED", "Stage 2 Gate 已通过；Stage 3 重建能力对照方案处于规划状态，须待项目负责人明确授权开工后启动。"
    if stage_id == "Stage 4":
        if "STAGE_4_GATE_PASSED" in overall:
            return "DONE", "项目状态记录 Stage 4 Gate 已通过。"
        if "STAGE_4" in current_phase:
            return "IN_PROGRESS", "项目当前阶段字段指向 Stage 4。"
        return "PLANNED", "长期平台扩展方向；必须由真实用例逐项驱动。"
    return "UNKNOWN", "没有匹配的状态规则。"


def status_label(status: str) -> str:
    labels = {
        "DONE": "已完成", "IN_PROGRESS": "进行中", "PLANNED": "已规划，尚未开工",
        "READY": "条件满足，可开始", "WAITING_USER": "等待项目负责人",
        "BLOCKED": "阻塞", "BLOCKED_LICENSE": "许可审查阻塞", "DEFERRED": "已决定延后",
        "PARTIAL": "部分通过 / 带保留", "REJECTED": "未通过，需要返工",
        "ACCEPTED": "已接受", "PASS": "已通过", "PASSED": "已通过",
        "NOT_RUN": "尚未运行", "BASELINE_ONLY": "历史基线已运行，完整验证未完成",
        "UNKNOWN": "状态未归类", "ACTIVE": "活动中", "INITIALIZED": "已初始化",
    }
    return labels.get(status, status.replace("_", " ").lower())


MATURITY_META = {
    "active": ("已接入 / 平台活动", "平台契约、工具或流程已在仓库中运行并有证据。"),
    "research": ("实验验证中", "已有实验脚本或运行结果，但完整验证或人工质量门未完成。"),
    "planned": ("规划 / 延后", "只有设计或验收门槛，尚无对应平台实现代码。"),
    "blocked": ("许可阻塞 / 未通过", "数据权利审查阻塞或实验评审未通过，未成为可用平台能力。"),
    "waiting": ("等待人工决定", "工程与自动证据已就绪，等待项目负责人独立验收。"),
}


def maturity_of(status: str) -> str:
    s = str(status or "UNKNOWN").upper()
    if s in ("DONE", "ACTIVE", "ACCEPTED", "PASS", "PASSED"):
        return "active"
    if s in ("PARTIAL", "BASELINE_ONLY", "IN_PROGRESS"):
        return "research"
    if s in ("PLANNED", "DEFERRED"):
        return "planned"
    if s in ("BLOCKED_LICENSE", "BLOCKED", "REJECTED"):
        return "blocked"
    if s in ("WAITING_USER", "READY"):
        return "waiting"
    return "research"


def license_status_label(status: str) -> str:
    labels = {
        "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION": "已确认：仅限非商业研究",
        "LEGAL_REVIEW_REQUIRED": "待独立许可审查",
        "RIGHTS_NOT_INDEPENDENTLY_VERIFIED": "来源权利尚未独立核实",
        "VERIFIED": "已核验",
        "NOT_APPLICABLE": "不适用",
    }
    return labels.get(status, status.replace("_", " ").lower())


def acquisition_status_label(status: str) -> str:
    labels = {
        "NOT_DOWNLOADED": "未下载",
        "ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0": "已获取并在本地持有；原始数据不入库",
        "ACQUIRED_LOCAL_AND_COMMITTED_TO_G_001_ARTIFACTS": "本地获取；部分实验资产已登记，权利仍需独立核验",
    }
    return labels.get(status, status.replace("_", " ").lower())


def experiment_status(experiment: dict[str, Any], acceptance_items: list[dict[str, Any]]) -> tuple[str, str]:
    raw = str(experiment.get("status", "")).upper()
    lifecycle = str(experiment.get("lifecycle", "")).upper()
    eid = experiment.get("id")
    prefixes = {
        "R-001": ("R-001-",), "R-002": ("R-002-",), "R-003": ("R-003-",),
        "C-001": ("C-001-",), "G-001": ("G-001-",),
        "H-001": ("AISTPP-RIGHTS",), "D-001": ("KITTI360-RIGHTS",),
    }
    related_prefixes = prefixes.get(str(eid), ())
    related = [
        item for item in acceptance_items
        if any(str(item.get("item_id", "")).startswith(prefix) for prefix in related_prefixes)
    ]
    related_states = [str(item.get("status", "")).upper() for item in related]
    if "REJECTED" in raw or "REJECTED" in related_states:
        return "REJECTED", "实验注册表或人工验收记录中存在明确的 REJECTED 结论。"
    if eid == "R-001" and ("PARTIAL" in raw or "PARTIAL" in related_states):
        return "PARTIAL", "多场景重建证据已形成，但点云/Mesh 人工验收仍为 PARTIAL。"
    if eid == "R-003" and "BASELINE" in raw:
        return "BASELINE_ONLY", "已有历史 controlled baseline；Dev 结果和最终技术决策仍未完成。"
    if lifecycle == "IN_PROGRESS" or "IN_PROGRESS" in raw:
        return "IN_PROGRESS", "实验注册表将该实验标记为进行中。"
    if "BLOCKED_LICENSE" in related_states:
        return "BLOCKED_LICENSE", "关联人工权利记录处于许可审查阻塞。"
    if lifecycle == "DEFERRED":
        return "DEFERRED", "实验注册表将该项标记为延后。"
    if lifecycle == "PLANNED" or raw == "PLANNED":
        return "PLANNED", "实验已经定义，但尚未进入完整执行。"
    if "NOT_RUN" in raw:
        return "NOT_RUN", "尚无真实运行证据。"
    return "UNKNOWN", "请查看实验注册表和详细 README 核实。"


def acceptance_for_experiment(eid: str, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    prefixes = {
        "R-001": ("R-001-",), "R-002": ("R-002-",), "R-003": ("R-003-",),
        "C-001": ("C-001-",), "G-001": ("G-001-",),
        "H-001": ("AISTPP-RIGHTS",), "D-001": ("KITTI360-RIGHTS",),
    }
    choices = prefixes.get(eid, ())
    return [
        {"id": item.get("item_id"), "scope": item.get("scope"), "status": item.get("status"),
         "decided_at": item.get("decided_at"), "evidence": item.get("evidence")}
        for item in items
        if any(str(item.get("item_id", "")).startswith(prefix) for prefix in choices)
    ]


def experiment_readme_path(eid: str) -> str:
    return {
        "R-001": "04-experiments/R-001-ETH3D/README.md",
        "R-002": "04-experiments/R-002-VGGT-OMEGA/README.md",
        "R-003": "04-experiments/R-003-3DGS/README.md",
        "C-001": "04-experiments/C-001-PROCEDURAL-ENVIRONMENT/README.md",
        "G-001": "04-experiments/G-001-VIDEO-GAME-SCENE/README.md",
        "H-001": "04-experiments/H-001-AISTPP/README.md",
        "D-001": "04-experiments/D-001-KITTI360/README.md",
    }[eid]


def ensure_repo_path(relative: str, where: str) -> None:
    if not (ROOT / relative).exists():
        raise RuntimeError(f"{where} references a missing repository path: {relative}")


def resolve_diagram_status(source: str, ctx: dict[str, Any]) -> tuple[str, str]:
    kind, _, ref = str(source).partition(":")
    if kind == "literal":
        return ref.upper(), f"展示配置显式标注为 {ref.upper()}（非动态状态）。"
    if kind == "experiment":
        experiment = ctx["experiments"].get(ref)
        if not experiment:
            raise RuntimeError(f"Unknown experiment in diagram status source: {source}")
        return experiment["display_status"], f"来自 EXPERIMENT-REGISTRY：{experiment['status_explanation']}"
    if kind == "task":
        task = ctx["tasks"].get(ref)
        if not task:
            raise RuntimeError(f"Unknown Backlog task in diagram status source: {source}")
        return task["status"], f"来自 ACTIVE-BACKLOG：{task['id']} = {task['status']}。"
    if kind == "human":
        item = ctx["human"].get(ref)
        if not item:
            raise RuntimeError(f"Unknown HUMAN-ACCEPTANCE item in diagram status source: {source}")
        return str(item.get("status", "UNKNOWN")).upper(), f"来自 HUMAN-ACCEPTANCE.json：{ref} = {item.get('status')}。"
    raise RuntimeError(f"Unknown status source kind: {source}")


def build_architecture_diagram(raw: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    def build_module(module: dict[str, Any], group_id: str) -> dict[str, Any]:
        status, explanation = resolve_diagram_status(module["status_source"], ctx)
        for field in ("evidence", "code_files", "contract_files"):
            for path in module.get(field, []):
                ensure_repo_path(path, f"architecture module {module['id']} {field}")
        maturity = maturity_of(status)
        return {
            **module, "layer_group": group_id, "status": status,
            "status_label": status_label(status), "status_explanation": explanation,
            "maturity": maturity, "maturity_label": MATURITY_META[maturity][0], "maturity_note": MATURITY_META[maturity][1],
        }

    layers = []
    for layer in raw.get("layers", []):
        if not layer.get("modules"):
            raise RuntimeError(f"architecture layer {layer.get('id')} has no modules")
        layers.append({**layer, "modules": [build_module(m, layer["id"]) for m in layer["modules"]]})
    if [layer.get("id") for layer in layers] != [f"L{i}" for i in range(6)]:
        raise RuntimeError("architecture_diagram must define exactly layers L0..L5 in order.")

    feedback_group = None
    if raw.get("feedback_group"):
        fg = raw["feedback_group"]
        feedback_group = {**fg, "modules": [build_module(m, fg["id"]) for m in fg["modules"]]}

    all_modules = [m for layer in layers for m in layer["modules"]] + (feedback_group["modules"] if feedback_group else [])
    by_id = {m["id"]: m for m in all_modules}
    if len(by_id) != len(all_modules):
        raise RuntimeError("architecture_diagram contains duplicate module ids")

    dep_kind_counts = {"code": 0, "schema": 0, "contract": 0, "planned": 0}
    dependency_count = 0
    for m in all_modules:
        relations = []
        for dep_id in m.get("depends_on", []):
            if dep_id not in by_id:
                raise RuntimeError(f"architecture module {m['id']} depends on unknown module {dep_id}")
            if dep_id == m["id"]:
                raise RuntimeError(f"architecture module {m['id']} cannot depend on itself")
            detail = (m.get("dep_details") or {}).get(dep_id)
            if not isinstance(detail, dict):
                raise RuntimeError(f"architecture dependency {m['id']} -> {dep_id} lacks dep_details evidence")
            kind = str(detail.get("kind", ""))
            if kind not in ("code", "schema", "contract", "planned"):
                raise RuntimeError(f"invalid dep kind {kind} for {m['id']} -> {dep_id}")
            rel_file = detail.get("file")
            ensure_repo_path(str(rel_file or ""), f"dependency {m['id']}->{dep_id}")
            note = str(detail.get("note", "")).strip()
            if not note:
                raise RuntimeError(f"dependency {m['id']}->{dep_id} lacks explanation note")
            if kind in ("code", "schema"):
                pattern = str(detail.get("pattern", ""))
                text = (ROOT / rel_file).read_text(encoding="utf-8", errors="ignore")
                if not pattern or pattern not in text:
                    raise RuntimeError(f"code/schema dependency {m['id']}->{dep_id} pattern {pattern!r} not found in {rel_file}")
            effective_kind = "planned" if (kind == "planned" or m["maturity"] == "planned") else kind
            dep_kind_counts[effective_kind] += 1
            dependency_count += 1
            relations.append({
                "id": dep_id, "kind": effective_kind, "declared_kind": kind,
                "file": rel_file, "note": note, "pattern": detail.get("pattern", ""),
                "target_status": by_id[dep_id]["status"], "target_maturity": by_id[dep_id]["maturity"],
            })
        m["dep_relations"] = relations
        m["dependents"] = [other["id"] for other in all_modules if m["id"] in other.get("depends_on", [])]

    maturity_counts: dict[str, int] = {}
    for m in all_modules:
        maturity_counts[m["maturity"]] = maturity_counts.get(m["maturity"], 0) + 1
    code_files = sorted({f for m in all_modules for f in m.get("code_files", [])})
    summary = {
        "module_count": len(all_modules), "dependency_count": dependency_count,
        "dep_kind_counts": dep_kind_counts, "maturity_counts": maturity_counts,
        "code_file_count": len(code_files), "code_files": code_files,
        "unimplemented_modules": [m["id"] for m in all_modules if m["maturity"] in ("planned", "blocked")],
    }
    return {**raw, "layers": layers, "feedback_group": feedback_group, "summary": summary}


def resolve_flow_status(rule: str, ctx: dict[str, Any]) -> tuple[str, str]:
    if rule == "dataset_acquired":
        dataset = ctx["datasets"].get("DS-ETH3D")
        if not dataset:
            raise RuntimeError("delivery_flow dataset_acquired rule requires DS-ETH3D")
        acquired = str(dataset.get("download_status", "")).startswith("ACQUIRED")
        confirmed = dataset.get("license_status") == "USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION"
        if acquired and confirmed:
            return "DONE", "DS-ETH3D 已获取（非商业研究确认）；原始数据不入 Git。"
        return "BLOCKED", "DS-ETH3D 获取或许可确认未完成。"
    if rule == "r001_baseline":
        experiment = ctx["experiments"].get("R-001")
        if not experiment:
            raise RuntimeError("delivery_flow r001_baseline rule requires R-001")
        raw = str(experiment.get("status", "")).upper()
        evidence = str(experiment.get("last_verified_evidence", ""))
        done = "EVALUATED" in raw and "Independent 2400px" in evidence
        return ("DONE" if done else "IN_PROGRESS"), "来自 EXPERIMENT-REGISTRY：R-001 Independent SfM-Dense 2400 px 已运行并评估；人工视觉验收单独记录。"
    if rule == "r001_quality_partial":
        item = ctx["human"].get("R-001-VISUAL")
        status = str(item.get("status", "UNKNOWN")).upper() if item else "UNKNOWN"
        if status == "PASS":
            return "DONE", "R-001 人工视觉验收为 PASS。"
        if status == "PARTIAL":
            return "PARTIAL", "自动几何指标已完成，但 R-001 人工视觉验收（点云与 Mesh gate）为 PARTIAL；不显示为 DONE。"
        if status == "REJECTED":
            return "REJECTED", "R-001 人工视觉验收为 REJECTED。"
        return "IN_PROGRESS", f"R-001 人工视觉验收状态：{status}。"
    if rule == "vs2_builder":
        task = ctx["tasks"].get("VS2-01")
        if not task:
            raise RuntimeError("delivery_flow vs2_builder rule requires VS2-01 in ACTIVE-BACKLOG")
        return task["status"], f"来自 ACTIVE-BACKLOG：VS2-01 = {task['status']}；真实 package validation ok=true。"
    if rule == "vs2_viewer":
        task = ctx["tasks"].get("VS2-03")
        if not task:
            raise RuntimeError("delivery_flow vs2_viewer rule requires VS2-03 in ACTIVE-BACKLOG")
        if "STAGE_2_GATE_PASSED" in str(ctx.get("overall", "")).upper():
            vs204 = ctx["tasks"].get("VS2-04", {})
            return task["status"], f"来自 ACTIVE-BACKLOG：VS2-03 = {task['status']}；VS2-04 = {vs204.get('status', 'UNKNOWN')}，合并后 Viewer 已通过负责人目视复验，Stage 2 Gate 已通过（PASSED）。"
        return task["status"], f"来自 ACTIVE-BACKLOG：VS2-03 = {task['status']}；Stage 2 Gate 尚未通过。"
    if rule == "human_gate":
        if "STAGE_2_GATE_PASSED" in str(ctx.get("overall", "")).upper():
            return "DONE", "Stage 2 Gate 已通过（PASSED）：VS2-04 = DONE（人工审查 ACCEPTED，第 1、2、3、6、7 项 PASS），第 4、5 项保留 PARTIAL（已知质量限制由负责人正式接受），R-001 维持 PARTIAL；仅针对 VS001 非商业只读审查切片。"
        task = ctx["tasks"].get("VS2-04")
        if task and task["status"] == "WAITING_USER":
            return "WAITING_USER", "VS2-04 = WAITING_USER，Stage 2 Gate NOT_PASSED，R-001 既有 PARTIAL 不变。"
        if task and task["status"] == "PARTIAL":
            return "PARTIAL", "VS2-04 = PARTIAL（2026-12-27 项目负责人记录），Stage 2 Gate NOT_PASSED，R-001 既有 PARTIAL 不变。"
        return "IN_PROGRESS", "Stage 2 Gate 尚未通过，等待项目负责人人工验收。"
    raise RuntimeError(f"Unknown delivery flow status rule: {rule}")


def build_delivery_flow(raw: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    nodes = []
    for node in raw.get("nodes", []):
        status, explanation = resolve_flow_status(node["status_rule"], ctx)
        for path in node.get("evidence", []):
            ensure_repo_path(path, f"delivery flow node {node['id']}")
        nodes.append({**node, "status": status, "status_label": status_label(status), "status_explanation": explanation})
    return {**raw, "nodes": nodes}


def build_experiment_principle(raw: dict[str, Any]) -> dict[str, Any]:
    stages = []
    for stage in raw.get("stages", []):
        for path in stage.get("evidence", []):
            ensure_repo_path(path, f"experiment principle stage {stage['id']}")
        stages.append({**stage, "status_label": status_label(str(stage.get("status", "UNKNOWN")))})
    return {**raw, "stages": stages}


def build_work_loop(raw: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    nodes = []
    for node in raw.get("nodes", []):
        status, explanation = resolve_diagram_status(node["status_source"], ctx)
        for path in node.get("evidence", []):
            ensure_repo_path(path, f"work loop node {node['id']}")
        nodes.append({**node, "status": status, "status_label": status_label(status), "status_explanation": explanation})
    return {**raw, "nodes": nodes}


def build_principles(raw: dict[str, Any], ctx: dict[str, Any], arch: dict[str, Any], tasks: list[dict[str, Any]], experiments: list[dict[str, Any]], overall: str, measurements: list[dict[str, Any]]) -> dict[str, Any]:
    module_map = {m["id"]: m for l in arch["layers"] for m in l["modules"]}
    if arch.get("feedback_group"):
        for m in arch["feedback_group"]["modules"]:
            module_map[m["id"]] = m

    seq_raw = raw.get("sequence", {})
    lanes = []
    for lane in seq_raw.get("lanes", []):
        m = module_map.get(lane.get("module"))
        if not m:
            raise RuntimeError(f"sequence lane references unknown module {lane.get('module')}")
        lanes.append({**lane, "name_full": m["name"], "status": m["status"], "status_label": m["status_label"], "code_files": m.get("code_files", []), "evidence": m.get("evidence", []), "role": m["role"], "status_explanation": m["status_explanation"]})
    messages = []
    for msg in seq_raw.get("messages", []):
        for path in msg.get("evidence", []):
            ensure_repo_path(path, f"sequence message {msg['id']}")
        out = {**msg, "state_label": {"executed": "已执行（有运行证据）", "partial": "已执行但带保留", "pending": "尚未发生 · 等待人工"}[msg["state"]]}
        if msg.get("status_source"):
            st, ex = resolve_diagram_status(msg["status_source"], ctx)
            out["status"] = st
            out["status_label"] = status_label(st)
            out["status_explanation"] = ex
        else:
            out["status"] = "DONE" if msg["state"] == "executed" else "WAITING_USER"
            out["status_label"] = status_label(out["status"])
        messages.append(out)
    sequence = {**seq_raw, "lanes": lanes, "messages": messages}

    sm_raw = raw.get("state_machine", {})
    sm_states = []
    for state in sm_raw.get("states", []):
        bind = state.get("bind", {})
        items = []
        if bind.get("kind") == "experiment_status":
            for e in experiments:
                if e.get("display_status") == bind.get("value"):
                    items.append({"id": e["id"], "title": e.get("display_title") or e["name"], "status": e["display_status"], "kind": "实验"})
        elif bind.get("kind") == "task_status":
            for tk in tasks:
                if tk.get("id", "").startswith("VS2-") and tk.get("status") == bind.get("value"):
                    items.append({"id": tk["id"], "title": tk.get("title", ""), "status": tk["status"], "kind": "交付任务"})
        extra_bind = state.get("task_bind")
        if isinstance(extra_bind, dict) and extra_bind.get("kind") == "task_status":
            seen = {it["id"] for it in items}
            for tk in tasks:
                if tk.get("id", "").startswith("VS2-") and tk.get("status") == extra_bind.get("value") and tk["id"] not in seen:
                    items.append({"id": tk["id"], "title": tk.get("title", ""), "status": tk["status"], "kind": "交付任务"})
        sm_states.append({**state, "status_label": status_label(state["code"]), "items": items})
    transitions = []
    for tr in sm_raw.get("transitions", []):
        ensure_repo_path(tr["evidence"], f"state transition {tr['from']}->{tr['to']}")
        transitions.append(tr)
    state_machine = {**sm_raw, "states": sm_states, "transitions": transitions,
                     "stage2_gate": "PASSED" if "STAGE_2_GATE_PASSED" in str(overall).upper() else "NOT_PASSED"}

    audit_rel = "viewer/evidence/vs001-runtime-scene/review-packet/ply-glb-consistency-audit.json"
    caps_rel = "viewer/evidence/vs001-runtime-scene/review-packet/review-captures.json"
    audit = json.loads((ROOT / audit_rel).read_text(encoding="utf-8"))
    caps = json.loads((ROOT / caps_rel).read_text(encoding="utf-8"))
    rb = audit["bounds"]["runtime_frame"]
    sb = audit["bounds"]["source_frame"]
    quant = audit["fused_ply_distribution_runtime"]["quantiles"]
    rotation_obj = audit["runtime_transform_audit"]["objects"][0]
    pc_metrics = caps["quality_reports"]["point_cloud"]["metrics"]
    f1_5cm = next((m["value"] for m in pc_metrics if m.get("name") == "f1" and abs(float(m.get("tolerance", {}).get("value", 0)) - 0.05) < 1e-9), None)
    if f1_5cm is None:
        raise RuntimeError("review-captures.json missing 5cm F1 metric for fused point cloud")
    spatial_frame = {
        "title": "空间坐标与包围盒原理：+Z-up 到 +Y-up 与「取景被拉远」的真实原因",
        "note": "图形尺寸直接读取 ply-glb-consistency-audit.json 的实测包围盒（单位：米）。灰色外框是融合点云 AABB（被 0.75% 稀疏离群点拉大），彩色框是主体网格/预览 GLB 范围。",
        "source_frame": audit["coordinate_frames"]["source"], "runtime_frame": audit["coordinate_frames"]["runtime"],
        "scale_status": audit["coordinate_frames"]["scale_status"], "scale_source": audit["coordinate_frames"]["scale_source"],
        "rotation_wxyz": rotation_obj["rotation_wxyz"], "translation": rotation_obj["translation"], "scale": rotation_obj["scale"],
        "source_bounds": sb, "runtime_bounds": rb,
        "core_quantile_bounds": {ax: [quant[ax]["0.01"], quant[ax]["0.99"]] for ax in ("x", "y", "z")},
        "outlier_count": audit["fused_ply_distribution_runtime"]["points_outside_reference_aabb"],
        "inside_fraction": audit["fused_ply_distribution_runtime"]["fraction_inside_reference_aabb"],
        "voxel_05_overlap": audit["voxel_coverage"]["sizes"]["0.5"]["fraction_fused_points_in_glb_occupied_voxels"],
        "iou_glb_poisson": audit["comparisons"]["preview_glb_vs_poisson_ply_runtime"]["aabb_iou"],
        "iou_glb_fused": audit["comparisons"]["preview_glb_vs_fused_ply_runtime"]["aabb_iou"],
        "counts": {
            "fused": audit["inputs"]["fused_ply"]["vertex_count"],
            "poisson": audit["inputs"]["poisson_ply"]["vertex_count"],
            "glb_vertices": audit["inputs"]["preview_glb"]["vertex_count"],
            "glb_triangles": audit["inputs"]["preview_glb"]["triangle_count"],
            "f1_5cm": f1_5cm,
        },
        "evidence": [audit_rel, caps_rel, "viewer/evidence/vs001-runtime-scene/review-packet/GEOMETRY-AUDIT.md"],
    }

    caps_by_file = {c["file"]: c for c in caps.get("captures", [])}
    pkt_dir = "viewer/evidence/vs001-runtime-scene/review-packet"
    views = []
    for vid, label in (("iso", "等轴 Iso"), ("front", "正视 Front"), ("right", "右侧 Right"), ("top", "俯视 Top")):
        pc_name, glb_name, both_name = f"02-pointcloud-{vid}.png", f"03-glb-{vid}.png", f"04-both-{vid}.png"
        pc_cap, glb_cap, both_cap = caps_by_file[pc_name], caps_by_file[glb_name], caps_by_file[both_name]
        if not (pc_cap["camera"] == glb_cap["camera"] == both_cap["camera"]):
            raise RuntimeError(f"geometry compare camera mismatch for preset {vid}")
        for fname in (pc_name, glb_name, both_name):
            ensure_repo_path(f"{pkt_dir}/{fname}", "geometry compare source capture")
        entry = {"id": vid, "label": label, "camera": pc_cap["camera"], "camera_locked": True,
                 "repo_sources": [f"{pkt_dir}/{pc_name}", f"{pkt_dir}/{glb_name}", f"{pkt_dir}/{both_name}"]}
        for prefix in ("pc", "glb", "both"):
            rel = f"./assets/evidence/{prefix}-{vid}.png"
            if not (DOCS / rel.lstrip("./")).is_file():
                raise RuntimeError(f"geometry compare media missing: {rel}")
            entry[prefix] = rel
        views.append(entry)
    geometry_compare = {
        "title": "同机位几何对照：融合点云 vs 派生 GLB 预览",
        "note": "左右两图来自 VS2-04 审查包同一相机预设的真实 Viewer 截图（02-pointcloud-*.png 与 03-glb-*.png）。支持拖动同步平移、1×–4× 缩放与局部放大镜，直接观察点云孔洞/噪声与网格表面的差别。",
        "license_note": "ETH3D delivery_area · CC BY-NC-SA 4.0 · 仅限非商业研究（RESEARCH_ONLY）",
        "views": views, "spatial": spatial_frame,
    }

    pkg_val_rel = f"{pkt_dir}/package-validation.json"
    pkg_val = json.loads((ROOT / pkg_val_rel).read_text(encoding="utf-8"))
    readme = (ROOT / "viewer/README.md").read_text(encoding="utf-8")
    run_cmd = "node server/serve.mjs --package-root <scene-package-dir> --dist-dir dist --port 4173"
    run_url = "http://127.0.0.1:4173/?package=/package/"
    if run_cmd not in readme or run_url not in readme:
        raise RuntimeError("Viewer README does not contain expected local serve command/URL")
    pkg_size_label = next((m["value"] for m in measurements if m.get("label") == "Package 大小"), "未记录")
    vs_state = caps.get("viewer_state_after_capture", {})
    viewer_runtime = {
        "package_validation_ok": bool(pkg_val.get("ok")),
        "asset_count": len(pkg_val.get("assets", [])),
        "package_size_label": pkg_size_label,
        "preview_glb_bytes": audit["inputs"]["preview_glb"]["bytes"],
        "runtime_scene_objects": vs_state.get("runtimeScene", {}).get("objectCount"),
        "scale_status": vs_state.get("runtimeScene", {}).get("scaleStatus") or spatial_frame["scale_status"],
        "up_axis": vs_state.get("runtimeScene", {}).get("upAxis") or "+Y",
        "glb_info": caps.get("gl_info", {}),
        "chrome_version": caps.get("chrome", {}).get("browser_version", ""),
        "local_run_command": run_cmd, "local_run_url": run_url, "viewer_dir_note": "在仓库的 viewer/ 目录下执行命令",
        "evidence": [pkg_val_rel, f"{pkt_dir}/review-captures.json", "viewer/README.md", f"{pkt_dir}/README.md"],
    }
    home_specs = [
        ("overview", "Viewer 界面总览（静态）", "./assets/evidence/viewer-overview-iso.png", "01-overview-both-iso.png", "含 Scene / Runtime Scene / 图层与质量面板的 Viewer 运行截图；融合点云与派生 GLB 同框。"),
        ("both", "点云 + GLB 同框（静态）", "./assets/evidence/both-iso.png", "04-both-iso.png", "无侧栏遮挡的同框视图：融合点云（3,368,012 点）与派生 GLB 预览叠加。"),
        ("pc", "融合点云正视（静态）", "./assets/evidence/pc-front.png", "02-pointcloud-front.png", "正视预设仅显示融合点云；官方 F1@5cm = 0.824972 仅适用于该融合点云。"),
        ("glb", "派生 GLB 正视（静态）", "./assets/evidence/glb-front.png", "03-glb-front.png", "正视预设仅显示派生 GLB；与上一标签同一相机位置与目标（机位一致）。"),
    ]
    home_views = []
    for hid, label, src, fname, cap in home_specs:
        if not (DOCS / src.lstrip("./")).is_file():
            raise RuntimeError(f"home specimen asset missing: {src}")
        repo_src = f"{pkt_dir}/{fname}"
        ensure_repo_path(repo_src, "home specimen source capture")
        cinfo = caps_by_file[fname]
        home_views.append({
            "id": hid, "label": label, "src": src, "cap": cap, "repo_source": repo_src,
            "camera_view": cinfo.get("view"), "camera_position": [round(v, 3) for v in cinfo["camera"]["position"]],
            "camera_target": [round(v, 3) for v in cinfo["camera"]["target"]], "layers": cinfo.get("layers", {}),
        })
    geometry_compare["viewer_runtime"] = viewer_runtime

    return {"sequence": sequence, "state_machine": state_machine, "spatial_frame": spatial_frame,
            "geometry_compare": geometry_compare, "viewer_runtime": viewer_runtime, "home_views": home_views}


def build_traceability_map(raw_map: list[dict[str, Any]], arch: dict[str, Any], ctx: dict[str, Any]) -> list[dict[str, Any]]:
    module_map = {m["id"]: m for l in arch["layers"] for m in l["modules"]}
    if arch.get("feedback_group"):
        for m in arch["feedback_group"]["modules"]:
            module_map[m["id"]] = m
    out = []
    for row in raw_map:
        mid = row.get("module_id")
        m = module_map.get(mid)
        if not m:
            raise RuntimeError(f"traceability_map references unknown module {mid}")
        for p in row.get("test_files", []) + row.get("artifact_files", []):
            ensure_repo_path(p, f"traceability row {mid}")
        tasks = []
        for tid in row.get("task_ids", []):
            tk = ctx["tasks"].get(tid)
            if not tk:
                raise RuntimeError(f"traceability_map references unknown backlog task {tid}")
            tasks.append({"id": tid, "title": tk.get("title", ""), "status": tk["status"], "status_label": status_label(tk["status"])})
        humans = []
        for hid in row.get("human_ids", []):
            h = ctx["human"].get(hid)
            if not h:
                raise RuntimeError(f"traceability_map references unknown human acceptance id {hid}")
            hs = str(h.get("status", "UNKNOWN")).upper()
            humans.append({"id": hid, "status": hs, "status_label": status_label(hs), "scope": h.get("scope", "")})
        out.append({
            **row,
            "module_name": m["name"], "module_short": m.get("short") or m["name"], "group_id": m["layer_group"],
            "module_status": m["status"], "module_status_label": m["status_label"], "module_status_source": m["status_source"],
            "maturity": m["maturity"], "maturity_label": m["maturity_label"], "code_files": m.get("code_files", []),
            "tasks": tasks, "human_items": humans,
        })
    return out


def noscript_fallback(portal: dict[str, Any]) -> str:
    delivery = portal.get("delivery", {})
    tasks = delivery.get("tasks", [])
    done = [t["id"] for t in tasks if t.get("status") == "DONE"]
    waiting = [t["id"] for t in tasks if t.get("status") == "WAITING_USER"]
    gate_passed = delivery.get("stage2_gate") == "PASSED"
    stage = delivery.get("current_stage", {})
    stage_label = f"{stage.get('id', 'Stage 2')}（{stage.get('title', '')}）"
    gate_label = "已通过（PASSED）" if gate_passed else delivery.get("stage2_gate_label", "尚未通过")
    if gate_passed:
        boundary = (
            '<p><strong>状态边界：</strong>R-001 人工视觉验收为 PARTIAL；VS2-04 审查任务已完成（ACCEPTED），第 4、5 项已知限制保留 PARTIAL；'
            'Stage 1 Gate 已通过、Stage 2 Gate 已通过（PASSED，仅 VS001 只读审查切片范围）；'
            'VS2-05 保持 DEFERRED，ETH3D delivery_area 仅限 CC BY-NC-SA 4.0 非商业研究。</p>'
        )
    else:
        boundary = (
            '<p><strong>状态边界：</strong>R-001 人工视觉验收为 PARTIAL；'
            f'Stage 1 Gate 已通过、Stage 2 Gate {delivery.get("stage2_gate_label", "尚未通过")}；'
            'ETH3D delivery_area 仅限 CC BY-NC-SA 4.0 非商业研究。</p>'
        )
    return (
        '<noscript><div class="noscript-fallback"><h1>Kynorbit 项目门户（无脚本模式）</h1>'
        f'<p>{portal.get("portal", {}).get("plain_explanation", "")}</p>'
        f'<p><strong>当前阶段：</strong>{stage_label} · Stage 2 Gate {gate_label}。'
        f'已完成任务：{"、".join(done) or "—"}；等待项目负责人：{"、".join(waiting) or "—"}。</p>'
        + boundary +
        '<p>启用 JavaScript 可查看交互式架构图、端到端流程图与实验原理图。权威文档：'
        '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/START_HERE.md">Start Here 项目入口</a>、'
        '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/09-dashboard/PROJECT-OVERVIEW.md">项目状态摘要</a>、'
        '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/DELIVERY-ROADMAP-v1.0.md">交付路线图</a>。</p>'
        '</div></noscript>'
    )


def make_portal_data() -> dict[str, Any]:
    content = read_json("docs/data/portal-content.json")
    projects_doc = read_json("03-projects/PROJECT-REGISTRY.json")
    project_status = read_json("03-projects/PROJECT-STATUS.json")
    experiments_doc = read_json("04-experiments/EXPERIMENT-REGISTRY.json")
    datasets_doc = read_json("05-datasets/DATASET-REGISTRY.json")
    human_doc = read_json("09-dashboard/HUMAN-ACCEPTANCE.json")
    goal_program = read_json("00-program/goal-baseline.json")
    if goal_program.get("schema_version") != 1 or goal_program.get("kind") != "goal_baseline":
        raise RuntimeError("00-program/goal-baseline.json is not a valid Kynorbit goal baseline")
    if len(goal_program.get("goals", [])) != 12 or len(goal_program.get("stages", [])) != 4:
        raise RuntimeError("Goal baseline must expose 12 goals and 4 overall phases to the portal")
    roadmap = read_text("00-program/DELIVERY-ROADMAP-v1.0.md")
    backlog = read_text("00-program/ACTIVE-BACKLOG.md")
    datasets = {d["id"]: d for d in datasets_doc.get("datasets", []) if d.get("id")}
    human_items = human_doc.get("items", [])
    registered_experiments = experiments_doc.get("experiments", [])
    curated_experiments = content.get("experiments", {})
    missing = sorted({e.get("id") for e in registered_experiments} - set(curated_experiments))
    if missing:
        raise RuntimeError("Missing portal explanation for registered experiment(s): " + ", ".join(missing))

    experiments: list[dict[str, Any]] = []
    for item in registered_experiments:
        eid = item["id"]
        detail = curated_experiments[eid]
        state, explanation = experiment_status(item, human_items)
        dataset_records = []
        for dataset_id in item.get("dataset_ids", []):
            if dataset_id not in datasets:
                raise RuntimeError(f"{eid} references unknown dataset {dataset_id}")
            dataset = datasets[dataset_id]
            dataset_records.append({
                "id": dataset_id, "name": dataset.get("name", dataset_id),
                "license": dataset.get("license", "未记录"),
                "license_status": dataset.get("license_status", "UNKNOWN"),
                "license_status_label": license_status_label(str(dataset.get("license_status", "UNKNOWN"))),
                "download_status": dataset.get("download_status", "UNKNOWN"),
                "download_status_label": acquisition_status_label(str(dataset.get("download_status", "UNKNOWN"))),
                "intended_use": dataset.get("intended_use", ""),
                "official_url": dataset.get("official_url"),
            })
        readme_path = experiment_readme_path(eid)
        acceptance_path = f"04-experiments/{item.get('acceptance_file', '')}"
        links = [{"label": "实验说明", "url": github_file(readme_path)}]
        if acceptance_path.endswith("ACCEPTANCE.md"):
            links.append({"label": "验收标准", "url": github_file(acceptance_path)})
        for path in detail.get("links", []):
            links.append({"label": Path(path).name, "url": github_file(path)})
        experiments.append({
            **item,
            "display_title": detail["title"], "plain_explanation": detail["plain"],
            "research_question": detail["research"], "capability_domains": detail.get("capabilities", []),
            "approach": detail.get("approach", []), "results": detail.get("results", []),
            "limitations": detail.get("limitations", []), "next_gate_explanation": detail.get("next", ""),
            "metrics": detail.get("metrics", []), "display_status": state,
            "status_label": status_label(state), "status_explanation": explanation,
            "coordinating_project_record": next((p for p in projects_doc.get("projects", []) if p.get("id") == item.get("coordinating_project")), None),
            "target_project_record": next((p for p in projects_doc.get("projects", []) if p.get("id") == item.get("target_project")), None),
            "datasets": dataset_records, "human_acceptance": acceptance_for_experiment(eid, human_items),
            "links": links,
        })

    for exp in experiments:
        for metric in exp.get("metrics", []):
            if not isinstance(metric, dict) or not str(metric.get("scope", "")).strip():
                raise RuntimeError(f"experiment {exp['id']} metric {metric.get('label')} lacks explicit scope/applicability text")

    current_phase = str(project_status.get("current_phase", ""))
    overall = str(project_status.get("overall_acceptance", ""))
    stages = []
    for stage in content.get("stages", []):
        status, explanation = stage_status(stage["id"], current_phase, overall, roadmap, backlog)
        stages.append({**stage, "status": status, "status_label": status_label(status), "status_explanation": explanation})

    tasks = parse_backlog_tasks(backlog)
    next_gate = project_status.get("next_gate", [])
    active_work = project_status.get("active_work", [])
    current_stage = next((s for s in stages if s["status"] == "IN_PROGRESS"), None)
    if current_stage is None:
        current_stage = next((s for s in reversed(stages) if s["status"] == "DONE"), stages[-1] if stages else {})
    stage2_gate_passed = "STAGE_2_GATE_PASSED" in overall.upper()

    project_cards = []
    for item in projects_doc.get("projects", []):
        extra = content.get("projects", {}).get("extra_notes", {}).get(item.get("id"), "")
        mode = item.get("repository_mode", "")
        remote_created = bool(item.get("repository_url"))
        project_cards.append({
            **item, "status_label": status_label(str(item.get("lifecycle", "UNKNOWN"))),
            "repository_kind": "monorepo 目录" if mode == "MONOREPO_DIRECTORY" else ("独立仓库" if remote_created else "尚未建立独立仓库"),
            "repository_created": remote_created, "display_note": extra,
            "dependency_names": item.get("depends_on", []),
        })

    context = {
        "experiments": {e["id"]: e for e in experiments},
        "human": {str(item.get("item_id")): item for item in human_items},
        "tasks": {t["id"]: t for t in tasks},
        "datasets": datasets,
        "overall": overall,
    }
    architecture_diagram = build_architecture_diagram(content.get("architecture_diagram", {}), context)
    delivery_flow = build_delivery_flow(content.get("delivery_flow", {}), context)
    experiment_principle = build_experiment_principle(content.get("experiment_principle", {}))
    work_loop = build_work_loop(content.get("work_loop", {}), context)
    principles = build_principles(content.get("principles", {}), context, architecture_diagram, tasks, experiments, overall, content.get("delivery", {}).get("measurements", []))

    return {
        "schema_version": 1, "content_updated_at": content.get("content_updated_at"),
        "experience": content.get("experience", {}),
        "portal": content["portal"], "capabilities": content.get("capabilities", []),
        "stages": stages, "architecture": content.get("architecture", []),
        "architecture_diagram": architecture_diagram, "work_loop": work_loop, "principles": principles,
        "traceability_map": build_traceability_map(content.get("traceability_map", []), architecture_diagram, context),
        "experiments": experiments, "experiment_principle": experiment_principle,
        "projects": {"program": projects_doc.get("program", {}),
                     "program_explanation": content.get("projects", {}).get("program", {}),
                     "items": project_cards},
        "delivery": {
            **content.get("delivery", {}), "tasks": [t for t in tasks if t["id"].startswith("VS2-")],
            "flow": delivery_flow,
            "stage2_gate": "PASSED" if stage2_gate_passed else "NOT_PASSED",
            "stage2_gate_label": "已通过" if stage2_gate_passed else "尚未通过",
            "current_stage": current_stage, "next_gate": next_gate,
            "active_work": active_work, "blockers": project_status.get("blockers", []),
            "human_acceptance": human_items, "human_acceptance_policy": human_doc.get("policy", ""),
            "license_scope": project_status.get("authorization", {}),
            "links": {
                "roadmap": github_file("00-program/DELIVERY-ROADMAP-v1.0.md"),
                "backlog": github_file("00-program/ACTIVE-BACKLOG.md"),
                "slice": github_file("00-program/VERTICAL-SLICE-001.md"),
                "issue": f"https://github.com/{OWNER_REPO}/issues/27",
                "code_pr": f"https://github.com/{OWNER_REPO}/pull/26",
                "vs2_evidence": f"https://github.com/{OWNER_REPO}/tree/master/viewer/evidence/vs001-runtime-scene",
                "review_packet": f"https://github.com/{OWNER_REPO}/tree/master/viewer/evidence/vs001-runtime-scene/review-packet",
            },
        },
        "glossary": content.get("glossary", []), "glossary_flow": content.get("glossary_flow", {}),
        "faqs": content.get("faqs", []),
        "goal_program": goal_program,
        "meta": {
            "repository": OWNER_REPO,
            "default_branch": projects_doc.get("program", {}).get("default_branch", "master"),
            "last_recorded_verification": {
                "date": project_status.get("last_verified_at"),
                "commit": project_status.get("last_verified_commit"),
                "note": "这是项目状态文件中最后一次记录的验证基准，不等于当前 master HEAD 或本次网站部署提交。",
            },
            "publishing": project_status.get("publishing", {}),
            "source_of_truth": [
                {"name":"项目章程/战略/范围","path":"00-program/CHARTER.md / VISION.md / SCOPE.md / PROJECT-STRATEGY-v1.0.md"},
                {"name":"阶段路线与活动任务","path":"00-program/DELIVERY-ROADMAP-v1.0.md / ACTIVE-BACKLOG.md"},
                {"name":"项目注册表与状态","path":"03-projects/PROJECT-REGISTRY.json / PROJECT-STATUS.json"},
                {"name":"实验注册表与详细实验说明","path":"04-experiments/EXPERIMENT-REGISTRY.json / 每个实验 README、ACCEPTANCE 和报告"},
                {"name":"数据集许可与状态","path":"05-datasets/DATASET-REGISTRY.json"},
                {"name":"人工验收记录","path":"09-dashboard/HUMAN-ACCEPTANCE.json"},
                {"name":"G01–G12 总体目标与第一阶段 Backlog","path":"00-program/goal-baseline.json / GOAL-BASELINE-v1.0.md"},
                {"name":"统一评估协议","path":"06-quality/evaluation-protocol-v1.0.json"},
            ],
            "generated_file": "docs/data/command-center.json",
            "build_identity_note": "last_recorded_verification 来自 03-projects/PROJECT-STATUS.json（最后一次记录的验证，不是实时 GitHub 状态）；构建提交与 Pages Run 来自 docs/data/site-build.json（部署时由工作流注入，本地预览由生成器写入当前 Git HEAD）。",
        },
    }


def make_legacy_summary(portal: dict[str, Any]) -> dict[str, Any]:
    delivery = portal["delivery"]
    return {
        "updated_at": portal.get("content_updated_at"),
        "repository": portal["meta"]["repository"],
        "overall_status": "STAGE_2_IN_PROGRESS" if delivery["stage2_gate"] != "PASSED" else "STAGE_2_COMPLETE",
        "current_stage": {
            "id": delivery.get("current_stage", {}).get("id", "Stage 2"),
            "name": delivery.get("current_stage", {}).get("title", "Vertical Slice 001"),
            "status": delivery.get("current_stage", {}).get("status", "IN_PROGRESS"),
            "gate": f"Stage 1 PASS · Stage 2 Gate {delivery['stage2_gate_label']}",
            "summary": (
                "VS2-01/02/03/04 已完成；VS2-04 人工审查复验记录为 ACCEPTED（第 4、5 项已知限制保留 PARTIAL）；"
                "Stage 2 Gate 已通过（PASSED，仅 VS001 只读审查切片范围）；R-001 维持 PARTIAL。"
            ) if delivery["stage2_gate"] == "PASSED" else "VS2-01/02/03 已交付；Stage 2 Gate 尚未通过。",
        },
        "tasks": delivery.get("tasks", []),
        "stages": [{"id": s["id"], "name": s["title"], "status": s["status"], "description": s["goal"]} for s in portal["stages"]],
        "scenario": {"name": delivery.get("name"), "user_task": delivery.get("user_task"),
                     "input": delivery.get("input"), "license": delivery.get("license"),
                     "acceptance": delivery.get("stage2_gate_label")},
        "next_steps": delivery.get("next_gate", []),
        "architecture_layers": [{"name": a["name"], "description": a["role"]} for a in portal["architecture"]],
        "links": delivery.get("links", {}),
    }


def html_shell(slug: str, title: str, description: str, fallback: str = "") -> str:
    sheet = "spatial"
    theme_color = "#070b10"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="{theme_color}">
  <meta name="description" content="{description}">
  <link rel="icon" href="data:,">
  <title>{title} · Kynorbit</title>
  <link rel="stylesheet" href="./assets/portal.css">
  <link rel="stylesheet" href="./assets/portal-spatial.css">
  <link rel="stylesheet" href="./assets/portal-v4.css">
  <script defer src="./assets/vendor/gsap/gsap.min.js"></script>
  <script defer src="./assets/portal-diagrams.js"></script>
  <script defer src="./assets/portal-spatial.js"></script>
  <script defer src="./assets/portal-principles.js"></script>
  <script defer src="./assets/portal.js"></script>
</head>
<body data-page="{slug}" data-sheet="{sheet}">
  <a class="skip-link" href="#main">跳到正文</a>
  <div id="portal-root">
    <div class="loading-shell"><span class="brand-mark">K</span><div><strong>Kynorbit</strong><p>正在整理项目资料…</p></div></div>
  </div>
  {fallback}
</body>
</html>
"""


def generated_overview(portal: dict[str, Any]) -> str:
    lines = [
        "# Generated Kynorbit Portal Index", "",
        "> Generated from canonical project/experiment/dataset/acceptance registries and curated explanations. Do not hand-edit.", "",
        "## Project portfolio", "",
        "| ID | Project | Lifecycle | Repository | Role |", "|---|---|---|---|---|",
        f"| KYN-PROGRAM | {portal['projects']['program'].get('name', 'Kynorbit Program')} | ACTIVE | 总控仓库 | {portal['projects']['program'].get('role', '')} |",
    ]
    for p in portal["projects"]["items"]:
        lines.append(f"| {p['id']} | {p['name']} | {p.get('lifecycle')} | {p['repository_kind']} | {p.get('role', '')} |")
    lines += ["", "## Experiments", "", "| ID | Name | Lifecycle | Display status | Target project | Datasets |", "|---|---|---|---|---|---|"]
    for e in portal["experiments"]:
        lines.append(f"| {e['id']} | {e['name']} | {e.get('lifecycle', 'UNKNOWN')} | {e['display_status']} | {e.get('target_project', '')} | {', '.join(e.get('dataset_ids', [])) or '—'} |")
    lines += ["", "## Stage status", "", "| Stage | Status | Goal |", "|---|---|---|"]
    for s in portal["stages"]:
        lines.append(f"| {s['id']} | {s['status']} | {s['goal']} |")
    lines += ["", "## Current delivery", "", f"- Stage 2 Gate: {portal['delivery']['stage2_gate']}", "- Stage 2 tasks:", ""]
    for t in portal["delivery"]["tasks"]:
        lines.append(f"  - {t['id']} — {t['status']} — {t['title']}")
    lines += ["", "## Data rights", ""]
    for e in portal["experiments"]:
        for d in e["datasets"]:
            lines.append(f"- {e['id']} uses {d['id']}: license {d['license']}, rights {d['license_status']}, acquisition {d['download_status']}.")
    lines += ["", "## Generation policy", "", "- Portal explanations: docs/data/portal-content.json.", "- Dynamic status/identity/rights: canonical registries and project status files.", "- No runtime GitHub API calls are made by the website.", ""]
    return "\n".join(lines)


def main() -> int:
    check = "--check" in sys.argv[1:]
    portal = make_portal_data()
    payload = json.dumps(portal, ensure_ascii=False, indent=2) + "\n"
    legacy = json.dumps(make_legacy_summary(portal), ensure_ascii=False, indent=2) + "\n"
    head = git_head_info()
    local_build = {
        "kind": "LOCAL_GENERATED_PREVIEW",
        "commit": head.get("commit"),
        "branch": head.get("branch"),
        "run_id": None,
        "generated_at": None,
        "note": "Local preview identity from git HEAD. Pages deployment replaces this file with the actual workflow commit and run identity.",
    }
    outputs: list[tuple[Path, str]] = [
        (DOCS / "data" / "command-center.json", payload),
        (DOCS / "data" / "project-dashboard.json", legacy),
        (DOCS / "data" / "site-build.json", json.dumps(local_build, ensure_ascii=False, indent=2) + "\n"),
        (ROOT / "09-dashboard" / "PROJECT-OVERVIEW.md", generated_overview(portal)),
    ]
    fallback = noscript_fallback(portal)
    for filename, (slug, title, description) in PAGES.items():
        outputs.append((DOCS / filename, html_shell(slug, title, description, fallback)))
    site_build_path = DOCS / "data" / "site-build.json"
    ok = True
    for path, text in outputs:
        if check and path == site_build_path:
            # Build/deploy identity is intentionally git-ignored and changes with every commit/run.
            continue
        if not write_text(path, text, check):
            ok = False
    if check and not ok:
        print("Portal generated outputs are stale. Run: python scripts/generate_dashboard.py")
        return 1
    print("KYNORBIT PORTAL DATA")
    print(f"projects={len(portal['projects']['items']) + 1} experiments={len(portal['experiments'])} datasets={len({d['id'] for e in portal['experiments'] for d in e['datasets']})} stages={len(portal['stages'])}")
    print("RESULT: PASS" if ok else "RESULT: GENERATED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PORTAL GENERATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
