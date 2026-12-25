/* Kynorbit Portal V3 — page renderers (data from generated command-center.json) */
const DATA_URL = "./data/command-center.json";
const NAV = [
  ["home", "项目介绍", "index.html"], ["strategy", "目标与战略", "strategy.html"],
  ["roadmap", "总体路线", "roadmap.html"], ["architecture", "技术架构", "architecture.html"],
  ["experiments", "实验地图", "experiments.html"], ["projects", "项目组合", "projects.html"],
  ["delivery", "当前交付", "delivery.html"], ["glossary", "术语与 FAQ", "glossary.html"],
];
const $ = (selector, root = document) => root.querySelector(selector);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const p = (text, cls = "") => '<p class="' + cls + '">' + esc(text) + "</p>";
const ul = (items, cls = "list-tight") => '<ul class="' + cls + '">' + (items || []).map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>";
const badge = (status, label) => {
  let s = String(status || "UNKNOWN").toUpperCase();
  const tone = ["DONE", "ACCEPTED", "ACTIVE"].includes(s) ? "done"
    : ["IN_PROGRESS", "BASELINE_ONLY"].includes(s) ? "active"
    : ["WAITING_USER", "PARTIAL", "READY"].includes(s) ? "wait"
    : ["REJECTED", "BLOCKED", "BLOCKED_LICENSE"].includes(s) ? "blocked" : "planned";
  const zh = { PARTIAL: "部分通过 / 带保留", REJECTED: "未通过，需要返工", ACCEPTED: "已接受", HARD_REQUIREMENT: "硬性要求", BLOCKED_LICENSE: "许可审查阻塞", PENDING: "待定", NOT_RUN: "尚未运行", FROZEN: "已冻结", PASS: "已通过", ACTIVE: "活动中", READY: "可开始" };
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

function homeSpecimen(d) {
  const views = [
    { id: "both", label: "点云 + GLB 同框", src: "./assets/evidence/both-overlay.png", cap: "真实 Viewer 同屏叠加：fused point cloud（3,368,012 点）与派生 GLB 预览；原始 Poisson PLY 不由 Viewer v1 直接渲染。" },
    { id: "pc", label: "融合点云", src: "./assets/evidence/fused-pointcloud.png", cap: "Independent SfM-Dense 2400px 融合点云（3,368,012 点）；官方 F1@5cm = 0.824972 仅适用于该表示。" },
    { id: "glb", label: "派生 GLB 预览", src: "./assets/evidence/glb-preview.png", cap: "由 Poisson Mesh 派生的轻量 GLB 预览（43,873 顶点 / 79,999 三角形）；非水密拓扑与表面质量仍需人工审查。" },
    { id: "viewer", label: "Viewer 全界面", src: "./assets/vertical-slice-delivery-area.png", cap: "VS2-03 真实包浏览器运行截图：Runtime Scene 面板、图层控制与 Reference Grid（默认关闭）。" }
  ];
  return '<div class="sp-specimen-main" data-specimen-root="1">' +
    '<div class="sp-specimen-bar"><span>LIVE EVIDENCE / VS001</span><span class="sp-mono">ETH3D delivery_area / +Y-up / metric</span></div>' +
    '<div class="sp-specimen-viewport"><img data-specimen-img="1" src="' + views[0].src + '" alt="' + esc(views[0].cap) + '">' +
    '<div class="sp-hud-chip" aria-hidden="true"><span>3,368,012 pts</span><span>F1@5cm 0.824972*</span><span>GLB 79,999 tris</span></div></div>' +
    '<div class="sp-specimen-tabs" role="group" aria-label="标本视图切换">' + views.map((v, i) =>
      '<button type="button" class="sp-media-tab' + (i === 0 ? " is-active" : "") + '" data-specimen-view="' + v.id + '" data-src="' + esc(v.src) + '" data-cap="' + esc(v.cap) + '">' + esc(v.label) + "</button>").join("") + "</div>" +
    '<p class="sp-specimen-cap" data-specimen-cap="1">*F1 仅适用于 fused point cloud。' + esc(views[0].cap) + "</p></div>";
}

function evidenceChain(d) {
  const items = [
    { step: "输入观测 / Input Assets", src: "./assets/evidence/source-photos.jpg", title: "44 张 DSLR 原始照片", text: "ETH3D delivery_area 实拍图像；44/44 完成相机注册（Independent SfM）。" },
    { step: "融合点云 / Fused Cloud", src: "./assets/evidence/fused-pointcloud.png", title: "3,368,012 融合点", text: "官方 F1@5cm = 0.824972 仅针对该融合点云；点云孔洞与边界仍需人工判断。" },
    { step: "派生预览 / GLB Mesh", src: "./assets/evidence/glb-preview.png", title: "43,873 顶点 / 79,999 三角形", text: "由非水密 Poisson Mesh 派生；原始 Poisson PLY 为 4,820,312 顶点，Mesh 无官方 F1。" }
  ];
  return '<div class="sp-notes-grid">' + items.map((it) =>
    '<div class="sp-note-card"><figure class="sp-media-frame"><img src="' + it.src + '" alt="' + esc(it.title) + '" loading="lazy"></figure>' +
    '<p style="margin-top:10px;font-family:var(--sp-font-mono);font-size:12px;color:var(--sp-ice)">' + esc(it.step) + "</p>" +
    "<h3>" + esc(it.title) + "</h3><p>" + esc(it.text) + "</p></div>").join("") + "</div>" +
    '<div class="sp-notes-grid" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);margin-top:20px">' +
      '<dl class="sp-kv-list">' +
        '<div><dt>图像与注册</dt><dd>44 张 DSLR，44/44 注册</dd></div>' +
        '<div><dt>对齐残差</dt><dd>median 3.522 mm / mean 3.877 mm / max 8.999 mm</dd></div>' +
        '<div><dt>Mesh 拓扑</dt><dd>非水密；87 边界环；无官方 F1</dd></div>' +
        '<div><dt>自动证据 vs 人工验收</dt><dd>R-001 PARTIAL / VS2-04 WAITING_USER</dd></div>' +
      "</dl>" +
      '<div class="callout warning" style="margin:0"><strong>这件标本证明了什么，又没证明什么</strong><p>Kynorbit 已把 ETH3D delivery_area 从原始图像重建并打包为带哈希、坐标与许可信息的 Scene Package，在真实 WebGL2 Viewer 中加载。截图与自动指标是技术证据，不代替项目负责人视觉验收；Stage 2 Gate 仍为 NOT_PASSED。ETH3D 仅限非商业研究用途（CC BY-NC-SA 4.0）。</p></div>' +
    "</div>";
}

function experimentLedger(d) {
  return '<div class="ledger-wrap"><table class="ledger-table" aria-label="七个专业实验状态台账"><colgroup><col style="width:10%"><col style="width:32%"><col style="width:29%"><col style="width:29%"></colgroup>' +
    "<thead><tr><th>编号</th><th>实验与问题</th><th>当前真实状态</th><th>下一步 Gate</th></tr></thead><tbody>" +
    d.experiments.map((e) => "<tr><td data-label=\"编号\"><code>" + esc(e.id) + "</code></td>" +
      '<td data-label="实验"><strong>' + esc(e.display_title || e.name) + "</strong><br><span>" + esc(e.plain_explanation) + "</span></td>" +
      '<td data-label="状态">' + badge(e.display_status, e.status_label) + "<br><small>" + esc(e.status_explanation || "") + "</small></td>" +
      '<td data-label="下一 Gate">' + esc(e.next_gate || "以实验 README 为准") + '<br><a href="experiments.html">在实验地图中查看</a></td></tr>').join("") +
    "</tbody></table></div>";
}

function home(d) {
  const x = d.portal;
  const loop = d.work_loop || { nodes: [] };
  return '<section class="sp-masthead sp-hero"><div class="container">' +
    '<div class="sp-hero-grid"><div>' +
      '<h1>三维世界的<br>创造、重建与审查</h1>' +
      '<p class="sp-hero-sub">' + esc(x.plain_explanation) + "</p>" +
      '<div class="sp-phase-rail" aria-label="平台四大能力主线"><span>Create</span><i>→</i><span>Reconstruct</span><i>→</i><span>Organize</span><i>→</i><span>Experience</span></div>' +
      '<div class="sp-hero-actions"><a class="btn primary" href="delivery.html">' + icon("flow") + ' 进入 VS001 交付流水线</a><a class="btn" href="architecture.html">' + icon("layers") + ' 六层技术架构</a><a class="btn ghost" href="strategy.html">目标与战略</a></div>' +
    "</div>" + homeSpecimen(d) + "</div>" +
    spTitleblock([["当前阶段", "Stage 2 / IN_PROGRESS"], ["Stage 2 Gate", d.delivery.stage2_gate, d.delivery.stage2_gate !== "PASSED"], ["人工审查", "VS2-04 WAITING_USER / R-001 PARTIAL", true], ["当前切片", "VS001 / ETH3D delivery_area"], ["数据许可", "CC BY-NC-SA 4.0（仅非商业研究）"]]) +
  "</div></section>" +

    '<section class="section sp-section-tight"><div class="container"><div id="work-loop-diagram"></div></div></section>' +

    '<section class="section"><div class="container">' + head("真实三维成果：从照片到可运行场景", "全部画面来自仓库中的真实输入与真实运行产物；F1 指标只归属于 fused point cloud，Mesh 与人工验收单独陈述。") + evidenceChain(d) + "</div></section>" +

    '<section class="section"><div class="container">' + head("输入、处理与输出", "平台面向多种输入和多种原生三维表示，不承诺所有输入都能得到同一种输出。") +
    '<div class="sp-io-strip"><div><h3>输入：观测与约束</h3>' + ul(x.inputs) + '</div><div><h3>处理：专业工具与场景组织</h3>' + ul(["目标理解与约束拆解", "权利 / 数据预检和路线选择", "重建或创造算法执行", "资产、坐标、来源与质量登记", "Runtime 加载、评价、反馈和修复"]) + '</div><div><h3>输出：可验证的数字世界</h3>' + ul(x.outputs) + "</div></div>" + "</div></section>" +

    '<section class="section"><div class="container"><div id="home-stages-diagram"></div>' +
    '<div class="sp-cap-inline" aria-label="长期能力域 A–E">' + d.capabilities.map((c) => '<span class="sp-cap-chip"><b>' + esc(c.id) + '</b> ' + esc(capName(c.id)) + "：" + esc(c.title) + "</span>").join("") + "</div></div></section>" +

    '<section class="section"><div class="container">' + head("实验状态台账（实时绑定注册表）", "七个专业实验的真实状态、限制与下一 Gate；历史基线不等于实验通过，R-001 人工验收仍为 PARTIAL。") + experimentLedger(d) + "</div></section>" +

    '<section class="section"><div class="container">' + head("当前交付与下一步目标", "唯一正在推进的产品交付主线是 Stage 2 / VS001；所有下一步都必须回到真实证据与负责人决策。") +
    '<div class="sp-next-grid"><div class="sp-next-col"><h3>当前交付：' + esc(d.delivery.name) + "</h3><p>" + esc(d.delivery.user_task) + "</p>" +
    '<div class="task-list">' + (d.delivery.tasks || []).map((t) => '<div class="task-row status-' + esc(t.status) + '"><span class="task-id">' + esc(t.id) + '</span><div><b>' + esc(t.title || t.name) + "</b></div>" + badge(t.status, t.status === "DONE" ? "已完成" : t.status === "WAITING_USER" ? "等待负责人" : null) + "</div>").join("") + "</div>" +
    '<p style="margin-top:14px"><a class="btn primary" href="delivery.html">打开可播放交付流水线</a></p></div>' +
    '<div class="sp-next-col"><h3>下一 Gate：必须完成的条件</h3>' + ul(d.delivery.next_gate || []) +
    '<div class="callout warning" style="margin-top:14px"><strong>不误读状态</strong><p>VS2-01 / VS2-02 / VS2-03 已完成，只代表场景包构建、Runtime Scene 接入与真实包浏览器自动运行完成；Stage 2 Gate 仍为 NOT_PASSED，直到负责人完成 VS2-04 独立视觉验收。</p></div>' +
    '<h3 style="margin-top:18px">继续阅读</h3><div class="pill-row"><a class="btn ghost" href="strategy.html">目标与战略</a><a class="btn ghost" href="roadmap.html">总体路线</a><a class="btn ghost" href="glossary.html">术语与 FAQ</a></div></div></div>' +
    '<p class="small muted" style="margin-top:18px">' + esc(x.work_style) + "</p></div></section>";
}

function strategy(d) {
  const x = d.portal;
  return hero("PROGRAM STRATEGY", "目标、使命与长期方向", "Kynorbit 的长期目标是建立一套 AI 原生、工具可替换、原生表示优先、可审查并能持续迭代的三维世界创造与重建研发体系。") +
    '<section class="section"><div class="container"><div class="two-col">' + panel("MISSION / 使命", "<h3>" + esc(x.mission) + "</h3>") + panel("LONG-TERM GOAL / 终局目标", "<h3>" + esc(x.long_term_goal) + "</h3>") + "</div>" + head("用户价值", "平台的价值不是替代一个专业工具，而是让不同来源的三维能力形成可交付的工作流。") +
    '<div class="panel-grid">' + [["统一组织", "把不同来源的资产组织到同一个有身份、有层级、有坐标的场景。"], ["原生表示", "Mesh、点云、Gaussian、NeRF、Rig 等表示可以共存，不强制转换。"], ["有来源和权利", "输入、工具、版本、许可、输出和转换链路都能追溯。"], ["可编辑与可交互", "只对实际支持的对象与表示开放编辑能力，不夸大 Renderer 能力。"], ["可验证", "几何、外观、时序、性能、复现和人工验收分开管理。"], ["可迭代交付", "失败会形成证据与任务，再通过修复和复跑闭环。"]].map((v) => panel(v[0], "<p>" + v[1] + "</p>")).join("") + "</div></div></section>" +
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
  return hero("DELIVERY ROADMAP", "总体路线与阶段", "长期能力版图告诉我们 Kynorbit 最终要具备什么；Stage 0–4 说明项目按什么顺序交付。每个阶段都必须有真实场景、技术能力、模块和出口 Gate。") +
    '<section class="section"><div class="container"><div class="callout"><strong>先区分三套概念</strong><p>A–E 是长期能力域；Stage 0–4 是当前交付路线；P0–P5 是项目成熟度、G0–G6 是专项技术 Gate、R/G/C/H/D 是实验编号。它们描述不同维度，不能直接互换。</p></div>' +
    '<div id="roadmap-diagram" style="margin-top:20px"></div></div></section>' +
    '<section class="section"><div class="container">' + head("阶段完整文字详情（与交互时间轴同步）", "点击展开每个阶段的依赖、输入、模块、测试、证据、许可、风险、Gate 与不做事项；Stage 3/4 为规划方向，不代表已获准开工。", "STAGE DETAILS") +
    '<div style="display:grid;gap:10px">' + d.stages.map(stageFullDetails).join("") + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("阶段执行原则", "Gate 是出口条件，不是进度条装饰。") + '<div class="panel pad">' + bullets(["先确定用户结果、真实场景和许可，再决定模块边界与接口。", "尽早把 Builder、Runner、Scene Package、Viewer 和真实数据接通，不等待所有模块完成。", "单元测试、CI、合成 E2E、真实数据运行、质量指标和人工验收分别记录。", "新的通用模块必须有真实复用证据；只有一个场景使用时优先保持最小实现。", "后续 Stage 3/4 在 Stage 2 完成后再按证据细化，不自动开启 GPU 任务或新增实验。"]) + "</div>" + links([{ label: "权威交付路线图", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/DELIVERY-ROADMAP-v1.0.md" }, { label: "活动 Backlog", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/ACTIVE-BACKLOG.md" }, { label: "路线变更记录", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/PLAN-CHANGELOG.md" }]) + "</div></section>";
}

function architecture(d) {
  const ad = d.architecture_diagram || { edges: [] };
  return spMasthead("六层技术架构与模块依赖",
    "六层是逻辑职责边界，不代表六个独立服务或仓库。下图采用 Layered Topology Map：六层按逻辑顺序横向排布，模块信息优先，跨层主数据流、L5 至 L1 反馈闭环与 L0 至 L5 约束用不同线型区分；点击模块查看详情，点击层标签折叠其余层。",
    [["图形方式", "Layered Topology Map（六层水平拓扑）"], ["架构层数", "L0 至 L5（6 层逻辑边界）"], ["模块数量", "25 个绑定状态的模块"], ["模块状态", "含 PARTIAL / REJECTED / PLANNED / BLOCKED_LICENSE"], ["组织形态", "模块化单体优先；真实复用后再拆分"]],
    '<a class="btn primary" href="delivery.html">在 VS001 中看架构落地</a><a class="btn ghost" href="strategy.html">为什么这样划分</a>') +

    '<section class="section sp-section-tight"><div class="container"><div id="architecture-diagram"></div></div></section>' +

    '<section class="section"><div class="container">' + head("跨层接口与数据流契约", "边标签来自权威架构配置：主干自 L0 流向 L5，L5 → L1 修复重跑反馈和 L0 → L5 验收目标约束同时存在。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="跨层数据流接口"><colgroup><col style="width:18%"><col style="width:44%"><col style="width:38%"></colgroup><thead><tr><th>接口</th><th>数据载荷</th><th>性质</th></tr></thead><tbody>' +
    ad.edges.map((e) => '<tr><td data-label="接口"><code>' + esc(e.from + " → " + e.to) + "</code></td><td data-label=\"载荷\"><strong>" + esc(e.label) + "</strong></td><td data-label=\"性质\">" + esc(e.feedback ? "闭环反馈：失败与评价结果返回编排层重跑" : e.dashed ? "约束传递：验收目标约束最终审查" : "主干数据流") + "</td></tr>").join("") +
    "</tbody></table></div></div></section>" +

    '<section class="section"><div class="container">' + head("重要数据对象与契约边界", "它们不是重复文档，而是不同生命周期和职责的契约。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="重要数据对象契约"><colgroup><col style="width:26%"><col style="width:74%"></colgroup><thead><tr><th>数据对象</th><th>职责边界</th></tr></thead><tbody>' +
    [["Dataset / Split", "说明输入数据的身份、版本、合法用途和 Train/Dev/Validation/Held-out 划分。"], ["RunSpec / Run Manifest", "描述要执行什么，以及真实执行的命令、环境、参数、日志和产物。"], ["Asset Manifest", "记录单个原生资产的格式、坐标、单位、哈希、来源和权利。"], ["Scene Manifest", "静态描述场景身份、坐标约定、相机、资产引用和质量报告。"], ["Runtime Scene", "描述对象实例、父子关系、TRS 变换与可见性，不承载临时模拟状态。"], ["Quality / Human Acceptance", "质量报告绑定特定表示；人工验收由负责人独立记录。"]].map((r) => '<tr><td data-label="对象"><strong>' + esc(r[0]) + "</strong></td><td data-label=\"职责\">" + esc(r[1]) + "</td></tr>").join("") +
    "</tbody></table></div>" +
    '<div class="two-col" style="margin-top:18px">' + panel("Kynorbit 逐步积累的职责", bullets(["Task / Pipeline Runner 与执行证据", "Scene、Asset、Object、Runtime 契约", "Provenance / License / Quality / Version 治理", "Model / Tool / Renderer Adapters", "Viewer、场景浏览与验收工作流"])) + panel("外部专业工具与基础设施（复用而非冒称自研）", bullets(["COLMAP：传统 SfM / MVS 基线", "Blender + bpy：程序化建模与场景组装", "Three.js：浏览器 Viewer 与 Runtime", "Nerfstudio / gsplat：Gaussian 训练与渲染", "VGGT 等模型：学习型多视角几何研究", "Pose / SMPL / Rig 工具：人体动作恢复"])) + "</div>" +
    '<div class="callout warning" style="margin-top:14px"><strong>技术边界</strong><p>Adapter 必须显式处理坐标、单位、相机约定、许可和输出能力。一个格式能被解析，不代表它具备对象编辑、精确测量或实时交互能力。</p></div>' +
    links([{ label: "系统上下文与数据流", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/KYNORBIT-SYSTEM-CONTEXT.md" }, { label: "权威技术基线", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/00-program/REFERENCE-BASELINE-v1.2.md" }, { label: "参考架构", url: "https://github.com/Vin535LFJ/Kynorbit/blob/master/02-architecture/REFERENCE-ARCHITECTURE.md" }]) + "</div></section>";
}

function expCard(e) {
  const cap = e.capability_domains || [], datasets = e.datasets || [], human = e.human_acceptance || [];
  const dataHtml = datasets.length ? datasets.map((ds) => '<div style="margin:6px 0"><b class="small">' + esc(ds.id) + " · " + esc(ds.name) + "</b>" + p("许可：" + (ds.license || "未记录") + "；权利状态：" + (ds.license_status_label || ds.license_status || "UNKNOWN") + "；获取：" + (ds.download_status_label || ds.download_status || "UNKNOWN"), "small muted") + p(ds.intended_use || "", "small muted") + link(ds.official_url, "数据官方页面") + "</div>").join("") : p("当前没有注册外部数据集；按实验 README 的资产来源和许可规则管理。", "small muted");
  const humanHtml = human.length ? '<div class="exp-section"><h4>关联人工决定</h4>' + human.map((h) => p(h.id + "：" + h.status + " · " + h.scope, "small muted")).join("") + "</div>" : "";
  const metricHtml = e.metrics && e.metrics.length ? '<div class="metric-row">' + e.metrics.map((m) => '<div class="metric-chip"><b>' + esc(m.value) + "</b><span>" + esc(m.label) + "</span></div>").join("") + "</div>" : "";
  const ownership = p("协调项目：" + (e.coordinating_project || "—") + " · 目标项目：" + (e.target_project || "—") + (e.target_project_is_provisional ? "（暂定，最终归属待 P3 确认）" : ""), "small muted");
  return '<article class="panel experiment-card" data-exp-id="' + esc(e.id) + '" data-priority="' + esc(e.priority || "") + '" data-caps="' + esc(cap.join(",")) + '" data-status="' + esc(e.display_status) + '" data-search="' + esc([e.id, e.name, e.display_title, e.plain_explanation, e.research_question, ...(e.approach || [])].join(" ").toLowerCase()) + '">' +
    '<div class="topline"><span class="exp-id">' + esc(e.id) + " · " + esc(e.domain || "research") + "</span>" + badge(e.display_status, e.status_label) + "</div>" +
    "<h3>" + esc(e.display_title || e.name) + "</h3>" + p(e.status_explanation, "small muted") + '<p class="question">' + esc(e.plain_explanation) + "</p>" +
    '<div class="exp-section"><h4>研究问题</h4>' + p(e.research_question, "body-copy") + "</div>" +
    '<div class="pill-row">' + cap.map((c) => '<span class="pill">' + esc(c) + " · " + capName(c) + "</span>").join("") + '<span class="pill">优先级 ' + esc(e.priority || "未记录") + "</span></div>" +
    '<div class="exp-section"><h4>技术路线</h4>' + bullets(e.approach) + "</div>" +
    '<div class="exp-section"><h4>已有结果与证据</h4>' + bullets(e.results) + "</div>" + metricHtml +
    '<div class="exp-section"><h4>限制与风险</h4>' + bullets(e.limitations) + "</div>" +
    '<div class="exp-section"><h4>下一 Gate</h4>' + p(e.next_gate_explanation || e.next_gate || "以实验 README 为准。", "body-copy") + "</div>" +
    '<div class="exp-section"><h4>数据与许可</h4>' + dataHtml + "</div>" + humanHtml +
    '<div class="exp-section"><h4>项目归属</h4>' + ownership + "</div>" + links(e.links) + "</article>";
}

function experiments(d) {
  const caps = [...new Set(d.experiments.flatMap((e) => e.capability_domains || []))].sort();
  const states = [...new Set(d.experiments.map((e) => e.display_status))].sort();
  const priorities = [...new Set(d.experiments.map((e) => e.priority).filter(Boolean))].sort();
  return hero("RESEARCH & EXPERIMENTS", "实验地图", "每个实验都回答一个可验证的专业问题。实验状态来自实验注册表和人工验收记录；历史基线完成，不等于整个实验已完成或技术已被采用。") +
    '<section class="section"><div class="container"><div id="experiment-principle"></div></div></section>' +
    '<section class="section"><div class="container"><div class="callout"><strong>如何阅读实验状态</strong><p>PLANNED 表示有设计但尚未完整执行；BASELINE_ONLY 表示已有历史基线但完整验证未完成；IN_PROGRESS 表示仍有明确工作；BLOCKED_LICENSE 表示数据集/标注许可审查阻塞（H-001、D-001 目前处于此状态）；PARTIAL 表示带保留的人工结论；REJECTED 表示未通过 rubric，需要返工。每个状态标签同时显示中文说明与机器状态。</p></div>' + head("七个专业实验", "用搜索与筛选器按能力域、状态或优先级查看。每项都展示问题、方法、数据、结果、限制、下一 Gate 和详情链接。") +
    '<div class="experiment-toolbar"><input id="experiment-search" class="search-input" type="search" placeholder="搜索实验名称、技术或研究问题…" aria-label="搜索实验"><select id="experiment-capability" class="filter-select" aria-label="按能力域筛选"><option value="">全部能力域</option>' + caps.map((c) => '<option value="' + c + '">' + c + " · " + capName(c) + "</option>").join("") + '</select><select id="experiment-priority" class="filter-select" aria-label="按优先级筛选"><option value="">全部优先级</option>' + priorities.map((v) => '<option value="' + esc(v) + '">' + esc(v) + "</option>").join("") + '</select><select id="experiment-status" class="filter-select" aria-label="按状态筛选"><option value="">全部状态</option>' + states.map((s) => '<option value="' + s + '">' + esc(s) + "</option>").join("") + '</select></div><div class="experiment-grid" id="experiment-grid">' + d.experiments.map(expCard).join("") + '</div><p id="experiment-empty" class="muted small" hidden>没有找到符合条件的实验，请清除筛选条件。</p></div></section>';
}

function projects(d) {
  const x = d.projects;
  return hero("PROJECT PORTFOLIO", "项目组合与职责", "Kynorbit 采用总控仓库与专业方向协同。项目注册表中的 PLANNED/DEFERRED 项目不代表对应独立仓库已经建立。") +
    '<section class="section"><div class="container"><div class="panel pad" style="margin-bottom:18px"><h2 style="margin:0 0 7px">' + esc(x.program.name || "Kynorbit Program") + "</h2><p>" + esc(x.program.role || x.program_explanation.summary || "项目战略、阶段路线、项目和实验索引、权利治理与 Gate 管理。") + '</p><div class="pill-row"><span class="pill">Repository: ' + esc(x.program.repository_full_name || x.program.repository || "") + '</span><span class="pill">Default branch: ' + esc(x.program.default_branch || "master") + '</span><span class="pill">Lifecycle: ' + esc(x.program.lifecycle || "ACTIVE") + "</span></div></div>" + head("专业项目方向", "协调项目说明谁负责组织实验；目标项目是未来可能归属的方向，可能仍为暂定。") +
    '<div class="project-grid">' + x.items.map((i) => '<article class="panel project-card"><span class="project-id">' + esc(i.id) + " · " + esc(i.priority || "priority not set") + '</span><div style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-top:7px"><h3>' + esc(i.name) + "</h3>" + badge(i.lifecycle, i.status_label) + "</div><p>" + esc(i.role) + "</p>" + (i.display_note ? p(i.display_note, "small") : "") + '<div class="project-meta"><span class="pill">' + esc(i.repository_kind) + "</span>" + (i.root_path ? '<span class="pill">' + esc(i.root_path) + "</span>" : "") + "</div>" + p("依赖：" + (i.dependency_names || []).join("、") || "无", "small muted") + (i.creation_gate ? p("创建 Gate：" + i.creation_gate, "small muted") : "") + "</article>").join("") + "</div></div></section>" +
    '<section class="section"><div class="container">' + head("项目之间如何协作", "KYN-LAB 目前是实验协调与工具链目录；其他专业方向会在有真实工作量和稳定边界后再决定是否拆仓库。") +
    '<div class="proj-flow">' + [["PROGRAM", "KYN-PROGRAM", "战略、计划、注册表、阶段 Gate"], ["COORDINATION", "KYN-LAB", "Runner、实验、基准和复现"], ["CAPABILITY LINES", "RECON / MOTION / FORGE", "专业算法和资产生产方向"], ["COMMON PRODUCT", "CORE / STUDIO", "共性契约和工作台，满足 Gate 后再建设"]].map((v) => '<div class="proj-node"><small>' + v[0] + "</small><b>" + v[1] + "</b><span>" + v[2] + "</span></div>").join("") + "</div></div></section>";
}

function delivery(d) {
  const x = d.delivery;
  return spMasthead("当前交付：VS001 真实室内场景审查",
    x.user_task + " " + x.input,
    [["交付切片", x.slice_id || "VS001"], ["Stage 2 Gate", x.stage2_gate, true], ["VS2-04 人工审查", "WAITING_USER", true], ["R-001 视觉验收", "PARTIAL（融合点云 F1 不适用于 Mesh）", true], ["许可范围", "CC BY-NC-SA 4.0（仅非商业研究）"]],
    '<a class="btn primary" href="#delivery-flow">运行重建流水线</a><a class="btn ghost" href="' + esc(x.links.review_packet) + '" target="_blank" rel="noopener">打开多视角审查包</a>') +

    '<section class="section sp-section-tight"><div class="container"><div id="delivery-flow"></div>' +
    '<div class="callout warning" style="margin-top:14px"><strong>权利边界：' + esc(x.license) + "</strong><p>数据可访问不等于商业授权；这个切片不允许被包装成 ETH3D 商业演示或客户交付。</p></div></div></section>" +

    '<section class="section"><div class="container">' + head("Stage 2 任务与当前状态", "区分代码任务、真实数据运行和负责人视觉验收。") +
    '<div class="task-list">' + (x.tasks || []).map((t) => '<div class="task-row status-' + esc(t.status) + '"><span class="task-id">' + esc(t.id) + "</span><div><b>" + esc(t.title || t.name) + "</b>" + p((x.task_explanations || []).find((a) => a.id === t.id)?.detail || t.acceptance || "") + '<span class="task-evidence">依赖：' + esc(t.dependency || "无") + "</span></div>" + badge(t.status, t.status === "DONE" ? "已完成" : t.status === "WAITING_USER" ? "等待负责人" : null) + "</div>").join("") + "</div>" +
    '<div class="callout warning" style="margin-top:16px"><strong>Stage 2 Gate：' + esc(x.stage2_gate_label) + "</strong><p>自动化测试、PR 合并和真实 Package 浏览器运行不能代替人工视觉验收。只有负责人独立审查后，才能记录 VS2-04 结论并判断 Stage 2 Gate 是否满足。</p></div></div></section>" +

    '<section class="section"><div class="container">' + head("五类状态必须分开理解", "自动化通过、真实运行和人工接受是不同证据，不能互相替代。") +
    '<div class="ledger-wrap"><table class="ledger-table" aria-label="五类状态区分"><colgroup><col style="width:24%"><col style="width:76%"></colgroup><thead><tr><th>证据类型</th><th>能说明什么</th></tr></thead><tbody>' +
    (x.status_distinctions || []).map((v) => '<tr><td data-label="证据类型"><strong>' + esc(v.label) + '</strong></td><td data-label="含义">' + esc(v.meaning) + "</td></tr>").join("") + "</tbody></table></div></div></section>" +

    '<section class="section"><div class="container">' + head("真实场景运行全景（技术证据，不是人工验收）", "来自 viewer/evidence/vs001-runtime-scene/review-packet/：fused 点云与派生 GLB 预览同时显示。") + evidenceFigure() +
    '<div class="sp-io-strip" style="margin-top:16px"><div><h3>点云</h3><p>孔洞、漂浮点、边界缺失、覆盖范围与噪声。官方 F1 只适用于 fused point cloud。</p></div><div><h3>GLB 预览</h3><p>表面连续性、覆盖范围、异常膨胀/裁剪，以及与点云的空间对齐。</p></div><div><h3>坐标与尺度</h3><p>源 Scene +Z-up 到 Runtime +Y-up，右手系、米制依据和 scale source。</p></div></div>' +
    links([{ label: "多视角人工审查包", url: x.links.review_packet }, { label: "VS2-03 真实运行证据", url: x.links.vs2_evidence }, { label: "Issue #27 / VS2-001", url: x.links.issue }, { label: "VS001 场景规格", url: x.links.slice }, { label: "当前 Backlog", url: x.links.backlog }]) + "</div></section>" +

    '<section class="section"><div class="container">' + head("人工验收记录（来自 HUMAN-ACCEPTANCE.json）", "以下为已记录的人工决定；VS2-04 尚未记录，等待项目负责人独立判断。") +
    '<div class="task-list">' + (x.human_acceptance || []).map((h) => '<div class="task-row"><span class="task-id">' + esc(h.item_id) + "</span><div><b>" + esc(h.scope) + "</b>" + p(h.decided_at ? ("决定日期：" + h.decided_at + "；证据：" + h.evidence) : ("证据：" + h.evidence), "small muted") + "</div>" + badge(h.status) + "</div>").join("") + "</div></div></section>" +

    (x.measurements && x.measurements.length ? '<section class="section"><div class="container">' + head("真实运行测量（本机 headless，仅记录）", "来自 VS2-03 浏览器 E2E 与 PLY/GLB 几何审计的真实数值；环境为 headless Chrome + 集显，不代表交互窗口或 RTX 4060 性能。") + '<div class="measure-table">' + x.measurements.map((m) => '<div class="measure-row"><span class="measure-label">' + esc(m.label) + '</span><span class="measure-value">' + esc(m.value) + '</span><span class="measure-note">' + esc(m.note) + "</span></div>").join("") + "</div></div></section>" : "") +

    '<section class="section"><div class="container">' + head("当前已知限制", "这些限制应保持显式，不能用一个成功状态掩盖。") + '<div class="panel pad">' + bullets(x.limits) + "</div></div></section>";
}

function glossary(d) {
  return hero("GLOSSARY & FAQ", "术语与新手指南", "第一次接触三维重建和场景运行时，不需要先读完所有论文。这里解释门户中反复出现的关键术语，并回答项目边界问题。") +
    '<section class="section"><div class="container">' + head("术语表", "按关键字搜索；专业缩写第一次出现时都应该能在这里找到解释。") +
    '<input class="search-input" id="glossary-search" type="search" placeholder="搜索术语，例如 SfM、Runtime Scene、Held-out…" aria-label="搜索术语" style="width:100%;margin-bottom:13px"><div class="glossary-grid" id="glossary-grid">' + (d.glossary || []).map((t) => '<article class="glossary-item" data-search="' + esc((t.term + " " + t.full + " " + t.meaning).toLowerCase()) + '"><h3>' + esc(t.term) + "</h3><small>" + esc(t.full) + "</small><p>" + esc(t.meaning) + "</p></article>").join("") + '</div><p class="small muted" id="glossary-empty" hidden>没有找到匹配的术语。</p></div></section>' +
    '<section class="section"><div class="container">' + head("常见问题", "用这些问题理解 Kynorbit 的范围和目前的完成程度。") + '<div class="faq-list">' + (d.faqs || []).map((x) => "<details><summary>" + esc(x.q) + "</summary><p>" + esc(x.a) + "</p></details>").join("") + "</div></div></section>";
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
  return '<header class="site-header"><div class="header-progress" id="header-progress"></div><div class="header-inner"><a class="brand" href="index.html"><span class="brand-mark">K</span><span class="brand-copy"><strong>Kynorbit</strong><small>AI-native 3D world platform</small></span></a><button class="header-menu" id="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">导航 ☰</button><nav class="site-nav" id="site-nav" aria-label="主导航">' + NAV.map((n) => '<a href="' + n[2] + '" ' + (n[0] === pageName ? 'aria-current="page"' : "") + ">" + n[1] + "</a>").join("") + '</nav></div></header><main id="main">' + content + "</main>" + footer(d, b);
}

function wire(d) {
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
    document.querySelectorAll(".experiment-card").forEach((el) => {
      const ok = (!q || el.dataset.search.includes(q)) && (!c || el.dataset.caps.split(",").includes(c)) && (!pr || el.dataset.priority === pr) && (!s || el.dataset.status === s);
      el.hidden = !ok; if (ok) count += 1;
    });
    const empty = $("#experiment-empty"); if (empty) empty.hidden = count > 0;
  };
  search?.addEventListener("input", apply); cap?.addEventListener("change", apply); prio?.addEventListener("change", apply); state?.addEventListener("change", apply);
  const gs = $("#glossary-search");
  gs?.addEventListener("input", () => {
    const q = gs.value.trim().toLowerCase(); let count = 0;
    document.querySelectorAll(".glossary-item").forEach((el) => { const ok = !q || el.dataset.search.includes(q); el.hidden = !ok; if (ok) count += 1; });
    const empty = $("#glossary-empty"); if (empty) empty.hidden = count > 0;
  });

  const specRoot = $("[data-specimen-root]");
  if (specRoot) {
    specRoot.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-specimen-view]");
      if (!btn) return;
      const img = $("[data-specimen-img]", specRoot), cap = $("[data-specimen-cap]", specRoot);
      if (img) { img.src = btn.dataset.src; img.alt = btn.dataset.cap; }
      if (cap) cap.textContent = btn.dataset.cap;
      specRoot.querySelectorAll("[data-specimen-view]").forEach((b) => b.classList.toggle("is-active", b === btn));
      specRoot.dataset.specimen = btn.dataset.specimenView;
    });
  }

  const bp = window.KynorbitSpatial;
  if (bp) {
    const loopEl = $("#work-loop-diagram");
    if (loopEl && d.work_loop) bp.mountLoop(loopEl, d.work_loop);
    const stagesEl = $("#home-stages-diagram");
    if (stagesEl && d.stages) bp.mountStages(stagesEl, d.stages);
    const arch = $("#architecture-diagram");
    if (arch && d.architecture_diagram) bp.mountArchitecture(arch, d.architecture_diagram);
    const flow = $("#delivery-flow");
    if (flow && d.delivery.flow) bp.mountPipeline(flow, d.delivery.flow);
  }
  const diagrams = window.KynorbitDiagrams;
  if (diagrams) {
    const roadmapEl = $("#roadmap-diagram");
    if (roadmapEl) diagrams.mountRoadmap(roadmapEl, { stages: d.stages, edges: [] });
    const principle = $("#experiment-principle");
    if (principle && d.experiment_principle) diagrams.mountExperimentPrinciple(principle, d.experiment_principle);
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
