/* Kynorbit Portal V3 — page renderers (data from generated command-center.json) */
const DATA_URL = "./data/command-center.json";
const NAV = [
  ["home", "项目介绍", "index.html"], ["strategy", "目标与战略", "strategy.html"],
  ["roadmap", "总体路线", "roadmap.html"], ["architecture", "技术架构", "architecture.html"],
  ["experiments", "实验地图", "experiments.html"], ["projects", "项目状态", "projects.html"],
  ["delivery", "当前交付", "delivery.html"], ["glossary", "术语与 FAQ", "glossary.html"],
];
const $ = (selector, root = document) => root.querySelector(selector);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const slugify = (value) => String(value ?? "").trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "");
const p = (text, cls = "") => '<p class="' + cls + '">' + esc(text) + "</p>";
const ul = (items, cls = "list-tight") => '<ul class="' + cls + '">' + (items || []).map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>";
const badge = (status, label) => {
  let s = String(status || "UNKNOWN").toUpperCase();
  const tone = ["DONE", "ACCEPTED", "ACHIEVED", "PASS", "PASSED", "ACTIVE"].includes(s) ? "done"
    : ["IN_PROGRESS"].includes(s) ? "active"
    : ["WAITING_USER", "PARTIAL", "READY", "BASELINE_ONLY", "NOT_PASSED"].includes(s) ? "wait"
    : ["REJECTED", "BLOCKED", "BLOCKED_LICENSE"].includes(s) ? "blocked" : "planned";
  const zh = { ACHIEVED: "已达成", PARTIAL: "部分完成 / 带保留", REJECTED: "未通过，需要返工", ACCEPTED: "已接受", HARD_REQUIREMENT: "硬性要求", BLOCKED_LICENSE: "许可审查阻塞", PENDING: "待定", NOT_RUN: "尚未运行", FROZEN: "已冻结", PASS: "已通过", PASSED: "已通过", ACTIVE: "活动中", READY: "可开始", DONE: "已完成", IN_PROGRESS: "进行中", WAITING_USER: "等待项目负责人", PLANNED: "已规划，尚未开工", DEFERRED: "已决定延后", BASELINE_ONLY: "仅历史基线", NOT_PASSED: "尚未通过" };
  const text = label || zh[s] || s.replaceAll("_", " ");
  return '<span class="badge ' + tone + '" data-status="' + esc(s) + '">' + esc(text) + (text !== s ? '<span class="badge-code">' + esc(s) + "</span>" : "") + "</span>";
};
const link = (url, label) => url ? '<a class="inline-link" href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(label || "查看资料") + "</a>" : "";
const links = (items) => '<div class="source-links">' + (items || []).map((x) => link(x.url, x.label)).join("") + "</div>";
const bullets = (items) => ul(items);

/* Inline SVG icon subset (Lucide-style stroke paths, no external requests) */
const ICONS = {
  layers: '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
  flow: '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M6 9v6a3 3 0 0 0 3 3h6"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z"/>',
  play: '<path d="m6 3 14 9-14 9V3Z"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  alert: '<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>',
};
const icon = (name, size = 14) => '<svg class="ico" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICONS[name] || "") + "</svg>";

function hero(_kicker, title, description, meta = "") {
  return '<section class="page-hero"><div class="container"><h1>' + esc(title) + "</h1><p>" + esc(description) + "</p>" + (meta ? '<div class="page-meta">' + meta + "</div>" : "") + "</div></section>";
}
function head(title, description, _kicker = "") {
  return '<div class="section-head"><div><h2>' + esc(title) + "</h2></div><p>" + esc(description || "") + "</p></div>";
}
function panel(title, body, extraClass = "") {
  return '<article class="panel pad ' + extraClass + '"><h3>' + esc(title) + "</h3>" + body + "</article>";
}
function capName(code) { return ({ A: "Create", B: "Reconstruct", C: "Dynamic Human", D: "AI Visual Generation", E: "Experience" })[code] || code; }

function evidenceFigure() {
  return '<figure class="evidence-figure"><img src="./assets/vertical-slice-delivery-area.png" alt="Kynorbit Viewer 中的 ETH3D delivery_area 室内场景：融合点云与派生 GLB Mesh 预览同时显示，右侧展示 Scene、Runtime Scene 和图层元数据"><figcaption><strong>真实场景运行画面 · VS001 / ETH3D delivery_area</strong><span>画面来自实际 Viewer 浏览器运行，不是概念渲染。当前显示 fused point cloud 与派生 GLB 预览；原始 Poisson PLY 不由 Viewer v1 直接渲染。底层数据仅限非商业研究用途（CC BY-NC-SA 4.0）。截图源文件：<code>viewer/evidence/vs001-runtime-scene/review-packet/04-both-front.png</code>。</span></figcaption></figure>';
}

function spTitleblock(rows) {
  return '<div class="sp-titleblock" role="table" aria-label="工程图签">' + rows.map((r) =>
    '<div class="sp-tb-row" role="row"><span role="cell">' + esc(r[0]) + '</span><b role="cell" class="' + (r[2] ? "warn" : "") + '">' + esc(r[1]) + "</b></div>").join("") + "</div>";
}

function spMasthead(title, lead, rows, actionsHtml) {
  return '<section class="sp-masthead sp-masthead-compact"><div class="container sp-masthead-top"><div><h1>' + esc(title) + '</h1><p>' + esc(lead) + '</p>' +
    (actionsHtml ? '<div class="sp-hero-actions">' + actionsHtml + "</div>" : "") + "</div>" + spTitleblock(rows) + "</div></section>";
}

function experimentLedger(d) {
  return '<div class="ledger-wrap"><table class="ledger-table" aria-label="七个专业实验状态台账"><thead><tr><th>编号</th><th>实验与问题</th><th>当前真实状态</th><th>下一 Gate</th></tr></thead><tbody>' +
    d.experiments.map((e) => '<tr><td data-label="编号"><code>' + esc(e.id) + '</code></td>' +
      '<td data-label="实验"><strong>' + esc(e.display_title || e.name) + "</strong><br><span>" + esc(e.plain_explanation) + "</span></td>" +
      '<td data-label="状态">' + badge(e.display_status, e.status_label) + "<br><small>" + esc(e.status_explanation || "") + "</small></td>" +
      '<td data-label="下一 Gate">' + esc(e.next_gate || "以实验 README 为准") + '<br><a href="experiments.html#exp-' + esc(e.id) + '">在实验地图中查看</a></td></tr>').join("") +
    "</tbody></table></div>";
}

function expById(d, id) { return (d.experiments || []).find((e) => e.id === id) || {}; }
function taskById(d, id) { return ((d.delivery && d.delivery.tasks) || []).find((t) => t.id === id) || {}; }

const GOAL_PHASE_ZH = { phase_1: "第一阶段", phase_2: "第二阶段", phase_3: "第三阶段", phase_4: "第四阶段" };
const GOAL_LINE_ZH = { product_experience: "产品体验线", technical_capabilities: "3D 技术能力线", validation_and_application: "验证与应用线", engineering_maturity: "工程成熟度线" };
const GOAL_GUIDANCE_GROUPS = [
  ["parallel_work_packages", "可并行工作包"],
  ["hard_dependency_sequences", "必须先完成的硬依赖序列"],
  ["route_decisions", "技术路线选择点"],
  ["real_data_or_gpu_work", "真实数据 / GPU 工作"],
  ["owner_acceptance_or_authorization", "负责人验收 / 授权"],
];
const GOAL_GATE_DIMENSIONS = [
  ["functional_acceptance", "功能验收"],
  ["data_correctness", "数据正确性"],
  ["quality_evaluation", "质量评价"],
  ["test_coverage", "测试覆盖"],
  ["runtime_evidence", "实际运行证据"],
  ["performance_and_resources", "性能与资源成本"],
  ["license_and_provenance", "许可与来源"],
  ["documentation_and_status_sync", "文档与状态同步"],
  ["known_limitations", "已知限制"],
  ["owner_decisions", "负责人决定"],
];

function goalStatusCounts(gp) {
  return (gp.goals || []).reduce((acc, g) => { const key = String(g.status || "UNKNOWN").toUpperCase(); acc[key] = (acc[key] || 0) + 1; return acc; }, {});
}

function goalName(gp, id) {
  return ((gp.goals || []).find((g) => g.id === id) || {}).name || id;
}

function goalStatusStrip(gp) {
  const counts = goalStatusCounts(gp);
  const phases = gp.stages || [];
  const tasks = gp.first_phase_backlog || [];
  const doneTasks = tasks.filter((t) => t.status === "DONE").length;
  return '<div class="goal-summary-strip" aria-label="G01-G12 状态摘要">' +
    Object.entries(counts).map(([status, count]) => '<div class="goal-summary-item">' + badge(status) + '<strong>' + esc(count) + '</strong><span>项目标</span></div>').join("") +
    '<div class="goal-summary-item"><span class="goal-summary-label">总体阶段</span><strong>' + esc(phases.filter((s) => s.gate_status === "NOT_PASSED").length) + ' / ' + esc(phases.length) + '</strong><span>Gate 尚未通过</span></div>' +
    '<div class="goal-summary-item"><span class="goal-summary-label">第一阶段任务</span><strong>' + esc(doneTasks) + ' / ' + esc(tasks.length) + '</strong><span>DONE</span></div></div>';
}

function goalNextStep(goal) {
  const taskIds = goal.next_task_ids || [];
  return '<p class="small goal-next-step" data-goal-next-step="' + esc(goal.id) + '"><b>下一步：</b>' + esc(goal.next_step || "") +
    (taskIds.length ? ' <span class="goal-next-task-ids">任务编号 ' + taskIds.map((id) => '<code>' + esc(id) + '</code>').join(" ") + '</span>' : "") +
    '</p>';
}

function goalMatrix(gp) {
  return (gp.lines || []).map((line) => {
    const lineGoals = (gp.goals || []).filter((g) => g.line === line.id);
    return '<div class="goal-line" data-goal-line="' + esc(line.id) + '"><div class="goal-line-head"><h3>' + esc(line.name || GOAL_LINE_ZH[line.id] || line.id) + '</h3><span>' + esc(lineGoals.length) + ' 项目标</span></div><div class="goal-list">' +
      lineGoals.map((g) => '<details class="goal-row" id="goal-' + esc(g.id) + '" data-goal-id="' + esc(g.id) + '"><summary><span class="goal-id">' + esc(g.id) + '</span><span class="goal-name">' + esc(g.name) + '</span><span class="goal-maturity" title="成熟度"><b>' + esc(g.maturity) + '</b>/5</span>' + badge(g.status) + '</summary>' +
        '<div class="goal-row-body"><div><h4>目标与当前实现</h4>' + p(g.definition) + ul(g.current_implementation) + '</div><div><h4>主要差距与下一步</h4>' + ul(g.gaps) + '<p class="small muted"><b>成熟度依据：</b>' + esc(g.maturity_rationale) + '</p>' + goalNextStep(g) + '<p class="small"><b>直接依赖：</b>' + esc((g.depends_on || []).map((id) => id + " " + goalName(gp, id)).join("；") || "无") + '</p><p class="small"><b>证据：</b>' + esc((g.evidence || []).join(" · ")) + '</p></div></div></details>').join("") +
      '</div></div>';
  }).join("");
}

function goalStageDetails(stage) {
  const dimensions = stage.gate_dimensions || {};
  const lists = [
    ["risks", "阶段风险", stage.risks],
    ["cross_stage_constraints", "跨阶段约束", stage.cross_stage_constraints],
    ["parallel_research_tasks", "可并行研究任务", stage.parallel_research_tasks],
  ];
  return '<details class="goal-gate-detail" data-goal-gate-detail="' + esc(stage.id) + '"><summary>十维 Gate、风险与跨阶段约束</summary><div class="goal-gate-detail-body">' +
    '<h4>十维出口 Gate</h4><div class="goal-gate-dimensions">' + GOAL_GATE_DIMENSIONS.map(([key, label]) =>
      '<div class="goal-gate-dimension" data-goal-gate-dimension="' + esc(key) + '"><span>' + esc(label) + '</span><p>' + esc(dimensions[key] || "") + '</p></div>'
    ).join("") + '</div><div class="goal-stage-lists">' + lists.map(([key, label, items]) =>
      '<section data-goal-stage-list="' + esc(key) + '"><h4>' + esc(label) + '</h4>' + ul(items) + '</section>'
    ).join("") + '</div></div></details>';
}

function goalPhaseCards(gp) {
  return '<div class="goal-phase-grid">' + (gp.stages || []).map((stage) => '<article class="goal-phase-card" data-goal-phase="' + esc(stage.id) + '"><div class="goal-phase-top"><span>' + esc(GOAL_PHASE_ZH[stage.id] || stage.id) + '</span>' + badge(stage.status) + '</div><h3>' + esc(stage.name.replace(/^第[一二三四]阶段：/, "")) + '</h3><div class="goal-phase-goals">' + (stage.goals || []).map((id) => '<a href="strategy.html#goal-' + esc(id) + '"><code>' + esc(id) + '</code> ' + esc(goalName(gp, id)) + '</a>').join("") + '</div><p>' + esc(stage.purpose) + '</p><div class="goal-phase-gate"><span>出口 Gate</span>' + badge(stage.gate_status) + '</div>' + ul(stage.gate_criteria) + '<p class="small muted">' + esc(stage.exit_decision) + '</p>' + goalStageDetails(stage) + '</article>').join("") + '</div>';
}

function goalGuidanceItem(item, gp) {
  return '<article class="goal-guidance-item" data-goal-guidance-item="' + esc(item.id) + '"><div class="goal-guidance-item-head"><code>' + esc(item.id) + '</code><span>' +
    (item.goals || []).map((id) => '<a href="strategy.html#goal-' + esc(id) + '">' + esc(id) + '</a>').join("") + '</span></div><p>' + esc(item.description) + '</p></article>';
}

function dependencyGuidance(gp) {
  const guidance = gp.dependency_guidance || {};
  const foundations = guidance.foundation_goals || [];
  const foundationGroup = '<section class="goal-guidance-group" data-goal-guidance="foundation_goals"><div class="goal-guidance-group-head"><h4>基础能力</h4><span>' + esc(foundations.length) + '</span></div><div class="goal-guidance-foundations">' +
    foundations.map((id) => '<a href="strategy.html#goal-' + esc(id) + '"><code>' + esc(id) + '</code><span>' + esc(goalName(gp, id)) + '</span></a>').join("") + '</div></section>';
  return '<details class="goal-guidance" data-goal-guidance-panel open><summary>依赖关系执行说明：基础能力、并行工作、硬序列与授权边界</summary><div class="goal-guidance-grid">' + foundationGroup +
    GOAL_GUIDANCE_GROUPS.map(([key, label]) => '<section class="goal-guidance-group" data-goal-guidance="' + esc(key) + '"><div class="goal-guidance-group-head"><h4>' + esc(label) + '</h4><span>' + esc((guidance[key] || []).length) + '</span></div><div class="goal-guidance-items">' +
      (guidance[key] || []).map((item) => goalGuidanceItem(item, gp)).join("") + '</div></section>').join("") + '</div></details>';
}

function goalTopology(gp) {
  const goals = gp.goals || [];
  const deps = gp.goal_dependencies || [];
  const byTarget = new Map();
  deps.forEach((dep) => { if (!byTarget.has(dep.to)) byTarget.set(dep.to, []); byTarget.get(dep.to).push(dep); });
  return '<div class="goal-topology-grid">' + goals.map((g) => '<article class="goal-node" data-topology-goal="' + esc(g.id) + '"><div class="goal-node-head"><code>' + esc(g.id) + '</code>' + badge(g.status) + '</div><strong>' + esc(g.name) + '</strong><span class="goal-node-meta">成熟度 ' + esc(g.maturity) + '/5 · ' + esc(GOAL_PHASE_ZH[g.phase] || g.phase) + '</span><div class="goal-node-deps"><span>直接前置</span>' + ((byTarget.get(g.id) || []).length ? (byTarget.get(g.id) || []).map((dep) => '<a href="strategy.html#goal-' + esc(dep.from) + '" title="' + esc(dep.reason) + '"><code>' + esc(dep.from) + '</code><small>' + esc(dep.kind) + '</small></a>').join("") : '<em>基础目标</em>') + '</div></article>').join("") + '</div>' +
    dependencyGuidance(gp) +
    '<details class="goal-dependency-detail"><summary>查看全部 ' + esc(deps.length) + ' 条有类型与理由的依赖边</summary><div class="ledger-wrap"><table class="ledger-table" aria-label="G01-G12 目标依赖拓扑"><thead><tr><th>前置</th><th>后继</th><th>类型</th><th>依赖理由</th></tr></thead><tbody>' + deps.map((dep) => '<tr><td data-label="前置"><code>' + esc(dep.from) + '</code> ' + esc(goalName(gp, dep.from)) + '</td><td data-label="后继"><code>' + esc(dep.to) + '</code> ' + esc(goalName(gp, dep.to)) + '</td><td data-label="类型"><span class="pill">' + esc(dep.kind) + '</span></td><td data-label="理由">' + esc(dep.reason) + '</td></tr>').join("") + '</tbody></table></div></details>';
}

