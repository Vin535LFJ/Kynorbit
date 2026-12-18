// Kynorbit 统一本地控制台（只读显示台）— 单页应用，hash 路由。
// 所有数据来自 GET /api/state（console/server.mjs 聚合仓库内 JSON），本文件不写任何仓库状态。

const $ = (sel) => document.querySelector(sel);
const view = $("#view");
const state = { data: null, error: null, loadedAt: null };

const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtBytes = (n) => (n == null ? "—" : n > 1048576 ? (n / 1048576).toFixed(1) + " MB" : n > 1024 ? (n / 1024).toFixed(1) + " KB" : n + " B");
const fmtTime = (iso) => { if (!iso) return "—"; const d = new Date(iso); return Number.isNaN(d.getTime()) ? iso : d.toLocaleString("zh-CN", { hour12: false }); };
const short = (s, n = 120) => { const t = String(s ?? ""); return t.length > n ? t.slice(0, n) + "…" : t; };

const STATUS_CLASS = {
  DONE: "ok", ACCEPTED: "ok", READY: "ok",
  IN_PROGRESS: "info", PARTIAL: "warn", WAITING_USER: "warn", PLANNED: "idle", NOT_STARTED: "idle", DEFERRED: "idle",
  BLOCKED: "bad", BLOCKED_LICENSE: "bad", REJECTED: "bad", FAILED: "bad",
};
const statusPill = (s) => `<span class="pill ${STATUS_CLASS[s] || "idle"}">${esc(s || "—")}</span>`;

function expStatusPill(raw) {
  const s = String(raw || "");
  if (s.includes("PENDING")) return `<span class="pill warn" title="${esc(s)}">待验收/待定</span>`;
  if (s.includes("RUNNING") || s.includes("IN_PROGRESS")) return `<span class="pill info" title="${esc(s)}">进行中</span>`;
  if (s.includes("PARTIAL")) return `<span class="pill warn" title="${esc(s)}">部分完成</span>`;
  if (s.includes("BLOCKED")) return `<span class="pill bad" title="${esc(s)}">阻塞</span>`;
  return statusPill(s.split("_")[0]);
}

