#!/usr/bin/env python3
"""Validate the generated Kynorbit portal, source coverage and critical status boundaries."""
from __future__ import annotations

import json
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Unable to read valid JSON {path.relative_to(ROOT)}: {exc}")
        return {}


def main() -> int:
    data_path = DOCS / "data" / "command-center.json"
    if not data_path.is_file():
        fail("Generated docs/data/command-center.json is missing; run scripts/generate_dashboard.py first.")
        portal = {}
    else:
        portal = load(data_path)

    if portal:
        for key in ("experience", "portal", "capabilities", "stages", "architecture", "experiments", "projects", "delivery", "glossary", "glossary_flow", "faqs", "goal_program", "meta"):
            if key not in portal:
                fail(f"Portal data missing required root field: {key}")

        goal_program = portal.get("goal_program", {})
        canonical_goal_program = load(ROOT / "00-program" / "goal-baseline.json")
        if goal_program != canonical_goal_program:
            fail("Portal goal_program must exactly match 00-program/goal-baseline.json.")
        goal_ids = [item.get("id") for item in goal_program.get("goals", [])]
        if goal_ids != [f"G{i:02d}" for i in range(1, 13)]:
            fail(f"Portal goal_program must contain G01-G12 in order, got {goal_ids}.")
        if any(not str(item.get("next_step", "")).strip() for item in goal_program.get("goals", [])):
            fail("Portal goal_program must expose a non-empty next_step for every G01-G12 goal.")
        guidance = goal_program.get("dependency_guidance", {})
        guidance_categories = {
            "parallel_work_packages",
            "hard_dependency_sequences",
            "route_decisions",
            "real_data_or_gpu_work",
            "owner_acceptance_or_authorization",
        }
        if (
            not guidance.get("foundation_goals")
            or any(not guidance.get(category) for category in guidance_categories)
        ):
            fail("Portal goal_program must expose foundation goals and all five dependency-guidance work categories.")
        goal_phases = goal_program.get("stages", [])
        if [item.get("id") for item in goal_phases] != ["phase_1", "phase_2", "phase_3", "phase_4"]:
            fail("Portal goal_program must contain four overall phases in order.")
        if any(item.get("gate_status") != "NOT_PASSED" for item in goal_phases):
            fail("All four G01-G12 overall phase Gates must remain NOT_PASSED.")
        gate_dimension_keys = {
            "functional_acceptance",
            "data_correctness",
            "quality_evaluation",
            "test_coverage",
            "runtime_evidence",
            "performance_and_resources",
            "license_and_provenance",
            "documentation_and_status_sync",
            "known_limitations",
            "owner_decisions",
        }
        for phase in goal_phases:
            if set(phase.get("gate_dimensions", {})) != gate_dimension_keys:
                fail(f"Portal phase {phase.get('id')} must expose exactly ten Gate dimensions.")
            for field in ("risks", "cross_stage_constraints", "parallel_research_tasks"):
                if not phase.get(field):
                    fail(f"Portal phase {phase.get('id')} must expose non-empty {field}.")
        if len(goal_program.get("goal_dependencies", [])) != 39:
            fail("Portal goal_program dependency topology must contain all 39 canonical edges.")
        first_phase_tasks = goal_program.get("first_phase_backlog", [])
        if len(first_phase_tasks) != 9 or not {"DONE", "READY"}.issubset({str(t.get("status")) for t in first_phase_tasks}):
            fail("Portal goal_program must expose the nine first-phase tasks with DONE/READY boundaries.")
        workspace = goal_program.get("project_workspace_model", {})
        workspace_entities = [item.get("id") for item in workspace.get("entity_types", [])]
        if workspace_entities != ["project", "dataset", "task", "experiment", "run", "artifact", "review", "delivery"]:
            fail("Portal project workspace must define the eight lifecycle entities in order.")
        if len(workspace.get("relations", [])) != 8 or not workspace.get("current_traces"):
            fail("Portal project workspace must expose eight relations and at least one real trace.")
        if not any("goal-baseline.json" in str(item.get("path", "")) for item in portal.get("meta", {}).get("source_of_truth", [])):
            fail("Portal meta.source_of_truth must list the G01-G12 goal baseline.")

        evaluation_stage = next((s for s in portal.get("experiment_principle", {}).get("stages", []) if s.get("id") == "evaluation"), {})
        vs204_metric = next((m for m in evaluation_stage.get("metrics", []) if m.get("label") == "VS2-04"), {})
        if vs204_metric.get("value") != "ACCEPTED":
            fail("Portal evaluation metric for VS2-04 must remain current ACCEPTED while item 4/5 quality limits stay PARTIAL.")
        current_goal_strings = [
            next((m for m in portal.get("architecture_diagram", {}).get("feedback_group", {}).get("modules", []) if m.get("id") == "human_acceptance"), {}).get("role", ""),
            portal.get("principles", {}).get("sequence", {}).get("note", ""),
            evaluation_stage.get("summary", ""),
            " ".join(evaluation_stage.get("details", [])),
        ]
        current_goal_text = " ".join(str(item) for item in current_goal_strings)
        for phrase in ("当前 VS2-04 = PARTIAL", "Stage 2 Gate 仍未通过", "VS2-04 当前为 PARTIAL", "VS2-04 独立场景工作流审查已于 2026-12-27 记录为 PARTIAL"):
            if phrase in current_goal_text:
                fail(f"Portal current-state explanation still contains stale pre-review wording: {phrase}")
        if "ACCEPTED" not in current_goal_text or "PASSED" not in current_goal_text or "2026-12-27" not in current_goal_text:
            fail("Portal current-state explanations must distinguish current ACCEPTED/PASSED state from preserved 2026-12-27 history.")

        capabilities = portal.get("capabilities", [])
        if [item.get("id") for item in capabilities] != ["A", "B", "C", "D", "E"]:
            fail("Capability map must contain exactly A–E in order.")
        stages = portal.get("stages", [])
        if [item.get("id") for item in stages] != [f"Stage {i}" for i in range(5)]:
            fail("Delivery roadmap must contain Stage 0 through Stage 4 in order.")
        for stage in stages:
            for field in ("goal", "why", "work", "deliverables", "gate", "not_scope", "depends_on", "inputs", "modules", "tests", "evidence", "license", "risks", "sources"):
                if not stage.get(field):
                    fail(f"{stage.get('id')} is missing stage detail: {field}")
            if stage.get("status") not in ("DONE", "IN_PROGRESS", "PLANNED", "PASS", "UNKNOWN"):
                fail(f"{stage.get('id')} has unexpected stage status: {stage.get('status')}")
        meta = portal.get("meta", {})
        if not isinstance(meta.get("last_recorded_verification"), dict):
            fail("Portal meta.last_recorded_verification is missing.")
        if not meta.get("build_identity_note"):
            fail("Portal meta.build_identity_note (verification vs build vs deploy identity) is missing.")

        experiments = portal.get("experiments", [])
        expected_ids = {"R-001", "R-002", "R-003", "C-001", "G-001", "H-001", "D-001"}
        actual_ids = {item.get("id") for item in experiments}
        if actual_ids != expected_ids:
            fail(f"Experiment coverage mismatch: expected {sorted(expected_ids)}, got {sorted(actual_ids)}.")

        for experiment in experiments:
            eid = experiment.get("id")
            for field in ("display_title", "plain_explanation", "research_question", "approach", "results", "limitations", "next_gate_explanation", "links"):
                value = experiment.get(field)
                if value is None or value == "" or value == []:
                    fail(f"{eid} is missing portal detail: {field}")
            if not experiment.get("links"):
                fail(f"{eid} has no primary source links.")
            for dataset in experiment.get("datasets", []):
                if not dataset.get("license_status"):
                    fail(f"{eid}/{dataset.get('id')} has no explicit license status.")

        by_id = {item.get("id"): item for item in experiments}
        required_states = {
            "R-001": "PARTIAL",
            "R-002": "PLANNED",
            "R-003": "BASELINE_ONLY",
            "C-001": "REJECTED",
            "G-001": "IN_PROGRESS",
            "H-001": "BLOCKED_LICENSE",
            "D-001": "BLOCKED_LICENSE",
        }
        for eid, expected in required_states.items():
            actual = by_id.get(eid, {}).get("display_status")
            if actual != expected:
                fail(f"{eid} status boundary changed unexpectedly: expected {expected}, got {actual}.")

        delivery = portal.get("delivery", {})
        if delivery.get("stage2_gate") != "PASSED":
            fail("Stage 2 Gate must be PASSED after the owner's 2026-12-31 post-merge acceptance decision.")
        waiting_tasks = [item.get("id") for item in delivery.get("tasks", []) if item.get("status") == "WAITING_USER"]
        next_gate_text = " ".join(str(item) for item in delivery.get("next_gate", []))
        owner_action_pending = bool(waiting_tasks)
        stale_pr41_phrases = (
            "PR_41_OPEN",
            "PR #41 remains OPEN",
            "PR #41 尚未合并",
            "PR #41 未合并",
            "PR #41 候选未合并",
            "等待负责人复验且尚未合并",
            "是否合并 PR #41",
            "PR #41 复验与后续授权",
            "缺 XYZ 轴指示与图层透明度/颜色控制",
        )
        for phrase in stale_pr41_phrases:
            if phrase in next_gate_text:
                fail(f"delivery.next_gate still contains stale pre-merge PR #41 wording: {phrase}")
        if "VS2-04" in next_gate_text and ("复验" in next_gate_text and "完成" not in next_gate_text):
            fail("delivery.next_gate must not still ask for an unfinished VS2-04 re-review.")
        task = next((item for item in delivery.get("tasks", []) if item.get("id") == "VS2-04"), None)
        if not task or task.get("status") != "DONE":
            fail("VS2-04 review task must be DONE after review and limit disposition are complete.")
        for vs205_id in ("VS2-05", "VS2-06"):
            t_item = next((item for item in delivery.get("tasks", []) if item.get("id") == vs205_id), None)
            if not t_item or t_item.get("status") != "DEFERRED":
                fail(f"{vs205_id} must remain DEFERRED.")
        current_delivery_text = " ".join(
            str(value)
            for value in (
                delivery.get("current_stage", {}).get("summary", ""),
                task.get("detail", ""),
                task.get("acceptance", ""),
                " ".join(str(item) for item in delivery.get("next_gate", [])),
                " ".join(str(item) for item in delivery.get("blockers", [])),
                " ".join(str(item) for item in delivery.get("active_work", [])),
            )
        )
        for phrase in stale_pr41_phrases:
            if phrase in current_delivery_text:
                fail(f"Current portal delivery state still contains stale PR #41 wording: {phrase}")
        stage2 = next((item for item in stages if item.get("id") == "Stage 2"), {})
        stage_by_id = {s.get("id"): s.get("status") for s in stages}
        expected_stage_statuses = {"Stage 0": "DONE", "Stage 1": "DONE", "Stage 2": "DONE", "Stage 3": "PLANNED", "Stage 4": "PLANNED"}
        if stage_by_id != expected_stage_statuses:
            fail(f"Stage statuses must be {expected_stage_statuses}, got {stage_by_id}.")
        if delivery.get("current_stage", {}).get("id") != "Stage 2" or delivery.get("current_stage", {}).get("status") != "DONE":
            fail("delivery.current_stage must be Stage 2 with status DONE.")
        stage2_text = " ".join(str(item) for item in stage2.get("risks", []))
        faq_text = " ".join(str(item.get("a", "")) for item in portal.get("faqs", []))
        for phrase in stale_pr41_phrases:
            if phrase in stage2_text or phrase in faq_text:
                fail(f"Portal narrative still contains stale PR #41 wording: {phrase}")
        vs204_human = next((item for item in delivery.get("human_acceptance", []) if item.get("item_id") == "VS2-04"), None)
        if not vs204_human or str(vs204_human.get("status", "")).upper() != "ACCEPTED":
            fail("HUMAN-ACCEPTANCE.json must contain VS2-04 = ACCEPTED (decided 2026-12-31).")
        else:
            v_dec = vs204_human.get("decision") or {}
            verdict_by_num = {int(it["item"]): str(it.get("verdict", "")).upper() for it in v_dec.get("items", []) if "item" in it}
            expected_verdicts = {1: "PASS", 2: "PASS", 3: "PASS", 4: "PARTIAL", 5: "PARTIAL", 6: "PASS", 7: "PASS"}
            if verdict_by_num != expected_verdicts:
                fail(f"VS2-04 item verdicts must keep 4 and 5 as PARTIAL and 1/2/3/6/7 as PASS, got {verdict_by_num}.")
            if v_dec.get("stage2_gate") != "PASSED" or v_dec.get("overall") != "PASS":
                fail("VS2-04 decision must record overall PASS and stage2_gate PASSED.")
            if not vs204_human.get("previous_decision_2026_12_27"):
                fail("VS2-04 2026-12-27 PARTIAL decision must be preserved in previous_decision_2026_12_27.")
            if not v_dec.get("accepted_limits"):
                fail("VS2-04 accepted_limits must explicitly document formally accepted limits.")
            dim_reviews = v_dec.get("dimension_reviews") or {}
            expected_dims = {"A_fused_point_cloud": "PARTIAL", "B_poisson_mesh": "PARTIAL", "C_runtime_scene_and_viewer": "PASS"}
            actual_dims = {k: str((dim_reviews.get(k) or {}).get("verdict", "")).upper() for k in expected_dims}
            if actual_dims != expected_dims:
                fail(f"VS2-04 dimension_reviews must keep A/B PARTIAL and C PASS, got {actual_dims}.")
        for r001_mid in ("R-001-MESH-GATE",):
            r_mesh = next((item for item in delivery.get("human_acceptance", []) if item.get("item_id") == r001_mid), None)
            if not r_mesh or str(r_mesh.get("status", "")).upper() != "PARTIAL":
                fail(f"{r001_mid} must remain PARTIAL.")
        r001_human = next((item for item in delivery.get("human_acceptance", []) if item.get("item_id") == "R-001-VISUAL"), None)
        if not r001_human or str(r001_human.get("status", "")).upper() != "PARTIAL":
            fail("R-001-VISUAL must remain PARTIAL (existing verdict maintained).")
        if vs204_human and vs204_human.get("status") == "ACCEPTED":
            r_dec = (r001_human or {}).get("decision") or {}
            if r_dec.get("known_pose") != "PARTIAL" or r_dec.get("independent_sfm") != "PARTIAL":
                fail("R-001-VISUAL known_pose and independent_sfm must remain PARTIAL.")
        vs203 = next((item for item in delivery.get("tasks", []) if item.get("id") == "VS2-03"), None)
        if vs203 and vs203.get("status") == "DONE":
            stale = [
                blocker for blocker in delivery.get("blockers", [])
                if "VS001" in str(blocker)
                and "real delivery_area package browser E2E" in str(blocker)
                and "pending" in str(blocker).lower()
            ]
            if stale:
                fail("VS2-03 is DONE but an obsolete real-package browser E2E pending blocker is still published.")
        for field in ("user_task", "input", "license", "pipeline", "facts", "task_explanations", "limits", "links", "status_distinctions", "measurements"):
            if not delivery.get(field):
                fail(f"Current delivery explanation is missing: {field}")
        measurements = delivery.get("measurements", [])
        if len(measurements) < 6:
            fail("Current delivery must expose real measurement records (environment, errors, cold load, FPS, heap, package size, negative cases, geometry audit).")
        measurement_text = " ".join(str(m.get("value", "")) + " " + str(m.get("note", "")) for m in measurements)
        for needle in ("0 / 0", "951.0 ms", "99.251%"):
            if needle not in measurement_text:
                fail(f"delivery.measurements is missing recorded value: {needle}")
        distinctions = delivery.get("status_distinctions", [])
        if len(distinctions) < 5:
            fail("Current delivery must explain all five status distinctions (CI, synthetic E2E, real package, human acceptance, Stage Gate).")

        # Repository links must point to real files in this checkout (no dead evidence links).
        repo_prefix = "https://github.com/Vin535LFJ/Kynorbit/blob/master/"
        checked_links = 0

        def check_repo_link(url: str, where: str) -> None:
            nonlocal checked_links
            if not url or not url.startswith(repo_prefix):
                return
            relative = url[len(repo_prefix):].split("#", 1)[0]
            checked_links += 1
            if not (ROOT / relative).exists():
                fail(f"{where} links to a missing repository path: {relative}")

        project_status = load(ROOT / "03-projects" / "PROJECT-STATUS.json")
        project_dashboard = load(DOCS / "data" / "project-dashboard.json")
        repository_status = project_status.get("repository", {})
        candidate_status = str(project_status.get("verification", {}).get("vs2_04_viewer_review_controls_candidate", ""))
        if "PR_41_MERGED" not in candidate_status or "POST_MERGE_REVIEW_COMPLETED" not in candidate_status or "AWAITING_OWNER_POST_MERGE" in candidate_status:
            fail("PROJECT-STATUS verification must record PR #41 merged and owner post-merge review completed.")
        if "STAGE_2_GATE_PASSED" not in str(project_status.get("overall_acceptance", "")):
            fail("PROJECT-STATUS overall_acceptance must contain STAGE_2_GATE_PASSED.")
        active_project_text = " ".join(
            str(value)
            for value in (
                repository_status.get("working_tree", ""),
                candidate_status,
                " ".join(str(item) for item in project_status.get("active_work", [])),
                " ".join(str(item) for item in project_status.get("blockers", [])),
                " ".join(str(item) for item in project_status.get("next_gate", [])),
                " ".join(
                    str(item.get("acceptance", ""))
                    for item in project_dashboard.get("tasks", [])
                ),
            )
        )
        for phrase in stale_pr41_phrases:
            if phrase in active_project_text:
                fail(f"Current PROJECT-STATUS fields still contain stale PR #41 wording: {phrase}")
        post_merge_stale_phrases = (
            "will publish this VS001 Stage 2 closure once the closure PR merges",
            "closure changes are on branch docs/vs001-vs204-closure awaiting PR review",
            "收尾 PR 合并入 master 后将由下一次 Pages 部署刷新",
        )
        publishing_text = json.dumps(project_status.get("publishing", {}), ensure_ascii=False)
        current_post_merge_text = (
            " ".join(str(item) for item in project_status.get("active_work", []))
            + "\n"
            + str(project_status.get("operational_state_correction_2026_12_31", ""))
            + "\n"
            + publishing_text
        )
        for phrase in post_merge_stale_phrases:
            if phrase in current_post_merge_text:
                fail(f"Post-merge publishing status still contains pre-merge pending wording: {phrase}")
        if str(project_status.get("publishing", {}).get("last_success", {}).get("commit", "")).startswith("a16f0d9"):
            fail("PROJECT-STATUS publishing.last_success must record a deployment containing PR #43, not the pre-closure a16f0d9 deploy.")
        if project_status.get("publishing", {}).get("last_success", {}).get("commit") != repository_status.get("last_verified_master_commit"):
            fail("PROJECT-STATUS publishing.last_success.commit must match repository.last_verified_master_commit.")
        verified_master_commit = project_status.get("last_verified_commit")
        if verified_master_commit != repository_status.get("last_verified_master_commit"):
            fail("PROJECT-STATUS last_verified_commit must match repository.last_verified_master_commit.")
        if not (
            repository_status.get("last_verified_master_commit")
            == repository_status.get("latest_verified_master_commit")
            == repository_status.get("latest_master_commit")
        ):
            fail("PROJECT-STATUS latest and last-verified master commit fields must describe one verified snapshot.")
        if repository_status.get("last_verified_master_ci_run") != repository_status.get("latest_master_ci_run"):
            fail("PROJECT-STATUS latest and last-verified master CI runs must match.")
        if repository_status.get("latest_master_pages_run") != project_status.get("publishing", {}).get("last_success", {}).get("run_id"):
            fail("PROJECT-STATUS latest master Pages run must match publishing.last_success.run_id.")
        if portal.get("meta", {}).get("last_recorded_verification", {}).get("commit") != verified_master_commit:
            fail("Portal meta.last_recorded_verification must match PROJECT-STATUS.last_verified_commit.")
        for asset in ("assets/portal.js", "assets/portal-principles.js"):
            source_text = (DOCS / asset).read_text(encoding="utf-8")
            for phrase in stale_pr41_phrases:
                if phrase in source_text:
                    fail(f"Portal source docs/{asset} still contains stale PR #41 wording: {phrase}")

        for experiment in experiments:
            for entry in experiment.get("links", []):
                check_repo_link(str(entry.get("url", "")), str(experiment.get("id")))
        for stage in stages:
            for source in stage.get("sources", []):
                check_repo_link(repo_prefix + str(source), str(stage.get("id")))
        for url in (delivery.get("links") or {}).values():
            if isinstance(url, str):
                check_repo_link(url, "delivery")
        content = load(DOCS / "data" / "portal-content.json")
        experience = portal.get("experience", {})
        if experience.get("schema_version") != 1:
            fail("Portal experience contract must declare schema_version=1.")
        expected_guides = {"home", "strategy", "roadmap", "architecture", "experiments", "projects", "delivery", "glossary"}
        guides = experience.get("page_guides", {})
        if set(guides) != expected_guides:
            fail(f"V4 page guides must cover exactly the eight pages, got {sorted(guides)}.")
        for page_key, guide in guides.items():
            for field in ("purpose", "decision", "primary", "links", "benchmarks"):
                if not guide.get(field):
                    fail(f"V4 page guide {page_key} is missing {field}.")
            if len(guide.get("links", [])) < 3:
                fail(f"V4 page guide {page_key} needs at least three direct anchors.")
            if len(guide.get("benchmarks", [])) < 2:
                fail(f"V4 page guide {page_key} needs at least two benchmark references.")
        expected_goal_guides = {
            "strategy": "#goal-baseline",
            "roadmap": "#goal-roadmap",
            "projects": "#project-workspace",
        }
        for page_key, anchor in expected_goal_guides.items():
            guide = guides.get(page_key, {})
            if guide.get("primary", {}).get("href") != anchor:
                fail(f"V4 page guide {page_key} must lead with the G01-G12/workspace anchor {anchor}.")
            if anchor not in {str(item.get("href")) for item in guide.get("links", [])}:
                fail(f"V4 page guide {page_key} must link its G01-G12/workspace anchor {anchor}.")
        search_copy = experience.get("search", {})
        for field in ("label", "placeholder", "shortcut", "empty"):
            if not search_copy.get(field):
                fail(f"V4 global search contract is missing {field}.")

        glossary_terms = [str(item.get("term", "")) for item in portal.get("glossary", [])]
        flow = portal.get("glossary_flow", {})
        flow_stages = flow.get("stages", [])
        if not flow.get("title") or not flow.get("note") or len(flow_stages) != 5:
            fail("V4 glossary relation flow must expose a title, note and five production-chain stages.")
        flow_terms: list[str] = []
        for flow_stage in flow_stages:
            if not flow_stage.get("title") or not flow_stage.get("role") or not flow_stage.get("terms"):
                fail(f"V4 glossary flow stage {flow_stage.get('id')} is incomplete.")
            flow_terms.extend(str(term) for term in flow_stage.get("terms", []))
        if len(flow_terms) != len(set(flow_terms)):
            fail("V4 glossary flow must place each term exactly once.")
        if set(flow_terms) != set(glossary_terms):
            missing_flow = sorted(set(glossary_terms) - set(flow_terms))
            extra_flow = sorted(set(flow_terms) - set(glossary_terms))
            fail(f"V4 glossary flow term coverage mismatch: missing={missing_flow}, extra={extra_flow}.")
        for eid, item in (content.get("experiments") or {}).items():
            for relative in item.get("links", []):
                checked_links += 1
                if not (ROOT / relative).exists():
                    fail(f"portal-content {eid} links to a missing repository path: {relative}")
        if checked_links < 30:
            fail(f"Expected to verify repository source links, only checked {checked_links}.")

        # Portal V3: interactive diagrams and status-boundary checks.
        arch = portal.get("architecture_diagram", {})
        arch_layers = arch.get("layers", [])
        if [layer.get("id") for layer in arch_layers] != [f"L{i}" for i in range(6)]:
            fail("architecture_diagram must contain six logical layers L0..L5.")
        if not arch.get("source_ref") or not (ROOT / arch["source_ref"].get("path", "")).is_file():
            fail("architecture_diagram must cite an existing authoritative source_ref path.")
        arch_modules = []
        for layer in arch_layers:
            if not layer.get("modules"):
                fail(f"architecture layer {layer.get('id')} has no modules.")
            for module in layer.get("modules", []):
                arch_modules.append(module)
        fg = arch.get("feedback_group") or {}
        if fg.get("id") != "FB" or len(fg.get("modules", [])) < 3:
            fail("architecture_diagram must expose the non-numbered cross-layer feedback_group FB with its modules.")
        for module in fg.get("modules", []):
            arch_modules.append(module)
        for module in arch_modules:
            for field in ("id", "name", "role", "inputs", "outputs", "status", "status_explanation", "evidence", "maturity", "maturity_label"):
                if not module.get(field):
                    fail(f"architecture module {module.get('id')} is missing {field}.")
            if not isinstance(module.get("code_files"), list):
                fail(f"architecture module {module.get('id')} must declare code_files list (may be empty for planned/blocked modules).")
            for path in module.get("evidence", []) + module.get("code_files", []) + module.get("contract_files", []):
                if not (ROOT / path).exists():
                    fail(f"architecture module {module.get('id')} references missing path: {path}")
            for rel in module.get("dep_relations", []):
                if rel.get("kind") not in ("code", "schema", "contract", "planned"):
                    fail(f"architecture dependency {module.get('id')} -> {rel.get('id')} has invalid kind")
                if not (ROOT / str(rel.get("file", ""))).exists():
                    fail(f"architecture dependency {module.get('id')} -> {rel.get('id')} evidence file missing")
        if len(arch_modules) < 25:
            fail(f"architecture_diagram should expose at least 25 real modules (incl. feedback rail), got {len(arch_modules)}.")
        arch_statuses = {str(m.get("status")) for m in arch_modules}
        for required in ("DONE", "PARTIAL", "REJECTED", "PLANNED", "DEFERRED", "BLOCKED_LICENSE", "BASELINE_ONLY"):
            if required not in arch_statuses:
                fail(f"architecture_diagram module statuses must include real state {required}.")
        human_module = next((m for m in arch_modules if m.get("id") == "human_acceptance"), None)
        if not human_module or human_module.get("status") != "DONE" or human_module.get("maturity") != "active":
            fail("architecture_diagram human_acceptance module must reflect VS2-04 task DONE (maturity=active).")
        maturity = {str(m.get("maturity")) for m in arch_modules}
        for required in ("active", "research", "planned", "blocked"):
            if required not in maturity:
                fail(f"architecture_diagram must expose maturity {required} derived from real status.")
        if "waiting" in maturity:
            fail("architecture_diagram must not leave any module in waiting maturity after VS2-04 is recorded.")
        planned_ids = {m["id"] for m in arch_modules if m.get("maturity") == "planned"}
        for mid in ("vggt", "gaussian_runtime", "native_poisson", "editing"):
            if mid not in planned_ids:
                fail(f"planned/deferred module {mid} must be classified as maturity=planned")
            if next(m for m in arch_modules if m["id"] == mid).get("code_files"):
                fail(f"planned/deferred module {mid} must not claim implementation code files")
        arch_module_ids = {str(m.get("id")) for m in arch_modules}
        experiment_ids = {str(item.get("id")) for item in experiments}
        for term in portal.get("glossary", []):
            related = term.get("related", {})
            term_name = term.get("term", "?")
            for mid in related.get("modules", []):
                if mid not in arch_module_ids:
                    fail(f"Glossary term {term_name} links to unknown architecture module: {mid}")
            for eid in related.get("experiments", []):
                if eid not in experiment_ids:
                    fail(f"Glossary term {term_name} links to unknown experiment: {eid}")
            if not related.get("modules") or not related.get("experiments") or not related.get("pages"):
                fail(f"Glossary term {term_name} must link to at least one module, experiment and evidence page.")
            for page_link in related.get("pages", []):
                relative = str(page_link.get("href", "")).split("#", 1)[0]
                if not relative or not (DOCS / relative).is_file():
                    fail(f"Glossary term {term_name} links to missing evidence page: {page_link.get('href')}")
        summary = arch.get("summary", {})
        kc = summary.get("dep_kind_counts", {})
        if sum(kc.values()) != summary.get("dependency_count"):
            fail("architecture dependency kind counts must sum to dependency_count.")
        if kc.get("code", 0) < 5 or kc.get("planned", 0) < 3:
            fail("architecture must distinguish code-verified dependencies from planned ones.")

        principles = portal.get("principles", {})
        seq = principles.get("sequence", {})
        if len(seq.get("lanes", [])) < 6 or len(seq.get("messages", [])) != 8:
            fail("principles.sequence must expose 6 lanes and 8 ordered VS001 messages.")
        pending_msgs = [m for m in seq.get("messages", []) if m.get("state") == "pending"]
        if pending_msgs:
            fail("principles.sequence must not show pending human acceptance messages after VS2-04 is recorded.")
        m8 = next((m for m in seq.get("messages", []) if m.get("id") == "m8"), None)
        if not m8 or m8.get("state") != "executed" or m8.get("status") != "DONE":
            fail("principles.sequence m8 must record the completed VS2-04 review task (state=executed, status=DONE).")
        for msg in seq.get("messages", []):
            for path in msg.get("evidence", []):
                if not (ROOT / path).exists():
                    fail(f"sequence message {msg.get('id')} references missing evidence path: {path}")
        sm = principles.get("state_machine", {})
        if len(sm.get("states", [])) != 8 or len(sm.get("transitions", [])) != 9:
            fail("principles.state_machine must expose 8 states and 9 transitions.")
        sm_items = {s["code"]: {i["id"] for i in s.get("items", [])} for s in sm.get("states", [])}
        expected_items = {"PLANNED": {"R-002"}, "BLOCKED_LICENSE": {"H-001", "D-001"}, "IN_PROGRESS": {"G-001"}, "BASELINE_ONLY": {"R-003"}, "REJECTED": {"C-001"}, "PARTIAL": {"R-001"}, "WAITING_USER": set(), "DONE": {"VS2-01", "VS2-02", "VS2-03", "VS2-04"}}
        for code, expected in expected_items.items():
            if sm_items.get(code) != expected:
                fail(f"state_machine state {code} items mismatch: expected {sorted(expected)}, got {sorted(sm_items.get(code, set()))}")
        for tr in sm.get("transitions", []):
            if not (ROOT / tr["evidence"]).exists():
                fail(f"state transition evidence missing: {tr['evidence']}")
        gc = principles.get("geometry_compare", {})
        if len(gc.get("views", [])) != 4:
            fail("principles.geometry_compare must expose 4 real camera presets.")
        for v in gc.get("views", []):
            for key in ("pc", "glb", "both"):
                if not (DOCS / str(v.get(key, "")).lstrip("./")).is_file():
                    fail(f"geometry_compare view {v.get('id')} missing {key} media: {v.get(key)}")
        sf = principles.get("spatial_frame", {})
        if abs(float(sf.get("counts", {}).get("f1_5cm", 0)) - 0.824972) > 1e-9:
            fail("spatial_frame must read the real fused point-cloud F1@5cm (0.824972) from audit data.")
        if int(sf.get("outlier_count", 0)) != 25217:
            fail("spatial_frame must read the real fused outlier count (25,217) from audit data.")
        for path in sf.get("evidence", []):
            if not (ROOT / path).exists():
                fail(f"spatial_frame references missing evidence path: {path}")

        # V3.3 acceptance invariants: 34 deps preserved, evidence grades, camera lock, metric scopes, single-source traceability, known statuses.
        dep_total = sum(len(m.get("dep_relations", [])) for m in arch_modules)
        if dep_total != 34 or summary.get("dependency_count") != 34:
            fail(f"V3.3 requires all 34 dependency relations preserved, got {dep_total}.")
        for m in arch_modules:
            for rel in m.get("dep_relations", []):
                if rel.get("kind") in ("code", "schema") and not rel.get("pattern"):
                    fail(f"code/schema dependency {m.get('id')}->{rel.get('id')} lacks verified pattern string")
        if summary.get("maturity_counts", {}).get("planned") != 4:
            fail("V3.3 planned maturity count must remain 4.")
        if summary.get("maturity_counts") != {"active": 14, "research": 4, "planned": 4, "blocked": 3}:
            fail(f"Architecture maturity counts must be active=14/research=4/planned=4/blocked=3, got {summary.get('maturity_counts')}.")

        exps_by_id = {e["id"]: e for e in experiments}
        for eid, expected_status in (("R-001", "PARTIAL"), ("C-001", "REJECTED"), ("H-001", "BLOCKED_LICENSE"), ("D-001", "BLOCKED_LICENSE"), ("R-003", "BASELINE_ONLY"), ("R-002", "PLANNED")):
            actual = exps_by_id.get(eid, {}).get("display_status")
            if actual != expected_status:
                fail(f"Known status mismatch: {eid} must be {expected_status}, got {actual}")
        r002 = exps_by_id.get("R-002", {})
        r002_current = " ".join(str(r002.get(field, "")) for field in ("research_question", "approach", "results", "limitations", "next_gate_explanation"))
        for phrase in ("校准多视角", "4–6", "4-6"):
            if phrase in r002_current:
                fail(f"R-002 current portal copy still contains stale preflight wording: {phrase}")
        for phrase in ("多视角图像", "VGGT-Omega", "VGGT-1B", "manual gate", "1–2 帧", "courtyard", "6 帧"):
            if phrase not in r002_current:
                fail(f"R-002 current portal copy is missing synchronized preflight boundary: {phrase}")
        tasks_by_id = {t["id"]: t for t in delivery.get("tasks", [])}
        if tasks_by_id.get("VS2-04", {}).get("status") != "DONE":
            fail("Known status mismatch: VS2-04 task must be DONE (completed 2026-12-31)")
        if delivery.get("stage2_gate") != "PASSED":
            fail("Known status mismatch: Stage 2 Gate must be PASSED")
        for exp in experiments:
            for metric in exp.get("metrics", []):
                if not str(metric.get("scope", "")).strip():
                    fail(f"Metric missing scope: {exp['id']} {metric.get('label')}")
        r001_f1 = [m for m in exps_by_id.get("R-001", {}).get("metrics", []) if m.get("label") == "F1 @ 5 cm"]
        if not r001_f1 or ("fused point cloud" not in r001_f1[0]["scope"] and "融合点云" not in r001_f1[0]["scope"]):
            fail("R-001 F1 metric scope must restrict F1 to fused point cloud.")

        tmap = portal.get("traceability_map", [])
        if len(tmap) < 15:
            fail(f"traceability_map must cover at least 15 modules, got {len(tmap)}")
        tmap_ids = {r["module_id"] for r in tmap}
        for required_mid in ("brief", "runner", "colmap", "vggt", "gaussian", "blender", "video_scene", "scene_package", "runtime_scene", "pointcloud_glb", "viewer", "native_poisson", "editing", "ci_tests", "human_acceptance"):
            if required_mid not in tmap_ids:
                fail(f"traceability_map missing required module {required_mid}")
        arch_by_id = {m["id"]: m for m in arch_modules}
        human_by_id = {str(h.get("item_id")): h for h in delivery.get("human_acceptance", [])}
        for row in tmap:
            if row["module_status"] != arch_by_id[row["module_id"]]["status"]:
                fail(f"traceability_map module status diverges from architecture status: {row['module_id']}")
            for tk in row.get("tasks", []):
                if tk["status"] != tasks_by_id.get(tk["id"], {}).get("status"):
                    fail(f"traceability_map task status diverges from backlog: {tk['id']}")
            for hu in row.get("human_items", []):
                if hu["status"] != str(human_by_id.get(hu["id"], {}).get("status", "")).upper():
                    fail(f"traceability_map human status diverges from HUMAN-ACCEPTANCE.json: {hu['id']}")

        for v in principles.get("geometry_compare", {}).get("views", []):
            if not v.get("camera_locked") or not v.get("camera", {}).get("position"):
                fail(f"geometry_compare preset {v.get('id')} must be camera-locked with camera position/target data")
        for hv in principles.get("home_views", []):
            if not (DOCS / hv["src"].lstrip("./")).is_file() or not (ROOT / hv["repo_source"]).is_file():
                fail(f"home_views capture paths missing: {hv}")
            if len(hv.get("camera_position", [])) != 3 or len(hv.get("camera_target", [])) != 3:
                fail(f"home_views missing camera position/target: {hv.get('id')}")
        vrt = principles.get("viewer_runtime", {})
        if not vrt.get("package_validation_ok") or not vrt.get("local_run_command") or "LIVE" in str(vrt):
            fail("viewer_runtime must report real package validation and local run command without LIVE claim")

        flow = delivery.get("flow", {})
        flow_nodes = flow.get("nodes", [])
        flow_ids = [node.get("id") for node in flow_nodes]
        for required_id in ("input", "preprocessing", "reconstruction", "quality", "scene_package", "runtime_viewer", "human_acceptance"):
            if required_id not in flow_ids:
                fail(f"delivery.flow is missing required node: {required_id}")
        flow_statuses = {str(node.get("status")) for node in flow_nodes}
        if flow_statuses == {"DONE"}:
            fail("delivery.flow must not show every node as DONE; unfinished states must stay visible.")
        if "PARTIAL" not in flow_statuses:
            fail("delivery.flow must expose the real unfinished PARTIAL state.")
        for node in flow_nodes:
            for field in ("title", "cn", "summary", "inputs", "outputs", "components", "metrics", "evidence", "status_explanation"):
                if not node.get(field):
                    fail(f"delivery.flow node {node.get('id')} is missing {field}.")
            for path in node.get("evidence", []):
                if not (ROOT / path).exists():
                    fail(f"delivery.flow node {node.get('id')} references missing evidence path: {path}")
        by_flow = {node.get("id"): node for node in flow_nodes}
        if by_flow.get("quality", {}).get("status") != "PARTIAL":
            fail("delivery.flow quality node must remain PARTIAL while R-001 human acceptance is PARTIAL.")
        if by_flow.get("human_acceptance", {}).get("status") != "DONE":
            fail("delivery.flow human_acceptance node must be DONE now that VS2-04 review is complete and Stage 2 Gate is PASSED.")
        ha_flow_text = str(by_flow.get("human_acceptance", {}).get("status_explanation", ""))
        for needle in ("R-001", "PARTIAL"):
            if needle not in ha_flow_text:
                fail(f"delivery.flow human_acceptance explanation must retain R-001 PARTIAL boundary (missing {needle}).")

        for node in flow_nodes:
            media = node.get("media")
            if media and not (DOCS / media).is_file():
                fail(f"delivery.flow node {node.get('id')} media missing in docs/: {media}")
            media_alt = node.get("media_alt")
            if media_alt and not (DOCS / media_alt).is_file():
                fail(f"delivery.flow node {node.get('id')} media_alt missing in docs/: {media_alt}")

        work_loop = portal.get("work_loop", {})
        loop_nodes = work_loop.get("nodes", [])
        if len(loop_nodes) < 5:
            fail("work_loop must expose the core loop stations with status_source bindings.")
        if work_loop.get("center", {}).get("status") not in ("IN_PROGRESS", "DONE"):
            fail("work_loop center must reflect a real stage status.")
        if work_loop.get("center", {}).get("status") != "DONE":
            fail("work_loop center must be DONE after Stage 2 Gate passes.")
        loop_by_id = {n.get("id"): n for n in loop_nodes}
        if loop_by_id.get("evaluate", {}).get("status") != "PARTIAL":
            fail("work_loop evaluate node must remain PARTIAL while R-001 human acceptance is PARTIAL.")
        for node in loop_nodes:
            for field in ("name", "role", "inputs", "outputs", "evidence", "status", "status_source"):
                if not node.get(field):
                    fail(f"work_loop node {node.get('id')} is missing {field}.")
            for path in node.get("evidence", []):
                if not (ROOT / path).exists():
                    fail(f"work_loop node {node.get('id')} references missing evidence path: {path}")

        principle = portal.get("experiment_principle", {})
        p_stages = principle.get("stages", [])
        if [s.get("id") for s in p_stages] != ["images", "poses", "pointcloud", "mesh", "evaluation"]:
            fail("experiment_principle must contain the five stages Images → Poses → Point Cloud → Mesh → Evaluation.")
        by_stage = {s.get("id"): s for s in p_stages}
        point_text = str(by_stage.get("pointcloud", {}))
        mesh_text = str(by_stage.get("mesh", {}))
        if "F1" not in point_text or "仅 fused point cloud" not in point_text:
            fail("experiment_principle point cloud stage must attribute F1 to fused point cloud only.")
        mesh_metrics = " ".join(str(m.get("label", "")) for m in by_stage.get("mesh", {}).get("metrics", []))
        if "F1" in mesh_metrics:
            fail("experiment_principle Mesh stage must not present point-cloud F1 as a Mesh metric.")
        if "没有官方 F1" not in mesh_text:
            fail("experiment_principle Mesh stage must state that no official F1 applies to Mesh.")
        if by_stage.get("evaluation", {}).get("status") != "PARTIAL":
            fail("experiment_principle evaluation stage must remain PARTIAL (R-001 human acceptance).")
        for stage in p_stages:
            for path in stage.get("evidence", []):
                if not (ROOT / path).exists():
                    fail(f"experiment_principle stage {stage.get('id')} references missing evidence path: {path}")

        datasets = {d.get("id"): d for e in experiments for d in e.get("datasets", [])}
        eth3d = datasets.get("DS-ETH3D", {})
        if eth3d.get("license") != "CC BY-NC-SA 4.0":
            fail("ETH3D license must remain explicitly CC BY-NC-SA 4.0.")
        if "non-commercial" not in str(eth3d.get("intended_use", "")).lower():
            fail("ETH3D intended use must retain non-commercial scope.")
        mg_tv = datasets.get("DS-MGTV-CAT-VIDEO", {})
        if mg_tv and mg_tv.get("license_status") != "RIGHTS_NOT_INDEPENDENTLY_VERIFIED":
            fail("G-001 source video rights must remain explicitly not independently verified.")

        projects = portal.get("projects", {}).get("items", [])
        project_map = {p.get("id"): p for p in projects}
        if project_map.get("KYN-LAB", {}).get("repository_kind") != "monorepo 目录":
            fail("KYN-LAB must be described as a monorepo directory, not an independent repository.")
        for pid in ("KYN-RECON", "KYN-MOTION", "KYN-FORGE"):
            project = project_map.get(pid, {})
            if project.get("lifecycle") == "PLANNED" and project.get("repository_created"):
                fail(f"{pid} is planned and must not be presented as an existing standalone repository.")

        # Portal V4: benchmark matrix, before/after design audit, screenshots and Stage 3 preflight.
        benchmark_matrix = load(DOCS / "data" / "benchmark-matrix-v4.json")
        benchmarks = benchmark_matrix.get("benchmarks", [])
        expected_benchmark_ids = {
            "cesium-stories", "sketchfab-3d-viewer", "polycam-3d-model-viewer",
            "polycam-virtual-walkthrough", "nerfstudio-docs", "observable",
            "threejs-examples", "linear", "apple-hig",
        }
        if {str(item.get("id")) for item in benchmarks} != expected_benchmark_ids:
            fail("Benchmark matrix must cover the nine requested Cesium/Sketchfab/Polycam/Nerfstudio/Observable/Three.js/Linear/Apple HIG references.")
        benchmark_pages: set[str] = set()
        benchmark_shots: set[str] = set()
        for benchmark in benchmarks:
            bid = benchmark.get("id", "?")
            for field in ("name", "requested_url", "access_status", "corresponding_pages", "observed_design", "design_principles", "kynorbit_problems", "implemented_changes", "verification_methods", "screenshots"):
                if not benchmark.get(field):
                    fail(f"Benchmark {bid} is missing {field}.")
            if not str(benchmark.get("requested_url", "")).startswith("https://"):
                fail(f"Benchmark {bid} must record the real requested URL.")
            for page_ref in benchmark.get("corresponding_pages", []):
                benchmark_pages.add(str(page_ref.get("slug")))
                if not (DOCS / str(page_ref.get("url", ""))).is_file():
                    fail(f"Benchmark {bid} maps to a missing page: {page_ref.get('url')}")
            for shot in benchmark.get("screenshots", []):
                repository_path = str(shot.get("repository_path", ""))
                portal_path = str(shot.get("portal_path", ""))
                if not repository_path.startswith("docs/assets/evidence/portal-v4/benchmarks/") or portal_path != repository_path[len("docs/"):]:
                    fail(f"Benchmark {bid} has an inconsistent screenshot path: {repository_path}")
                if not (ROOT / repository_path).is_file():
                    fail(f"Benchmark {bid} references a missing archived screenshot: {repository_path}")
                benchmark_shots.add(repository_path)
        if benchmark_pages != expected_guides:
            fail(f"Benchmark matrix page coverage mismatch: expected {sorted(expected_guides)}, got {sorted(benchmark_pages)}.")
        if len(benchmark_shots) < 40:
            fail(f"Benchmark matrix should retain real visit screenshots, got {len(benchmark_shots)} unique files.")
        embedded_stage3 = benchmark_matrix.get("stage3_license_preflight", {})
        if embedded_stage3.get("weights_downloaded") is not False or embedded_stage3.get("gpu_benchmark_run") is not False:
            fail("Benchmark matrix Stage 3 preflight must state that no weights were downloaded and no GPU benchmark was run.")
        for source_entry in benchmark_matrix.get("source_manifest", []):
            archived = ROOT / str(source_entry.get("archived_repository_path", ""))
            if not archived.is_file():
                fail(f"Benchmark source_manifest archived file missing: {archived.relative_to(ROOT) if str(archived).startswith(str(ROOT)) else archived}")
            elif hashlib.sha256(archived.read_bytes()).hexdigest() != str(source_entry.get("sha256", "")):
                fail(f"Benchmark source_manifest sha256 mismatch for archived file: {source_entry.get('archived_repository_path')}")
        mapping_pages: set[str] = set()
        for benchmark in benchmarks:
            visited_urls = set(benchmark.get("actual_visited_urls") or []) | {str(benchmark.get("requested_url", ""))}
            mappings = benchmark.get("page_mappings", [])
            if [str(m.get("page_key")) for m in mappings] != [str(p.get("slug")) for p in benchmark.get("corresponding_pages", [])]:
                fail(f"Benchmark {benchmark.get('id')} page_mappings must match corresponding_pages in order.")
            for mapping in mappings:
                mapping_pages.add(str(mapping.get("page_key")))
                for field in ("benchmark_urls", "observed_features", "design_principles", "kynorbit_problems", "implemented_changes", "verification_methods"):
                    if not mapping.get(field):
                        fail(f"Benchmark {benchmark.get('id')} page mapping {mapping.get('page_key')} missing {field}.")
                for url in mapping.get("benchmark_urls", []):
                    if url not in visited_urls:
                        fail(f"Benchmark {benchmark.get('id')} page mapping cites URL not in actual_visited_urls: {url}")
        if mapping_pages != expected_guides:
            fail("Benchmark page_mappings must cover all eight portal pages.")

        design_audit = load(DOCS / "data" / "portal-v4-audit.json")
        audit_dimensions = [str(item.get("key")) for item in design_audit.get("dimensions", [])]
        expected_dimensions = [
            "info_hierarchy", "purpose_clarity", "visual_explanation", "interaction_feedback",
            "evidence_traceability", "responsive_layout", "accessibility_readability", "performance_motion",
        ]
        if audit_dimensions != expected_dimensions:
            fail(f"Design audit dimensions mismatch: expected {expected_dimensions}, got {audit_dimensions}.")
        audit_pages = design_audit.get("pages", [])
        expected_audit_slugs = ["index", "strategy", "roadmap", "architecture", "experiments", "projects", "delivery", "glossary"]
        if [str(page.get("slug")) for page in audit_pages] != expected_audit_slugs:
            fail("Design audit must contain the eight pages in canonical order.")
        audit_baseline = design_audit.get("baseline", {})
        audit_commit = str(audit_baseline.get("commit", ""))
        if len(audit_commit) != 40 or any(ch not in "0123456789abcdef" for ch in audit_commit):
            fail("Design audit baseline must preserve a full historical Git commit SHA.")
        if audit_baseline.get("short_commit") != audit_commit[:7]:
            fail("Design audit baseline short_commit must match its preserved commit SHA.")
        if audit_baseline.get("pr") != 44:
            fail("Design audit baseline must remain the historical PR #44 Portal V4 snapshot.")
        audit_viewports = design_audit.get("capture_provenance", {}).get("viewports", {})
        expected_viewport_widths = {"desktop": 1440, "tablet": 1024, "mobile": 390}
        for name, width in expected_viewport_widths.items():
            if int(audit_viewports.get(name, {}).get("width", 0)) != width:
                fail(f"Design audit viewport {name} must be captured at {width}px.")
        for page in audit_pages:
            slug = str(page.get("slug"))
            scores = page.get("scores", {})
            before_scores = scores.get("before", {})
            after_scores = scores.get("after", {})
            dimensions = {str(item.get("key")): item for item in page.get("dimensions", [])}
            if set(dimensions) != set(expected_dimensions):
                fail(f"Design audit page {slug} dimension coverage mismatch.")
            for key in expected_dimensions:
                before = int(before_scores.get(key, -1))
                after = int(after_scores.get(key, -1))
                if not (0 <= before <= 5 and 0 <= after <= 5):
                    fail(f"Design audit page {slug}/{key} scores must be in 0..5.")
                if int(dimensions.get(key, {}).get("before", -1)) != before or int(dimensions.get(key, {}).get("after", -1)) != after:
                    fail(f"Design audit page {slug}/{key} score and dimension detail disagree.")
                if after < 4:
                    fail(f"Design audit page {slug}/{key} remains below 4/5 after the V4 recheck.")
            measured = page.get("measured", {})
            for viewport, width in expected_viewport_widths.items():
                metrics = measured.get("viewports", {}).get(viewport, {})
                if metrics.get("before_overflow_x") is not False or metrics.get("after_overflow_x") is not False:
                    fail(f"Design audit page {slug}/{viewport} must record zero horizontal overflow before and after.")
                if int(metrics.get("before_scroll_width", 0)) != width or int(metrics.get("after_scroll_width", 0)) != width:
                    fail(f"Design audit page {slug}/{viewport} scroll width must equal the declared viewport.")
            errors = measured.get("console_page_errors", {})
            if errors.get("before") or errors.get("after"):
                fail(f"Design audit page {slug} must record zero console/page errors.")
            screenshots = page.get("screenshots", {})
            for phase in ("before", "after"):
                for viewport in expected_viewport_widths:
                    shot_path = str(screenshots.get(phase, {}).get(viewport, ""))
                    if not shot_path or not (DOCS / shot_path).is_file():
                        fail(f"Design audit page {slug} is missing {phase}/{viewport} screenshot: {shot_path}")
        audit_summary = design_audit.get("summary", {})
        audit_prov = design_audit.get("capture_provenance", {})
        for prefix in ("before", "after"):
            archived_audit = ROOT / str(audit_prov.get(f"{prefix}_audit_repository_path", ""))
            if not archived_audit.is_file():
                fail(f"Design audit {prefix} archived audit.json missing: {audit_prov.get(f'{prefix}_audit_repository_path')}")
            elif hashlib.sha256(archived_audit.read_bytes()).hexdigest() != str(audit_prov.get(f"{prefix}_audit_sha256", "")):
                fail(f"Design audit {prefix}_audit_sha256 does not match the archived audit JSON bytes.")
        if audit_summary.get("page_count") != 8 or audit_summary.get("benchmark_count") != 9:
            fail("Design audit summary must report 8 pages and 9 benchmarks.")
        if audit_summary.get("all_after_core_dimensions_ge_4") is not True or audit_summary.get("below_4_items"):
            fail("Design audit summary must confirm all after core dimensions are >=4 and list no below-4 items.")
        if audit_summary.get("console_page_error_count_before") != 0 or audit_summary.get("console_page_error_count_after") != 0:
            fail("Design audit summary must record zero browser console/page errors before and after.")
        for benchmark in design_audit.get("benchmarks", []):
            if not benchmark.get("id") or not benchmark.get("urls") or not benchmark.get("observed") or not benchmark.get("principle"):
                fail("Design audit benchmark summary contains an incomplete entry.")
            for evidence_file in benchmark.get("evidence_files", []):
                if not (DOCS / str(evidence_file)).is_file():
                    fail(f"Design audit benchmark {benchmark.get('id')} references missing evidence: {evidence_file}")

        stage3_plan_path = ROOT / "04-experiments" / "STAGE-3-MINIMUM-START-PLAN.md"
        if not stage3_plan_path.is_file():
            fail("Stage 3 minimum-start plan is missing.")
        stage3 = load(ROOT / "04-experiments" / "stage3-preflight.json")
        if stage3.get("kind") != "stage3_preflight" or stage3.get("stage_3_status") != "PLANNED" or stage3.get("execution_authorized") is not False:
            fail("Stage 3 preflight must remain PLANNED and not authorized for execution.")
        stage3_scope = stage3.get("scope", {})
        for key in ("gpu_experiments_started", "model_weights_downloaded_in_this_task", "vggt_omega_manual_gate_requested", "vggt_omega_manual_gate_approved", "vggt_omega_downloaded", "vggt_omega_run", "historical_evidence_modified", "stage_2_or_r001_acceptance_modified", "vs2_05_started"):
            if stage3_scope.get(key) is not False:
                fail(f"Stage 3 preflight scope.{key} must be false.")
        scenes = stage3.get("dataset_preflight", {}).get("scenes", {})
        if stage3.get("dataset_preflight", {}).get("license") != "CC BY-NC-SA 4.0":
            fail("Stage 3 preflight must preserve ETH3D CC BY-NC-SA 4.0.")
        if not scenes.get("courtyard", {}).get("stage3_primary") or not scenes.get("courtyard", {}).get("available"):
            fail("Stage 3 preflight must select the available courtyard Dev scene.")
        if scenes.get("facade", {}).get("available") is not False or scenes.get("facade", {}).get("downloaded") is not False:
            fail("Stage 3 preflight must keep facade undownloaded and untouched as final held-out.")
        if scenes.get("delivery_area", {}).get("stage3_primary") is not False:
            fail("Stage 3 preflight must not reuse delivery_area as the primary new Dev scene.")
        stage3_models = {str(item.get("id")): item for item in stage3.get("model_candidates", [])}
        for model_id in ("COLMAP-3.13.0", "DA3-SMALL", "VGGT-Omega-1B-416-Reproduction", "VGGT-1B"):
            if model_id not in stage3_models:
                fail(f"Stage 3 preflight is missing required model candidate: {model_id}")
        if stage3_models.get("DA3-SMALL", {}).get("weight_license") != "Apache-2.0":
            fail("DA3-SMALL weight license must remain Apache-2.0 in the preflight.")
        if "CC-BY-NC-4.0" not in str(stage3_models.get("VGGT-1B", {}).get("weight_license", "")):
            fail("VGGT-1B weight license must remain explicitly non-commercial.")
        omega = stage3_models.get("VGGT-Omega-1B-416-Reproduction", {})
        if "Noncommercial Research License" not in str(omega.get("weight_license", "")) or omega.get("gated") != "manual":
            fail("VGGT-Omega candidate must preserve its non-commercial license and manual-gated status.")
        if stage3_models.get("VGGT-1B-Commercial", {}).get("rights_status") != "NOT_CLEARED":
            fail("VGGT-1B-Commercial must remain NOT_CLEARED until the gated license is reviewed.")
        for model_id in ("DA3-SMALL", "DA3-BASE", "VGGT-Omega-1B-416-Reproduction", "VGGT-1B"):
            if stage3_models.get(model_id, {}).get("download_status") != "NOT_DOWNLOADED":
                fail(f"Stage 3 preflight model {model_id} must remain NOT_DOWNLOADED.")
        host_gpu = stage3.get("local_environment", {}).get("host_gpu", {})
        if "RTX 4060 Laptop" not in str(host_gpu.get("name", "")) or int(host_gpu.get("memory_total_mib", 0)) != 8188:
            fail("Stage 3 preflight must record the measured RTX 4060 Laptop 8188 MiB GPU.")
        protocol = stage3.get("unified_comparison_protocol", {})
        if protocol.get("primary_scene") != "courtyard" or not protocol.get("alignment_protocol") or not protocol.get("metrics_separation"):
            fail("Stage 3 preflight must define courtyard alignment and separated metrics.")
        r003 = stage3.get("r003_new_dev_run", {})
        split = r003.get("proposed_split", {})
        if r003.get("status") != "PROPOSED_NOT_EXECUTED" or split.get("train") != 30 or split.get("validation") != 4 or split.get("evaluation_only_dev") != 4:
            fail("Stage 3 preflight must keep the proposed courtyard 30/4/4 R-003 split unexecuted.")
        if r003.get("historical_delivery_area_held_out_reuse") is not False or r003.get("facade_touched") is not False:
            fail("Stage 3 preflight must protect historical and future held-out data.")
        if not (ROOT / str(r003.get("parent_split", ""))).is_file():
            fail("Stage 3 preflight parent courtyard split is missing.")
        if len(r003.get("arms", [])) != 2:
            fail("Stage 3 preflight must define fixed and densify R-003 arms.")
        decision_gate = stage3.get("decision_gate", {})
        if not decision_gate.get("adopt") or not decision_gate.get("defer") or not decision_gate.get("reject"):
            fail("Stage 3 preflight must define ADOPT / DEFER / REJECT criteria.")
        if "PLANNED" not in str(decision_gate.get("stage_3_gate_effect", "")):
            fail("Stage 3 preflight decision gate must state that Stage 3 remains PLANNED.")
        backlog_text = (ROOT / "00-program" / "ACTIVE-BACKLOG.md").read_text(encoding="utf-8")
        if "STAGE-3-MINIMUM-START-PLAN.md" not in backlog_text or "stage3-preflight.json" not in backlog_text:
            fail("ACTIVE-BACKLOG must link the Stage 3 preflight plan without authorizing execution.")

    expected_pages = (
        "index.html", "strategy.html", "roadmap.html", "architecture.html",
        "experiments.html", "projects.html", "delivery.html", "glossary.html",
    )
    for page in expected_pages:
        path = DOCS / page
        if not path.is_file():
            fail(f"Portal page is missing: docs/{page}")
        else:
            text = path.read_text(encoding="utf-8")
            if 'data-page="' not in text or "./assets/portal.css" not in text or "./assets/portal.js" not in text:
                fail(f"Portal shell has missing page identifier or assets: docs/{page}")
            if "./assets/portal-diagrams.js" not in text:
                fail(f"Portal shell does not load the Diagram & Motion Engine: docs/{page}")
            if "./assets/vendor/gsap/gsap.min.js" not in text or "./assets/portal-spatial.js" not in text:
                fail(f"Portal shell must load vendored GSAP and spatial diagram engine: docs/{page}")
            if "./assets/portal-principles.js" not in text:
                fail(f"Portal shell must load multi-template principle diagrams: docs/{page}")
            if "./assets/portal-v4.css" not in text:
                fail(f"Portal shell must load the V4 wayfinding/evidence stylesheet: docs/{page}")
            expected_sheet = "spatial"
            if f'data-sheet="{expected_sheet}"' not in text:
                fail(f"Portal page has unexpected data-sheet (expected {expected_sheet}): docs/{page}")
            if "<noscript>" not in text or "无脚本模式" not in text or "START_HERE.md" not in text:
                fail(f"Portal shell is missing the no-script fallback content: docs/{page}")
            if owner_action_pending and "等待项目负责人：—" in text:
                fail(f"Portal no-script fallback hides a pending owner action: docs/{page}")
            if delivery.get("stage2_gate") == "PASSED":
                for required_fb in ("Stage 2 Gate 已通过", "PARTIAL", "CC BY-NC-SA 4.0"):
                    if required_fb not in text:
                        fail(f"Portal no-script fallback missing {required_fb!r} in docs/{page}")
            if "VS2-04 合并后复验与后续授权" in text:
                fail(f"Portal no-script fallback still shows stale post-merge VS2-04 action in docs/{page}")
            if "PR #41 复验与后续授权" in text:
                fail(f"Portal no-script fallback still shows stale pre-merge PR #41 wording: docs/{page}")

    for asset in (
        "assets/portal.css", "assets/portal.js", "assets/portal-diagrams.js",
        "assets/portal-spatial.css", "assets/portal-spatial.js", "assets/portal-principles.js",
        "assets/portal-v4.css",
        "assets/vendor/gsap/gsap.min.js", "assets/vendor/gsap/LICENSE.txt",
    ):
        if not (DOCS / asset).is_file():
            fail(f"Portal asset missing: docs/{asset}")
    for font in (
        "assets/fonts/ibm-plex-sans-latin-400-normal.woff2",
        "assets/fonts/ibm-plex-sans-latin-600-normal.woff2",
        "assets/fonts/ibm-plex-sans-latin-700-normal.woff2",
        "assets/fonts/ibm-plex-mono-latin-400-normal.woff2",
        "assets/fonts/ibm-plex-mono-latin-600-normal.woff2",
        "assets/fonts/IBM-PLEX-SANS-LICENSE.txt",
        "assets/fonts/IBM-PLEX-MONO-LICENSE.txt",
    ):
        if not (DOCS / font).is_file():
            fail(f"Spatial font/license asset missing: docs/{font}")

    if ERRORS:
        print("KYNORBIT PORTAL VALIDATION: FAIL")
        for error in ERRORS:
            print("FAIL:", error)
        print(f"RESULT: FAIL ({len(ERRORS)} errors)")
        return 1

    print("KYNORBIT PORTAL VALIDATION")
    print("==========================")
    print(f"PASS  page routes: {len(expected_pages)}")
    print("PASS  capability domains: A–E")
    print("PASS  delivery stages: Stage 0–4")
    print("PASS  experiments: 7/7 with explanations and source links")
    print("PASS  critical experiment / human-acceptance status boundaries")
    print("PASS  dataset rights and repository-lifecycle boundaries")
    print("PASS  repository source links resolve to existing files")
    print("PASS  architecture diagram (6 layers), delivery flow (7 nodes incl. PARTIAL) and R-001 principle diagram")
    print("PASS  no-script fallback and diagram engine assets present on all pages")
    print("PASS  V4 page guides, global search contract, glossary relation map and evidence controls")
    print("PASS  benchmark matrix (9 references), 8-page before/after audit and 48 page screenshots")
    print("PASS  Stage 3 minimum-start preflight remains PLANNED, non-commercial and unexecuted")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