function goalBacklog(gp) {
  return '<div class="ledger-wrap"><table class="ledger-table" aria-label="第一阶段可执行 Backlog"><thead><tr><th>任务</th><th>优先级</th><th>状态</th><th>目标</th><th>具体工作</th><th>依赖</th></tr></thead><tbody>' +
    (gp.first_phase_backlog || []).map((task) => '<tr id="task-' + esc(task.id) + '" data-goal-task="' + esc(task.id) + '"><td data-label="任务"><strong><code>' + esc(task.id) + '</code> ' + esc(task.title) + '</strong><details><summary>前置、输出、测试与验收</summary><div class="goal-task-detail"><b>前置</b>' + ul(task.prerequisites) + '<b>输出</b>' + ul(task.outputs) + '<b>测试</b>' + ul(task.tests) + '<b>验收</b>' + ul(task.acceptance_criteria) + '</div></details></td><td data-label="优先级"><span class="pill">' + esc(task.priority) + '</span></td><td data-label="状态">' + badge(task.status) + '</td><td data-label="目标">' + (task.goal_ids || []).map((id) => '<a href="strategy.html#goal-' + esc(id) + '"><code>' + esc(id) + '</code></a>').join(" ") + '</td><td data-label="工作">' + ul(task.work) + '</td><td data-label="依赖">' + esc((task.dependencies || []).join("、") || "无") + '</td></tr>').join("") + '</tbody></table></div>';
}

function workspaceModel(gp) {
  const model = gp.project_workspace_model || {};
  const entities = model.entity_types || [];
  const relations = model.relations || [];
  const traces = model.current_traces || [];
  const gh = "https://github.com/Vin535LFJ/Kynorbit/blob/master/";
  return '<div class="workspace-chain" aria-label="项目工作空间八类实体">' + entities.map((entity, index) => '<div class="workspace-entity" data-workspace-entity="' + esc(entity.id) + '"><span>' + String(index + 1).padStart(2, "0") + '</span><strong>' + esc(entity.label) + '</strong><small>' + esc(entity.source) + '</small></div>' + (index < entities.length - 1 ? '<i aria-hidden="true">→</i>' : "")).join("") + '</div>' +
    '<div class="workspace-grid"><div class="panel pad"><h3>关系与基数</h3><div class="workspace-relations">' + relations.map((rel) => '<div><code>' + esc(rel.from) + '</code><span>' + esc(rel.type) + ' · ' + esc(rel.cardinality) + '</span><code>' + esc(rel.to) + '</code></div>').join("") + '</div></div><div class="panel pad"><h3>完整性边界</h3>' + badge((model.completeness || {}).status) + ul((model.completeness || {}).implemented) + '<p class="small muted"><b>仍缺少：</b>' + esc(((model.completeness || {}).gaps || []).join("；")) + '</p></div></div>' +
    traces.map((trace) => '<article class="workspace-trace" data-workspace-trace="' + esc(trace.trace_id) + '"><div class="workspace-trace-head"><div><span class="sp-evidence-kicker">REAL TRACE · ' + esc(trace.trace_id) + '</span><h3>Project → Dataset → Task → Experiment/Run → Artifact → Review → Delivery</h3></div>' + badge("DONE", "链路已登记") + '</div><div class="workspace-trace-grid"><div><small>Project</small><code>' + esc(trace.project) + '</code></div><div><small>Dataset</small><code>' + esc(trace.dataset) + '</code></div><div><small>Task</small><code>' + esc(trace.task) + '</code></div><div><small>Experiment</small><code>' + esc(trace.experiment) + '</code></div><div><small>Review</small><code>' + esc(trace.review) + '</code></div><div><small>Delivery</small><strong>' + esc(trace.delivery) + '</strong></div></div><div class="workspace-refs"><div><b>Run Manifest</b>' + (trace.run_refs || []).map((rel) => '<a href="' + gh + esc(rel) + '" target="_blank" rel="noopener"><code>' + esc(rel) + '</code></a>').join("") + '</div><div><b>Artifact / Evidence</b>' + (trace.artifact_refs || []).map((rel) => '<a href="' + gh + esc(rel) + '" target="_blank" rel="noopener"><code>' + esc(rel) + '</code></a>').join("") + '</div></div><p class="callout warning">' + esc(trace.boundary) + '</p></article>').join("");
}

function vs204Info(d) {
  const del = (d && d.delivery) || {};
  const haList = del.human_acceptance || [];
  const ha = haList.find((h) => (h.item_id || h.id) === "VS2-04") || {};
  const r001Ha = haList.find((h) => (h.item_id || h.id) === "R-001-VISUAL") || {};
  const decision = ha.decision || {};
  const task = taskById(d || {}, "VS2-04");
  const gate = String(del.stage2_gate || decision.stage2_gate || "NOT_PASSED").toUpperCase();
  const gatePassed = gate === "PASSED";
  const humanStatus = String(ha.status || (task.status === "DONE" && gatePassed ? "ACCEPTED" : task.status) || "PARTIAL").toUpperCase();
  const taskStatus = String(task.status || (humanStatus === "ACCEPTED" ? "DONE" : "PARTIAL")).toUpperCase();
  const date = ha.decided_at || "";
  const r001Status = String(r001Ha.status || "PARTIAL").toUpperCase();
  const currentStage = del.current_stage || {};
  const stage2 = ((d && d.stages) || []).find((s) => s.id === "Stage 2") || {};
  const stageStatus = String(currentStage.status || stage2.status || (gatePassed ? "DONE" : "IN_PROGRESS")).toUpperCase();
  const items = Array.isArray(decision.items) ? decision.items : [];
  const passItems = items.filter((it) => String(it.verdict || "").toUpperCase() === "PASS").map((it) => it.item);
  const partialItems = items.filter((it) => String(it.verdict || "").toUpperCase() === "PARTIAL").map((it) => it.item);
  return {
    gate, gatePassed, humanStatus, taskStatus, date, r001Status,
    gateLabel: del.stage2_gate_label || (gatePassed ? "已通过" : "尚未通过"),
    currentStageId: currentStage.id || stage2.id || "Stage 2",
    stageStatus,
    accepted: humanStatus === "ACCEPTED",
    passNums: (passItems.length ? passItems : [1, 2, 3, 6, 7]).join("、"),
    partialNums: (partialItems.length ? partialItems : [4, 5]).join("、"),
    dateText: date ? "（" + date + "）" : ""
  };
}

function homeSpecimen(d) {
  const views = (d.principles && d.principles.home_views) || [];
  const rt = (d.principles && d.principles.viewer_runtime) || {};
  const f1 = (((d.principles || {}).spatial_frame || {}).counts || {}).f1_5cm;
  const first = views[0] || { src: "./assets/evidence/both-iso.png", cap: "真实 Viewer 运行截图", camera_position: [], camera_target: [], repo_source: "" };
  const fmtCam = (v) => "pos [" + (v.camera_position || []).map((n) => Number(n).toFixed(2)).join(", ") + "] → target [" + (v.camera_target || []).map((n) => Number(n).toFixed(2)).join(", ") + "]";
  return '<div class="sp-specimen-main sp-static-specimen" data-specimen-root="1">' +
    '<div class="sp-specimen-bar"><span>STATIC CAPTURE / 真实 Viewer 运行截图</span><span class="sp-static-badge">静态采集 · 非实时三维交互</span></div>' +
    '<div class="sp-specimen-viewport"><img data-specimen-img="1" src="' + first.src + '" alt="' + esc(first.cap) + '">' +
    '<div class="sp-hud-chip" aria-hidden="true"><span>STATIC SCREENSHOT</span><span>3,368,012 pts</span><span>F1@5cm ' + esc(f1 ? Number(f1).toFixed(6) : "0.824972") + '*</span><span>GLB 79,999 tris</span></div></div>' +
    '<div class="sp-specimen-tabs" role="group" aria-label="真实截图预设切换（静态图片）">' + views.map((v, i) =>
      '<button type="button" class="sp-media-tab' + (i === 0 ? " is-active" : "") + '" data-specimen-view="' + v.id + '" data-src="' + esc(v.src) + '" data-cap="' + esc(v.cap) + '" data-camera="' + esc(fmtCam(v)) + '" data-source="' + esc(v.repo_source) + '" data-layers="' + esc(JSON.stringify(v.layers || {})) + '">' + esc(v.label) + "</button>").join("") + "</div>" +
    '<div class="sp-specimen-meta"><p class="sp-specimen-meta-cam" data-specimen-meta>机位：' + esc(fmtCam(first)) + "</p>" +
    '<p class="sp-specimen-cap" data-specimen-cap="1">*F1 仅适用于融合点云。' + esc(first.cap) + "</p>" +
    '<p class="sp-specimen-src">来源文件：<a data-specimen-source href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(first.repo_source) + '" target="_blank" rel="noopener">' + esc(first.repo_source) + "</a> · ETH3D CC BY-NC-SA 4.0（仅非商业研究）</p></div>" +
    '<details class="sp-local-viewer"><summary>为什么不直接嵌入实时 Viewer？如何本地打开真实交互三维场景？</summary>' +
      '<p>真实 Scene Package 约 <b>' + esc(rt.package_size_label || "305.9 MiB") + '</b>（package validation ok=' + esc(String(rt.package_validation_ok)) + '，' + esc(rt.asset_count) + ' 个资产对象），位于本地目录而非 Git 仓库；GitHub Pages 只发布 <code>docs/</code> 静态文件，无法承载 300+ MiB 场景包，强行嵌入 iframe 会对公网访客显示加载失败。门户因此只展示真实采集截图，并在下方提供与本地交互 Viewer 的明确区分。</p>' +
      '<p>在本地准备好 Scene Package 后，在仓库 <code>viewer/</code> 目录执行（命令与 README 一致）：</p>' +
      '<pre class="sp-code-block"><code>' + esc(rt.local_run_command || "") + '</code></pre>' +
      '<p>浏览器打开 <a href="' + esc(rt.local_run_url || "#") + '"><code>' + esc(rt.local_run_url || "") + '</code></a> 即可交互浏览。也可在<a href="experiments.html#geometry-compare">同机位几何对照</a>中对真实截图做同步缩放与局部放大镜比较。</p>' +
    "</details></div>";
}

function sceneChain(d) {
  const nodes = ((d.delivery && d.delivery.flow && d.delivery.flow.nodes) || []);
  const byId = (id) => nodes.find((n) => n.id === id) || {};
  const steps = [
    { key: "input", title: "1 · 输入素材", desc: "44 张 DSLR 实拍图像与许可边界（ETH3D 非商业研究）", link: "delivery.html#delivery-flow" },
    { key: "reconstruction", title: "2 · 重建成果", desc: "相机位姿、3,368,012 融合点云与非水密 Poisson Mesh", link: "experiments.html#representation-flow" },
    { key: "scene_package", title: "3 · Scene Package", desc: "场景清单、哈希、Runtime Scene 与质量报告打包", link: "architecture.html" },
    { key: "runtime_viewer", title: "4 · Viewer 本地加载", desc: "浏览器校验 SHA-256 并渲染 PLY / 派生 GLB", link: "delivery.html#delivery-flow" },
    { key: "human_acceptance", title: "5 · 审查与验收", desc: "门户展示的是审查截图；人工结论须负责人记录", link: "projects.html" }
  ];
  return '<div class="sp-scene-chain" aria-label="输入素材到 Viewer 与静态审查包的关系">' + steps.map((s, i) => {
    const n = byId(s.key);
    return '<div class="sp-sc-step"><div class="sp-sc-head"><b>' + esc(s.title) + "</b>" + badge(n.status || "UNKNOWN") + "</div><p>" + esc(s.desc) + '</p><a href="' + s.link + '">查看证据 →</a></div>' + (i < steps.length - 1 ? '<span class="sp-sc-arrow" aria-hidden="true">→</span>' : "");
  }).join("") + "</div>";
}

function evidenceChain(d) {
  const items = [
    { step: "输入 / Input Assets", src: "./assets/evidence/source-photos.jpg", title: "44 张 DSLR 原始照片", text: "ETH3D delivery_area 实拍图像；44/44 完成相机注册（Independent SfM）。" },
    { step: "点云 / Fused Cloud", src: "./assets/evidence/fused-pointcloud.png", title: "3,368,012 融合点", text: "官方 F1@5cm = 0.824972 仅针对该融合点云；点云孔洞与边界仍需人工判断。" },
    { step: "网格预览 / GLB Mesh", src: "./assets/evidence/glb-preview.png", title: "43,873 顶点 / 79,999 三角形", text: "由非水密 Poisson Mesh 派生；源 Poisson PLY 为 4,820,312 顶点，Mesh 无官方 F1。" }
  ];
  return '<div class="sp-notes-grid">' + items.map((it) =>
    '<div class="sp-note-card"><figure class="sp-media-frame"><img src="' + it.src + '" alt="' + esc(it.title) + '" loading="lazy"></figure>' +
    '<p class="sp-evidence-kicker">' + esc(it.step) + "</p>" +
    "<h3>" + esc(it.title) + "</h3><p>" + esc(it.text) + "</p></div>").join("") + "</div>";
}