async function loadState() {
  try {
    const res = await fetch("/api/state", { cache: "no-store" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    state.data = await res.json();
    state.error = null;
    state.loadedAt = new Date();
  } catch (e) {
    state.error = String(e.message || e);
  }
  updateChrome();
}

function updateChrome() {
  const s = state.data;
  if (!s) {
    $("#pillGit").textContent = state.error ? "状态加载失败" : "加载中…";
    $("#pillGit").className = "pill " + (state.error ? "bad" : "");
    return;
  }
  const repo = s.repo || {};
  $("#pillGit").textContent = `${repo.branch || "?"} @ ${repo.commit || "?"}${repo.dirty ? " (有未提交改动)" : ""}`;
  $("#pillGit").className = "pill " + (repo.dirty ? "warn" : "ok");
  $("#pillGit").title = `HEAD ${repo.commit_full || ""}\n加载于 ${state.loadedAt?.toLocaleString("zh-CN", { hour12: false }) || ""}`;
  const progress = s.data.progress;
  const acceptance = s.data.acceptance;
  if (progress?.tasks) {
    const done = progress.tasks.filter((t) => t.status === "DONE").length;
    $("#badgeTasks").textContent = `${done}/${progress.tasks.length}`;
  }
  if (acceptance?.items) {
    const waiting = acceptance.items.filter((i) => i.status === "WAITING_USER").length;
    $("#badgeAcceptance").textContent = waiting ? `${waiting} 待定` : "";
  }
}

// ---------- views ----------
function viewOverview() {
  const s = state.data;
  const { progress, acceptance, coverage, experiments, datasets, gpu_jobs, project_status } = s.data;
  const tasks = progress?.tasks || [];
  const done = tasks.filter((t) => t.status === "DONE").length;
  const pct = tasks.length ? Math.round((done / tasks.length) * 1000) / 10 : 0;
  const waiting = (acceptance?.items || []).filter((i) => i.status === "WAITING_USER");
  const exps = experiments?.experiments || [];
  const dsets = datasets?.datasets || [];
  const jobs = gpu_jobs?.jobs || [];
  const phases = [...(progress?.phases || [])].sort((a, b) => a.order - b.order);

  const phaseRows = phases.map((p) => {
    const pt = tasks.filter((t) => t.phase_id === p.phase_id);
    const pd = pt.filter((t) => t.status === "DONE").length;
    const pp = pt.length ? Math.round((pd / pt.length) * 100) : 0;
    return `<div class="phase-row" title="${esc(p.name)}">
      <b>${esc(p.phase_id)}</b>
      <div><div class="name">${esc(p.name)}</div><div class="bar ${pp === 100 ? "ok" : ""}"><i style="width:${pp}%"></i></div></div>
      <div class="count">${pd}/${pt.length} · ${pp}%</div>
    </div>`;
  }).join("");

  const waitingRows = waiting.map((i) => `<li>
    <span class="pill warn">待你决定</span>
    <div class="grow"><b>${esc(i.item_id)}</b><div class="sub">${esc(i.scope || "")}</div></div>
    <a href="#/acceptance" class="small">去验收 →</a>
  </li>`).join("") || `<li><span class="small">没有等待用户决定的事项。</span></li>`;

  const expRows = exps.map((e) => `<li>
    <b style="min-width:44px">${esc(e.id)}</b>
    <div class="grow"><div>${esc(e.name)}</div><div class="sub">${esc(short(e.status, 90))}</div></div>
    ${expStatusPill(e.status)}
  </li>`).join("");

  const covSummary = coverage?.summary || {};
  const covChips = Object.entries(covSummary).map(([k, v]) => `<span class="pill ${STATUS_CLASS[k] || "idle"}">${esc(k)} ${v}</span>`).join("");

  return `
    ${state.error ? `<div class="note warn">状态加载失败：${esc(state.error)}</div>` : ""}
    <div class="grid g4">
      <div class="card stat"><div class="num">${done}/${tasks.length}</div><div class="lbl">执行任务 DONE（${pct}%）</div><div class="bar ${pct === 100 ? "ok" : ""}"><i style="width:${pct}%"></i></div><div class="sub">分支 ${esc(progress?.branch || "—")} · 基线 ${esc((progress?.base_master || "").slice(0, 7))}</div></div>
      <div class="card stat"><div class="num">${waiting.length}</div><div class="lbl">项人工验收等待你决定</div><div class="sub"><a href="#/acceptance">打开验收包 →</a></div></div>
      <div class="card stat"><div class="num">${exps.length}</div><div class="lbl">登记实验</div><div class="sub">${exps.filter((e) => /PENDING|IN_PROGRESS|PARTIAL|RUNNING/.test(String(e.status))).length} 个进行中/待验收</div></div>
      <div class="card stat"><div class="num">${dsets.length}</div><div class="lbl">登记数据集</div><div class="sub"><a href="#/datasets">查看许可与获取状态 →</a></div></div>
    </div>

    <div class="grid g2" style="margin-top:14px">
      <div class="card">
        <h3>分阶段进度（${tasks.length} 项任务）</h3>
        ${phaseRows || `<div class="empty">暂无任务数据</div>`}
        <p class="hint">来源：<code>09-dashboard/EXECUTION-PROGRESS.json</code>（由 <code>scripts/update_progress.py</code> 生成，请勿手工改状态）。</p>
      </div>
      <div class="card">
        <h3>需要你决定（${waiting.length}）</h3>
        <ul class="list">${waitingRows}</ul>
        <h3 style="margin-top:14px">五档 Benchmark 覆盖</h3>
        <div class="chips">${covChips || '<span class="small">暂无数据</span>'}</div>
        <p class="hint">来源：<code>05-datasets/BENCHMARK-COVERAGE.json</code> · <a href="#/benchmark">详情 →</a></p>
      </div>
    </div>

    <div class="grid g2" style="margin-top:14px">
      <div class="card">
        <h3>实验状态（${exps.length}）</h3>
        <ul class="list">${expRows}</ul>
        <p class="hint"><a href="#/experiments">查看实验登记与下一步门槛 →</a></p>
      </div>
      <div class="card">
        <h3>快速入口</h3>
        <ul class="list">
          <li><div class="grow"><b>3D 交互评审</b><div class="sub">旋转查看 R-001 真值 / 重建点云 / Poisson Mesh 与 C-001 场景包</div></div><a href="#/review3d">打开 →</a></li>
          <li><div class="grow"><b>人工验收包</b><div class="sub">R-001、C-001、ADR-0012、G-001 的验收材料与打分</div></div><a href="#/acceptance">打开 →</a></li>
          <li><div class="grow"><b>任务进度</b><div class="sub">37 项任务的证据与备注，可筛选搜索</div></div><a href="#/tasks">打开 →</a></li>
          <li><div class="grow"><b>后台管理（只读）</b><div class="sub">数据源、Git 状态、资产与写操作边界</div></div><a href="#/admin">打开 →</a></li>
        </ul>
        <p class="hint">项目阶段：${esc(short(project_status?.current_phase, 140) || "—")}</p>
      </div>
    </div>
    ${jobs.length ? `<div class="card" style="margin-top:14px"><h3>GPU / 重型作业状态（${jobs.length}）</h3>
      <div class="table-wrap" style="border:0"><table><thead><tr><th>作业</th><th>类型</th><th>CI</th><th>本机</th><th>备注</th></tr></thead><tbody>
      ${jobs.map((j) => `<tr><td><b>${esc(j.job_id)}</b><div class="small">${esc(j.name)}</div></td><td class="nowrap">${esc(j.kind)}</td><td class="nowrap">${esc(j.ci_status)}</td><td class="nowrap">${esc(j.local_status)}</td><td class="small">${esc(short(j.note, 140))}</td></tr>`).join("")}
      </tbody></table></div></div>` : ""}
  `;
}

function frameView(route) {
  const s = state.data;
  if (route === "acceptance") {
    return `<div class="frame-bar">
      <b>人工验收包</b>
      <span class="pill warn">全部保持 WAITING_USER</span>
      <span class="small">页面里的按钮只整理答案，不改仓库状态；把“决定摘要”发回后才落库。</span>
      <div class="spacer"></div>
      <button class="btn" onclick="this.closest('#view').querySelector('iframe').contentWindow.location.reload()">重新加载</button>
      <a class="btn" href="/HUMAN-ACCEPTANCE-PACKET.html" target="_blank" rel="noopener">在新标签打开</a>
    </div>
    <iframe src="/HUMAN-ACCEPTANCE-PACKET.html" title="人工验收包"></iframe>`;
  }
  const ok = s?.assets?.review3d;
  if (route === "c001edit") {
    return `<div class="frame-bar">
      <b>C-001 编辑验证</b>
      <span class="pill ok">交互式 · 可编辑性证据</span>
      <span class="small">点选单个对象 → 只改它（位置 / 旋转 / 缩放 / 颜色）→ 导出编辑状态 → 重新加载并校验 object_id 与修改保持</span>
      <div class="spacer"></div>
      <a class="btn" href="/c001-edit/index.html" target="_blank" rel="noopener">在新标签打开</a>
    </div>
    <iframe src="/c001-edit/index.html" title="C-001 编辑验证"></iframe>`;
  }
  return `<div class="frame-bar">
    <b>3D 交互评审</b>
    <span class="pill ${ok ? "ok" : "warn"}">${ok ? "本地资产已就绪" : "本地资产未生成"}</span>
    <span class="small">${ok ? "左键旋转 · 右键平移 · 滚轮缩放 · 双击重置" : "请先在 WSL kynorbit-preview 环境运行 prepare_review3d.py（见 review3d/README.md）"}</span>
    <div class="spacer"></div>
    <button class="btn" onclick="this.closest('#view').querySelector('iframe').contentWindow.location.reload()">重新加载</button>
    <a class="btn" href="/review3d/index.html" target="_blank" rel="noopener">在新标签打开</a>
  </div>
  ${ok ? "" : `<div class="note warn" style="margin:10px 14px 0">缺少 <code>review3d/assets/{gt.ply,fused1200.ply,mesh1200.glb}</code>。生成命令：<code>kynorbit-lab/scripts/prepare_review3d.py</code>（详见 <code>review3d/README.md</code>）。静态截图见 <code>review3d/evidence/</code>。</div>`}
  <iframe src="/review3d/index.html" title="3D 交互评审"></iframe>`;
}

function viewTasks() {
  const progress = state.data.data.progress;
  const tasks = progress?.tasks || [];
  const phases = [...(progress?.phases || [])].sort((a, b) => a.order - b.order);
  const statuses = [...new Set(tasks.map((t) => t.status))].sort();
  return `
    <div class="toolbar">
      <input class="search" id="taskSearch" placeholder="搜索 Task ID / 标题 / 备注 / 证据…">
      <select class="btn" id="taskPhase"><option value="">全部阶段</option>${phases.map((p) => `<option value="${esc(p.phase_id)}">${esc(p.phase_id)} · ${esc(p.name)}</option>`).join("")}</select>
      <select class="btn" id="taskStatus"><option value="">全部状态</option>${statuses.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("")}</select>
      <span class="small" id="taskCount"></span>
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th>阶段</th><th>Task ID</th><th>任务</th><th>状态</th><th>证据</th><th>备注</th></tr></thead>
      <tbody id="taskBody"></tbody>
    </table></div>
    <p class="hint small">来源：<code>09-dashboard/EXECUTION-PROGRESS.json</code> · 状态由仓库维护者按证据更新；本页只读。</p>`;
}

function bindTasks() {
  const tasks = state.data?.data?.progress?.tasks || [];
  const render = () => {
    const q = ($("#taskSearch")?.value || "").trim().toLowerCase();
    const ph = $("#taskPhase")?.value || "";
    const st = $("#taskStatus")?.value || "";
    const rows = tasks.filter((t) => {
      if (ph && t.phase_id !== ph) return false;
      if (st && t.status !== st) return false;
      if (q) {
        const hay = [t.task_id, t.title, t.notes, ...(t.evidence || [])].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    $("#taskCount").textContent = `显示 ${rows.length} / ${tasks.length} 项`;
    $("#taskBody").innerHTML = rows.map((t) => `<tr>
      <td class="nowrap">${esc(t.phase_id)}</td>
      <td class="mono nowrap"><b>${esc(t.task_id)}</b></td>
      <td>${esc(t.title)}</td>
      <td class="nowrap">${statusPill(t.status)}</td>
      <td class="small">${(t.evidence || []).length ? (t.evidence || []).map((e) => `<div><code>${esc(short(e, 70))}</code></div>`).join("") : "—"}</td>
      <td class="small" style="max-width:460px">${esc(t.notes || "")}</td>
    </tr>`).join("") || `<tr><td colspan="6" class="empty">没有匹配的任务</td></tr>`;
  };
  ["taskSearch", "taskPhase", "taskStatus"].forEach((id) => $("#" + id)?.addEventListener("input", render));
  render();
}

function viewBenchmark() {
  const cov = state.data.data.coverage;
  if (!cov) return `<div class="empty">暂无覆盖数据</div>`;
  const summary = Object.entries(cov.summary || {}).map(([k, v]) => `<span class="pill ${STATUS_CLASS[k] || "idle"}">${esc(k)} ${v}</span>`).join("");
  const entries = (cov.entries || []).map((e) => `<tr>
    <td class="nowrap"><b>${esc(e.tier)}</b></td>
    <td class="mono nowrap">${esc(e.benchmark_id)}</td>
    <td class="mono">${esc(e.dataset_id)}${e.subset_id ? `<div class="small">${esc(e.subset_id)}</div>` : ""}</td>
    <td class="nowrap">${esc(e.role || "—")}</td>
    <td class="nowrap">${statusPill(e.status)}</td>
    <td class="nowrap small">${esc(e.license_decision || "—")}</td>
    <td class="small">${esc(e.note || "")}</td>
  </tr>`).join("");
  return `
    <div class="note">状态由 <code>scripts/generate_benchmark_coverage.py</code> 从 manifest / integrity / license gates / 注册表自动推导，不手写。生成时间：${esc(cov.generated_at || "—")}。</div>
    <div class="chips" style="margin-bottom:12px">${summary}</div>
    <div class="table-wrap"><table>
      <thead><tr><th>档位</th><th>Benchmark</th><th>数据集 / 子集</th><th>角色</th><th>状态</th><th>许可判定</th><th>说明</th></tr></thead>
      <tbody>${entries}</tbody>
    </table></div>
    <p class="hint small">来源：<code>05-datasets/BENCHMARK-COVERAGE.json</code>（${esc(cov.entries?.length || 0)} 条）· <a href="/05-datasets/BENCHMARK-COVERAGE.md" target="_blank" rel="noopener">Markdown 版</a></p>`;
}

function viewExperiments() {
  const exps = state.data.data.experiments?.experiments || [];
  return `
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>实验</th><th>领域</th><th>优先级</th><th>状态</th><th>下一步门槛</th><th>验收文件</th></tr></thead>
      <tbody>${exps.map((e) => `<tr>
        <td class="mono nowrap"><b>${esc(e.id)}</b></td>
        <td><b>${esc(e.name)}</b><div class="small">${esc(short(e.question, 140))}</div></td>
        <td class="nowrap">${esc(e.domain)}</td>
        <td class="nowrap">${esc(e.priority)}</td>
        <td><span class="pill info" style="white-space:normal">${esc(e.status)}</span></td>
        <td class="small" style="max-width:380px">${esc(e.next_gate || "—")}</td>
        <td class="small">${e.acceptance_file ? `<a href="/04-experiments/${esc(e.acceptance_file)}" target="_blank" rel="noopener">${esc(e.acceptance_file)}</a>` : "—"}</td>
      </tr>`).join("")}</tbody>
    </table></div>
    <p class="hint small">来源：<code>04-experiments/EXPERIMENT-REGISTRY.json</code>（${exps.length} 个实验）</p>`;
}

function viewDatasets() {
  const ds = state.data.data.datasets?.datasets || [];
  return `
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>数据集</th><th>许可</th><th>许可状态</th><th>获取状态</th><th>版本</th><th>说明</th></tr></thead>
      <tbody>${ds.map((d) => `<tr>
        <td class="mono nowrap"><b>${esc(d.id)}</b></td>
        <td><b>${esc(d.name)}</b><div class="small"><a href="${esc(d.official_url)}" target="_blank" rel="noopener">${esc(d.official_url)}</a></div></td>
        <td class="nowrap small">${esc(d.license || "—")}</td>
        <td class="small">${esc(d.license_status || "—")}</td>
        <td class="small">${esc(d.download_status || "—")}</td>
        <td class="small">${esc(short(d.version, 60))}</td>
        <td class="small" style="max-width:360px">${esc(short(d.notes, 220))}</td>
      </tr>`).join("")}</tbody>
    </table></div>
    <p class="hint small">来源：<code>05-datasets/DATASET-REGISTRY.json</code>（${ds.length} 个数据集）· 策略：${esc(short(state.data.data.datasets?.policy, 180))}</p>`;
}

function viewAdmin() {
  const s = state.data;
  const repo = s.repo || {};
  const srcRows = Object.entries(s.sources || {}).map(([key, v]) => `<tr>
    <td class="mono nowrap">${esc(key)}</td>
    <td class="mono">${esc(v.path)}</td>
    <td class="nowrap">${v.ok ? `<span class="pill ok">OK</span>` : `<span class="pill bad">FAIL</span>`}</td>
    <td class="nowrap small">${fmtBytes(v.bytes)}</td>
    <td class="nowrap small">${fmtTime(v.mtime)}</td>
  </tr>`).join("");
  const assetRows = Object.entries(s.assets || {}).map(([k, v]) => `<tr><td class="mono">${esc(k)}</td><td>${v ? `<span class="pill ok">就绪</span>` : `<span class="pill warn">未生成</span>`}</td></tr>`).join("");
  return `
    <div class="note"><b>当前模式：只读（阶段一）。</b>控制台后端只提供 <code>GET /api/state</code> 聚合读取与静态文件服务；任何 POST/PUT/PATCH/DELETE 都返回 405。这保证控制台不会在未经你确认的情况下修改仓库状态、验收结论或实验数据。</div>

    <div class="grid g2">
      <div class="card">
        <h3>运行环境</h3>
        <dl class="kv">
          <dt>仓库根目录</dt><dd class="mono">${esc(repo.root || "—")}</dd>
          <dt>当前分支</dt><dd class="mono">${esc(repo.branch || "—")}</dd>
          <dt>当前提交</dt><dd class="mono">${esc(repo.commit_full || "—")}${repo.dirty ? ` <span class="pill warn">工作树有未提交改动</span>` : ` <span class="pill ok">干净</span>`}</dd>
          <dt>控制台模式</dt><dd><span class="pill info">READ_ONLY</span></dd>
          <dt>数据刷新</dt><dd>${state.loadedAt ? esc(state.loadedAt.toLocaleString("zh-CN", { hour12: false })) : "—"}（点击右上角“刷新数据”重新聚合）</dd>
        </dl>
      </div>
      <div class="card">
        <h3>资产就绪状态</h3>
        <table><thead><tr><th>资产</th><th>状态</th></tr></thead><tbody>${assetRows}</tbody></table>
        <p class="hint">控制台页面：<code>/console/index.html</code> · 验收包：<code>/HUMAN-ACCEPTANCE-PACKET.html</code> · 3D 评审：<code>/review3d/index.html</code> · 产品 Viewer：<code>/viewer/dist/index.html</code>（需单独启动 <code>viewer/server/serve.mjs</code>）。</p>
      </div>
    </div>

    <div class="section-title">数据源（只读聚合，每次请求实时读取）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>键</th><th>文件</th><th>状态</th><th>大小</th><th>修改时间</th></tr></thead>
      <tbody>${srcRows}</tbody>
    </table></div>

    <div class="section-title">后台管理（阶段二，待你确认后才实施）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>能力</th><th>现状</th><th>拟写入对象</th><th>需要的保护</th></tr></thead>
      <tbody>
        <tr><td><b>统一显示台 / 状态聚合</b></td><td><span class="pill ok">已实现（只读）</span></td><td>不写任何文件</td><td>仅监听 127.0.0.1；拒绝点目录与路径穿越；非 GET/HEAD 返回 405</td></tr>
        <tr><td><b>验收决定录入</b></td><td><span class="pill warn">待批准</span></td><td><code>09-dashboard/HUMAN-ACCEPTANCE.json</code> + 重新生成看板</td><td>只允许从验收包“决定摘要”写入；保留操作者/时间/原文审计；写前展示 git diff，写后运行 <code>validate_program.py</code>；不自动 commit/push</td></tr>
        <tr><td><b>验收包一键重生成 / 校验</b></td><td><span class="pill warn">待批准</span></td><td>允许列表内的脚本（validate_program / generate_dashboard / update_progress / review3d check）</td><td>白名单命令、无 shell 拼接、超时与日志落盘、只在本机执行</td></tr>
        <tr><td><b>实验 / 任务状态编辑</b></td><td><span class="pill warn">待批准</span></td><td><code>09-dashboard/EXECUTION-PROGRESS.json</code> 等注册表</td><td>状态必须附证据路径；状态机校验（不允许跳级/伪造时间戳）；建议只通过 PR 修改，不在控制台直接改</td></tr>
        <tr><td><b>启动 GPU / 重型作业</b></td><td><span class="pill bad">不计划放进控制台</span></td><td>—</td><td>高负载 GPU 作业继续串行、由命令行 Runner 执行；控制台最多展示状态</td></tr>
      </tbody>
    </table></div>
    <p class="hint small">阶段二需要一条 ADR 记录写操作边界与审计方式（见 <code>07-decisions/ADR/ADR-0013-LOCAL-CONSOLE-READ-ONLY-PHASE1.md</code>，PROPOSED）。</p>`;
}

const ROUTES = {
  overview: { title: "总览", render: viewOverview },
  acceptance: { title: "人工验收", frame: true, render: () => frameView("acceptance") },
  review3d: { title: "3D 评审", frame: true, render: () => frameView("review3d") },
  c001edit: { title: "C-001 编辑验证", frame: true, render: () => frameView("c001edit") },
  tasks: { title: "任务进度", render: viewTasks, after: bindTasks },
  benchmark: { title: "基准覆盖", render: viewBenchmark },
  experiments: { title: "实验", render: viewExperiments },
  datasets: { title: "数据集", render: viewDatasets },
  admin: { title: "后台管理", render: viewAdmin },
};

function currentRoute() {
  const m = (location.hash || "").match(/^#\/([a-z0-9]+)/);
  return m && ROUTES[m[1]] ? m[1] : "overview";
}

async function render() {
  const route = currentRoute();
  const def = ROUTES[route];
  document.querySelectorAll("#sidebar a.nav").forEach((a) => a.classList.toggle("active", a.dataset.route === route));
  $("#pageTitle").textContent = def.title;
  view.className = def.frame ? "frame" : "";
  if (!state.data && !state.error) {
    view.innerHTML = `<div class="empty">加载中…</div>`;
    await loadState();
    return render();
  }
  if (state.error) {
    view.className = "";
    view.innerHTML = `<div class="note warn">无法读取 <code>/api/state</code>：${esc(state.error)}。请确认通过 <code>node console/server.mjs</code> 打开本页（不要直接双击 file://）。</div>`;
    return;
  }
  view.innerHTML = def.render();
  if (def.after) def.after();
}

$("#btnRefresh").addEventListener("click", async () => { await loadState(); render(); });
window.addEventListener("hashchange", render);
render();