function home(d) {
  const x = d.portal;
  const r001 = expById(d, "R-001"), c001 = expById(d, "C-001");
  const vs201 = taskById(d, "VS2-01"), vs203 = taskById(d, "VS2-03"), vs204 = taskById(d, "VS2-04"), vs205 = taskById(d, "VS2-05"), vs206 = taskById(d, "VS2-06");
  const v = vs204Info(d);
  const vs204Label = v.accepted ? "ACCEPTED" : (v.humanStatus || vs204.status || "PARTIAL");
  const sf = (d.principles && d.principles.spatial_frame) || { counts: {} };
  const f1 = (sf.counts && sf.counts.f1_5cm) ? Number(sf.counts.f1_5cm).toFixed(6) : "0.824972";
  const caps = [
    { en: "Create", zh: "创造", text: "程序化生成实验 C-001 评审未通过，尚未接入平台主线。", badges: [badge(c001.display_status || "REJECTED")], exp: c001 },
    { en: "Reconstruct", zh: "重建", text: "COLMAP 基线已真实跑通；人工视觉验收仍带保留。", badges: [badge(r001.display_status || "PARTIAL")], exp: r001 },
    { en: "Organize", zh: "组织", text: "Scene Package 与 Runtime Scene 已打包并通过离线校验。", badges: [badge(vs201.status || "DONE")], task: vs201 },
    { en: "Experience", zh: "体验", text: "Viewer 已加载真实包；语义编辑与保存重载延后。", badges: [badge(vs203.status || "DONE"), badge(vs206.status || "DEFERRED")], task: vs203 }
  ];
  const problems = [
    { q: "工具割裂，结果难以复用", m: "确定性 Runner 以 RunSpec argv 调用外部工具；原生表示经统一契约进入 Scene Package，不强迫全部转成 Mesh。", ev: "kynorbit_runner.py · scene_package.py · viewer/src/loaders/ply.ts", href: "architecture.html" },
    { q: "来源、许可、指标、验收容易混为一谈", m: "质量指标按表示绑定，人工验收独立记录；ETH3D F1 只属于融合点云，Stage 2 Gate 由负责人决定。", ev: "R-001 " + v.r001Status + " · VS2-04 " + vs204Label + (v.accepted && v.date ? "（" + v.date + "）" : "") + " · HUMAN-ACCEPTANCE.json", href: "delivery.html" },
    { q: "单次演示不等于可交付场景", m: "以 VS001 垂直切片打通 数据 → 重建 → 打包 → Viewer → 人工审查，每个阶段同时交付能力、模块与真实结果。", ev: "ETH3D delivery_area · 3,368,012 点 · GLB 79,999 三角形", href: "delivery.html" }
  ];
  return '<section class="sp-masthead sp-hero"><div class="container">' +
    '<div class="sp-hero-grid"><div>' +
      '<p class="sp-eyebrow">Kynorbit · Spatial Computing / Digital Twin 平台</p>' +
      '<h1>三维世界的<br>创造、重建与审查</h1>' +
      '<p class="sp-hero-sub">' + esc(x.plain_explanation) + "</p>" +
      '<div class="sp-cap-rail" aria-label="Create / Reconstruct / Organize / Experience 与当前真实状态">' + caps.map((c) =>
        '<div class="sp-cap-item"><span class="sp-cap-en">' + c.en + '</span><span class="sp-cap-zh">' + c.zh + "</span>" +
        '<div class="sp-cap-badges">' + c.badges.join("") + '</div><p class="sp-cap-now">' + esc(c.text) + "</p></div>").join("") + "</div>" +
      '<div class="sp-hero-actions"><a class="btn primary" href="delivery.html">' + icon("flow") + '观察 VS001 交付流程</a><a class="btn" href="architecture.html">' + icon("layers") + '六层架构与依赖</a><a class="btn ghost" href="experiments.html#geometry-compare">点云 vs GLB 对照</a></div>' +
    "</div>" + homeSpecimen(d) + "</div>" +
    spTitleblock([["当前阶段", v.currentStageId + " / " + v.stageStatus], ["Stage 2 Gate", v.gate, !v.gatePassed], ["人工审查", "VS2-04 " + vs204Label + " / R-001 " + v.r001Status, v.humanStatus !== "ACCEPTED" || v.r001Status === "PARTIAL"], ["当前切片", "VS001 / ETH3D delivery_area"], ["数据许可", "CC BY-NC-SA 4.0（仅非商业研究）"]]) +
  "</div></section>" +

  '<section class="section sp-section-tight"><div class="container">' + head("输入素材、重建成果、Scene Package 与 Viewer 的关系", "门户首页展示的是第 4 步真实运行后采集的第 5 步审查截图（静态证据），不是实时三维画布。各节点状态直接来自交付流程规则。") + sceneChain(d) + '</div></section>' +

  '<section class="section"><div class="container">' + head("它解决什么问题，平台如何回应", "不是替代单个专业工具，而是让不同来源的三维能力形成有来源、有指标、可审查的交付流程。") +
    '<div class="sp-io-strip">' + problems.map((pr) =>
      '<div><h3>' + esc(pr.q) + "</h3><p>" + esc(pr.m) + '</p><p class="sp-evidence-kicker">真实实现 / 证据：' + esc(pr.ev) + ' · <a href="' + pr.href + '">查看对应页面</a></p></div>').join("") + "</div></div></section>" +

  '<section class="section sp-section-tight"><div class="container"><div id="work-loop-diagram"></div>' +
    '<p class="sp-small-link">这条闭环与六层架构如何对应？<a href="architecture.html">打开 Layered Topology Map（25 个真实模块 / 34 条有证据的依赖）→</a></p></div></section>' +

  '<section class="section"><div class="container">' + head("当前真实成果：从 44 张照片到可运行的浏览器场景", "全部画面来自仓库中的真实输入与真实运行产物；点云、Mesh 与人工验收的结论严格分开。") + evidenceChain(d) +
    '<div class="sp-notes-grid sp-notes-two" style="margin-top:20px">' +
      '<dl class="sp-kv-list">' +
        '<div><dt>图像与注册</dt><dd>44 张 DSLR，44/44 注册</dd></div>' +
        '<div><dt>对齐残差</dt><dd>median 3.522 mm / mean 3.877 mm / max 8.999 mm</dd></div>' +
        '<div><dt>官方指标归属</dt><dd>F1@5cm ' + esc(f1) + ' 仅 fused point cloud；Mesh 无官方 F1</dd></div>' +
        '<div><dt>真实运行</dt><dd>3 个对象加载：融合点云 + 派生 GLB + 原生 Poisson（unsupported 不渲染）</dd></div>' +
      "</dl>" +
      '<div class="callout warning" style="margin:0"><strong>这件标本证明了什么，又没证明什么</strong><p>' +
        (v.gatePassed
          ? "证明了 Scene Package 契约、Runtime Scene 转换、Viewer 真实加载与审查包生成已经打通（VS2-01/02/03 DONE），且 VS2-04 审查任务已完成（" + v.humanStatus + (v.date ? "，" + v.date : "") + "），第 " + v.passNums + " 项结论为 PASS，Stage 2 Gate 已通过（PASS）。但未证明 Mesh 表面质量全面提升或商业可用性：第 " + v.partialNums + " 项点云离群点/局部孔洞/0.12m 点径遮挡与原始 Poisson 非水密、不原生渲染、GLB 简化的质量限制已被正式接受并保留 PARTIAL，R-001 人工视觉验收仍为 " + v.r001Status + "；ETH3D 仅限非商业研究（CC BY-NC-SA 4.0）。"
          : "证明了 Scene Package 契约、Runtime Scene 转换、Viewer 真实加载与审查包生成已经打通（VS2-01/02/03 DONE）。但没有证明 Mesh 表面质量或商业可用性：R-001 人工视觉验收仍为 " + v.r001Status + "，VS2-04 人工验收当前为 " + v.humanStatus + v.dateText + "，Stage 2 Gate 为 " + v.gate + "；ETH3D 仅限非商业研究（CC BY-NC-SA 4.0）。") +
      "</p></div>" +
    "</div></div></section>" +

  '<section class="section"><div class="container">' + head("愿景、当前交付与下一目标必须分开", "长期方向不是当前成果；已交付项必须有仓库证据；未完成项保留真实状态。") +
    '<div class="sp-three-col">' +
      '<div class="sp-col"><h3>长期愿景 <span class="sp-col-tag">方向</span></h3>' + ul([
        "Create / Reconstruct / Organize / Experience 全链路平台化；当前 Create 仅探索（C-001 REJECTED），编辑能力 VS2-06 DEFERRED。",
        "多原生表示共存：Gaussian / NeRF / Rig；浏览器 Gaussian 适配为 PLANNED，R-003 仅 BASELINE_ONLY。",
        "面向真实用户任务的数字孪生工作台；Stage 3/4 为规划方向，未获准开工。"
      ]) + '<p class="sp-small-link"><a href="strategy.html">目标与战略 →</a></p></div>' +
      '<div class="sp-col"><h3>当前已交付 <span class="sp-col-tag ok">有证据</span></h3>' + ul([
        "Stage 1 契约阶段完成；Runtime Scene v0.1 双端校验与 Scene Package 打包（VS2-01 DONE）。",
        "Viewer 真实包浏览器运行（VS2-03 DONE）与 4 机位真实审查截图；PR #41 合并的 XYZ 三态轴与图层透明度/颜色/独立 Reset 已进入 master，人工审查包与几何一致性审计已生成。",
        (v.accepted ? "Stage 2 审查任务 VS2-04 已完成（ACCEPTED），Stage 2 Gate = " + v.gate + "（第 " + v.passNums + " 项 PASS，第 " + v.partialNums + " 项限制正式接受并保留 PARTIAL）。" : "Stage 2 任务 VS2-01–03 DONE；VS2-04 人工验收当前为 " + v.humanStatus + v.dateText + "。"),
        "R-001 COLMAP 基线：融合点云 F1@5cm " + f1 + "（仅该表示）；44/44 相机注册。"
      ]) + '<p class="sp-small-link"><a href="projects.html">项目状态与验收证据 →</a></p></div>' +
      '<div class="sp-col"><h3>下一目标 <span class="sp-col-tag warn">尚未完成</span></h3>' + ul([
        (v.gatePassed
          ? "Stage 2 已完成、Stage 2 Gate 已通过；下一目标为 Stage 3 重建能力受控比较方案细化与开工授权（Stage 3/4 当前为 PLANNED，待负责人批准开工，不自动启动）。"
          : "VS2-04 审查与 Stage 2 Gate 决议推进中（当前 VS2-04 = " + v.humanStatus + "，Stage 2 Gate = " + v.gate + "）；Stage 3/4 仅为规划方向，待负责人批准开工。"),
        "VS2-05 原生 Poisson PLY 渲染（DEFERRED）；VS2-06 对象语义编辑与保存重载（DEFERRED）。",
        "R-002 VGGT-Omega 仍是 PLANNED；H-001 / D-001 仍因许可 BLOCKED_LICENSE。"
      ]) + '<p class="sp-small-link"><a href="roadmap.html">阶段路线与任务依赖 →</a></p></div>' +
    "</div></div></section>" +

  '<section class="section"><div class="container">' + head("七个专业实验的真实状态", "状态来自 EXPERIMENT-REGISTRY 与 HUMAN-ACCEPTANCE；点击进入实验地图查看方法、数据许可、结果与限制。") +
    '<div class="sp-exp-strip">' + d.experiments.map((e) => '<a class="sp-exp-chip" href="experiments.html#exp-' + esc(e.id) + '"><b>' + esc(e.id) + "</b><span>" + esc(e.display_title || e.name) + "</span>" + badge(e.display_status, e.status_label) + "</a>").join("") + "</div>" +
    '<div class="pill-row" style="margin-top:16px"><a class="btn" href="experiments.html">打开实验地图</a><a class="btn ghost" href="roadmap.html">总体路线</a><a class="btn ghost" href="glossary.html">术语与 FAQ</a><a class="btn ghost" href="strategy.html">目标与战略</a></div>' +
    '<p class="small muted" style="margin-top:18px">' + esc(x.work_style) + "</p></div></section>";
}

function strategy(d) {
  const x = d.portal;
  const v = vs204Info(d);
  const gp = d.goal_program || { goals: [], lines: [], stages: [], first_phase_backlog: [] };
  const firstPhase = (gp.stages || []).find((s) => s.id === "phase_1") || {};
  return spMasthead("目标、使命与长期方向",
    "Kynorbit 的长期目标是建立一套 AI 原生、工具可替换、原生表示优先、可审查并能持续迭代的三维世界创造与重建研发体系。",
    [["定位", "AI 原生三维世界研发平台"], ["总体目标", "G01–G12 · 第一阶段 " + (firstPhase.status || "IN_PROGRESS")], ["总体第一阶段 Gate", firstPhase.gate_status || "NOT_PASSED", true], ["现有 Stage 2 Gate", v.gate, !v.gatePassed]]) +
    '<section class="section"><div class="container"><div class="two-col">' + panel("MISSION / 使命", "<h3>" + esc(x.mission) + "</h3>") + panel("LONG-TERM GOAL / 终局目标", "<h3>" + esc(x.long_term_goal) + "</h3>") + "</div>" + head("用户价值", "平台的价值不是替代一个专业工具，而是让不同来源的三维能力形成可交付的工作流。") +
    '<div class="panel-grid">' + [["统一组织", "把不同来源的资产组织到同一个有身份、有层级、有坐标的场景。"], ["原生表示", "Mesh、点云、Gaussian、NeRF、Rig 等表示可以共存，不强制转换。"], ["有来源和权利", "输入、工具、版本、许可、输出和转换链路都能追溯。"], ["可编辑与可交互", "只对实际支持的对象与表示开放编辑能力，不夸大 Renderer 能力。"], ["可验证", "几何、外观、时序、性能、复现和人工验收分开管理。"], ["可迭代交付", "失败会形成证据与任务，再通过修复和复跑闭环。"]].map((v) => panel(v[0], "<p>" + v[1] + "</p>")).join("") + "</div></div></section>" +
    '<section class="section" id="goal-baseline"><div class="container">' + head("G01–G12 总体目标矩阵", "状态、成熟度、当前实现、差距、依赖与下一任务全部读取 00-program/goal-baseline.json；总体目标与现有 Stage 0–4 分开表示。") + goalStatusStrip(gp) + goalMatrix(gp) + links([{ label: "总体目标基线文档", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/GOAL-BASELINE-v1.0.md" }, { label: "机器可读目标基线", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/goal-baseline.json" }, { label: "统一评估协议 v1.0", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/06-quality/evaluation-protocol-v1.0.json" }, { label: "行业与技术标杆基线", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/TECHNICAL-BENCHMARK-BASELINE-v1.0.md" }]) + "</div></section>" +
    '<section class="section"><div class="container">' + head("核心原则与两条主线", "原则解释取舍；两条主线避免把长期产品能力和近期专业实验混为一谈。") +
    '<div class="panel-grid">' + (x.principles || []).map((v) => panel(v.title, "<p>" + esc(v.detail) + "</p>")).join("") + "</div>" +
    '<div class="two-col" style="margin-top:16px">' + panel("主线一：产品 Runtime 与场景契约", "<p>围绕 Scene Package、Runtime Scene、Viewer、Provenance、Quality 和 Human Acceptance 逐步打通真实场景交付；每个阶段都必须有真实场景、模块和验收证据。</p>") + panel("主线二：专业 AI 能力实验", "<p>围绕重建、生成、动态人体、程序化创造等方向，用 R/G/C/H/D 实验验证工具、模型和数据；只有被真实用例证明稳定的能力才抽象为平台 Adapter 或模块。</p>") + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("长期能力版图 A–E", "每个能力域拥有不同输入、算法、评价方法和原生输出；跨领域实验可以同时验证多个能力。") +
    '<div class="panel-grid">' + d.capabilities.map((c) => '<article class="panel capability-card"><span class="cap-code">' + c.id + '</span><div class="subtitle">' + esc(c.name) + "</div><h3>" + esc(c.title) + '</h3><p class="detail">' + esc(c.summary) + '</p><div class="divider"></div><p class="small"><b>典型输入：</b>' + esc(c.inputs) + '</p><p class="small"><b>输出目标：</b>' + esc(c.outputs) + "</p>" + bullets(c.methods) + "</article>").join("") + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("AI-First, Human-Directed", "让 AI 执行大量专业工作，但不把最终判断权或权利责任交给模型。") +
    '<div class="panel data-flow"><div class="flow-lane">' + x.product_loop.map((s, i) => '<div class="flow-node"><small>STEP 0' + (i + 1) + "</small><b>" + esc(s.name) + "</b><span>" + esc(s.detail) + "</span></div>").join("") + '</div></div><div class="two-col" style="margin-top:16px">' + panel("AI 负责", bullets(["把目标拆成可执行任务和约束", "推荐专业工具并生成代码/参数", "运行工具、整理日志和自动化检查", "根据错误或质量报告提出修复", "保存版本、配置和复现证据"])) + panel("人负责", bullets(["确认目标、资源和合法使用范围", "提供数据、参考和真实尺寸等依据", "对视觉质量、适用性和风险作判断", "作出最终人工验收和阶段 Gate 决策", "批准商业用途、外部资源和重要架构变更"])) + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("Kynorbit 自研什么，复用什么？", "不把成熟外部工具误写成 Kynorbit 自研，也不在没有真实需求时重写所有算法。") +
    '<div class="two-col">' + panel("Kynorbit 逐步积累的职责", bullets(["Task / Pipeline Runner 与执行证据", "Scene、Asset、Object、Runtime 契约", "Provenance / License / Quality / Version 治理", "Model / Tool / Renderer Adapters", "Viewer、Runtime 与质量/验收工作流", "AI 建模与修复反馈闭环"])) + panel("外部专业工具与基础设施", bullets(["COLMAP：传统 SfM / MVS 基线", "Blender + bpy：程序化建模与场景组装", "Three.js：浏览器 Viewer 与 Runtime", "Nerfstudio / gsplat：Gaussian 训练与渲染", "VGGT 等模型：学习型多视角几何研究", "Pose / SMPL / Rig 工具：人体动作恢复"])) + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("明确不做什么", "明确边界能防止项目在核心能力尚未验证时过早平台化。") +
    '<div class="panel pad">' + bullets(x.not) + '</div><div class="callout" style="margin-top:14px"><strong>当前执行策略：长期平台架构 + 垂直切片优先</strong><p>' + esc(x.work_style) + "</p></div>" + links([{ label: "项目章程", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/CHARTER.md" }, { label: "愿景与能力目标", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/VISION.md" }, { label: "已批准项目战略", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/PROJECT-STRATEGY-v1.0.md" }, { label: "项目范围与边界", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/SCOPE.md" }]) + "</div></section>";
}

function stageFullDetails(stage) {
  function list(items) { return items && items.length ? ul(items) : '<p class="small muted">—</p>'; }
  const sources = (stage.sources || []).map((path) => '<a class="inline-link" href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(path) + '" target="_blank" rel="noopener">' + esc(path.split("/").pop()) + "</a>").join("");
  return '<details class="stage-full" id="detail-' + esc(stage.id.replaceAll(" ", "-")) + '"><summary>' + esc(stage.id.toUpperCase()) + " · " + esc(stage.title) + " " + badge(stage.status, stage.status_label) + "</summary>" +
    "<h3>" + esc(stage.goal) + "</h3>" + p(stage.status_explanation, "small muted") +
    '<div class="stage-detail"><div><h4>为什么做</h4>' + p(stage.why, "small muted") + "<h4>关键工作</h4>" + list(stage.work) + "<h4>前置依赖</h4>" + list(stage.depends_on) + "<h4>输入</h4>" + list(stage.inputs) + "<h4>能力 / 模块</h4>" + list(stage.modules) + "</div>" +
    "<div><h4>主要交付</h4>" + list(stage.deliverables) + "<h4>测试与验证</h4>" + list(stage.tests) + "<h4>证据</h4>" + list(stage.evidence) + "<h4>出口 Gate</h4>" + p(stage.gate, "small muted") + "<h4>许可与权利</h4>" + p(stage.license || "", "small muted") + "<h4>风险</h4>" + list(stage.risks) + "<h4>明确不做</h4>" + list(stage.not_scope) + "</div></div>" +
    (sources ? '<div class="source-links">' + sources + "</div>" : "") + "</details>";
}

function roadmap(d) {
  const v = vs204Info(d);
  const gp = d.goal_program || { goals: [], lines: [], stages: [], goal_dependencies: [], first_phase_backlog: [] };
  const firstPhase = (gp.stages || []).find((s) => s.id === "phase_1") || {};
  return spMasthead("总体路线、任务依赖与 Gate",
    "Stage 0–4 说明项目按什么顺序交付：每个阶段都必须有真实场景、技术能力、模块和出口 Gate。Stage 3/4 仅为规划方向，不代表已获准开工。",
    [["现有阶段", v.currentStageId + " / " + v.stageStatus], ["Stage 2 Gate", v.gate + (v.gatePassed ? "（VS2-04 " + v.humanStatus + "）" : "（VS2-04 = " + v.humanStatus + "）"), !v.gatePassed], ["总体目标", "G01–G12 · 第一阶段 " + (firstPhase.status || "IN_PROGRESS")], ["总体第一阶段 Gate", firstPhase.gate_status || "NOT_PASSED", true], ["当前任务", "VS2-01–04 " + (v.taskStatus === "DONE" ? "DONE" : "01–03 DONE · 04 " + v.taskStatus) + " · VS2-05/06 DEFERRED"], ["未开工", "Stage 3/4 规划方向（PLANNED）"]],
    '<a class="btn primary" href="delivery.html">查看 VS001 交付证据</a><a class="btn ghost" href="projects.html">项目状态与验收</a>') +
    '<section class="section sp-section-tight"><div class="container"><div class="callout"><strong>先区分这些编号体系</strong><p>G01–G12 是总体目标；Stage 0–4 是现有交付阶段；A–E 是长期能力域；P0–P5 是项目成熟度、G0–G6 是专项技术 Gate、R/G/C/H/D 是实验编号。它们描述不同维度，不能直接互换。</p></div><div id="roadmap-flow" style="margin-top:18px"></div></div></section>' +
    '<section class="section" id="goal-roadmap"><div class="container">' + head("G01–G12 四阶段总体路线与 Gate", "总体阶段是长期目标分组，不等于下方 Stage 0–4；四个总体 Gate 当前均为 NOT_PASSED，且不会因文档或测试完成自动通过。") + goalStatusStrip(gp) + goalPhaseCards(gp) + "</div></section>" +
    '<section class="section" id="goal-topology"><div class="container">' + head("G01–G12 目标依赖拓扑", "每个节点显示直接前置、依赖类型、成熟度和总体阶段；点击前置编号可回到 Strategy 的完整目标记录。") + goalTopology(gp) + "</div></section>" +
    '<section class="section" id="goal-backlog"><div class="container">' + head("第一阶段可执行 Backlog", "9 项任务的优先级、状态、前置、工作、输出、测试与验收均来自 goal-baseline.json；READY 不等于已获准启动新的 GPU 实验。") + goalBacklog(gp) + "</div></section>" +
    '<section class="section"><div class="container">' + head(v.gatePassed ? "Stage 2 任务依赖：VS2-04 审查完成，Stage 2 Gate 已通过" : "Stage 2 任务依赖与出口 Gate 状态", "任务依赖直接读取 ACTIVE-BACKLOG：" + (v.gatePassed ? "VS2-01–04 已完成（DONE），VS2-04 于 " + (v.date || "2026-12-31") + " 正式接受第 " + v.partialNums + " 项点云/Mesh 已知限制（质量结论保留 PARTIAL），Stage 2 Gate = PASSED；VS2-05/06 仍为 DEFERRED，Stage 3/4 未获准开工。" : "VS2-01–03 已完成，VS2-04 当前为 " + v.taskStatus + "，VS2-05/06 DEFERRED；Stage 2 Gate = " + v.gate + "。")) + renderTaskChain(d.delivery.tasks) +
    '<div class="ledger-wrap" style="margin-top:16px"><table class="ledger-table" aria-label="阶段状态与出口 Gate"><thead><tr><th>阶段</th><th>目标</th><th>状态</th><th>前置依赖</th><th>出口 Gate</th></tr></thead><tbody>' +
    d.stages.map((s) => '<tr><td data-label="阶段"><strong>' + esc(s.id) + '</strong></td><td data-label="目标">' + esc(s.goal) + '</td><td data-label="状态">' + badge(s.status, s.status_label) + '</td><td data-label="前置依赖">' + esc((s.depends_on || []).join("；")) + '</td><td data-label="出口 Gate">' + esc(s.gate || "") + "</td></tr>").join("") +
    "</tbody></table></div></div></section>" +
    '<section class="section"><div class="container">' + head("阶段完整文字详情（与交互路线同步）", "点击展开每个阶段的依赖、输入、模块、测试、证据、许可、风险、Gate 与不做事项。", "STAGE DETAILS") +
    '<div style="display:grid;gap:10px">' + d.stages.map(stageFullDetails).join("") + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("阶段执行原则", "Gate 是出口条件，不是进度条装饰。") + '<div class="panel pad">' + bullets(["先确定用户结果、真实场景和许可，再决定模块边界与接口。", "尽早把 Builder、Runner、Scene Package、Viewer 和真实数据接通，不等待所有模块完成。", "单元测试、CI、合成 E2E、真实数据运行、质量指标和人工验收分别记录。", "新的通用模块必须有真实复用证据；只有一个场景使用时优先保持最小实现。", "后续 Stage 3/4 在 Stage 2 完成后再按证据细化，不自动开启 GPU 任务或新增实验。"]) + "</div>" + links([{ label: "权威交付路线图", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/DELIVERY-ROADMAP-v1.0.md" }, { label: "活动 Backlog", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/ACTIVE-BACKLOG.md" }, { label: "路线变更记录", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/PLAN-CHANGELOG.md" }]) + "</div></section>";
}

function architecture(d) {
  const ad = d.architecture_diagram || { edges: [], layers: [], summary: {} };
  const sum = ad.summary || {};
  const kc = sum.dep_kind_counts || {};
  const mc = sum.maturity_counts || {};
  const allModules = (ad.layers || []).flatMap((l) => l.modules || []).concat((ad.feedback_group && ad.feedback_group.modules) || []);
  const layerName = {};
  (ad.layers || []).forEach((l) => { layerName[l.id] = l.id + " · " + l.name; });
  if (ad.feedback_group) layerName[ad.feedback_group.id] = "FB · 跨层评价与反馈闭环";
  const kindText = { main: "主干数据流", feedback: "闭环反馈：缺陷与评价返回编排层修复重跑", constraint: "约束传递：验收标准约束最终人工 Gate" };
  const maturityZh = { active: "已接入 / 平台活动", research: "实验验证中", planned: "规划 / 延后", blocked: "许可阻塞 / 未通过", waiting: "等待人工验收" };
  const maturityShort = { active: "已接入", research: "实验", planned: "规划", blocked: "阻塞", waiting: "验收" };
  return spMasthead("六层技术架构：真实模块、依赖证据与跨层闭环",
    "层定义与 ARCHITECTURE-BLUEPRINT-v0.2 §3.1 对齐：L0 意图 → L1 Runner → L2 专业管线 → L3 资产/场景/契约 → L4 表示加载与转换 → L5 Viewer Runtime；下方 FB 是蓝图单列的跨层评价与反馈闭环，不是第 7 层。点击层标签突出本层并弱化他层，点击模块查看代码证据与局部关系。",
    [["图形方式", "Layered Topology Map（6 层 + 跨层反馈带）"], ["层定义来源", "ARCHITECTURE-BLUEPRINT-v0.2 §3.1"], ["模块数量", (sum.module_count || allModules.length) + " 个（含跨层反馈 " + ((ad.feedback_group && ad.feedback_group.modules.length) || 0) + " 个）"], ["依赖证据", (sum.dependency_count || 0) + " 条：代码 " + (kc.code || 0) + " / Schema " + (kc.schema || 0) + " / 文档约定 " + (kc.contract || 0) + " / 规划 " + (kc.planned || 0)], ["成熟度", "已接入 " + (mc.active || 0) + " · 实验 " + (mc.research || 0) + " · 规划 " + (mc.planned || 0) + " · 阻塞 " + (mc.blocked || 0) + " · 等待 " + (mc.waiting || 0)]],
    '<a class="btn primary" href="experiments.html#spatial-bounds">空间坐标与包围盒原理</a><a class="btn ghost" href="delivery.html">在 VS001 中看架构落地</a>') +

    '<section class="section sp-section-tight"><div class="container"><div id="architecture-diagram"></div>' +
    '<p class="sp-small-link">坐标轴与尺度如何转换？<a href="experiments.html#spatial-bounds">打开空间坐标与包围盒实测示意（+Z-up → +Y-up、离群点与取景）→</a></p></div></section>' +

    '<section class="section"><div class="container">' + head("模块—代码—证据追溯表", "每个模块列出真实状态、实现代码文件与验收/报告证据；规划、延后与阻塞模块不伪造实现代码。生成器逐条校验文件存在性，并对代码/Schema 依赖匹配源码字符串。") +
    '<div class="arch-ledger-tools" role="search" aria-label="筛选模块证据表"><label><span>搜索模块或证据</span><input id="module-trace-search" class="search-input" type="search" placeholder="例如 Viewer、scene.json、PARTIAL…"></label><label><span>分组</span><select id="module-trace-layer" class="filter-select" aria-label="按架构分组筛选证据表"><option value="">全部分组</option>' + (ad.layers || []).map((l) => '<option value="' + esc(l.id) + '">' + esc(l.id + " · " + l.name) + "</option>").join("") + '<option value="FB">FB · 跨层反馈</option></select></label><label><span>成熟度</span><select id="module-trace-maturity" class="filter-select" aria-label="按成熟度筛选证据表"><option value="">全部成熟度</option>' + ["active", "research", "planned", "blocked", "waiting"].map((k) => '<option value="' + k + '">' + esc(maturityZh[k]) + "</option>").join("") + '</select></label><button type="button" class="btn ghost" id="module-trace-reset">清除筛选</button><span class="arch-ledger-count" id="module-trace-count" aria-live="polite"></span></div>' +
    '<details class="sp-trace-details" id="module-trace" open><summary>展开 / 收起 25 个模块的追溯明细</summary><p class="sp-small-link">层定义来源：<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/ARCHITECTURE-BLUEPRINT-v0.2.md" target="_blank" rel="noopener">00-program/ARCHITECTURE-BLUEPRINT-v0.2.md §3.1</a>；规划 / 延后模块不列实现代码；代码与 Schema 依赖由生成器逐条在源码中匹配证据字符串。</p><div class="ledger-wrap"><table class="ledger-table" aria-label="架构模块与代码证据追溯表"><thead><tr><th>分组</th><th>模块</th><th>成熟度</th><th>真实状态</th><th>实现代码</th><th>契约 / 验收证据</th></tr></thead><tbody>' +
    allModules.map((m) => {
      const codes = (m.code_files || []).length ? m.code_files.map((f) => '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(f) + '" target="_blank" rel="noopener">' + esc(f.split("/").pop()) + "</a>").join("、") : '<span class="muted">仓库中暂无实现代码</span>';
      const evs = (m.evidence || []).slice(0, 2).map((f) => '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(f) + '" target="_blank" rel="noopener">' + esc(f.split("/").pop()) + "</a>").join("、");
      return '<tr id="module-' + esc(m.id) + '" data-module-id="' + esc(m.id) + '" data-layer="' + esc(m.band_id || m.layer_group || "") + '" data-maturity="' + esc(m.maturity || "") + '" data-search="' + esc([m.id, m.name, m.short, m.role, m.status, m.maturity_label, ...(m.code_files || []), ...(m.evidence || [])].join(" ").toLowerCase()) + '"><td data-label="分组"><code>' + esc(m.layer_group || "") + '</code></td><td data-label="模块"><strong>' + esc(m.short || m.name) + '</strong><br><small>' + esc(m.name) + '</small><button type="button" class="arch-row-jump" data-arch-select="' + esc(m.id) + '" aria-label="在拓扑中聚焦 ' + esc(m.short || m.name) + '">在拓扑中聚焦</button></td><td data-label="成熟度"><span class="sp-maturity-tag maturity-' + esc(m.maturity) + '">' + esc(maturityShort[m.maturity] || "") + '</span></td><td data-label="真实状态">' + badge(m.status, m.status_label) + '</td><td data-label="实现代码">' + codes + '</td><td data-label="证据">' + evs + "</td></tr>";
    }).join("") +
    '</tbody></table></div><p class="muted small" id="module-trace-empty" hidden>没有匹配的模块；请清除筛选条件。</p></details>' +
    '<div class="sp-media-metrics" style="margin-top:16px">' + ["active", "research", "planned", "blocked", "waiting"].map((k) => '<div class="sp-mm"><small>' + esc(maturityZh[k]) + '</small><b>' + (mc[k] || 0) + " 个模块</b></div>").join("") + "</div>" +
    (function depLedger() {
      const kindLabel = { code: "代码实证", schema: "Schema 契约", contract: "文档约定", planned: "规划未实现" };
      const mname = {}; allModules.forEach((m) => { mname[m.id] = m.short || m.name; });
      const rows = [];
      allModules.forEach((m) => (m.dep_relations || []).forEach((rel) => {
        rows.push('<tr data-kind="' + esc(rel.kind) + '"><td data-label="上游（被依赖）"><code>' + esc(rel.id) + '</code> ' + esc(mname[rel.id] || "") + '</td><td data-label="下游（依赖方）"><code>' + esc(m.id) + '</code> ' + esc(mname[m.id] || "") + '</td><td data-label="证据等级">' + esc(kindLabel[rel.kind] || rel.kind) + '</td><td data-label="说明">' + esc(rel.note) + '</td><td data-label="来源文件"><a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(rel.file) + '" target="_blank" rel="noopener">' + esc(rel.file.split("/").pop()) + "</a></td></tr>");
      }));
      return '<details class="sp-trace-details" id="dep-ledger" style="margin-top:16px"><summary>展开全部 ' + rows.length + ' 条依赖关系清单（含证据等级、说明与来源文件）</summary><div class="ledger-wrap"><table class="ledger-table" aria-label="全部 34 条依赖关系清单"><thead><tr><th>上游（被依赖）</th><th>下游（依赖方）</th><th>证据等级</th><th>说明</th><th>来源文件</th></tr></thead><tbody>' + rows.join("") + "</tbody></table></div></details>";
    })() + "</div></section>" +

    '<section class="section"><div class="container">' + head("跨层接口与数据流契约", "主干自 L0 流向 L5，再由 L5 把运行画面与证据送入跨层反馈带 FB；FB → L1 是修复重跑闭环，L0 → FB 是验收标准约束。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="跨层数据流接口"><thead><tr><th>接口</th><th>数据载荷</th><th>性质</th></tr></thead><tbody>' +
    (ad.edges || []).map((e) => '<tr><td data-label="接口"><code>' + esc(e.from + " → " + e.to) + '</code></td><td data-label="载荷"><strong>' + esc(e.label) + '</strong></td><td data-label="性质">' + esc(kindText[e.kind] || (e.feedback ? kindText.feedback : e.dashed ? kindText.constraint : kindText.main)) + "</td></tr>").join("") +
    "</tbody></table></div></div></section>" +

    '<section class="section"><div class="container">' + head("重要数据对象与契约边界", "它们不是重复文档，而是不同生命周期和职责的契约。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="重要数据对象契约"><thead><tr><th>数据对象</th><th>职责边界</th></tr></thead><tbody>' +
    [["Dataset / Split", "说明输入数据的身份、版本、合法用途和 Train/Dev/Validation/Held-out 划分。"], ["RunSpec / Run Manifest", "描述要执行什么，以及真实执行的命令、环境、参数、日志和产物。"], ["Asset Manifest", "记录单个原生资产的格式、坐标、单位、哈希、来源和权利。"], ["Scene Manifest", "静态描述场景身份、坐标约定、相机、资产引用和质量报告。"], ["Runtime Scene", "描述对象实例、父子关系、TRS 变换与可见性，不承载临时模拟状态。"], ["Quality / Human Acceptance", "质量报告绑定特定表示；人工验收由负责人独立记录。"]].map((r) => '<tr><td data-label="对象"><strong>' + esc(r[0]) + '</strong></td><td data-label="职责">' + esc(r[1]) + "</td></tr>").join("") +
    "</tbody></table></div>" +
    '<div class="two-col" style="margin-top:18px">' + panel("Kynorbit 逐步积累的职责", bullets(["Task / Pipeline Runner 与执行证据", "Scene、Asset、Object、Runtime 契约", "Provenance / License / Quality / Version 治理", "Model / Tool / Renderer Adapters", "Viewer、场景浏览与验收工作流"])) + panel("外部专业工具与基础设施（复用而非冒称自研）", bullets(["COLMAP：传统 SfM / MVS 基线", "Blender + bpy：程序化建模与场景组装", "Three.js：浏览器 Viewer 与 Runtime", "Nerfstudio / gsplat：Gaussian 训练与渲染", "VGGT 等模型：学习型多视角几何研究", "Pose / SMPL / Rig 工具：人体动作恢复"])) + "</div>" +
    '<div class="callout warning" style="margin-top:14px"><strong>技术边界</strong><p>Adapter 必须显式处理坐标、单位、相机约定、许可和输出能力。一个格式能被解析，不代表它具备对象编辑、精确测量或实时交互能力。</p></div>' +
    links([{ label: "权威架构蓝图 v0.2", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/ARCHITECTURE-BLUEPRINT-v0.2.md" }, { label: "参考架构", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/02-architecture/REFERENCE-ARCHITECTURE.md" }, { label: "系统上下文与数据流", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/KYNORBIT-SYSTEM-CONTEXT.md" }, { label: "权威技术基线", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/REFERENCE-BASELINE-v1.2.md" }]) + "</div></section>";
}

function renderTaskChain(tasks) {
  const list = tasks || [];
  const pos = { "VS2-01": [20, 34], "VS2-02": [250, 34], "VS2-03": [480, 34], "VS2-04": [710, 34], "VS2-05": [480, 182], "VS2-06": [710, 182] };
  const w = 200, h = 92;
  const paths = [];
  list.forEach((tk) => {
    const deps = (String(tk.dependency || "").match(/VS2-\d+/g) || []).filter((x) => x !== tk.id && pos[x] && pos[tk.id]);
    deps.forEach((dep) => {
      const a = pos[dep], b = pos[tk.id];
      let d;
      if (a[1] === b[1]) d = "M " + (a[0] + w) + " " + (a[1] + h / 2) + " L " + b[0] + " " + (b[1] + h / 2);
      else d = "M " + (a[0] + w / 2) + " " + (a[1] + h) + " C " + (a[0] + w / 2) + " " + (a[1] + h + 34) + ", " + (b[0] + w / 2) + " " + (b[1] - 34) + ", " + (b[0] + w / 2) + " " + b[1];
      paths.push('<path class="tc-edge" d="' + d + '" fill="none" stroke="#4d7fbf" stroke-width="1.6" marker-end="url(#tc-arr)"' + (dep === "VS2-04" || dep === "VS2-03" && tk.id !== "VS2-04" ? ' stroke-dasharray="5 4"' : "") + "/>");
    });
  });
  let s = '<svg class="sp-task-chain" viewBox="0 0 1200 300" role="img" aria-label="Stage 2 任务依赖：VS2-01 到 VS2-04 主链与 VS2-05、VS2-06 延后分支"><defs><marker id="tc-arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#6f9ed8"/></marker></defs>';
  s += '<rect x="20" y="182" width="200" height="66" rx="8" class="tc-ext"/><text x="34" y="207" class="tc-ext-title">外部输入（非任务依赖）</text><text x="34" y="225" class="tc-ext-sub">新用户任务 + 对象身份证据</text>';
  s += '<path class="tc-edge" d="M 220 215 C 280 215, 300 228, 710 228" fill="none" stroke="#7e95ad" stroke-width="1.3" stroke-dasharray="4 4" marker-end="url(#tc-arr)"/>';
  s += paths.join("");
  list.forEach((tk) => {
    const xy = pos[tk.id]; if (!xy) return;
    const st = String(tk.status || "UNKNOWN").toUpperCase();
    const tone = st === "DONE" ? "done" : st === "WAITING_USER" ? "wait" : st === "DEFERRED" ? "planned" : "active";
    const stroke = { done: "#3ddc97", wait: "#f2b65a", planned: "#a78bfa", active: "#38bdf8" }[tone];
    s += '<g class="tc-node tone-' + tone + '" transform="translate(' + xy[0] + "," + xy[1] + ')">' +
      '<rect width="' + w + '" height="' + h + '" rx="9" class="tc-box" stroke="' + stroke + '"' + (tone === "planned" ? ' stroke-dasharray="5 4"' : "") + "/>" +
      '<text x="14" y="24" class="tc-id">' + esc(tk.id) + "</text>" +
      '<text x="' + (w - 12) + '" y="24" text-anchor="end" class="tc-status" fill="' + stroke + '">' + esc(st) + "</text>" +
      '<text x="14" y="46" class="tc-title">' + esc(String(tk.title || "").slice(0, 16)) + "</text>" +
      '<text x="14" y="64" class="tc-title">' + esc(String(tk.title || "").slice(16, 32)) + "</text>" +
      '<text x="14" y="82" class="tc-dep">依赖：' + esc(String(tk.dependency || "无").slice(0, 22)) + "</text></g>";
  });
  s += "</svg>";
  return '<div class="sp-task-chain-scroll" tabindex="0" role="region" aria-label="Stage 2 任务依赖图（窄屏可左右滑动）">' + s + "</div>";
}

function expCard(e) {
  const cap = e.capability_domains || [], datasets = e.datasets || [], human = e.human_acceptance || [];
  const dataHtml = datasets.length ? datasets.map((ds) => '<div class="exp-dataset"><b class="small">' + esc(ds.id) + " · " + esc(ds.name) + "</b>" + p("许可：" + (ds.license || "未记录") + "；权利状态：" + (ds.license_status_label || ds.license_status || "UNKNOWN") + "；获取：" + (ds.download_status_label || ds.download_status || "UNKNOWN"), "small muted") + p(ds.intended_use || "", "small muted") + link(ds.official_url, "数据官方页面") + "</div>").join("") : p("当前没有注册外部数据集；按实验 README 的资产来源和许可规则管理。", "small muted");
  const humanHtml = human.length ? '<div class="exp-section"><h4>关联人工决定（来自 HUMAN-ACCEPTANCE）</h4>' + human.map((h) => p(h.id + "：" + h.status + " · " + h.scope, "small muted")).join("") + "</div>" : "";
  const metricHtml = e.metrics && e.metrics.length
    ? '<div class="metric-row">' + e.metrics.map((m) => '<div class="metric-chip"><b>' + esc(m.value) + "</b><span>" + esc(m.label) + '</span><small class="metric-scope">' + esc(m.scope || "") + "</small></div>").join("") + "</div>"
    : '<p class="small muted exp-no-metric">当前无已确认的量化结果指标（' + esc(e.display_status || "") + '），不虚构数值。</p>';
  const ownership = p("协调项目：" + (e.coordinating_project || "—") + " · 目标项目：" + (e.target_project || "—") + (e.target_project_is_provisional ? "（暂定，最终归属待确认）" : ""), "small muted");
  return '<article class="panel experiment-card" id="exp-' + esc(e.id) + '" data-exp-id="' + esc(e.id) + '" data-priority="' + esc(e.priority || "") + '" data-caps="' + esc(cap.join(",")) + '" data-status="' + esc(e.display_status) + '" data-search="' + esc([e.id, e.name, e.display_title, e.plain_explanation, e.research_question, ...(e.approach || [])].join(" ").toLowerCase()) + '">' +
    '<div class="topline"><span class="exp-id">' + esc(e.id) + " · " + esc(e.domain || "research") + "</span>" + badge(e.display_status, e.status_label) + "</div>" +
    "<h3>" + esc(e.display_title || e.name) + "</h3>" + p(e.plain_explanation, "question") +
    '<div class="exp-key-results"><h4>关键结果与指标（默认可见）</h4>' + bullets((e.results || []).slice(0, 2)) + metricHtml + "</div>" +
    '<div class="exp-key-gate"><h4>下一 Gate</h4>' + p(e.next_gate_explanation || e.next_gate || "以实验 README 为准。", "small") + "</div>" +
    '<details class="exp-more"><summary>展开技术路线、完整结果、限制与数据许可</summary><div class="exp-more-body">' +
      '<div class="exp-section"><h4>研究问题</h4>' + p(e.research_question, "body-copy") + "</div>" +
      '<div class="pill-row">' + cap.map((c) => '<span class="pill">' + esc(c) + " · " + capName(c) + "</span>").join("") + '<span class="pill">优先级 ' + esc(e.priority || "未记录") + "</span></div>" +
      '<div class="exp-section"><h4>技术路线</h4>' + bullets(e.approach) + "</div>" +
      '<div class="exp-section"><h4>完整结果</h4>' + bullets(e.results) + "</div>" +
      '<div class="exp-section"><h4>限制与风险</h4>' + bullets(e.limitations) + "</div>" +
      '<div class="exp-section"><h4>数据与许可（含权利状态）</h4>' + dataHtml + "</div>" + humanHtml +
      '<div class="exp-section"><h4>项目归属</h4>' + ownership + "</div>" + links(e.links) +
    "</div></details>" +
    p(e.status_explanation, "small muted") +
  "</article>";
}

function experiments(d) {
  const v = vs204Info(d);
  const caps = [...new Set(d.experiments.flatMap((e) => e.capability_domains || []))].sort();
  const states = [...new Set(d.experiments.map((e) => e.display_status))].sort();
  const priorities = [...new Set(d.experiments.map((e) => e.priority).filter(Boolean))].sort();
  const dist = {};
  d.experiments.forEach((e) => { dist[e.display_status] = (dist[e.display_status] || 0) + 1; });
  const tocLinks = d.experiments.map((e) => '<a class="sp-toc-chip" href="#exp-' + esc(e.id) + '"><b>' + esc(e.id) + '</b><span class="sp-toc-status">' + esc(e.display_status) + "</span></a>").join("");
  return spMasthead("实验地图：目录、关键结果与真实证据",
    "先浏览目录快速定位，再看每个实验默认可见的关键结果、指标适用范围与下一 Gate；技术路线、完整结果、数据许可与限制按需展开。指标严格标注数据类型与适用范围。",
    [["实验数量", "7 个（A–E 能力域）"], ["真实状态分布", Object.entries(dist).map(([k, n]) => k + " " + n).join(" · ")], ["几何对照", "4 个真实机位 · 机位位置/目标完全一致"], ["指标边界", "F1@5cm 0.824972 仅 fused point cloud"], ["人工验收", "R-001-VISUAL " + v.r001Status + " · VS2-04 " + v.humanStatus + v.dateText, v.r001Status === "PARTIAL" || v.humanStatus !== "ACCEPTED"]],
    '<a class="btn primary" href="#experiment-list">浏览七个实验</a><a class="btn ghost" href="#geometry-compare">同机位局部放大对照</a>') +

    '<section class="section sp-section-tight"><div class="container"><nav class="sp-exp-toc" aria-label="实验目录与原理锚点">' +
      '<div class="sp-toc-principles"><span class="sp-toc-label">技术原理直达：</span><a href="#representation-flow">表示分支流程</a><a href="#geometry-compare">同机位点云 vs GLB 对照（可放大）</a><a href="#spatial-bounds">空间坐标与包围盒</a></div>' +
      '<div class="sp-toc-exps"><span class="sp-toc-label">实验直达（点击跳转到对应实验卡）：</span><div class="sp-toc-chips">' + tocLinks + "</div></div>" +
    "</nav></div></section>" +

    '<section class="section sp-section-tight"><div class="container"><div id="representation-flow"></div></div></section>' +
    '<section class="section" id="geometry-compare-section"><div class="container"><div id="geometry-compare"></div></div></section>' +
    '<section class="section" id="spatial-bounds-section"><div class="container"><div id="spatial-bounds"></div></div></section>' +

    '<section class="section" id="experiment-list"><div class="container"><div class="callout"><strong>如何阅读实验状态与指标</strong><p>PLANNED 表示有设计但未实现；BASELINE_ONLY 仅历史基线；IN_PROGRESS 仍有工作；BLOCKED_LICENSE 为许可阻塞（H-001、D-001）；PARTIAL 为带保留人工结论；REJECTED 未通过 rubric。指标下方均标注适用范围：点云 F1 只属于融合点云，Mesh / 图像外观 / Dev 集阈值不混用。未获独立第三方权利放行的原始视频帧不在公网复制展示，仅链接到仓库证据说明。</p></div>' + head("七个专业实验", "关键结果与指标默认可见；点击「展开技术路线、完整结果、限制与数据许可」查看细节。") +
    '<div class="experiment-toolbar"><input id="experiment-search" class="search-input" type="search" placeholder="搜索实验名称、技术或研究问题…" aria-label="搜索实验"><select id="experiment-capability" class="filter-select" aria-label="按能力域筛选"><option value="">全部能力域</option>' + caps.map((c) => '<option value="' + c + '">' + c + " · " + capName(c) + "</option>").join("") + '</select><select id="experiment-priority" class="filter-select" aria-label="按优先级筛选"><option value="">全部优先级</option>' + priorities.map((v) => '<option value="' + esc(v) + '">' + esc(v) + "</option>").join("") + '</select><select id="experiment-status" class="filter-select" aria-label="按状态筛选"><option value="">全部状态</option>' + states.map((s) => '<option value="' + s + '">' + esc(s) + "</option>").join("") + '</select><button type="button" class="btn ghost" id="experiment-filter-reset">清除筛选</button><span class="filter-result-count" id="experiment-result-count" aria-live="polite">显示 7 / 7 项</span></div><div class="experiment-grid" id="experiment-grid">' + d.experiments.map(expCard).join("") + '</div><p id="experiment-empty" class="muted small" hidden>没有找到符合条件的实验，请清除筛选条件。</p></div></section>';
}

function projects(d) {
  const x = d.projects, del = d.delivery || {};
  const v = vs204Info(d);
  const gp = d.goal_program || { project_workspace_model: {}, stages: [] };
  const firstPhase = (gp.stages || []).find((s) => s.id === "phase_1") || {};
  const repo = (d.meta && d.meta.repository) || "Vin535LFJ/Kynorbit";
  const gh = "https://github.com/" + repo;
  const taskLinks = [
    { label: "Issue #27 / VS2-001 人工审查", url: del.links.issue },
    { label: "PR #26（VS001 真实包与 Viewer）", url: del.links.code_pr },
    { label: "VS001 多视角审查包", url: del.links.review_packet },
    { label: "VS2-03 真实运行证据", url: del.links.vs2_evidence },
    { label: "CI 校验工作流 validate.yml", url: gh + "/actions/workflows/validate.yml" },
    { label: "Pages 部署工作流 pages.yml", url: gh + "/actions/workflows/pages.yml" },
    { label: "人工验收记录 HUMAN-ACCEPTANCE.json", url: gh + "/blob/master/09-dashboard/HUMAN-ACCEPTANCE.json" },
    { label: "活动 Backlog", url: del.links.backlog }
  ];
  return spMasthead("项目状态：真实验收、任务依赖与证据",
    "把「关键进展、真实验收状态、关联任务与证据」放在同一页：状态机节点里的编号来自注册表、Backlog 与人工验收记录实时解析；自动测试通过、真实运行完成与人工验收通过始终分开呈现。",
    [["现有阶段", v.currentStageId + " / " + v.stageStatus], ["Stage 2 Gate", v.gate, !v.gatePassed], ["总体第一阶段", (firstPhase.status || "IN_PROGRESS") + " / " + (firstPhase.gate_status || "NOT_PASSED"), true], ["VS2-04 人工审查", v.humanStatus + v.dateText, v.humanStatus !== "ACCEPTED"], ["R-001 视觉验收", v.r001Status + "（点云 F1 不适用 Mesh）", v.r001Status === "PARTIAL"], ["数据许可", "ETH3D CC BY-NC-SA 4.0（非商业研究）"]],
    '<a class="btn primary" href="delivery.html">打开 VS001 交付流程</a><a class="btn ghost" href="' + esc(del.links.review_packet) + '" target="_blank" rel="noopener">打开人工审查包</a>') +

    '<section class="section" id="project-workspace"><div class="container">' + head("项目工作空间：从项目到交付的只读关系链", "八类实体与八段关系来自 goal-baseline.json#project_workspace_model；当前以 VS001 真实证据验证跨 Registry、Run Manifest、Artifact 与人工验收引用。") + workspaceModel(gp) + '<p class="sp-small-link"><a href="roadmap.html#goal-topology">查看目标依赖 →</a> <a href="strategy.html#goal-baseline">查看 G01–G12 目标 →</a></p></div></section>' +
    '<section class="section sp-section-tight"><div class="container"><div id="state-machine-diagram"></div></div></section>' +

    '<section class="section" id="traceability-matrix"><div class="container">' + head("能力—实现—测试—交付产物—人工验收追溯矩阵", "所有状态均来自同一权威源并由生成器解析：模块状态来自注册表 / 任务 / 人工项（status_source），任务状态直接读 ACTIVE-BACKLOG，人工决定直接读 HUMAN-ACCEPTANCE.json。测试与产物路径逐一校验存在；没有实现代码的规划/延后模块明确留空，不另造第二套状态。") +
    '<div class="ledger-wrap matrix-scroll" tabindex="0" role="region" aria-label="能力与证据追溯矩阵（窄屏可左右滑动）"><table class="ledger-table" id="status-evidence-table" aria-label="能力与证据追溯矩阵"><thead><tr><th>模块</th><th>模块状态（来源）</th><th>实现代码</th><th>测试与自动校验</th><th>交付产物 / 证据</th><th>Backlog 任务</th><th>人工验收项</th></tr></thead><tbody>' +
    (d.traceability_map || []).map((r) => {
      const codeL = r.code_files.length ? r.code_files.map((f) => '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(f) + '" target="_blank" rel="noopener">' + esc(f.split("/").pop()) + "</a>").join("、") : '<span class="muted">无（规划/延后/阻塞）</span>';
      const testL = r.test_files.length ? r.test_files.map((f) => '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(f) + '" target="_blank" rel="noopener">' + esc(f.split("/").pop()) + "</a>").join("、") : '<span class="muted">无对应专用测试文件</span>';
      const artL = r.artifact_files.map((f) => '<a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/' + esc(f) + '" target="_blank" rel="noopener">' + esc(f.split("/").pop()) + "</a>").join("、");
      const taskL = r.tasks.length ? r.tasks.map((t) => '<div class="sp-matrix-item"><code>' + esc(t.id) + "</code> " + badge(t.status, t.status_label) + "</div>").join("") : '<span class="muted">—</span>';
      const humL = r.human_items.length ? r.human_items.map((h) => '<div class="sp-matrix-item"><code>' + esc(h.id) + "</code> " + badge(h.status, h.status_label) + "</div>").join("") : '<span class="muted">无直接人工条目</span>';
      return '<tr><td data-label="模块"><strong>' + esc(r.module_short) + '</strong><br><small><code>' + esc(r.module_status_source) + '</code></small></td>' +
        '<td data-label="模块状态">' + badge(r.module_status, r.module_status_label) + '</td>' +
        '<td data-label="实现代码">' + codeL + '</td><td data-label="测试">' + testL + '</td><td data-label="产物">' + artL + '</td><td data-label="任务">' + taskL + '</td><td data-label="人工验收">' + humL + "</td></tr>";
    }).join("") +
    "</tbody></table></div>" + '<p class="sp-small-link">注：同一表格中模块自身的生命周期状态与对应 Backlog / HUMAN-ACCEPTANCE 条目并列显示，是因为它们回答不同问题（例如工程任务 DONE 不等于人工视觉验收 PASS）；每个状态单元格都来自其对应权威文件。</p></div></section>' +

    '<section class="section"><div class="container">' + head("关键进展：Stage 2 任务链与关联证据", "VS2-01/02/03 已完成并有真实产物；" + (v.gatePassed ? "VS2-04 审查任务已完成（DONE），负责人于 " + (v.date || "2026-12-31") + " 正式接受人工审查结果（ACCEPTED），Stage 2 Gate 已通过；" : "VS2-04 当前为 " + v.taskStatus + "，Stage 2 Gate = " + v.gate + "；") + "VS2-05/06 保持 DEFERRED。") +
    renderTaskChain(del.tasks) +
    '<div class="task-list" style="margin-top:16px">' + (del.tasks || []).map((t) => '<div class="task-row status-' + esc(t.status) + '"><span class="task-id">' + esc(t.id) + '</span><div><b>' + esc(t.title || t.name) + "</b>" + p((del.task_explanations || []).find((a) => a.id === t.id)?.detail || t.acceptance || "") + '<span class="task-evidence">依赖：' + esc(t.dependency || "无") + "</span></div>" + badge(t.status) + "</div>").join("") + "</div>" +
    '<div class="sp-link-grid">' + taskLinks.filter((l) => l.url).map((l) => '<a href="' + esc(l.url) + '" target="_blank" rel="noopener">' + esc(l.label) + " ↗</a>").join("") + "</div>" +
    '<div class="callout' + (v.gatePassed ? "" : " warning") + '" style="margin-top:14px"><strong>Stage 2 Gate：' + esc(del.stage2_gate_label || (v.gatePassed ? "已通过" : "尚未通过")) + '</strong><p>CI、PR 合并与真实 Package 浏览器运行不能代替人工视觉验收。' +
      (v.gatePassed
        ? "项目负责人已于 " + (v.date || "2026-12-31") + " 完成合并后复验并将 VS2-04 记录为 " + v.humanStatus + "（任务 DONE，第 " + v.passNums + " 项 PASS；第 " + v.partialNums + " 项点云/Mesh 已知限制正式接受并保留 PARTIAL，VS2-05 保持 DEFERRED），Stage 2 Gate = PASSED。R-001-VISUAL（known_pose / independent_sfm）、R-001-MESH-GATE 与 R-001 实验结论仍为 " + v.r001Status + "，Issue #27 与 Issue #4 仍为 OPEN（未获单独关闭授权）。"
        : "项目负责人当前记录 VS2-04 = " + v.humanStatus + "（Stage 2 Gate = " + v.gate + "，Issue #27 保持 OPEN）；当前 R-001 仍为 " + v.r001Status + "。") +
    "</p></div></div></section>" +

    '<section class="section"><div class="container">' + head("真实验收记录（来自 HUMAN-ACCEPTANCE.json）", "以下是已记录的人工决定与硬性要求；VS2-04 最新记录为 " + v.humanStatus + v.dateText + "（2026-12-27 的 PARTIAL 结论作为历史保留），R-001-VISUAL 仍为 " + v.r001Status + "。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="人工验收记录"><thead><tr><th>条目</th><th>范围</th><th>状态</th><th>日期 / 证据</th></tr></thead><tbody>' +
    (del.human_acceptance || []).map((h) => '<tr><td data-label="条目"><code>' + esc(h.item_id || h.id || "") + '</code></td><td data-label="范围">' + esc(h.scope || "") + '</td><td data-label="状态">' + badge(h.status) + '</td><td data-label="证据">' + esc((h.decided_at ? h.decided_at + " · " : "") + (h.evidence || "")) + "</td></tr>").join("") +
    "</tbody></table></div></div></section>" +

    '<section class="section"><div class="container">' + head("实验状态台账与下一 Gate", "七个专业实验的真实状态、限制与下一 Gate；历史基线不等于实验通过。") + experimentLedger(d) + "</div></section>" +

    '<section class="section"><div class="container">' + head("项目组合与职责", "Kynorbit 采用总控仓库与专业方向协同。项目注册表中的 PLANNED/DEFERRED 项目不代表对应独立仓库已经建立。") +
    '<div class="panel pad" style="margin-bottom:18px"><h2 style="margin:0 0 7px">' + esc(x.program.name || "Kynorbit Program") + "</h2><p>" + esc(x.program.role || x.program_explanation.summary || "项目战略、阶段路线、项目和实验索引、权利治理与 Gate 管理。") + '</p><div class="pill-row"><span class="pill">Repository: ' + esc(x.program.repository_full_name || x.program.repository || "") + '</span><span class="pill">Default branch: ' + esc(x.program.default_branch || "master") + '</span><span class="pill">Lifecycle: ' + esc(x.program.lifecycle || "ACTIVE") + "</span></div></div>" +
    '<div class="project-grid">' + x.items.map((i) => '<article class="panel project-card"><span class="project-id">' + esc(i.id) + " · " + esc(i.priority || "priority not set") + '</span><div style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-top:7px"><h3>' + esc(i.name) + "</h3>" + badge(i.lifecycle, i.status_label) + "</div><p>" + esc(i.role) + "</p>" + (i.display_note ? p(i.display_note, "small") : "") + '<div class="project-meta"><span class="pill">' + esc(i.repository_kind) + "</span>" + (i.root_path ? '<span class="pill">' + esc(i.root_path) + "</span>" : "") + "</div>" + p("依赖：" + ((i.dependency_names || []).join("、") || "无"), "small muted") + (i.creation_gate ? p("创建 Gate：" + i.creation_gate, "small muted") : "") + "</article>").join("") + "</div>" +
    '<div class="proj-flow" style="margin-top:18px">' + [["PROGRAM", "KYN-PROGRAM", "战略、计划、注册表、阶段 Gate"], ["COORDINATION", "KYN-LAB", "Runner、实验、基准和复现"], ["CAPABILITY LINES", "RECON / MOTION / FORGE", "专业算法和资产生产方向"], ["COMMON PRODUCT", "CORE / STUDIO", "共性契约和工作台，满足 Gate 后再建设"]].map((v) => '<div class="proj-node"><small>' + v[0] + "</small><b>" + v[1] + "</b><span>" + v[2] + "</span></div>").join("") + "</div></div></section>";
}

function delivery(d) {
  const x = d.delivery;
  const v = vs204Info(d);
  return spMasthead("当前交付：VS001 真实室内场景审查",
    x.user_task + " " + x.input,
    [["交付切片", x.slice_id || "VS001"], ["Stage 2 Gate", x.stage2_gate || v.gate, !v.gatePassed], ["VS2-04 人工审查", v.humanStatus + v.dateText, v.humanStatus !== "ACCEPTED"], ["R-001 视觉验收", v.r001Status + "（融合点云 F1 不适用于 Mesh）", v.r001Status === "PARTIAL"], ["许可范围", "CC BY-NC-SA 4.0（仅非商业研究）"]],
    '<a class="btn primary" href="#delivery-flow">运行重建流水线</a><a class="btn ghost" href="' + esc(x.links.review_packet) + '" target="_blank" rel="noopener">打开多视角审查包</a>') +

    '<section class="section sp-section-tight"><div class="container"><div id="delivery-flow"></div>' +
    '<div class="callout warning" style="margin-top:14px"><strong>权利边界：' + esc(x.license) + "</strong><p>数据可访问不等于商业授权；这个切片不允许被包装成 ETH3D 商业演示或客户交付。</p></div></div></section>" +

    '<section class="section"><div class="container">' + head("核心技术原理：VS001 跨模块协作时序", "用系统时序图解释每一步由哪个模块执行、产出什么证据以及对应的验收结论：" + (v.gatePassed ? "8 步均已执行，第 8 步 VS2-04 已于 " + (v.date || "2026-12-31") + " 完成审查并记录为 " + v.humanStatus + "，Stage 2 Gate = " + v.gate + "；第 4、5 项点云/Mesh 质量限制保留 PARTIAL。" : "第 8 步人工视觉审查 VS2-04 当前为 " + v.humanStatus + v.dateText + "，Stage 2 Gate = " + v.gate + "。")) + '<div id="sequence-diagram"></div></div></section>' +

    '<section class="section"><div class="container">' + head("Stage 2 任务与当前状态", "区分代码任务、真实数据运行和负责人视觉验收。") +
    '<div class="task-list">' + (x.tasks || []).map((t) => '<div class="task-row status-' + esc(t.status) + '"><span class="task-id">' + esc(t.id) + "</span><div><b>" + esc(t.title || t.name) + "</b>" + p((x.task_explanations || []).find((a) => a.id === t.id)?.detail || t.acceptance || "") + '<span class="task-evidence">依赖：' + esc(t.dependency || "无") + "</span></div>" + badge(t.status, t.status === "DONE" ? "已完成" : t.status === "WAITING_USER" ? "等待负责人" : null) + "</div>").join("") + "</div>" +
    '<div class="callout' + (v.gatePassed ? "" : " warning") + '" style="margin-top:16px"><strong>Stage 2 Gate：' + esc(x.stage2_gate_label || v.gateLabel) + "</strong><p>自动化测试、PR 合并和真实 Package 浏览器运行不能代替人工视觉验收。" +
      (v.gatePassed
        ? "负责人已于 " + (v.date || "2026-12-31") + " 记录 VS2-04 = " + v.humanStatus + "（第 " + v.passNums + " 项 PASS，第 " + v.partialNums + " 项已知限制正式接受并保留 PARTIAL），Stage 2 Gate = " + v.gate + "；R-001 仍为 " + v.r001Status + "，Issue #27 与 Issue #4 保持 OPEN，VS2-05 保持 DEFERRED。"
        : "负责人当前记录 VS2-04 = " + v.humanStatus + v.dateText + "；Stage 2 Gate = " + v.gate + "，Issue #27 保持 OPEN。") +
    "</p></div></div></section>" +

    '<section class="section"><div class="container">' + head("五类状态必须分开理解", "自动化通过、真实运行和人工接受是不同证据，不能互相替代。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="五类状态区分"><colgroup><col style="width:24%"><col style="width:76%"></colgroup><thead><tr><th>证据类型</th><th>能说明什么</th></tr></thead><tbody>' +
    (x.status_distinctions || []).map((v) => '<tr><td data-label="证据类型"><strong>' + esc(v.label) + '</strong></td><td data-label="含义">' + esc(v.meaning) + "</td></tr>").join("") + "</tbody></table></div></div></section>" +

    '<section class="section"><div class="container">' + head("真实场景运行全景（技术证据，不是人工验收）", "来自 viewer/evidence/vs001-runtime-scene/review-packet/：fused 点云与派生 GLB 预览同时显示。") + evidenceFigure() +
    '<div class="sp-io-strip" style="margin-top:16px"><div><h3>点云</h3><p>孔洞、漂浮点、边界缺失、覆盖范围与噪声。官方 F1 只适用于 fused point cloud。</p></div><div><h3>GLB 预览</h3><p>表面连续性、覆盖范围、异常膨胀/裁剪，以及与点云的空间对齐。</p></div><div><h3>坐标与尺度</h3><p>源 Scene +Z-up 到 Runtime +Y-up，右手系、米制依据和 scale source。</p></div></div>' +
    links([{ label: "多视角人工审查包", url: x.links.review_packet }, { label: "VS2-03 真实运行证据", url: x.links.vs2_evidence }, { label: "Issue #27 / VS2-001", url: x.links.issue }, { label: "VS001 场景规格", url: x.links.slice }, { label: "当前 Backlog", url: x.links.backlog }]) + "</div></section>" +

    '<section class="section"><div class="container">' + head("人工验收记录（来自 HUMAN-ACCEPTANCE.json）", "以下为已记录的人工决定；VS2-04 最新记录为 " + v.humanStatus + v.dateText + "（2026-12-27 的 PARTIAL 决定保留在 previous_decision_2026_12_27 历史中），R-001 维持既有 " + v.r001Status + "。") +
    '<div class="task-list">' + (x.human_acceptance || []).map((h) => '<div class="task-row"><span class="task-id">' + esc(h.item_id) + "</span><div><b>" + esc(h.scope) + "</b>" + p(h.decided_at ? ("决定日期：" + h.decided_at + "；证据：" + h.evidence) : ("证据：" + h.evidence), "small muted") + "</div>" + badge(h.status) + "</div>").join("") + "</div></div></section>" +

    (x.measurements && x.measurements.length ? '<section class="section"><div class="container">' + head("真实运行测量（本机 headless，仅记录）", "来自 VS2-03 浏览器 E2E 与 PLY/GLB 几何审计的真实数值；环境为 headless Chrome + 集显，不代表交互窗口或 RTX 4060 性能。") + '<div class="measure-table">' + x.measurements.map((m) => '<div class="measure-row"><span class="measure-label">' + esc(m.label) + '</span><span class="measure-value">' + esc(m.value) + '</span><span class="measure-note">' + esc(m.note) + "</span></div>").join("") + "</div></div></section>" : "") +

    '<section class="section"><div class="container">' + head("当前已知限制", "这些限制应保持显式，不能用一个成功状态掩盖。") + '<div class="panel pad">' + bullets(x.limits) + "</div></div></section>";
}

function glossary(d) {
  const modules = [...((d.architecture_diagram || {}).layers || []).flatMap((layer) => layer.modules || []), ...(((d.architecture_diagram || {}).feedback_group || {}).modules || [])];
  const moduleLabels = new Map(modules.map((module) => [module.id, module.short || module.name]));
  const experimentLabels = new Map((d.experiments || []).map((experiment) => [experiment.id, experiment.display_title || experiment.name || experiment.id]));
  const termId = (term) => "term-" + slugify(term);
  const relatedHtml = (entry) => {
    const related = entry.related || {};
    const groups = [];
    if ((related.modules || []).length) groups.push('<span class="glossary-rel-group"><small>模块</small>' + related.modules.map((id) => '<a href="architecture.html#module-' + esc(id) + '">' + esc(moduleLabels.get(id) || id) + "</a>").join("") + "</span>");
    if ((related.experiments || []).length) groups.push('<span class="glossary-rel-group"><small>实验</small>' + related.experiments.map((id) => '<a href="experiments.html#exp-' + esc(id) + '">' + esc(experimentLabels.get(id) || id) + "</a>").join("") + "</span>");
    if ((related.pages || []).length) groups.push('<span class="glossary-rel-group"><small>证据</small>' + related.pages.map((page) => '<a href="' + esc(page.href) + '">' + esc(page.label) + "</a>").join("") + "</span>");
    return groups.length ? '<div class="glossary-relations"><span class="glossary-rel-label">关联</span>' + groups.join("") + "</div>" : "";
  };
  const flow = d.glossary_flow && Array.isArray(d.glossary_flow.stages) ? d.glossary_flow : null;
  const flowHtml = flow ? '<section class="section" id="glossary-flow"><div class="container">' + head(flow.title || "术语关系图", flow.note || "按真实生产链组织术语。", "RELATION MAP") +
    '<div class="glossary-flow" role="list">' + flow.stages.map((stage) => '<article class="glossary-flow-stage" role="listitem"><div class="glossary-flow-top"><span>' + esc(stage.index || "") + "</span><h3>" + esc(stage.title || "") + "</h3></div><p>" + esc(stage.role || "") + '</p><div class="glossary-flow-terms">' +
      (stage.terms || []).map((term) => '<a href="#' + esc(termId(term)) + '">' + esc(term) + "</a>").join("") + "</div></article>").join("") + "</div></div></section>" : "";
  return spMasthead("术语、关系图与上下文入口",
    "第一次接触三维重建和场景运行时，不需要先读完所有论文。这里解释门户中反复出现的关键术语，并回答项目边界问题。",
    [["术语条目", (d.glossary || []).length + " 条"], ["常见问题", (d.faqs || []).length + " 条"], ["维护方式", "随门户生成器构建"]]) +
    flowHtml +
    '<section class="section" id="glossary-terms"><div class="container">' + head("术语表", "按关键字搜索；每张术语卡直接链接到真实架构模块、实验与交付证据。") +
    '<div class="glossary-search-row"><input class="search-input" id="glossary-search" type="search" placeholder="搜索术语，例如 SfM、Runtime Scene、Held-out…" aria-label="搜索术语"><span class="filter-result-count" id="glossary-result-count" aria-live="polite">显示 ' + (d.glossary || []).length + " / " + (d.glossary || []).length + ' 条</span></div><div class="glossary-grid" id="glossary-grid">' + (d.glossary || []).map((t) => '<article class="glossary-item" id="' + esc(termId(t.term)) + '" data-search="' + esc((t.term + " " + t.full + " " + t.meaning + " " + JSON.stringify(t.related || {})).toLowerCase()) + '"><h3>' + esc(t.term) + "</h3><small>" + esc(t.full) + "</small><p>" + esc(t.meaning) + "</p>" + relatedHtml(t) + "</article>").join("") + '</div><p class="small muted" id="glossary-empty" hidden>没有找到匹配的术语。</p></div></section>' +
    '<section class="section"><div class="container">' + head("常见问题", "用这些问题理解 Kynorbit 的范围和目前的完成程度。") + '<div class="faq-list">' + (d.faqs || []).map((x) => "<details><summary>" + esc(x.q) + "</summary><p>" + esc(x.a) + "</p></details>").join("") + "</div></div></section>";
}

function pageGuide(d, pageName) {
  const g = d.experience && d.experience.page_guides && d.experience.page_guides[pageName];
  if (!g) return "";
  return '<section class="page-guide" data-guide-page="' + esc(pageName) + '" aria-label="页面目的与快捷入口"><div class="container page-guide-inner">' +
    '<div class="page-guide-main"><span class="page-guide-eyebrow">' + esc(g.eyebrow || "ORIENT") + '</span><p class="page-guide-purpose">' + esc(g.purpose || "") + '</p><p class="page-guide-decision"><b>阅读目标</b>' + esc(g.decision || "") + "</p></div>" +
    '<div class="page-guide-actions">' + (g.primary ? '<a class="btn primary" href="' + esc(g.primary.href) + '">' + esc(g.primary.label) + '</a>' : "") +
      '<details class="page-guide-links"><summary>本页直达</summary><nav aria-label="本页快捷入口">' + (g.links || []).map((x) => '<a href="' + esc(x.href) + '">' + esc(x.label) + "</a>").join("") + "</nav></details>" +
      '<p class="page-guide-benchmarks"><span>参考标杆</span>' + esc((g.benchmarks || []).join(" · ")) + "</p>" +
    "</div></div></section>";
}

function commandPalette(d) {
  const s = (d.experience && d.experience.search) || {};
  return '<div class="cmd-layer" id="command-palette" hidden><button class="cmd-backdrop" type="button" data-cmd-close aria-label="关闭全站搜索"></button><section class="cmd-dialog" role="dialog" aria-modal="true" aria-labelledby="cmd-title">' +
    '<div class="cmd-head"><div><span class="cmd-kicker">COMMAND / FIND</span><h2 id="cmd-title">' + esc(s.label || "全站搜索") + '</h2></div><button type="button" class="cmd-close" data-cmd-close aria-label="关闭搜索">Esc</button></div>' +
    '<div class="cmd-input-wrap"><span aria-hidden="true">⌕</span><input id="cmd-input" type="search" autocomplete="off" spellcheck="false" placeholder="' + esc(s.placeholder || "搜索页面、模块、实验、术语或阶段…") + '" aria-label="' + esc(s.label || "全站搜索") + '" aria-controls="cmd-results" aria-activedescendant=""></div>' +
    '<div class="cmd-results" id="cmd-results" role="listbox" aria-label="搜索结果"></div><p class="cmd-empty" id="cmd-empty" hidden>' + esc(s.empty || "没有匹配结果。") + '</p>' +
    '<div class="cmd-foot"><span><kbd>↑</kbd><kbd>↓</kbd> 选择</span><span><kbd>Enter</kbd> 打开</span><span><kbd>Esc</kbd> 关闭</span><span class="cmd-status" id="cmd-status" aria-live="polite"></span></div></section></div>';
}

function footer(d, b) {
  const m = d.meta || {}, v = m.last_recorded_verification || {};
  return '<footer class="site-footer"><div class="container footer-grid"><div><strong>Kynorbit：Create, Reconstruct, Organize, Experience</strong><p>AI 原生三维世界创造、真实世界重建、场景组织与交互体验研发平台。</p><p class="small">本门户是项目说明与状态索引，不替代权威实验报告和人工验收。</p></div><div><strong>项目资料</strong><div class="footer-links"><a href="https://github.com/' + esc(m.repository || "Vin535LFJ/Kynorbit") + '" target="_blank" rel="noopener">GitHub Repository</a><a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/START_HERE.md" target="_blank" rel="noopener">Start Here</a><a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/DELIVERY-ROADMAP-v1.0.md" target="_blank" rel="noopener">权威路线图</a></div></div><div><strong>状态与构建边界</strong><p>最后记录验证：' + esc(v.date || "未记录") + " · " + esc((v.commit || "未记录").slice(0, 12)) + "</p><p>" + esc(v.note || "") + "</p>" +
    (b?.commit ? (b.kind === "LOCAL_GENERATED_PREVIEW" ? '<p>本地预览构建提交：<span class="mono">' + esc(b.commit.slice(0, 12)) + "</span>" + (b.branch ? " · 分支 " + esc(b.branch) : "") + "（部署时替换为 Pages Run 身份）</p>" : '<p>本页部署提交：<span class="mono">' + esc(b.commit.slice(0, 12)) + "</span> · Pages Run " + esc(b.run_id || "") + "</p>") : "<p>站点构建信息在部署时注入；当前 JSON 不声称是实时 GitHub 状态。</p>") + "</div></div></footer>";
}

function page(d, pageName, b) {
  const titles = { home: "项目介绍", strategy: "目标与战略", roadmap: "总体路线", architecture: "技术架构", experiments: "实验地图", projects: "项目组合", delivery: "当前交付", glossary: "术语与 FAQ" };
  const title = titles[pageName] || "项目介绍";
  const content = pageName === "strategy" ? strategy(d) : pageName === "roadmap" ? roadmap(d) : pageName === "architecture" ? architecture(d) : pageName === "experiments" ? experiments(d) : pageName === "projects" ? projects(d) : pageName === "delivery" ? delivery(d) : pageName === "glossary" ? glossary(d) : home(d);
  const guide = pageGuide(d, pageName);
  let oriented = content;
  if (guide) {
    const firstClose = content.indexOf("</section>");
    oriented = firstClose >= 0 ? content.slice(0, firstClose + 10) + guide + content.slice(firstClose + 10) : guide + content;
  }
  const search = (d.experience && d.experience.search) || {};
  return '<header class="site-header"><div class="header-progress" id="header-progress"></div><div class="header-inner"><a class="brand" href="index.html"><span class="brand-mark">K</span><span class="brand-copy"><strong>Kynorbit</strong><small>AI-native 3D world platform</small></span></a><div class="header-actions"><button class="global-search-trigger" id="global-search-trigger" type="button" aria-haspopup="dialog" aria-controls="command-palette" aria-label="打开全站搜索"><span aria-hidden="true">⌕</span><span class="global-search-label">' + esc(search.label || "搜索") + '</span><kbd>' + esc(search.shortcut || "Ctrl K") + '</kbd></button><button class="header-menu" id="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">导航 ☰</button></div><nav class="site-nav" id="site-nav" aria-label="主导航">' + NAV.map((n) => '<a href="' + n[2] + '" ' + (n[0] === pageName ? 'aria-current="page"' : "") + ">" + n[1] + "</a>").join("") + '</nav></div></header>' + commandPalette(d) + '<main id="main">' + oriented + "</main>" + footer(d, b);
}

function prefersReducedMotion() {
  return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}

function ensureGuideAnchors() {
  const direct = {
    "roadmap-stages": "#roadmap-flow",
    "architecture-topology": "#architecture-diagram",
    "architecture-trace": "#module-trace",
    "experiment-ledger": "#experiment-list",
    "experiment-principles": "#representation-flow",
    "projects-summary": "#state-machine-diagram",
    "projects-evidence": "#traceability-matrix",
    "projects-state": "#state-machine-diagram",
    "delivery-sequence": "#sequence-diagram"
  };
  const headingTargets = {
    "home-problems": "它解决什么问题",
    "home-proof": "当前真实成果",
    "home-next": "愿景、当前交付与下一目标",
    "strategy-mission": "MISSION / 使命",
    "strategy-capabilities": "长期能力版图",
    "strategy-boundaries": "明确不做什么",
    "roadmap-task-deps": "Stage 2 任务依赖",
    "roadmap-details": "阶段完整文字详情",
    "architecture-contracts": "跨层接口与数据流契约",
    "projects-state": "能力—实现—测试—交付产物—人工验收追溯矩阵",
    "delivery-acceptance": "人工验收记录",
    "glossary-faq": "常见问题"
  };
  const headings = [...document.querySelectorAll("#main h2")];
  const wanted = [...new Set([...document.querySelectorAll('.page-guide a[href^="#"]')].map((a) => a.getAttribute("href").slice(1)))];
  const attach = (id, element) => {
    if (!element || document.getElementById(id)) return;
    if (!element.id) element.id = id;
    else {
      const alias = document.createElement("span");
      alias.id = id;
      alias.className = "anchor-alias";
      alias.setAttribute("aria-hidden", "true");
      element.prepend(alias);
    }
  };
  wanted.forEach((id) => {
    if (document.getElementById(id)) return;
    const selector = direct[id];
    if (selector) {
      const target = document.querySelector(selector);
      attach(id, target?.closest("section") || target);
      return;
    }
    const needle = headingTargets[id];
    if (!needle) return;
    const heading = headings.find((h) => h.textContent.includes(needle));
    const section = heading?.closest("section") || [...document.querySelectorAll("#main section")].find((el) => el.textContent.includes(needle));
    attach(id, section);
  });
}

function buildSearchIndex(d) {
  const items = [];
  const add = (kind, title, subtitle, href, keywords = "") => {
    items.push({ kind, title: String(title || ""), subtitle: String(subtitle || ""), href, hay: [kind, title, subtitle, href, keywords].join(" ").toLowerCase() });
  };
  const routeByPage = { home: "index.html", strategy: "strategy.html", roadmap: "roadmap.html", architecture: "architecture.html", experiments: "experiments.html", projects: "projects.html", delivery: "delivery.html", glossary: "glossary.html" };
  const labelByPage = Object.fromEntries(NAV.map((x) => [x[0], x[1]]));
  const guides = (d.experience && d.experience.page_guides) || {};
  Object.entries(guides).forEach(([key, g]) => add("页面", labelByPage[key] || key, g.purpose, routeByPage[key] || "index.html", [g.decision, ...(g.links || []).map((x) => x.label)].join(" ")));
  const gp = d.goal_program || {};
  (gp.goals || []).forEach((g) => add("目标", g.id + " · " + g.name, g.status + " · 成熟度 " + g.maturity + "/5 · " + (GOAL_PHASE_ZH[g.phase] || g.phase), "strategy.html#goal-" + g.id, [g.definition, ...(g.current_implementation || []), ...(g.gaps || []), ...(g.depends_on || [])].join(" ")));
  (gp.first_phase_backlog || []).forEach((t) => add("目标任务", t.id + " · " + t.title, t.priority + " · " + t.status + " · " + (t.goal_ids || []).join(","), "roadmap.html#task-" + t.id, [...(t.work || []), ...(t.outputs || []), ...(t.tests || []), ...(t.acceptance_criteria || [])].join(" ")));
  (d.experiments || []).forEach((e) => add("实验", e.id + " · " + (e.display_title || e.name), e.display_status + " · " + e.research_question, "experiments.html#exp-" + e.id, [e.plain_explanation, ...(e.approach || []), ...(e.results || []), ...(e.limitations || [])].join(" ")));
  (d.glossary || []).forEach((t) => add("术语", t.term, t.full + " · " + t.meaning, "glossary.html#term-" + slugify(t.term), t.full + " " + t.meaning));
  (d.stages || []).forEach((s) => add("阶段", s.id + " · " + s.title, s.status + " · " + s.goal, "roadmap.html#detail-" + s.id.replaceAll(" ", "-"), [s.why, ...(s.work || []), ...(s.modules || [])].join(" ")));
  const arch = d.architecture_diagram || {};
  const modules = [...(arch.layers || []).flatMap((l) => l.modules || []), ...((arch.feedback_group && arch.feedback_group.modules) || [])];
  modules.forEach((m) => add("架构模块", (m.short || m.name) + " · " + m.id, (m.layer_group || "") + " · " + m.status + " · " + (m.maturity_label || m.maturity || ""), "architecture.html#module-" + m.id, [m.role, ...(m.code_files || []), ...(m.evidence || []), ...(m.contract_files || [])].join(" ")));
  (d.delivery && d.delivery.tasks || []).forEach((t) => add("任务", t.id + " · " + (t.title || t.name), t.status + " · " + (t.dependency ? "依赖 " + t.dependency : "无依赖"), "delivery.html", [t.detail, t.acceptance].join(" ")));
  const seen = new Set();
  return items.filter((item) => {
    const key = item.kind + "|" + item.title + "|" + item.href;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function wireMobileDisclosure() {
  const trace = document.getElementById("module-trace");
  if (trace) trace.open = window.innerWidth >= 900;
  if (window.innerWidth >= 781) return;
  const sectionByHeading = (needle) => [...document.querySelectorAll("#main h2")].find((h) => h.textContent.includes(needle))?.closest("section");
  const wrap = (target, summary) => {
    if (!target || target.closest(".mobile-evidence-disclosure")) return;
    const details = document.createElement("details");
    details.className = "mobile-evidence-disclosure";
    details.innerHTML = "<summary>" + esc(summary) + '<span class="mobile-disclosure-hint">点击展开</span></summary>';
    target.parentNode.insertBefore(details, target);
    details.appendChild(target);
  };
  wrap(document.querySelector("#traceability-matrix .ledger-wrap"), "展开能力—实现—测试—产物—验收追溯矩阵（17 行）");
  wrap(sectionByHeading("关键进展：Stage 2 任务链与关联证据")?.querySelector(".task-list"), "展开 Stage 2 任务明细");
  wrap(sectionByHeading("真实验收记录")?.querySelector(".ledger-wrap"), "展开真实验收记录");
  wrap(sectionByHeading("实验状态台账与下一 Gate")?.querySelector(".ledger-wrap"), "展开七项实验状态台账");
  wrap(sectionByHeading("Stage 2 任务与当前状态")?.querySelector(".task-list"), "展开 Stage 2 任务明细");
  wrap(sectionByHeading("五类状态必须分开理解")?.querySelector(".ledger-wrap"), "展开五类证据状态说明");
  wrap(sectionByHeading("人工验收记录")?.querySelector(".task-list"), "展开人工验收记录");
  wrap(sectionByHeading("真实运行测量")?.querySelector(".measure-table"), "展开真实运行测量");
  wrap(document.querySelector("#experiment-grid"), "展开七个实验卡片与证据");
}

function openTargetDisclosures(target) {
  let details = target?.closest("details");
  while (details) {
    details.open = true;
    details = details.parentElement?.closest("details") || null;
  }
  if (target?.matches?.("[data-goal-task]")) {
    const taskDetails = target.querySelector("details");
    if (taskDetails) taskDetails.open = true;
  }
}

function revealHashTarget({ hash = location.hash, behavior = prefersReducedMotion() ? "auto" : "smooth", block = "start", scroll = true } = {}) {
  const raw = String(hash || "").replace(/^#/, "");
  if (!raw) return null;
  let target = null;
  try {
    target = document.getElementById(decodeURIComponent(raw));
  } catch {
    target = document.getElementById(raw);
  }
  if (!target) return null;
  openTargetDisclosures(target);
  if (scroll) requestAnimationFrame(() => target.scrollIntoView({ behavior, block }));
  return target;
}

function wireHashLinks() {
  document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", () => revealHashTarget({ hash: link.getAttribute("href"), scroll: false }));
  });
}

function wireGlobalSearch(d) {
  const trigger = $("#global-search-trigger"), layer = $("#command-palette");
  if (!trigger || !layer) return;
  const dialog = $(".cmd-dialog", layer), input = $("#cmd-input", layer), resultsEl = $("#cmd-results", layer), emptyEl = $("#cmd-empty", layer), statusEl = $("#cmd-status", layer);
  const allItems = buildSearchIndex(d);
  let visible = [], active = 0, previousFocus = null;
  const kindOrder = { "页面": 0, "目标": 1, "架构模块": 2, "实验": 3, "术语": 4, "阶段": 5, "任务": 6, "目标任务": 7 };
  const score = (item, q, tokens) => {
    if (!q) return 100 - (kindOrder[item.kind] || 9);
    if (!tokens.every((t) => item.hay.includes(t))) return -1;
    const title = item.title.toLowerCase();
    let value = tokens.every((t) => title.includes(t)) ? 80 : 30;
    if (title.startsWith(q)) value += 30;
    if (item.kind.toLowerCase().includes(q)) value += 8;
    return value - (kindOrder[item.kind] || 9);
  };
  function setActive(next) {
    if (!visible.length) { active = 0; input.removeAttribute("aria-activedescendant"); return; }
    active = (next + visible.length) % visible.length;
    resultsEl.querySelectorAll(".cmd-result").forEach((el, i) => {
      const on = i === active;
      el.classList.toggle("is-active", on);
      el.setAttribute("aria-selected", String(on));
      if (on) { input.setAttribute("aria-activedescendant", el.id); el.scrollIntoView({ block: "nearest" }); }
    });
  }
  function render() {
    const q = input.value.trim().toLowerCase(), tokens = q.split(/\s+/).filter(Boolean);
    const ranked = allItems.map((item) => ({ item, score: score(item, q, tokens) })).filter((x) => x.score >= 0).sort((a, b) => b.score - a.score || a.item.title.localeCompare(b.item.title, "zh-CN"));
    visible = ranked.slice(0, q ? 14 : 10).map((x) => x.item);
    active = 0;
    resultsEl.innerHTML = visible.map((item, i) => '<button type="button" class="cmd-result' + (i === 0 ? " is-active" : "") + '" id="cmd-option-' + i + '" role="option" aria-selected="' + (i === 0 ? "true" : "false") + '" data-index="' + i + '"><span class="cmd-kind">' + esc(item.kind) + '</span><span class="cmd-result-copy"><b>' + esc(item.title) + '</b><small>' + esc(item.subtitle) + '</small></span><span class="cmd-enter" aria-hidden="true">↵</span></button>').join("");
    emptyEl.hidden = visible.length > 0;
    statusEl.textContent = visible.length ? visible.length + " 条结果" : "0 条结果";
    if (visible.length) input.setAttribute("aria-activedescendant", "cmd-option-0"); else input.removeAttribute("aria-activedescendant");
  }
  function open() {
    previousFocus = document.activeElement;
    layer.hidden = false;
    document.body.classList.add("palette-open");
    input.value = "";
    render();
    requestAnimationFrame(() => input.focus());
  }
  function close(restore = true) {
    layer.hidden = true;
    document.body.classList.remove("palette-open");
    if (restore && previousFocus && typeof previousFocus.focus === "function") previousFocus.focus();
  }
  function activate(item) {
    if (!item) return;
    const target = new URL(item.href, location.href);
    if (target.pathname === location.pathname && target.hash) {
      close(false);
      history.replaceState(null, "", target.hash);
      const el = document.getElementById(target.hash.slice(1));
      if (el) {
        revealHashTarget({ hash: target.hash, behavior: prefersReducedMotion() ? "auto" : "smooth", block: "center" });
        if (el.dataset && el.dataset.moduleId) {
          el.classList.add("is-command-target");
          window.setTimeout(() => el.classList.remove("is-command-target"), 2200);
          window.KynorbitSpatial?.selectArchitectureModule?.(el.dataset.moduleId);
        }
      }
      return;
    }
    location.href = item.href;
  }
  trigger.addEventListener("click", open);
  layer.addEventListener("click", (event) => {
    if (event.target.closest("[data-cmd-close]")) { close(); return; }
    const result = event.target.closest(".cmd-result");
    if (result) activate(visible[Number(result.dataset.index)]);
  });
  input.addEventListener("input", render);
  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown") { event.preventDefault(); setActive(active + 1); }
    else if (event.key === "ArrowUp") { event.preventDefault(); setActive(active - 1); }
    else if (event.key === "Enter") { event.preventDefault(); activate(visible[active]); }
    else if (event.key === "Escape") { event.preventDefault(); close(); }
  });
  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") { event.preventDefault(); layer.hidden ? open() : close(); }
    else if (!layer.hidden && event.key === "Escape") { event.preventDefault(); close(); }
    else if (!layer.hidden && event.key === "Tab") {
      const focusable = [...dialog.querySelectorAll('button:not([disabled]),input:not([disabled])')];
      if (!focusable.length) return;
      const first = focusable[0], last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });
  window.KynorbitSearch = { open, close, activateHash: (hash) => activate({ href: hash }) };
}

function wire(d) {
  ensureGuideAnchors();
  wireMobileDisclosure();
  wireHashLinks();
  wireGlobalSearch(d);
  revealHashTarget({ behavior: "auto" });
  window.addEventListener("hashchange", () => revealHashTarget());
  const toggle = $("#nav-toggle"), nav = $("#site-nav");
  toggle?.addEventListener("click", () => { const open = nav.classList.toggle("open"); toggle.setAttribute("aria-expanded", String(open)); });
  const progress = $("#header-progress");
  if (progress) {
    const update = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      progress.style.transform = "scaleX(" + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ")";
    };
    window.addEventListener("scroll", update, { passive: true });
    update();
  }
  const search = $("#experiment-search"), cap = $("#experiment-capability"), prio = $("#experiment-priority"), state = $("#experiment-status");
  const apply = () => {
    const q = (search?.value || "").trim().toLowerCase(), c = cap?.value || "", pr = prio?.value || "", s = state?.value || "";
    let count = 0;
    const total = document.querySelectorAll(".experiment-card").length;
    document.querySelectorAll(".experiment-card").forEach((el) => {
      const ok = (!q || el.dataset.search.includes(q)) && (!c || el.dataset.caps.split(",").includes(c)) && (!pr || el.dataset.priority === pr) && (!s || el.dataset.status === s);
      el.hidden = !ok; if (ok) count += 1;
    });
    const empty = $("#experiment-empty"); if (empty) empty.hidden = count > 0;
    const countEl = $("#experiment-result-count"); if (countEl) countEl.textContent = "显示 " + count + " / " + total + " 项";
  };
  search?.addEventListener("input", apply); cap?.addEventListener("change", apply); prio?.addEventListener("change", apply); state?.addEventListener("change", apply);
  $("#experiment-filter-reset")?.addEventListener("click", () => {
    if (search) search.value = "";
    if (cap) cap.value = "";
    if (prio) prio.value = "";
    if (state) state.value = "";
    apply();
    search?.focus();
  });
  const gs = $("#glossary-search");
  gs?.addEventListener("input", () => {
    const q = gs.value.trim().toLowerCase(); let count = 0;
    const total = document.querySelectorAll(".glossary-item").length;
    document.querySelectorAll(".glossary-item").forEach((el) => { const ok = !q || el.dataset.search.includes(q); el.hidden = !ok; if (ok) count += 1; });
    const empty = $("#glossary-empty"); if (empty) empty.hidden = count > 0;
    const countEl = $("#glossary-result-count"); if (countEl) countEl.textContent = "显示 " + count + " / " + total + " 条";
  });

  const specRoot = $("[data-specimen-root]");
  if (specRoot) {
    specRoot.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-specimen-view]");
      if (!btn) return;
      const img = $("[data-specimen-img]", specRoot), cap = $("[data-specimen-cap]", specRoot), meta = $("[data-specimen-meta]", specRoot), srcLink = $("[data-specimen-source]", specRoot);
      if (img) { img.src = btn.dataset.src; img.alt = btn.dataset.cap; }
      if (cap) cap.textContent = "*F1 仅适用于融合点云。" + btn.dataset.cap;
      if (meta) meta.textContent = "机位：" + (btn.dataset.camera || "") + " · 图层 " + (btn.dataset.layers || "");
      if (srcLink && btn.dataset.source) { srcLink.href = "https://github.com/Vin535LFJ/Kynorbit/blob/master/" + btn.dataset.source; srcLink.textContent = btn.dataset.source; }
      specRoot.querySelectorAll("[data-specimen-view]").forEach((b) => b.classList.toggle("is-active", b === btn));
      specRoot.dataset.specimen = btn.dataset.specimenView;
    });
  }

  const bp = window.KynorbitSpatial;
  if (bp) {
    const loopEl = $("#work-loop-diagram");
    if (loopEl && d.work_loop) bp.mountLoop(loopEl, d.work_loop);
    const arch = $("#architecture-diagram");
    let archCtrl = null;
    if (arch && d.architecture_diagram) {
      archCtrl = bp.mountArchitecture(arch, Object.assign({}, d.architecture_diagram, { human_acceptance: (d.delivery && d.delivery.human_acceptance) || [] }));
      const traceSearch = $("#module-trace-search"), traceLayer = $("#module-trace-layer"), traceMaturity = $("#module-trace-maturity");
      const traceRows = [...document.querySelectorAll("#module-trace tbody tr[data-module-id]")];
      const applyTraceFilter = () => {
        const q = (traceSearch?.value || "").trim().toLowerCase(), tokens = q.split(/\s+/).filter(Boolean), layer = traceLayer?.value || "", maturity = traceMaturity?.value || "";
        let count = 0;
        traceRows.forEach((row) => {
          const ok = (!tokens.length || tokens.every((t) => row.dataset.search.includes(t))) && (!layer || row.dataset.layer === layer) && (!maturity || row.dataset.maturity === maturity);
          row.hidden = !ok;
          if (ok) count += 1;
        });
        const countEl = $("#module-trace-count"); if (countEl) countEl.textContent = "显示 " + count + " / " + traceRows.length + " 个模块";
        const empty = $("#module-trace-empty"); if (empty) empty.hidden = count > 0;
      };
      traceSearch?.addEventListener("input", applyTraceFilter);
      traceLayer?.addEventListener("change", applyTraceFilter);
      traceMaturity?.addEventListener("change", applyTraceFilter);
      $("#module-trace-reset")?.addEventListener("click", () => {
        if (traceSearch) traceSearch.value = "";
        if (traceLayer) traceLayer.value = "";
        if (traceMaturity) traceMaturity.value = "";
        applyTraceFilter();
        traceSearch?.focus();
      });
      applyTraceFilter();
      const table = $("#module-trace");
      table?.addEventListener("click", (event) => {
        const btn = event.target.closest("[data-arch-select]");
        if (!btn || !archCtrl) return;
        const id = btn.dataset.archSelect;
        if (archCtrl.selectNode(id)) {
          const diagram = $(".sp-diagram[data-sp-diagram=\"architecture\"]");
          diagram?.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
          const row = document.getElementById("module-" + id);
          row?.classList.add("is-command-target");
          window.setTimeout(() => row?.classList.remove("is-command-target"), 2200);
        }
      });
      const moduleHash = location.hash.match(/^#module-(.+)$/);
      if (moduleHash) {
        const id = decodeURIComponent(moduleHash[1]);
        if (table && !table.open) table.open = true;
        const targetRow = document.getElementById("module-" + id);
        archCtrl.selectNode(id);
        targetRow?.classList.add("is-command-target");
        if (targetRow && window.innerWidth < 900) targetRow.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "center" });
      }
    }
    const flow = $("#delivery-flow");
    if (flow && d.delivery.flow) bp.mountPipeline(flow, d.delivery.flow);
  }
  const pr = window.KynorbitPrinciples;
  if (pr && d.principles) {
    const ctxExtra = { human_acceptance: (d.delivery && d.delivery.human_acceptance) || [], delivery: d.delivery || {} };
    const seq = $("#sequence-diagram");
    if (seq) pr.mountSequence(seq, Object.assign({}, d.principles.sequence, ctxExtra));
    const sm = $("#state-machine-diagram");
    if (sm) pr.mountStateMachine(sm, Object.assign({}, d.principles.state_machine, ctxExtra));
    const geo = $("#geometry-compare");
    if (geo) pr.mountGeometryCompare(geo, Object.assign({}, d.principles.geometry_compare, ctxExtra));
    const rep = $("#representation-flow");
    if (rep && d.experiment_principle) pr.mountRepresentationFlow(rep, d.experiment_principle);
    const sb = $("#spatial-bounds");
    if (sb) pr.mountSpatialBounds(sb, d.principles.spatial_frame);
    const rm = $("#roadmap-flow");
    if (rm) pr.mountRoadmapFlow(rm, Object.assign({ stages: d.stages }, ctxExtra));
  }
}

async function load(url, optional = false) {
  try { const r = await fetch(url, { cache: "no-store" }); if (!r.ok) throw Error("HTTP " + r.status); return await r.json(); }
  catch (e) { if (optional) return null; throw e; }
}

async function main() {
  const root = $("#portal-root"), pageName = document.body.dataset.page || "home";
  try {
    const results = await Promise.all([load(DATA_URL), load("./data/site-build.json", true)]);
    root.innerHTML = page(results[0], pageName, results[1]);
    wire(results[0]);
  } catch (e) {
    root.innerHTML = '<div class="error-box"><h1>项目资料暂时无法载入</h1><p>门户所需的本地状态数据读取失败：' + esc(e.message) + '</p><p>请查看 <a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/09-dashboard/PROJECT-OVERVIEW.md">仓库状态摘要</a> 或 <a href="https://github.com/Vin535LFJ/Kynorbit/blob/master/START_HERE.md">Start Here</a>。</p></div>';
  }
}
document.addEventListener("DOMContentLoaded", main);
