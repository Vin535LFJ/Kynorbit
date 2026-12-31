/* Kynorbit Portal V3.2 — Multi-template technical principle diagrams.
 * Exposes window.KynorbitPrinciples = { mountGeometryCompare, mountRepresentationFlow, mountSequence, mountStateMachine, mountSpatialBounds, mountRoadmapFlow, destroyAll }.
 * Templates: synchronized geometry comparison (real review-packet captures), branching representation flow,
 * system sequence (observed vs pending), project state machine, spatial bounds audit, delivery roadmap.
 * All labels, statuses, metrics and evidence paths are resolved by scripts/generate_dashboard.py from repository data.
 */
(function (global) {
  "use strict";
  const REPO_BLOB = "https://github.com/Vin535LFJ/Kynorbit/blob/master/";
  const REPO_TREE = "https://github.com/Vin535LFJ/Kynorbit/tree/master/";
  const controllers = [];
  let uid = 0;

  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  const reducedMotion = () => Boolean(global.matchMedia && global.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const fmtInt = (n) => Number(n).toLocaleString("en-US");
  const fmtNum = (n, d = 2) => Number(n).toFixed(d);

  function repoUrl(path) {
    const p = String(path || "");
    if (/^https?:\/\//.test(p)) return p;
    return (p.endsWith("/") || !/\.[a-z0-9]+$/i.test(p.split("/").pop()) ? REPO_TREE : REPO_BLOB) + p;
  }

  function toneOf(status) {
    const s = String(status || "UNKNOWN").toUpperCase();
    if (["DONE", "ACCEPTED", "PASS", "PASSED", "METRIC_VERIFIED"].includes(s)) return "done";
    if (["IN_PROGRESS", "ACTIVE"].includes(s)) return "active";
    if (["WAITING_USER", "PARTIAL", "BASELINE_ONLY", "READY"].includes(s)) return "wait";
    if (["REJECTED", "BLOCKED", "BLOCKED_LICENSE", "FAILED", "NOT_PASSED"].includes(s)) return "blocked";
    return "planned";
  }

  const statusLabel = (s) => ({
    DONE: "已完成", ACTIVE: "活动中", IN_PROGRESS: "进行中", WAITING_USER: "等待项目负责人",
    PARTIAL: "部分通过 / 带保留", BASELINE_ONLY: "仅历史基线", PLANNED: "已规划，尚未开工",
    DEFERRED: "已决定延后", BLOCKED_LICENSE: "许可审查阻塞", REJECTED: "未通过，需要返工", NOT_PASSED: "尚未通过",
    ACCEPTED: "已接受", PASS: "已通过", PASSED: "已通过"
  }[String(s || "").toUpperCase()] || String(s || ""));

  function vs204Context(data) {
    const src = data || {};
    const del = src.delivery || {};
    const list = src.human_acceptance || del.human_acceptance || [];
    const ha = list.find((h) => (h.item_id || h.id) === "VS2-04") || {};
    const r001Ha = list.find((h) => (h.item_id || h.id) === "R-001-VISUAL") || {};
    const decision = ha.decision || {};
    const humanStatus = String(ha.status || "").toUpperCase();
    const st2 = (src.stages || []).find((s) => s.id === "Stage 2") || {};
    const fallbackGate = humanStatus === "ACCEPTED" && (st2.status === "DONE" || !src.stages) ? "PASSED" : "NOT_PASSED";
    const gate = String(src.stage2_gate || del.stage2_gate || decision.stage2_gate || fallbackGate).toUpperCase();
    const gatePassed = gate === "PASSED";
    const status = humanStatus || (gatePassed ? "ACCEPTED" : "PARTIAL");
    const r001Status = String(r001Ha.status || "PARTIAL").toUpperCase();
    const date = ha.decided_at || (gatePassed ? "2026-12-31" : "2026-12-27");
    const items = Array.isArray(decision.items) ? decision.items : [];
    const passItems = items.filter((it) => String(it.verdict || "").toUpperCase() === "PASS").map((it) => it.item);
    const partialItems = items.filter((it) => String(it.verdict || "").toUpperCase() === "PARTIAL").map((it) => it.item);
    return {
      gate, gatePassed, humanStatus: status, r001Status, date,
      accepted: status === "ACCEPTED",
      passNums: (passItems.length ? passItems : [1, 2, 3, 6, 7]).join("、"),
      partialNums: (partialItems.length ? partialItems : [4, 5]).join("、")
    };
  }

  function badge(status, label) {
    const s = String(status || "UNKNOWN").toUpperCase();
    const text = label || statusLabel(s);
    return '<span class="badge ' + toneOf(s) + '" data-status="' + esc(s) + '">' + esc(text) +
      (text !== s ? '<span class="badge-code">' + esc(s) + "</span>" : "") + "</span>";
  }

  function evidenceLinks(paths, emptyText) {
    if (!paths || !paths.length) return '<p class="sp-detail-empty">' + esc(emptyText || "暂无证据记录") + "</p>";
    return '<div class="sp-evidence">' + paths.map((p) => '<a href="' + esc(repoUrl(p)) + '" target="_blank" rel="noopener" title="' + esc(p) + '">' + esc(String(p).split("/").filter(Boolean).pop()) + "</a>").join("") + "</div>" +
      '<p class="sp-evidence-paths">' + paths.map((p) => "<span>" + esc(p) + "</span>").join("") + "</p>";
  }

  function list(items, emptyText) {
    return items && items.length ? "<ul>" + items.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : '<p class="sp-detail-empty">' + esc(emptyText || "暂无记录") + "</p>";
  }

  function figureShell(kind, title, note, extraHead, toolbarExtra, withDetail, withPlayer) {
    const id = "pr-" + (++uid);
    const playerButtons = withPlayer === false ? "" :
          '<button type="button" class="sp-btn" data-action="play" aria-pressed="false">播放</button>' +
          '<button type="button" class="sp-btn" data-action="pause">暂停</button>' +
          '<button type="button" class="sp-btn" data-action="step">单步</button>' +
          '<button type="button" class="sp-btn" data-action="replay">重播</button>' +
          '<button type="button" class="sp-btn" data-action="reset">复位</button>';
    return {
      id,
      html: '<div class="sp-diagram sp-principle" id="' + id + '" data-sp-diagram="' + esc(kind) + '" data-engine="' + (global.gsap ? "gsap" : "css-fallback") + '" data-step="0" data-state="idle">' +
        '<div class="sp-head"><div><h2>' + esc(title) + '</h2><p>' + esc(note || "") + '</p></div>' + (extraHead || "") + "</div>" +
        '<div class="sp-toolbar" role="group" aria-label="图解控制">' +
          playerButtons +
          (toolbarExtra || "") +
          (withPlayer === false ? "" : '<span class="sp-progress" aria-live="polite"></span>') +
        "</div>" +
        '<div class="sp-stage"></div>' +
        (withDetail === false ? "" : '<div class="sp-detail-full"><div class="sp-detail" aria-live="polite"></div></div>') +
        "</div>"
    };
  }

  /* Compact GSAP timeline player shared by principle diagrams. */
  function createPlayer(cfg) {
    const root = cfg.root, gsap = global.gsap || null;
    const total = cfg.total;
    let tl = null, tween = null, stepping = false, destroyed = false;
    const progress = root.querySelector(".sp-progress");
    const setState = (s) => { root.dataset.state = s; };
    const setStep = (n) => {
      root.dataset.step = String(n);
      root.dataset.total = String(total);
      progress.textContent = "步骤 " + n + " / " + total + (cfg.stepLabel ? "：" + cfg.stepLabel(n) : "");
      cfg.applyStep(n, root.dataset.state);
    };
    function build() {
      if (tween) { tween.kill(); tween = null; }
      if (tl) tl.kill();
      tl = null;
      if (!gsap) return;
      tl = gsap.timeline({ paused: true, onUpdate: sync, onComplete: () => {
        if (destroyed || root.dataset.state !== "playing") return;
        setState("complete"); setPlayUi(false); sync();
      }});
      cfg.buildTimeline(tl);
      tl.call(() => {}, null, total);
    }
    function sync() {
      if (destroyed || !tl) return;
      if (stepping) return;
      const step = Math.min(total, Math.max(0, Math.floor(tl.time() + 1e-4)));
      setStep(step);
    }
    function setPlayUi(playing) {
      const b = root.querySelector('[data-action="play"]');
      if (b) { b.classList.toggle("is-playing", playing); b.setAttribute("aria-pressed", String(playing)); }
    }
    function jump(n, state) {
      if (tween) { tween.kill(); tween = null; }
      stepping = false;
      if (tl) { tl.pause(); tl.time(n, false); }
      setPlayUi(false);
      setState(state || "paused");
      setStep(n);
    }
    function play() {
      if (reducedMotion() || !tl) { jump(total, "reduced-static"); return; }
      if (tl.time() >= total - 0.001) tl.time(0, false);
      setState("playing"); setPlayUi(true); tl.timeScale(1.15); tl.play(); sync();
    }
    function pause() {
      if (tween) { tween.kill(); tween = null; }
      stepping = false;
      if (tl) tl.pause();
      setState("paused"); setPlayUi(false); sync();
    }
    function step() {
      if (tween) { tween.kill(); tween = null; }
      if (tl) tl.pause();
      setPlayUi(false);
      const cur = Math.min(total, Number(root.dataset.step || 0));
      const next = cur >= total ? 1 : cur + 1;
      if (reducedMotion() || !tl) { jump(next, "paused"); return; }
      stepping = true; setState("stepping");
      const proxy = { t: tl.time() };
      tween = gsap.to(proxy, { t: next, duration: 0.32, ease: "power2.out",
        onUpdate: () => { if (tl) tl.time(proxy.t, false); },
        onComplete: () => { stepping = false; tween = null; jump(next, "paused"); }
      });
    }
    function replay() {
      if (reducedMotion() || !tl) { jump(total, "reduced-static"); return; }
      if (tween) { tween.kill(); tween = null; }
      stepping = false; setState("playing"); setPlayUi(true);
      tl.pause(0); tl.timeScale(1.15); tl.play(0); sync();
    }
    function reset() { jump(0, "idle"); if (cfg.onReset) cfg.onReset(); }
    root.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-action]");
      if (!btn || !root.contains(btn)) return;
      const a = btn.dataset.action;
      if (a === "play") play(); else if (a === "pause") pause(); else if (a === "step") step();
      else if (a === "replay") replay(); else if (a === "reset") reset();
      else if (cfg.onAction) cfg.onAction(a, btn);
    });
    build();
    return { play, pause, step, replay, reset, jump, build, get tl() { return tl; }, destroy() { destroyed = true; if (tween) tween.kill(); if (tl) tl.kill(); } };
  }

  function setDetail(root, html) {
    const d = root.querySelector(".sp-detail");
    if (d) d.innerHTML = html;
  }

  /* -------------------------------------------------------------------------
   * 1. Geometry comparison — real same-camera captures, synchronized zoom/pan/loupe
   * ------------------------------------------------------------------------- */
  function mountGeometryCompare(root, data) {
    const spatial = data.spatial || {};
    const counts = spatial.counts || {};
    const views = data.views || [];
    const vctx = vs204Context(data);
    const layers = [
      { id: "pc", label: "融合点云" }, { id: "glb", label: "派生 GLB 预览" }, { id: "both", label: "同框叠加" }
    ];
    const state = { view: "front", left: "pc", right: "glb", zoom: 1, tx: 0, ty: 0, loupe: false, lx: 0.36, ly: 0.62 };
    const shell = figureShell("geometry", data.title, data.note,
      '<div class="sp-legend"><span class="sp-legend-item">' + esc(data.license_note || "") + "</span></div>",
      '<button type="button" class="sp-btn" data-gp="loupe" aria-pressed="false">局部放大镜 2.6×</button><span class="gp-zoom-readout sp-mono" aria-live="polite">缩放 1.00×</span>' +
      '<button type="button" class="sp-btn" data-gp="zoom-out" aria-label="缩小">−</button>' +
      '<button type="button" class="sp-btn" data-gp="zoom-in" aria-label="放大">+</button>' +
      '<button type="button" class="sp-btn" data-gp="reset">复位视图</button>', true, false);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram");
    const stage = el.querySelector(".sp-stage");
    const detail = el.querySelector(".sp-detail");
    const viewBtns = views.map((v) => '<button type="button" class="sp-media-tab" data-gp-view="' + v.id + '">' + esc(v.label) + "</button>").join("");
    const pane = (side) => '<div class="gp-pane" data-side="' + side + '">' +
      '<div class="gp-pane-head"><span class="gp-side-label">' + (side === "left" ? "左侧图层" : "右侧图层") + '</span><div class="gp-layer-tabs" role="group" aria-label="' + (side === "left" ? "左侧" : "右侧") + '图层">' +
        layers.map((l) => '<button type="button" class="sp-media-tab" data-gp-layer="' + side + ':' + l.id + '">' + esc(l.label) + "</button>").join("") + "</div></div>" +
      '<div class="gp-viewport" data-gp-viewport="' + side + '" tabindex="0" role="img" aria-label="' + (side === "left" ? "左侧" : "右侧") + '几何视图，可拖动平移并使用放大镜"><div class="gp-canvas"><img alt="" draggable="false"></div><div class="gp-loupe" hidden></div></div>' +
      '<p class="gp-pane-cap" data-gp-cap="' + side + '"></p></div>';
    stage.innerHTML =
      '<div class="gp-tabs" role="group" aria-label="真实相机预设"><span class="gp-tabs-label">同一相机预设：</span>' + viewBtns + '<span class="gp-hint">拖动任一视图可同步平移；放大镜显示同位置像素细节</span></div>' +
      '<div class="gp-grid">' + pane("left") + pane("right") + "</div>" +
      '<div class="gp-table-wrap"><table class="ledger-table gp-table" aria-label="点云与 GLB 表示及指标边界"><thead><tr><th>维度</th><th>融合点云（Fused Point Cloud）</th><th>派生 GLB 预览（Preview GLB）</th></tr></thead><tbody>' +
        '<tr><td data-label="维度"><strong>数据规模</strong></td><td data-label="融合点云">' + fmtInt(counts.fused || 0) + " 点</td><td data-label=\"派生 GLB\">" + fmtInt(counts.glb_vertices || 0) + " 顶点 / " + fmtInt(counts.glb_triangles || 0) + " 三角形</td></tr>" +
        '<tr><td data-label="维度"><strong>来源</strong></td><td data-label="融合点云">Independent SfM-Dense 2400px 融合输出（原始表示）</td><td data-label="派生 GLB">由 Poisson PLY（' + fmtInt(counts.poisson || 0) + ' 顶点）二次误差抽稀派生；原始 Poisson PLY 不在 Viewer v1 渲染</td></tr>' +
        '<tr><td data-label="维度"><strong>官方指标</strong></td><td data-label="融合点云"><b>F1@5cm = ' + fmtNum(counts.f1_5cm || 0, 6) + '</b>（仅适用于此融合点云）</td><td data-label="派生 GLB">无官方 F1；Mesh 非水密（87 边界环），仅有几何一致性与人工视觉判断</td></tr>' +
        '<tr><td data-label="维度"><strong>几何关系</strong></td><td data-label="融合点云">' + (100 * (spatial.inside_fraction || 0)).toFixed(3) + '% 落在 GLB AABB 内；' + fmtInt(spatial.outlier_count || 0) + ' 点（0.749%）稀疏离群点拉大 AABB</td><td data-label="派生 GLB">GLB 与源 Poisson PLY AABB IoU ' + fmtNum(spatial.iou_glb_poisson || 0, 4) + '；0.5 m 体素覆盖融合点 ' + (100 * (spatial.voxel_05_overlap || 0)).toFixed(2) + '%</td></tr>' +
        '<tr><td data-label="维度"><strong>当前结论</strong></td><td data-label="融合点云">' + badge("PARTIAL") + ' R-001-VISUAL 人工视觉验收仍为 ' + esc(vctx.r001Status) + '</td><td data-label="派生 GLB">' + badge(vctx.humanStatus) +
          (vctx.accepted
            ? ' VS2-04 审查任务已完成（ACCEPTED），已用于本切片审查；第 ' + esc(vctx.partialNums) + ' 项点云/Mesh 质量限制已正式接受并保留 ' + badge("PARTIAL") + '（质量指标与简化预览边界不变）'
            : ' VS2-04 人工验收当前记录为 ' + esc(vctx.humanStatus) + '（' + esc(vctx.date) + '）；预览不能替代人工验收') + '</td></tr>' +
      "</tbody></table></div>" +
      '<p class="gp-credit">真实截图来源：viewer/evidence/vs001-runtime-scene/review-packet/（02-pointcloud-*.png、03-glb-*.png、04-both-*.png）。无渲染修饰、无生成图。</p>';

    function currentView() { return views.find((v) => v.id === state.view) || views[0]; }
    function render() {
      const v = currentView();
      if (!v) return;
      el.querySelectorAll("[data-gp-view]").forEach((b) => b.classList.toggle("is-active", b.dataset.gpView === state.view));
      el.querySelectorAll("[data-gp-layer]").forEach((b) => {
        const [side, lid] = b.dataset.gpLayer.split(":");
        b.classList.toggle("is-active", state[side] === lid);
      });
      el.querySelectorAll(".gp-pane").forEach((paneEl) => {
        const side = paneEl.dataset.side;
        const img = paneEl.querySelector(".gp-canvas img");
        const src = v[state[side]];
        img.src = src;
        img.alt = (side === "left" ? "左侧 " : "右侧 ") + (layers.find((l) => l.id === state[side]) || {}).label + " · " + v.label;
        const cap = paneEl.querySelector("[data-gp-cap]");
        const cam = v.camera || { position: [], target: [] };
        const pos = (cam.position || []).map((n) => Number(n).toFixed(2)).join(", ");
        const tgt = (cam.target || []).map((n) => Number(n).toFixed(2)).join(", ");
        cap.textContent = v.label + " · " + (layers.find((l) => l.id === state[side]) || {}).label + " · 机位锁定（相机相同）：pos [" + pos + "] → target [" + tgt + "]";
        const canvas = paneEl.querySelector(".gp-canvas");
        canvas.style.transform = "translate(" + state.tx.toFixed(1) + "%, " + state.ty.toFixed(1) + "%) scale(" + state.zoom.toFixed(2) + ")";
        const loupe = paneEl.querySelector(".gp-loupe");
        loupe.hidden = !state.loupe;
      });
      if (state.loupe) renderLoupes();
      const loupeBtn = el.querySelector('[data-gp="loupe"]');
      if (loupeBtn) { loupeBtn.setAttribute("aria-pressed", String(state.loupe)); loupeBtn.classList.toggle("is-playing", state.loupe); }
      el.dataset.view = state.view;
      el.dataset.zoom = String(state.zoom);
      const zr = el.querySelector(".gp-zoom-readout");
      if (zr) zr.textContent = "缩放 " + state.zoom.toFixed(2) + "× · 尺度 1:1 米制源 · 机位一致" + (state.loupe ? " · 放大镜 2.6×" : "");
      el.dataset.total = "0";
      el.dataset.step = "0";
      el.dataset.state = "static";
      detail.innerHTML = '<div class="sp-detail-head"><span class="sp-detail-id">Geometry Compare / ' + esc(state.view) + '</span>' + badge("PARTIAL") + "</div>" +
        "<h3>当前对照状态</h3>" +
        "<p><b>当前对照：</b>" + esc((layers.find((l) => l.id === state.left) || {}).label) + " ↔ " + esc((layers.find((l) => l.id === state.right) || {}).label) + " · 缩放 " + state.zoom.toFixed(2) + "×。同步平移 (" + state.tx.toFixed(0) + "%, " + state.ty.toFixed(0) + "%)。</p>" +
        "<p>左右两图来自同一相机预设（position 与 target 完全一致，由审查包 JSON 校验），因此可做严格 1:1 像素对齐比较。拖动视图平移、使用 +/− 缩放、开启放大镜查看同一位置像素细节；点云孔洞与 GLB 表面连续性可直接对照。自动截图与指标不替代 VS2-04 人工视觉验收。</p>" +
        "<h4>审计数据来源</h4>" + evidenceLinks(spatial.evidence || []);
    }

    function setZoom(next) {
      state.zoom = Math.min(4, Math.max(1, Math.round(next * 100) / 100));
      if (state.zoom === 1) { state.tx = 0; state.ty = 0; }
      render();
    }
    el.addEventListener("click", (e) => {
      const vb = e.target.closest("[data-gp-view]");
      if (vb) { state.view = vb.dataset.gpView; render(); return; }
      const lb = e.target.closest("[data-gp-layer]");
      if (lb) { const [side, lid] = lb.dataset.gpLayer.split(":"); state[side] = lid; render(); return; }
      const act = e.target.closest("[data-gp]");
      if (act) {
        const a = act.dataset.gp;
        if (a === "zoom-in") setZoom(state.zoom + 0.5);
        else if (a === "zoom-out") setZoom(state.zoom - 0.5);
        else if (a === "reset") { state.zoom = 1; state.tx = 0; state.ty = 0; state.loupe = false; state.view = "front"; state.left = "pc"; state.right = "glb"; render(); }
        else if (a === "loupe") { state.loupe = !state.loupe; render(); }
      }
    });
    let drag = null;
    function renderLoupes() {
      const loupeSize = 132, mag = 2.6;
      el.querySelectorAll(".gp-pane").forEach((p) => {
        const pv = p.querySelector(".gp-viewport"), l = p.querySelector(".gp-loupe"), img = p.querySelector(".gp-canvas img");
        const pr = pv.getBoundingClientRect();
        if (!img.src || pr.width === 0) return;
        const px = state.lx * pr.width, py = state.ly * pr.height;
        const lx = Math.min(pr.width - loupeSize - 6, Math.max(6, px - loupeSize / 2));
        const ly = Math.min(pr.height - loupeSize - 6, Math.max(6, py - loupeSize / 2));
        l.style.left = lx + "px"; l.style.top = ly + "px";
        const w = pr.width, h = pr.height;
        const ix = (px - w / 2 - (state.tx / 100) * w) / state.zoom + w / 2;
        const iy = (py - h / 2 - (state.ty / 100) * h) / state.zoom + h / 2;
        const bgW = w * state.zoom * mag, bgH = h * state.zoom * mag;
        l.style.backgroundImage = 'url("' + img.src + '")';
        l.style.backgroundSize = bgW.toFixed(1) + "px " + bgH.toFixed(1) + "px";
        l.style.backgroundPosition = (-(ix * state.zoom * mag - loupeSize / 2)).toFixed(1) + "px " + (-(iy * state.zoom * mag - loupeSize / 2)).toFixed(1) + "px";
      });
    }
    el.addEventListener("pointerdown", (e) => {
      const vp = e.target.closest(".gp-viewport");
      if (!vp) return;
      drag = { pane: vp.closest(".gp-pane"), x: e.clientX, y: e.clientY, tx: state.tx, ty: state.ty };
      vp.setPointerCapture?.(e.pointerId);
    });
    el.addEventListener("pointermove", (e) => {
      const paneEl = e.target.closest(".gp-pane");
      if (drag) {
        const w = drag.pane.querySelector(".gp-viewport").getBoundingClientRect().width || 1;
        state.tx = drag.tx + ((e.clientX - drag.x) / w) * 100;
        state.ty = drag.ty + ((e.clientY - drag.y) / w) * 100;
        render();
        return;
      }
      if (paneEl && state.loupe) {
        const rect = paneEl.querySelector(".gp-viewport").getBoundingClientRect();
        if (rect.width > 0) {
          state.lx = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
          state.ly = Math.min(1, Math.max(0, (e.clientY - rect.top) / rect.height));
          renderLoupes();
        }
      }
    });
    el.addEventListener("pointerup", () => { drag = null; });
    el.addEventListener("pointercancel", () => { drag = null; });
    el.addEventListener("keydown", (e) => {
      const vp = e.target.closest(".gp-viewport");
      if (!vp) return;
      const stepPct = 8;
      if (e.key === "ArrowLeft") { state.tx += stepPct; render(); e.preventDefault(); }
      else if (e.key === "ArrowRight") { state.tx -= stepPct; render(); e.preventDefault(); }
      else if (e.key === "ArrowUp") { state.ty += stepPct; render(); e.preventDefault(); }
      else if (e.key === "ArrowDown") { state.ty -= stepPct; render(); e.preventDefault(); }
      else if (e.key === "+" || e.key === "=") { setZoom(state.zoom + 0.5); e.preventDefault(); }
      else if (e.key === "-") { setZoom(state.zoom - 0.5); e.preventDefault(); }
    });
    render();
    const ctrl = { destroy() {} };
    controllers.push(ctrl);
    root.__spController = ctrl;
    return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 2. Representation flow — branching Images -> Poses -> {Point Cloud, Mesh} -> Evaluation
   * ------------------------------------------------------------------------- */
  function wrapText(s, width, maxLines) {
    const str = String(s || "");
    const lines = [];
    for (let i = 0; i < str.length && lines.length < maxLines; i += width) lines.push(str.slice(i, i + width));
    if (str.length > width * maxLines && lines.length) lines[lines.length - 1] = lines[lines.length - 1].slice(0, width - 1) + "…";
    return lines;
  }

  function mountRepresentationFlow(root, data) {
    const stages = data.stages || [];
    const stageById = new Map(stages.map((s) => [s.id, s]));
    const thumbs = { images: "./assets/evidence/source-photos.jpg", pointcloud: "./assets/evidence/fused-pointcloud.png", mesh: "./assets/evidence/glb-preview.png" };
    const nodes = {
      images: { x: 28, y: 40, w: 250, h: 190 }, poses: { x: 330, y: 50, w: 246, h: 180 },
      pointcloud: { x: 636, y: 18, w: 282, h: 194 }, mesh: { x: 636, y: 274, w: 282, h: 194 },
      evaluation: { x: 972, y: 118, w: 246, h: 246 }
    };
    const edges = [["images", "poses"], ["poses", "pointcloud"], ["poses", "mesh"], ["pointcloud", "evaluation"], ["mesh", "evaluation"]];
    const shell = figureShell("representation", data.title, data.note, "", "", true);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram");
    const stage = el.querySelector(".sp-stage");
    const arrowColors = { neutral: "#3d8bff", wait: "#f2b65a", blocked: "#f87171", done: "#3ddc97" };
    let mobile = el.clientWidth > 0 ? el.clientWidth < 760 : window.innerWidth < 900;
    let selected = null;
    let svg = null;

    function edgePath(a, b) {
      const A = nodes[a], B = nodes[b];
      const ax = A.x + A.w, ay = A.y + A.h / 2, bx = B.x, by = B.y + B.h / 2;
      if (a === "poses" && b === "mesh") {
        const sx = A.x + A.w, sy = A.y + A.h;
        const tx = B.x + 50, ty = B.y;
        return "M " + sx + " " + sy + " C " + (sx + 20) + " " + (sy + 70) + ", " + (tx - 40) + " " + (ty - 60) + ", " + tx + " " + ty;
      }
      if (a === "poses" && b === "pointcloud") {
        const sx = A.x + A.w, sy = A.y + A.h / 2, tx = B.x, ty = B.y + 60;
        return "M " + sx + " " + sy + " C " + (sx + 26) + " " + sy + ", " + (tx - 30) + " " + ty + ", " + tx + " " + ty;
      }
      if (a === "pointcloud" && b === "evaluation") {
        return "M " + ax + " " + (A.y + 72) + " C " + (ax + 30) + " " + (A.y + 72) + ", " + (bx - 30) + " " + (B.y + 70) + ", " + bx + " " + (B.y + 70);
      }
      if (a === "mesh" && b === "evaluation") {
        return "M " + ax + " " + (A.y + 120) + " C " + (ax + 30) + " " + (A.y + 120) + ", " + (bx - 30) + " " + (B.y + 160) + ", " + bx + " " + (B.y + 160);
      }
      return "M " + ax + " " + ay + " L " + bx + " " + by;
    }

    function buildSvg() {
      const defs = '<defs><marker id="rp-arr-' + shell.id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#6f9ed8"/></marker>' +
        '<clipPath id="rp-clip-' + shell.id + '"><rect width="72" height="46" rx="5"/></clipPath></defs>';
      let s = defs;
      s += '<g class="rp-edges">';
      edges.forEach(([a, b], i) => {
        s += '<path class="rp-edge" data-from="' + a + '" data-to="' + b + '" data-edge-index="' + i + '" pathLength="1" d="' + edgePath(a, b) + '" fill="none" stroke="#4d7fbf" stroke-width="1.6" stroke-dasharray="1" marker-end="url(#rp-arr-' + shell.id + ')"/>';
      });
      s += "</g>";
      s += '<g class="rp-nodes">';
      stages.forEach((st, i) => {
        const n = nodes[st.id]; if (!n) return;
        const tone = toneOf(st.status);
        const thumb = thumbs[st.id];
        let x = '<g class="rp-node tone-' + tone + '" data-id="' + esc(st.id) + '" tabindex="0" role="button" aria-label="' + esc(st.title + " " + st.cn + " " + st.status) + '" transform="translate(' + n.x + "," + n.y + ')">' +
          '<rect class="rp-node-box" width="' + n.w + '" height="' + n.h + '" rx="10"/>';
        if (thumb) {
          x += '<image href="' + thumb + '" x="14" y="14" width="72" height="46" preserveAspectRatio="xMidYMid slice" clip-path="url(#rp-clip-' + shell.id + ')"/>' +
            '<rect x="14" y="14" width="72" height="46" rx="5" fill="none" stroke="rgba(130,170,215,0.35)" stroke-width="1"/>';
        } else {
          x += '<rect x="14" y="14" width="72" height="46" rx="5" fill="none" stroke="rgba(130,170,215,0.3)" stroke-width="1" stroke-dasharray="3 3"/>' +
            '<text x="50" y="42" text-anchor="middle" font-size="10" class="rp-muted">' + (st.id === "poses" ? "CAMERA POSES" : "METRICS") + "</text>";
        }
        x += '<text x="96" y="30" font-size="13.5" font-weight="700" class="rp-title">' + esc(st.title) + "</text>" +
          '<text x="96" y="48" font-size="11" class="rp-cn">' + esc(st.cn) + "</text>" +
          '<text x="14" y="82" font-size="11" class="rp-status tone-' + tone + '">' + esc(st.status_label) + " · " + esc(st.status) + "</text>";
        wrapText(st.summary, 22, 3).forEach((line, li) => {
          x += '<text x="14" y="' + (102 + li * 16) + '" font-size="10.5" class="rp-summary">' + esc(line) + "</text>";
        });
        const metric = (st.metrics || [])[0];
        if (metric) {
          const my = n.h - 24;
          x += '<text x="14" y="' + my + '" font-size="10.5" class="rp-metric">' + esc(metric.label || "") + "：" + esc(String(metric.value || "").slice(0, 34)) + "</text>";
        }
        if (st.id === "mesh") {
          x += '<text x="14" y="' + (n.h - 9) + '" font-size="9.5" class="rp-muted">派生 GLB 43,873 顶点 / 79,999 三角形（非独立重建）</text>';
        }
        x += '<rect class="rp-hit" width="' + n.w + '" height="' + n.h + '" fill="transparent"/></g>';
        s += x;
      });
      s += "</g>";
      return '<svg class="sp-svg rp-svg" viewBox="0 0 1240 490" role="group" aria-label="R-001 表示分支流程：Images → Camera Poses → Point Cloud / Mesh → Evaluation">' + s + "</svg>";
    }

    function buildMobile() {
      return '<div class="sp-m-acc" role="group" aria-label="表示分支流程纵向列表">' + stages.map((st) => {
        const open = selected ? selected === st.id : true;
        const tone = toneOf(st.status);
        return '<div class="sp-m-layer" data-stage="' + st.id + '"><button type="button" class="sp-m-layer-head" data-rp-mobile="' + st.id + '" aria-expanded="' + open + '">' +
          '<span class="sp-dot tone-' + tone + '"></span><span class="sp-m-layer-title"><b>' + esc(st.title + " · " + st.cn) + "</b><small>" + esc(st.status_label + " · " + st.status) + "</small></span></button>" +
          (open ? '<div class="sp-m-layer-body"><p class="sp-m-node-role">' + esc(st.summary) + "</p></div>" : "") + "</div>";
      }).join("") + "</div>";
    }

    function renderDetail(id) {
      const st = stageById.get(id);
      if (!st) return;
      selected = id;
      const metrics = (st.metrics || []).map((m) => "<li><b>" + esc(m.label || m.name || "") + "</b>：" + esc(String(m.value || "")) + "</li>").join("");
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Principle / ' + esc(st.id) + "</span>" + badge(st.status, st.status_label) + "</div>" +
        "<h3>" + esc(st.title + " · " + st.cn) + "</h3>" +
        '<div class="sp-detail-grid"><div><p>' + esc(st.summary) + "</p>" + (st.representation ? '<p><b>表示类型：</b>' + esc(st.representation) + "</p>" : "") +
        "<h4>阶段指标</h4>" + (metrics ? "<ul>" + metrics + "</ul>" : '<p class="sp-detail-empty">无独立指标</p>') +
        "<h4>技术细节</h4>" + list(st.details) + "</div>" +
        "<div><h4>证据文件</h4>" + evidenceLinks(st.evidence) + "<h4>指标归属提醒</h4><p>官方 F1@5cm 仅适用于 fused point cloud；Poisson Mesh 与派生 GLB 无官方 F1，人工视觉验收仍为 PARTIAL。</p></div></div>");
      if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); }
    }

    function renderOverview() {
      selected = null;
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Principle / Representation Flow</span><span class="badge active">5 阶段 · 2 条表示分支</span></div>' +
        "<h3>同一重建管线，两种原生表示，两套指标边界</h3>" +
        "<p>从 44 张实拍图像出发恢复相机位姿，然后同时保留 <b>融合点云</b> 与 <b>Poisson Mesh</b> 两条表示分支：官方 F1 只归属于融合点云；Mesh 仅做几何诊断与人工视觉验收，并由离线脚本派生轻量 GLB 预览供 Viewer 加载。点击任一阶段查看输入输出、指标与证据。</p>" +
        "<h4>读取提示</h4>" + list(["播放 / 单步会按 Images → Poses → Point Cloud / Mesh → Evaluation 顺序激活阶段并绘制数据流连线。", "点云与 Mesh 是并列分支，不存在「点云转换成 Mesh」或「Mesh 指标即点云指标」的关系。", "Evaluation 节点保持 PARTIAL：自动指标完成不等于人工验收通过。"], ""));
    }

    function bindMobile() {
      stage.querySelectorAll("[data-rp-mobile]").forEach((b) => b.addEventListener("click", () => { selected = b.dataset.rpMobile; stage.innerHTML = buildMobile(); bindMobile(); renderDetail(selected); }));
    }

    let player = null;
    function applyStep(step) {
      stages.forEach((st, i) => {
        const n = stage.querySelector('.rp-node[data-id="' + st.id + '"]');
        if (n) { n.classList.toggle("is-lit", step > i); n.classList.toggle("is-current", step === i + 1); }
      });
      stage.querySelectorAll(".rp-edge").forEach((edge) => {
        const fromIdx = stages.findIndex((s) => s.id === edge.dataset.from);
        edge.classList.toggle("is-lit", fromIdx >= 0 && step > fromIdx);
      });
    }
    function mount() {
      mobile = el.clientWidth > 0 ? el.clientWidth < 760 : window.innerWidth < 900;
      if (mobile) { stage.innerHTML = buildMobile(); svg = null; bindMobile(); }
      else {
        stage.innerHTML = buildSvg();
        svg = stage.querySelector("svg");
        stage.querySelectorAll(".rp-node").forEach((n) => {
          n.addEventListener("click", () => renderDetail(n.dataset.id));
          n.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderDetail(n.dataset.id); } });
        });
      }
      player.build();
      player.jump(stages.length, reducedMotion() ? "reduced-static" : "paused");
    }
    player = createPlayer({
      root: el, total: stages.length,
      stepLabel: (n) => n === 0 ? "尚未激活" : (stages[n - 1] ? stages[n - 1].title + " · " + stages[n - 1].status : ""),
      applyStep,
      buildTimeline(tl) {
        if (!global.gsap) return;
        stages.forEach((st, i) => {
          const n = stage.querySelector('.rp-node[data-id="' + st.id + '"]');
          if (n) tl.fromTo(n, { opacity: 0.18 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, i + 0.05);
          edges.forEach(([a, b], ei) => {
            if (a !== st.id) return;
            const edge = stage.querySelector('.rp-edge[data-edge-index="' + ei + '"]');
            if (edge) tl.fromTo(edge, { strokeDashoffset: 1, opacity: 0.25 }, { strokeDashoffset: 0, opacity: 1, duration: 0.55, ease: "power1.inOut" }, i + 0.25);
          });
        });
      },
      onReset() { selected = null; renderOverview(); if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); } }
    });
    renderOverview();
    mount();
    if (player.tl) { if (reducedMotion()) player.jump(stages.length, "reduced-static"); else player.play(); }
    const obs = new ResizeObserver(() => {
      const next = el.clientWidth > 0 && el.clientWidth < 760;
      if (next !== mobile) { mobile = next; mount(); }
    });
    obs.observe(el);
    const ctrl = { destroy() { obs.disconnect(); player.destroy(); } };
    controllers.push(ctrl); root.__spController = ctrl; return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 3. System sequence — VS001 collaboration, observed messages vs pending gate
   * ------------------------------------------------------------------------- */
  function mountSequence(root, data) {
    const lanes = data.lanes || [], messages = data.messages || [];
    const vctx = vs204Context(data);
    const laneIndex = new Map(lanes.map((l, i) => [l.id, i]));
    const laneX = (i) => 92 + i * 214;
    const top = 98, stepY = 66, vbH = top + messages.length * stepY + 44;
    const shell = figureShell("sequence", data.title, data.note, "", "", true);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram"), stage = el.querySelector(".sp-stage");
    let mobile = el.clientWidth > 0 ? el.clientWidth < 760 : window.innerWidth < 900;
    let selected = null, svg = null;

    function laneName(l, maxLen) { return String(l.name || "").length > maxLen ? String(l.name).slice(0, maxLen) + "…" : String(l.name || ""); }

    function buildSvg() {
      let s = '<defs><marker id="sq-arr-' + shell.id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#7fb6ff"/></marker>' +
        '<marker id="sq-arr-pending-' + shell.id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#f2b65a"/></marker></defs>';
      // lifelines
      s += '<g class="sq-lifelines">';
      lanes.forEach((l, i) => {
        const x = laneX(i);
        s += '<line class="sq-lifeline" data-lane="' + l.id + '" x1="' + x + '" y1="70" x2="' + x + '" y2="' + (vbH - 20) + '" stroke="rgba(130,170,215,0.2)" stroke-width="1" stroke-dasharray="3 4"/>';
      });
      s += "</g>";
      // lane headers
      s += '<g class="sq-lanes">';
      lanes.forEach((l, i) => {
        const x = laneX(i), tone = toneOf(l.status), w = 190;
        s += '<g class="sq-lane tone-' + tone + '" data-lane="' + l.id + '" tabindex="0" role="button" aria-label="' + esc(l.name + " " + l.status) + '">' +
          '<rect class="sq-lane-box" x="' + (x - w / 2) + '" y="10" width="' + w + '" height="54" rx="8"/>' +
          '<rect x="' + (x - w / 2 + 8) + '" y="10" width="' + (w - 16) + '" height="3" rx="1.5" fill="' + ({ done: "#3ddc97", active: "#38bdf8", wait: "#f2b65a", blocked: "#f87171", planned: "#94a3b8" }[tone]) + '"/>' +
          '<text x="' + x + '" y="32" text-anchor="middle" font-size="12" font-weight="700" class="sq-lane-name">' + esc(laneName(l, 18)) + "</text>" +
          '<text x="' + x + '" y="50" text-anchor="middle" font-size="10" class="sq-lane-status">' + esc(l.layer + " · " + l.status) + "</text></g>";
      });
      s += "</g>";
      // messages
      s += '<g class="sq-messages">';
      messages.forEach((m, i) => {
        const y = top + i * stepY, fi = laneIndex.get(m.from), ti = laneIndex.get(m.to);
        if (fi === undefined || ti === undefined) return;
        const x1 = laneX(fi), x2 = laneX(ti);
        const pending = m.state === "pending";
        const color = pending ? "#f2b65a" : (m.status === "PARTIAL" ? "#f2b65a" : "#7fb6ff");
        const marker = pending ? "sq-arr-pending-" + shell.id : "sq-arr-" + shell.id;
        let pathD, labelX, labelAnchor = "middle";
        if (fi === ti) {
          pathD = "M " + x1 + " " + y + " C " + (x1 + 66) + " " + (y - 16) + ", " + (x1 + 66) + " " + (y + 26) + ", " + (x1 + 4) + " " + (y + 18);
          labelX = x1 + 76; labelAnchor = "start";
        } else {
          const dir = x2 > x1 ? 1 : -1;
          pathD = "M " + (x1 + dir * 8) + " " + (y + 10) + " L " + (x2 - dir * 12) + " " + (y + 10);
          labelX = (x1 + x2) / 2;
        }
        const dash = pending ? ' stroke-dasharray="6 4"' : ' pathLength="1" stroke-dasharray="1"';
        s += '<g class="sq-msg' + (pending ? " is-pending" : "") + '" data-idx="' + i + '" data-id="' + esc(m.id) + '" tabindex="0" role="button" aria-label="' + esc("步骤 " + (i + 1) + "：" + m.label + "（" + m.state_label + "）") + '">' +
          '<rect class="sq-msg-hit" x="10" y="' + (y - 26) + '" width="1220" height="58" fill="transparent"/>' +
          '<path class="sq-arrow" data-msg-index="' + i + '" d="' + pathD + '" fill="none" stroke="' + color + '" stroke-width="1.7"' + dash + ' marker-end="url(#' + marker + ')"/>' +
          '<circle class="sq-dot" cx="' + x1 + '" cy="' + (y + 10) + '" r="3.5" fill="' + color + '"/>' +
          '<text x="' + labelX + '" y="' + (y - 2) + '" text-anchor="' + labelAnchor + '" font-size="11.5" font-weight="600" class="sq-label' + (pending ? " is-pending" : "") + '">' + esc((i + 1) + ". " + m.label) + "</text>" +
          '<text x="' + labelX + '" y="' + (y + 31) + '" text-anchor="' + labelAnchor + '" font-size="10" class="sq-state' + (pending ? " is-pending" : "") + '">' + esc(m.state_label + " · " + (m.status || "")) + "</text>" +
          "</g>";
      });
      s += "</g>";
      return '<svg class="sp-svg sq-svg" viewBox="0 0 1280 ' + vbH + '" role="group" aria-label="VS001 系统协作时序图">' + s + "</svg>";
    }

    function buildMobile() {
      return '<div class="sq-m-list" role="group" aria-label="VS001 协作时序步骤列表">' + messages.map((m, i) => {
        const pending = m.state === "pending";
        return '<button type="button" class="sq-m-item' + (pending ? " is-pending" : "") + '" data-sq-msg="' + esc(m.id) + '">' +
          '<span class="sq-m-num">' + (i + 1) + "</span><span class=\"sq-m-body\"><b>" + esc(m.label) + "</b><small>" + esc(laneName(lanes[laneIndex.get(m.from)] || {}, 16) + " → " + laneName(lanes[laneIndex.get(m.to)] || {}, 16)) + " · " + esc(m.state_label) + "</small></span></button>";
      }).join("") + "</div>";
    }

    function renderMessage(m) {
      if (!m) return;
      selected = m.id;
      const from = lanes[laneIndex.get(m.from)] || {}, to = lanes[laneIndex.get(m.to)] || {};
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Sequence / ' + esc(m.id) + "</span>" + badge(m.state === "pending" ? "WAITING_USER" : (m.status || "DONE"), m.state === "pending" ? "尚未发生 · 等待人工" : m.state_label) + "</div>" +
        "<h3>" + esc(m.label) + "</h3>" +
        '<p><b>交互：</b>' + esc(from.name || m.from) + " → " + esc(to.name || m.to) + "　<b>状态：</b>" + esc(m.state_label) + (m.status ? "（" + esc(m.status) + "）" : "") + "</p>" +
        '<p class="sp-status-note">' + esc(m.summary) + "</p>" +
        '<div class="sp-detail-grid"><div><h4>输入</h4>' + list(m.inputs) + "<h4>输出</h4>" + list(m.outputs) + "</div>" +
        "<div><h4>证据文件</h4>" + evidenceLinks(m.evidence) + "</div></div>");
      if (mobile) stage.querySelectorAll(".sq-m-item").forEach((b) => b.classList.toggle("is-selected", b.dataset.sqMsg === m.id));
      else stage.querySelectorAll(".sq-msg").forEach((g) => g.classList.toggle("is-selected", g.dataset.id === m.id));
    }

    function renderLane(lane) {
      if (!lane) return;
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Lane / ' + esc(lane.layer + " · " + lane.module) + "</span>" + badge(lane.status, lane.status_label) + "</div>" +
        "<h3>" + esc(lane.name) + "</h3>" +
        "<p><b>对应架构模块：</b>" + esc(lane.name_full || lane.module) + "（" + esc(lane.layer) + "）</p>" +
        '<p class="sp-status-note">' + esc(lane.status_explanation || "") + "</p>" +
        "<h4>职责</h4><p>" + esc(lane.role) + "</p>" +
        "<h4>实现代码</h4>" + evidenceLinks(lane.code_files, "仓库中暂无该模块实现代码（规划/延后或阻塞）") +
        "<h4>验收与报告证据</h4>" + evidenceLinks(lane.evidence));
    }

    function renderOverview() {
      selected = null;
      if (vctx.gatePassed || vctx.accepted) {
        setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Sequence / VS001</span><span class="badge done">8 步均已执行 · Stage 2 人工审查完成</span></div>' +
          "<h3>8 步均已执行并完成 Stage 2 人工审查</h3>" +
          "<p>全部 8 步都有真实运行产物或仓库文件作为证据；第 8 步「独立视觉审查决策 VS2-04」已于 " + esc(vctx.date) + " 完成合并后复验并正式接受（<b>" + esc(vctx.humanStatus) + " · 任务 DONE</b>），第 " + esc(vctx.passNums) + " 项为 PASS，第 " + esc(vctx.partialNums) + " 项点云离群点/局部孔洞与原始 Poisson 非水密、GLB 简化等已知限制由负责人正式接受并保留质量 <b>PARTIAL</b>（VS2-05 仍 DEFERRED）。Stage 2 Gate = <b>" + esc(vctx.gate) + "</b>；R-001 仍为 <b>" + esc(vctx.r001Status) + "</b>，Issue #27 与 Issue #4 仍为 OPEN。点击任一消息或泳道查看输入输出与证据。</p>" +
          "<h4>如何读图</h4>" + list(["蓝色实线箭头：有运行证据的已执行交互；若消息结论为 PARTIAL 或处于 pending，则以琥珀色标出带保留或未发生的步骤。", "播放 / 单步按真实时间顺序逐条绘制消息；复位回到第 0 步。", "点击顶部泳道查看对应架构模块的职责、状态与实现代码。"], ""));
        return;
      }
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Sequence / VS001</span><span class="badge wait">7 步已执行 · 人工审查 ' + esc(vctx.humanStatus) + '</span></div>' +
        "<h3>已执行到 Viewer 审查包，VS2-04 当前记录为 " + esc(vctx.humanStatus) + "</h3>" +
        "<p>前 7 步都有真实运行产物或仓库文件作为证据；第 8 步「独立视觉审查决策 VS2-04」当前记录为 <b>" + esc(vctx.humanStatus) + "</b>（" + esc(vctx.date) + "）；Stage 2 Gate = " + esc(vctx.gate) + "、R-001 仍为 " + esc(vctx.r001Status) + "、Issue #27 保持 OPEN。点击任一消息或泳道查看输入输出与证据。</p>" +
        "<h4>如何读图</h4>" + list(["蓝色实线箭头：有运行证据的已执行交互；琥珀色实线箭头：结论带保留（PARTIAL）或尚未完成的人工 Gate。", "播放 / 单步按真实时间顺序逐条绘制消息；复位回到第 0 步。", "点击顶部泳道查看对应架构模块的职责、状态与实现代码。"], ""));
    }

    let player = null;
    function applyStep(step) {
      stage.querySelectorAll(".sq-msg").forEach((g) => {
        const idx = Number(g.dataset.idx);
        g.classList.toggle("is-lit", idx < step);
        g.classList.toggle("is-current", idx === step - 1);
      });
      stage.querySelectorAll(".sq-lane").forEach((g) => {
        const l = g.dataset.lane;
        const activeMsg = messages[Math.max(0, Math.min(messages.length - 1, step - 1))];
        g.classList.toggle("is-active", Boolean(step > 0 && activeMsg && (activeMsg.from === l || activeMsg.to === l)));
      });
    }
    function mount() {
      mobile = el.clientWidth > 0 ? el.clientWidth < 760 : window.innerWidth < 900;
      if (mobile) {
        stage.innerHTML = buildMobile(); svg = null;
        stage.querySelectorAll("[data-sq-msg]").forEach((b) => b.addEventListener("click", () => renderMessage(messages.find((m) => m.id === b.dataset.sqMsg))));
      } else {
        stage.innerHTML = buildSvg(); svg = stage.querySelector("svg");
        stage.querySelectorAll(".sq-msg").forEach((g) => {
          g.addEventListener("click", () => renderMessage(messages[Number(g.dataset.idx)]));
          g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderMessage(messages[Number(g.dataset.idx)]); } });
        });
        stage.querySelectorAll(".sq-lane").forEach((g) => {
          g.addEventListener("click", () => renderLane(lanes.find((l) => l.id === g.dataset.lane)));
          g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderLane(lanes.find((l) => l.id === g.dataset.lane)); } });
        });
      }
      player.build();
      player.jump(messages.length, reducedMotion() ? "reduced-static" : "paused");
    }
    player = createPlayer({
      root: el, total: messages.length,
      stepLabel: (n) => n === 0 ? "尚未开始" : (messages[n - 1] ? messages[n - 1].label : ""),
      applyStep,
      buildTimeline(tl) {
        if (!global.gsap) return;
        messages.forEach((m, i) => {
          const arrow = stage.querySelector('.sq-arrow[data-msg-index="' + i + '"]');
          const g = stage.querySelector('.sq-msg[data-idx="' + i + '"]');
          if (m.state === "pending") {
            if (g) tl.fromTo(g, { opacity: 0.2 }, { opacity: 1, duration: 0.45, ease: "power1.out" }, i);
          } else if (arrow) {
            tl.fromTo(arrow, { strokeDashoffset: 1, opacity: 0.2 }, { strokeDashoffset: 0, opacity: 1, duration: 0.55, ease: "power1.inOut" }, i + 0.08);
            if (g) tl.fromTo(g, { opacity: 0.35 }, { opacity: 1, duration: 0.35 }, i + 0.08);
          }
        });
      },
      onReset() { selected = null; renderOverview(); }
    });
    renderOverview();
    mount();
    if (player.tl) { if (reducedMotion()) player.jump(messages.length, "reduced-static"); else player.play(); }
    const obs = new ResizeObserver(() => {
      const next = el.clientWidth > 0 && el.clientWidth < 760;
      if (next !== mobile) { mobile = next; mount(); }
    });
    obs.observe(el);
    const ctrl = { destroy() { obs.disconnect(); player.destroy(); } };
    controllers.push(ctrl); root.__spController = ctrl; return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 4. State machine — real experiments/tasks positioned on lifecycle states
   * ------------------------------------------------------------------------- */
  function mountStateMachine(root, data) {
    const states = data.states || [], transitions = data.transitions || [];
    const vctx = vs204Context(data);
    const stateById = new Map(states.map((s) => [s.id, s]));
    const colRow = { blocked_license: [0, 0], planned: [1, 0], in_progress: [2, 0], waiting_user: [3, 0], rejected: [0, 1], baseline_only: [1, 1], partial: [2, 1], done: [3, 1] };
    const boxOf = (id) => {
      const cr = colRow[id] || [0, 0];
      return { x: 24 + cr[0] * 302, y: 48 + cr[1] * 294, w: 286, h: 166 };
    };
    const shell = figureShell("state", data.title, data.note, "", "", true);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram"), stage = el.querySelector(".sp-stage");
    let mobile = el.clientWidth > 0 ? el.clientWidth < 760 : window.innerWidth < 900;
    let selected = null, svg = null;

    function trPath(tr) {
      const a = boxOf(tr.from), b = boxOf(tr.to);
      const acx = a.x + a.w / 2, bcx = b.x + b.w / 2, acy = a.y + a.h / 2, bcy = b.y + b.h / 2;
      if (tr.from === "partial" && tr.to === "rejected") {
        return "M " + acx + " " + (a.y + a.h) + " L " + acx + " 556 L " + bcx + " 556 L " + bcx + " " + (b.y + b.h);
      }
      if (a.y === b.y) {
        const right = bcx > acx;
        const sx = right ? a.x + a.w : a.x, tx = right ? b.x : b.x + b.w;
        return "M " + sx + " " + acy + " C " + (sx + (tx - sx) * 0.4) + " " + acy + ", " + (sx + (tx - sx) * 0.6) + " " + bcy + ", " + tx + " " + bcy;
      }
      if (a.x === b.x) {
        const down = b.y > a.y;
        return "M " + acx + " " + (down ? a.y + a.h : a.y) + " L " + bcx + " " + (down ? b.y : b.y + b.h);
      }
      // cross-row: route through the channel between rows (y = 272)
      const ch = 272, s = bcx > acx ? 1 : -1;
      return "M " + acx + " " + (a.y + a.h) + " L " + acx + " " + (ch - 14) + " Q " + acx + " " + ch + " " + (acx + s * 14) + " " + ch +
        " L " + (bcx - s * 14) + " " + ch + " Q " + bcx + " " + ch + " " + bcx + " " + (ch + 14) + " L " + bcx + " " + b.y;
    }

    function buildSvg() {
      const tones = { done: "#3ddc97", active: "#38bdf8", wait: "#f2b65a", blocked: "#f87171", planned: "#94a3b8" };
      let s = "<defs>" + Object.entries(tones).map(([k, c]) => '<marker id="sm-arr-' + k + "-" + shell.id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="' + c + '"/></marker>').join("") + "</defs>";
      // transitions
      s += '<g class="sm-transitions">';
      transitions.forEach((tr, i) => {
        const target = stateById.get(tr.to);
        const tone = target ? target.tone : "planned";
        s += '<path class="sm-tr" data-tr-index="' + i + '" pathLength="1" d="' + trPath(tr) + '" fill="none" stroke="' + tones[tone] + '" stroke-width="1.5" stroke-dasharray="1" marker-end="url(#sm-arr-' + tone + "-" + shell.id + ')"/>';
      });
      s += "</g>";
      // states
      s += '<g class="sm-states">';
      states.forEach((st) => {
        const b = boxOf(st.id), tone = st.tone || toneOf(st.code);
        const items = st.items || [];
        let x = '<g class="sm-node tone-' + tone + (items.length ? " is-occupied" : "") + (["partial", "waiting_user"].includes(st.id) && items.length ? " is-blocking" : "") + '" data-state-id="' + esc(st.id) + '" tabindex="0" role="button" aria-label="' + esc(st.name + " " + st.code + " " + items.length + " 项") + '" transform="translate(' + b.x + "," + b.y + ')">' +
          '<rect class="sm-node-box" width="' + b.w + '" height="' + b.h + '" rx="10"/>' +
          '<text x="16" y="26" font-size="14" font-weight="700" class="sm-name">' + esc(st.name) + "</text>" +
          '<text x="16" y="44" font-size="10.5" class="sm-code">' + esc(st.code) + " · " + esc(st.status_label) + "</text>" +
          '<text x="' + (b.w - 14) + '" y="26" text-anchor="end" font-size="11" class="sm-count">' + items.length + " 项</text>";
        if (items.length) {
          items.slice(0, 3).forEach((it, idx) => {
            const y = 58 + idx * 30;
            x += '<rect x="14" y="' + y + '" width="' + (b.w - 28) + '" height="24" rx="4" class="sm-item-box"/>' +
              '<text x="22" y="' + (y + 16) + '" font-size="10.5" class="sm-item-id">' + esc(it.id) + "</text>" +
              '<text x="' + (b.w - 22) + '" y="' + (y + 16) + '" text-anchor="end" font-size="10" class="sm-item-title">' + esc(String(it.title || it.kind || "").slice(0, 14)) + "</text>";
          });
          if (items.length > 3) x += '<text x="16" y="' + (58 + 3 * 30 + 12) + '" font-size="10" class="sm-more">+' + (items.length - 3) + " 项…</text>";
        } else {
          x += '<text x="16" y="76" font-size="10.5" class="sm-empty">当前无项目落在该状态</text>';
        }
        x += '<rect class="sm-hit" width="' + b.w + '" height="' + b.h + '" fill="transparent"/></g>';
        s += x;
      });
      s += "</g>";
      // stage 2 gate banner
      const gateBannerText = vctx.gatePassed
        ? "Stage 2 Gate = PASSED · VS2-04 审查完成（" + vctx.partialNums + " 项限制保留 PARTIAL，R-001 仍 PARTIAL）"
        : "Stage 2 Gate = " + (data.stage2_gate || vctx.gate) + " · VS2-04 当前为 " + vctx.humanStatus + "（" + vctx.date + " 记录）";
      s += '<g class="sm-gate-banner"><rect x="24" y="582" width="760" height="44" rx="8"/><text x="40" y="609" font-size="11.5" class="sm-gate-text">' + esc(gateBannerText) + "</text></g>";
      return '<svg class="sp-svg sm-svg" viewBox="0 0 1240 646" role="group" aria-label="实验与交付状态机">' + s + "</svg>";
    }

    function buildMobile() {
      return '<div class="sp-m-acc" role="group" aria-label="状态机纵向列表">' + states.map((st) => {
        const open = selected ? selected === st.id : false;
        const items = st.items || [];
        return '<div class="sp-m-layer" data-state="' + st.id + '"><button type="button" class="sp-m-layer-head" data-sm-mobile="' + st.id + '" aria-expanded="' + open + '">' +
          '<span class="sp-dot tone-' + (st.tone || "planned") + '"></span><span class="sp-m-layer-title"><b>' + esc(st.name) + "</b><small>" + esc(st.code) + "</small></span><span class=\"sp-m-layer-meta\">" + items.length + " 项</span></button>" +
          (open ? '<div class="sp-m-layer-body">' + (items.length ? items.map((it) => '<p class="sp-m-node-role"><b>' + esc(it.id) + "</b> · " + esc(it.title || it.kind) + "</p>").join("") : '<p class="sp-m-node-role">当前无项目</p>') + "</div>" : "") + "</div>";
      }).join("") + "</div>";
    }

    function renderState(st) {
      if (!st) return;
      selected = st.id;
      const out = transitions.filter((t) => t.from === st.id);
      const inc = transitions.filter((t) => t.to === st.id);
      const itemsHtml = (st.items || []).length ? "<ul>" + st.items.map((it) => "<li><b>" + esc(it.id) + "</b> · " + esc(it.title || "") + " " + badge(it.status) + "</li>").join("") + "</ul>" : '<p class="sp-detail-empty">当前没有真实项目落在该状态。</p>';
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">State / ' + esc(st.code) + "</span>" + badge(st.code, st.status_label) + "</div>" +
        "<h3>" + esc(st.name) + "</h3>" +
        '<p class="sp-maturity-line">状态语义：' + esc(st.status_label) + "（机器码 " + esc(st.code) + "）。下方条目由注册表 / Backlog 实时解析。</p>" +
        "<h4>当前真实项目（" + (st.items || []).length + "）</h4>" + itemsHtml +
        "<h4>进入条件</h4>" + (inc.length ? "<ul>" + inc.map((t) => "<li>" + esc((stateById.get(t.from) || {}).name || t.from) + " → 本状态：<b>" + esc(t.label) + "</b>（<a href=\"" + esc(repoUrl(t.evidence)) + "\" target=\"_blank\" rel=\"noopener\">" + esc(t.evidence.split("/").pop()) + "</a>）</li>").join("") + "</ul>" : '<p class="sp-detail-empty">起始或外部阻塞状态。</p>') +
        "<h4>离开条件</h4>" + (out.length ? "<ul>" + out.map((t) => "<li>→ " + esc((stateById.get(t.to) || {}).name || t.to) + "：<b>" + esc(t.label) + "</b>（<a href=\"" + esc(repoUrl(t.evidence)) + "\" target=\"_blank\" rel=\"noopener\">" + esc(t.evidence.split("/").pop()) + "</a>）</li>").join("") + "</ul>" : '<p class="sp-detail-empty">当前没有定义离开路径。</p>'));
      if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); }
    }

    function renderOverview() {
      selected = null;
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">State Machine / Project Status</span>' + badge(data.stage2_gate || "NOT_PASSED") + "</div>" +
        (vctx.gatePassed
          ? "<h3>R-001 保持 PARTIAL，VS2-04 审查任务已完成，Stage 2 Gate 已通过</h3>" +
            "<p>状态机不是装饰图：每个状态节点里的编号由 EXPERIMENT-REGISTRY、ACTIVE-BACKLOG 与 HUMAN-ACCEPTANCE 实时解析。VS2-04 已进入 DONE（人工验收 " + esc(vctx.humanStatus) + "，" + esc(vctx.date) + "），PARTIAL 状态节点现仅保留 R-001，DONE 节点包含 VS2-01、VS2-02、VS2-03、VS2-04。PR #41 已合并为 eab52bb、PR #42 已合并为 a16f0d9，合并后复验已完成。</p>" +
            "<h4>当前卡点</h4>" + list(["R-001（PARTIAL）：自动几何指标与真实运行已完成，但人工视觉验收（R-001-VISUAL known_pose / independent_sfm 与 R-001-MESH-GATE）仍带保留。", "H-001 / D-001（BLOCKED_LICENSE）：数据权利审查阻塞，未进入执行。", "C-001（REJECTED）：评审未通过，需要返工，不算平台能力。"], "") +
            "<h4>已正式接受的非阻塞限制</h4><p>VS2-04 第 " + esc(vctx.partialNums) + " 项点云离群点/局部孔洞/0.12m 点径遮挡与原始 Poisson 非水密、不原生渲染、GLB 简化为已知限制，已于 " + esc(vctx.date) + " 由负责人正式接受（质量结论保留 PARTIAL，不阻塞 Stage 2 Gate；VS2-05 仍 DEFERRED，不自动启动）。Issue #27 与 Issue #4 仍为 OPEN，未获单独关闭授权。</p>"
          : "<h3>真实项目当前所在状态：R-001 为 " + esc(vctx.r001Status) + "，VS2-04 为 " + esc(vctx.humanStatus) + "，Stage 2 Gate = " + esc(vctx.gate) + "</h3>" +
            "<p>状态机不是装饰图：每个状态节点里的编号由 EXPERIMENT-REGISTRY、ACTIVE-BACKLOG 与 HUMAN-ACCEPTANCE 实时解析。节点上的「离开条件」写明进入下一状态需要的 Gate 证据；没有满足条件前不得把 PARTIAL 画成 DONE。</p>" +
            "<h4>当前卡点</h4>" + list(["R-001（PARTIAL）：自动几何指标与真实运行已完成，但人工视觉验收（点云与 Mesh gate）仍带保留。", "VS2-04（" + vctx.humanStatus + "，" + vctx.date + " 记录）：Stage 2 Gate 为 " + vctx.gate + "，Issue #27/#4 保持 OPEN。", "H-001 / D-001（BLOCKED_LICENSE）：数据权利审查阻塞，未进入执行。", "C-001（REJECTED）：评审未通过，需要返工，不算平台能力。"], "")) +
        "<h4>如何读图</h4>" + list(["播放 / 单步按迁移条件顺序点亮状态与箭头；点击任一状态查看当前真实项目、进入与离开条件。", "所有带编号的节点条目来自权威注册表，不是示例占位。"], ""));
    }

    function bindMobile() {
      stage.querySelectorAll("[data-sm-mobile]").forEach((b) => b.addEventListener("click", () => renderState(stateById.get(b.dataset.smMobile))));
    }

    let player = null;
    function applyStep(step) {
      const visited = new Set();
      stage.querySelectorAll(".sm-tr").forEach((p) => {
        const idx = Number(p.dataset.trIndex);
        const tr = transitions[idx];
        const lit = idx < step;
        p.classList.toggle("is-lit", lit);
        p.classList.toggle("is-current", idx === step - 1);
        if (lit && tr) { visited.add(tr.from); visited.add(tr.to); }
      });
      stage.querySelectorAll(".sm-node").forEach((n) => {
        n.classList.toggle("is-visited", visited.has(n.dataset.stateId));
        n.classList.toggle("is-current", Boolean(step > 0 && transitions[step - 1] && transitions[step - 1].to === n.dataset.stateId));
      });
    }
    function mount() {
      mobile = el.clientWidth > 0 && el.clientWidth < 760;
      if (mobile) { stage.innerHTML = buildMobile(); svg = null; bindMobile(); }
      else {
        const legend = '<ol class="sm-legend">' + transitions.map((tr, i) => '<li><b>' + (i + 1) + "</b> " + esc((stateById.get(tr.from) || {}).name || tr.from) + " → " + esc((stateById.get(tr.to) || {}).name || tr.to) + "：" + esc(tr.label) + "</li>").join("") + "</ol>";
        stage.innerHTML = '<div class="sm-svg-wrap">' + buildSvg() + "</div>" + legend;
        svg = stage.querySelector("svg");
        stage.querySelectorAll(".sm-node").forEach((n) => {
          n.addEventListener("click", () => renderState(stateById.get(n.dataset.stateId)));
          n.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderState(stateById.get(n.dataset.stateId)); } });
        });
        // numbered badges at transition path midpoints so arrow conditions map to the legend
        const ns = "http://www.w3.org/2000/svg";
        const badgeLayer = document.createElementNS(ns, "g");
        badgeLayer.setAttribute("class", "sm-badges");
        svg.appendChild(badgeLayer);
        stage.querySelectorAll(".sm-tr").forEach((p, i) => {
          try {
            const pt = p.getPointAtLength(p.getTotalLength() * 0.5);
            const c = document.createElementNS(ns, "circle");
            c.setAttribute("cx", pt.x.toFixed(1)); c.setAttribute("cy", pt.y.toFixed(1)); c.setAttribute("r", "10"); c.setAttribute("class", "sm-badge-bg");
            const tx = document.createElementNS(ns, "text");
            tx.setAttribute("x", pt.x.toFixed(1)); tx.setAttribute("y", (pt.y + 3.5).toFixed(1)); tx.setAttribute("text-anchor", "middle"); tx.setAttribute("class", "sm-badge-txt");
            tx.textContent = String(i + 1);
            badgeLayer.appendChild(c); badgeLayer.appendChild(tx);
          } catch (_) {}
        });
      }
      player.build();
      player.jump(transitions.length, reducedMotion() ? "reduced-static" : "paused");
    }
    player = createPlayer({
      root: el, total: transitions.length,
      stepLabel: (n) => n === 0 ? "尚未开始" : (transitions[n - 1] ? ((stateById.get(transitions[n - 1].from) || {}).code || "") + " → " + ((stateById.get(transitions[n - 1].to) || {}).code || "") + "：" + transitions[n - 1].label : ""),
      applyStep,
      buildTimeline(tl) {
        if (!global.gsap) return;
        transitions.forEach((tr, i) => {
          const p = stage.querySelector('.sm-tr[data-tr-index="' + i + '"]');
          if (p) tl.fromTo(p, { strokeDashoffset: 1, opacity: 0.25 }, { strokeDashoffset: 0, opacity: 1, duration: 0.55, ease: "power1.inOut" }, i + 0.05);
          const node = stage.querySelector('.sm-node[data-state-id="' + tr.to + '"]');
          if (node) tl.fromTo(node, { opacity: 0.45 }, { opacity: 1, duration: 0.35 }, i + 0.1);
        });
      },
      onReset() { selected = null; renderOverview(); if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); } }
    });
    renderOverview();
    mount();
    if (player.tl) { if (reducedMotion()) player.jump(transitions.length, "reduced-static"); else player.play(); }
    const obs = new ResizeObserver(() => { const next = el.clientWidth > 0 && el.clientWidth < 760; if (next !== mobile) { mobile = next; mount(); } });
    obs.observe(el);
    const ctrl = { destroy() { obs.disconnect(); player.destroy(); } };
    controllers.push(ctrl); root.__spController = ctrl; return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 5. Spatial bounds — real audit AABB to scale, +Z-up -> +Y-up, outliers
   * ------------------------------------------------------------------------- */
  function mountSpatialBounds(root, data) {
    const sf = data || {};
    const rb = sf.runtime_bounds || {}, qb = sf.core_quantile_bounds || {};
    const fused = rb.fused_ply, poisson = rb.poisson_ply, glb = rb.preview_glb;
    const shell = figureShell("bounds", sf.title || "空间坐标与包围盒", sf.note || "", '<div class="sp-legend"><span class="sp-legend-item">单位：米 · 右手系 · Runtime +Y-up</span></div>', "", true);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram"), stage = el.querySelector(".sp-stage");
    let mobile = el.clientWidth > 0 && el.clientWidth < 760, svg = null, selected = null;

    function buildSvg() {
      const xmin = -60, xmax = 22, zmin = -46, zmax = 16;
      const plotX = 430, plotY = 62, plotW = 740, plotH = 392;
      const sc = Math.min(plotW / (xmax - xmin), plotH / (zmax - zmin));
      const ox = plotX + (plotW - (xmax - xmin) * sc) / 2, oy = plotY + (plotH - (zmax - zmin) * sc) / 2;
      const px = (x) => ox + (x - xmin) * sc, pz = (z) => oy + (z - zmin) * sc;
      const rect = (b) => ({ x: px(b.min[0]), y: pz(b.min[2]), w: (b.max[0] - b.min[0]) * sc, h: (b.max[2] - b.min[2]) * sc });
      let s = "";
      // grid
      s += '<g class="sb-grid">';
      for (let gx = -60; gx <= 20; gx += 10) {
        s += '<line x1="' + px(gx) + '" y1="' + oy + '" x2="' + px(gx) + '" y2="' + (oy + (zmax - zmin) * sc) + '" stroke="rgba(130,170,215,0.1)" stroke-width="1"/>' +
          '<text x="' + px(gx) + '" y="' + (oy + (zmax - zmin) * sc + 18) + '" text-anchor="middle" font-size="9.5" class="sb-tick">' + gx + " m</text>";
      }
      for (let gz = -40; gz <= 10; gz += 10) {
        s += '<line x1="' + ox + '" y1="' + pz(gz) + '" x2="' + (ox + (xmax - xmin) * sc) + '" y2="' + pz(gz) + '" stroke="rgba(130,170,215,0.1)" stroke-width="1"/>' +
          '<text x="' + (ox - 8) + '" y="' + (pz(gz) + 3) + '" text-anchor="end" font-size="9.5" class="sb-tick">' + gz + " m</text>";
      }
      s += '<text x="' + (ox + (xmax - xmin) * sc / 2) + '" y="' + (plotY + plotH + 34) + '" text-anchor="middle" font-size="10.5" class="sb-axis-label">Runtime X（米，向右为正）</text>' +
        '<text x="' + (ox - 40) + '" y="' + (plotY + plotH / 2) + '" text-anchor="middle" font-size="10.5" class="sb-axis-label" transform="rotate(-90 ' + (ox - 40) + " " + (plotY + plotH / 2) + ')">Runtime Z（俯视：向下为正）</text>';
      s += "</g>";

      // source triad (step 1)
      s += '<g class="sb-source sb-step" data-step-group="1">' +
        '<rect x="20" y="54" width="366" height="188" rx="10" class="sb-panel"/>' +
        '<text x="38" y="80" font-size="12" font-weight="700" class="sb-panel-title">1 · 源坐标系：+Z-up</text>' +
        '<text x="38" y="98" font-size="10.5" class="sb-panel-sub">' + esc((sf.source_frame || {}).frame_id || "") + " · 右手 · " + esc((sf.source_frame || {}).unit || "m") + "</text>" +
        '<g transform="translate(106,164)">' +
          '<line x1="0" y1="0" x2="72" y2="0" stroke="#7fb6ff" stroke-width="1.8" marker-end="url(#sb-arr-' + shell.id + ')"/><text x="80" y="4" font-size="11" class="sb-axis-x">+X</text>' +
          '<line x1="0" y1="0" x2="0" y2="-58" stroke="#6fd6c8" stroke-width="1.8" marker-end="url(#sb-arr-' + shell.id + ')"/><text x="4" y="-64" font-size="11" class="sb-axis-y">+Y</text>' +
          '<circle cx="0" cy="0" r="13" fill="none" stroke="#f2b65a" stroke-width="1.6"/><circle cx="0" cy="0" r="4" fill="#f2b65a"/><text x="20" y="26" font-size="11" class="sb-axis-z">+Z 指向观察者（Up）</text>' +
        "</g>" +
        '<text x="240" y="150" font-size="10.5" class="sb-panel-sub">融合点云源 AABB：' + fmtNum(fused.size[0]) + " × " + fmtNum(fused.size[1]) + " × " + fmtNum(fused.size[2]) + " m</text>" +
        '<text x="240" y="168" font-size="10.5" class="sb-panel-sub">Poisson 源 AABB：' + fmtNum(poisson.size[0]) + " × " + fmtNum(poisson.size[1]) + " × " + fmtNum(poisson.size[2]) + " m</text>" +
        '<text x="38" y="224" font-size="10" class="sb-muted">源数据中 Z 是高度轴（7.206 m 为真实层高）。</text>' +
      "</g>";

      // rotation + runtime triad (step 2)
      s += '<g class="sb-rotate sb-step" data-step-group="2">' +
        '<rect x="20" y="256" width="366" height="204" rx="10" class="sb-panel"/>' +
        '<text x="38" y="282" font-size="12" font-weight="700" class="sb-panel-title">2 · Runtime 坐标系：+Y-up</text>' +
        '<text x="38" y="300" font-size="10.5" class="sb-panel-sub">' + esc((sf.runtime_frame || {}).frame_id || "") + " · 右手 · " + esc((sf.runtime_frame || {}).unit || "m") + "</text>" +
        '<g transform="translate(106,394)">' +
          '<line x1="0" y1="0" x2="72" y2="0" stroke="#7fb6ff" stroke-width="1.8" marker-end="url(#sb-arr-' + shell.id + ')"/><text x="80" y="4" font-size="11" class="sb-axis-x">+X</text>' +
          '<line x1="0" y1="0" x2="0" y2="-58" stroke="#6fd6c8" stroke-width="1.8" marker-end="url(#sb-arr-' + shell.id + ')"/><text x="4" y="-64" font-size="11" class="sb-axis-y">+Y（原 +Z）</text>' +
          '<circle cx="0" cy="0" r="13" fill="none" stroke="#f2b65a" stroke-width="1.6"/><line x1="-8" y1="-8" x2="8" y2="8" stroke="#f2b65a" stroke-width="1.4"/><line x1="-8" y1="8" x2="8" y2="-8" stroke="#f2b65a" stroke-width="1.4"/><text x="20" y="26" font-size="11" class="sb-axis-z">+Z 指向屏内（原 −Y）</text>' +
        "</g>" +
        '<text x="236" y="340" font-size="10.5" class="sb-panel-sub">绕 X 轴 −90° 刚体旋转</text>' +
        '<text x="236" y="358" font-size="10.5" class="sb-code">q(wxyz) = [' + fmtNum(sf.rotation_wxyz[0], 4) + ", " + fmtNum(sf.rotation_wxyz[1], 4) + ", 0, 0]</text>" +
        '<text x="236" y="376" font-size="10.5" class="sb-panel-sub">scale = [1, 1, 1] · translation = [0, 0, 0]</text>' +
        '<text x="236" y="394" font-size="10.5" class="sb-panel-sub">scale_status = ' + esc(sf.scale_status || "") + "</text>" +
        '<text x="38" y="442" font-size="9.5" class="sb-muted">源 Z 尺寸 7.206 m = Runtime Y 尺寸 7.206 m（轴向映射已由审计验证）</text>' +
      "</g>";

      // AABB overlay (step 3)
      const rf = rect(fused), rp = rect(poisson), rg = rect(glb);
      s += '<g class="sb-aabb sb-step" data-step-group="3">' +
        '<rect class="sb-box sb-box-fused" data-sb="fused" x="' + rf.x + '" y="' + rf.y + '" width="' + rf.w + '" height="' + rf.h + '" rx="3"/>' +
        '<rect class="sb-box sb-box-poisson" data-sb="poisson" x="' + rp.x + '" y="' + rp.y + '" width="' + rp.w + '" height="' + rp.h + '" rx="3"/>' +
        '<rect class="sb-box sb-box-glb" data-sb="glb" x="' + rg.x + '" y="' + rg.y + '" width="' + rg.w + '" height="' + rg.h + '" rx="3"/>' +
        '<text x="' + (rf.x + 6) + '" y="' + (rf.y - 8) + '" font-size="10.5" class="sb-label-fused">融合点云 AABB：' + fmtNum(fused.size[0]) + " × " + fmtNum(fused.size[2]) + " m</text>" +
        '<text x="' + (rg.x + 6) + '" y="' + (rg.y - 8) + '" font-size="10.5" class="sb-label-glb">Poisson / 派生 GLB AABB：' + fmtNum(glb.size[0]) + " × " + fmtNum(glb.size[2]) + " m（IoU " + fmtNum(sf.iou_glb_poisson, 4) + "）</text>" +
      "</g>";

      // core quantile + outlier callout (step 4)
      const core = { min: [qb.x[0], 0, qb.z[0]], max: [qb.x[1], 0, qb.z[1]] };
      const rc = rect(core);
      s += '<g class="sb-core sb-step" data-step-group="4">' +
        '<rect class="sb-core-rect" data-sb="core" x="' + rc.x + '" y="' + rc.y + '" width="' + rc.w + '" height="' + rc.h + '" rx="3"/>' +
        '<text x="' + (rc.x + 8) + '" y="' + (rc.y + 18) + '" font-size="10" class="sb-label-core">融合点云 1%–99% 分位核心范围</text>' +
        '<path class="sb-callout" d="M ' + (rf.x + 26) + " " + (rf.y + 36) + " Q " + (rf.x - 24) + " " + (rf.y + 76) + " " + (rf.x + 30) + " " + (rf.y + rf.h - 26) + '" fill="none" marker-end="url(#sb-arr-out-' + shell.id + ')"/>' +
        '<text x="' + (rf.x + 12) + '" y="' + (rf.y + rf.h + 18) + '" font-size="10.5" class="sb-label-outlier">' + fmtInt(sf.outlier_count || 0) + " 点（" + (100 * (1 - (sf.inside_fraction || 0))).toFixed(3) + "%）在 GLB AABB 之外，拉大取景范围</text>" +
      "</g>";
      s += '<defs><marker id="sb-arr-' + shell.id + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#9cc9ff"/></marker>' +
        '<marker id="sb-arr-out-' + shell.id + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#f2b65a"/></marker></defs>';
      return '<svg class="sp-svg sb-svg" viewBox="0 0 1200 520" role="group" aria-label="空间坐标与包围盒实测示意图">' + s + "</svg>";
    }

    function buildMobile() {
      return '<div class="sb-mobile">' +
        '<div class="sb-m-row"><small>1 · 源坐标系</small><b>' + esc((sf.source_frame || {}).frame_id || "") + " · +Z-up · " + esc((sf.source_frame || {}).unit || "m") + "</b><p>融合点云 AABB " + fmtNum(fused.size[0]) + " × " + fmtNum(fused.size[1]) + " × " + fmtNum(fused.size[2]) + " m。</p></div>" +
        '<div class="sb-m-row"><small>2 · 刚体旋转到 Runtime</small><b>+Y-up · 绕 X −90° · q=[' + fmtNum(sf.rotation_wxyz[0], 4) + ", " + fmtNum(sf.rotation_wxyz[1], 4) + ", 0, 0]</b><p>scale=[1,1,1]，translation=[0,0,0]；scale_status = " + esc(sf.scale_status || "") + "。</p></div>" +
        '<div class="sb-m-row"><small>3 · 实测包围盒（俯视 X–Z）</small><b>融合 ' + fmtNum(fused.size[0]) + " × " + fmtNum(fused.size[2]) + " m vs GLB " + fmtNum(glb.size[0]) + " × " + fmtNum(glb.size[2]) + " m</b><p>GLB 与源 Poisson AABB IoU " + fmtNum(sf.iou_glb_poisson, 4) + "；与融合点云 AABB IoU " + fmtNum(sf.iou_glb_fused, 4) + "。</p></div>" +
        '<div class="sb-m-row"><small>4 · 为什么总览里主体偏小</small><b>' + fmtInt(sf.outlier_count || 0) + " 点（" + (100 * (1 - (sf.inside_fraction || 0))).toFixed(3) + "%）离群点</b><p>99% 核心范围接近网格；Fit view 使用全部可见对象 AABB，被稀疏离群点拉大。这是真实重建限制，不是变换错误。</p></div>" +
        "</div>";
    }

    function renderDetail(key) {
      const map = {
        fused: ["融合点云 AABB（Runtime）", fused, "包含 0.749% 稀疏离群点；Fit view 取景被拉大。"],
        poisson: ["Poisson PLY AABB（Runtime）", poisson, "源 Mesh 4,820,312 顶点；非水密，无官方 F1。"],
        glb: ["派生 GLB AABB（Runtime）", glb, "由 Poisson 抽稀到 43,873 顶点 / 79,999 三角形，与源 AABB IoU " + fmtNum(sf.iou_glb_poisson, 4) + "。"],
        core: ["融合点云 1%–99% 分位核心范围", { min: [qb.x[0], 0, qb.z[0]], max: [qb.x[1], 0, qb.z[1]], size: [qb.x[1] - qb.x[0], 0, qb.z[1] - qb.z[0]] }, "去除两端各 1% 尾部后的主体范围，说明离群点如何放大 AABB。"]
      };
      const m = map[key];
      if (!m) return;
      selected = key;
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Spatial Audit / ' + esc(key) + '</span><span class="badge active">只读审计</span></div>' +
        "<h3>" + esc(m[0]) + "</h3><p>" + esc(m[2]) + "</p>" +
        '<div class="sp-media-metrics"><div class="sp-mm"><small>min (x, y, z) m</small><b>' + m[1].min.map((v) => fmtNum(v)).join(", ") + "</b></div>" +
        '<div class="sp-mm"><small>max (x, y, z) m</small><b>' + m[1].max.map((v) => fmtNum(v)).join(", ") + "</b></div>" +
        '<div class="sp-mm"><small>尺寸 (x, y, z) m</small><b>' + m[1].size.map((v) => fmtNum(v)).join(", ") + "</b></div>" +
        '<div class="sp-mm"><small>规模</small><b>' + fmtInt(sf.counts.fused) + " 点 / GLB " + fmtInt(sf.counts.glb_triangles) + " 三角形</b></div></div>" +
        "<h4>审计依据</h4>" + evidenceLinks(sf.evidence));
    }

    function renderOverview() {
      selected = null;
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Spatial Audit / VS001</span><span class="badge active">+Z-up → +Y-up</span></div>' +
        "<h3>坐标变换一致，但包围盒差异来自真实重建限制</h3>" +
        "<p>所有数值直接读取 <code>ply-glb-consistency-audit.json</code>：三个对象共享同一刚体变换（绕 X 轴 −90°、单位尺度、零平移），把源 +Z-up 映射为 Runtime +Y-up。预览 GLB 与源 Poisson AABB 只差 ≤ 2.25 cm（IoU " + fmtNum(sf.iou_glb_poisson, 4) + "），但融合点云 AABB 因 25,217 个离群点扩大到 " + fmtNum(fused.size[0]) + " × " + fmtNum(fused.size[2]) + " m，导致 Fit view 取景偏远、主体显小——这是真实数据限制，不是尺度或变换错误。</p>" +
        "<h4>关键审计数值</h4>" +
        '<div class="sp-media-metrics"><div class="sp-mm"><small>融合点在 GLB AABB 内</small><b>' + (100 * sf.inside_fraction).toFixed(3) + "%</b></div>" +
        '<div class="sp-mm"><small>0.5 m 体素重合</small><b>' + (100 * sf.voxel_05_overlap).toFixed(2) + "%</b></div>" +
        '<div class="sp-mm"><small>GLB vs Poisson AABB IoU</small><b>' + fmtNum(sf.iou_glb_poisson, 4) + "</b></div>" +
        '<div class="sp-mm"><small>尺度来源</small><b>' + esc(sf.scale_status || "") + "</b></div></div>" +
        "<h4>可点击图元</h4><p>点击 SVG 中的融合点云 / Poisson / GLB / 核心范围矩形，查看对应实测 min / max / 尺寸。</p>" +
        "<h4>审计证据</h4>" + evidenceLinks(sf.evidence));
    }

    let player = null;
    function applyStep(step) {
      stage.querySelectorAll(".sb-step").forEach((g) => {
        const s = Number(g.dataset.stepGroup);
        g.classList.toggle("is-lit", step >= s);
        g.classList.toggle("is-current", step === s);
      });
    }
    function mount() {
      mobile = el.clientWidth > 0 && el.clientWidth < 760;
      if (mobile) { stage.innerHTML = buildMobile(); svg = null; }
      else {
        stage.innerHTML = buildSvg(); svg = stage.querySelector("svg");
        stage.querySelectorAll("[data-sb]").forEach((r) => {
          r.style.cursor = "pointer";
          r.addEventListener("click", () => renderDetail(r.dataset.sb));
        });
      }
      player.build();
      player.jump(4, reducedMotion() ? "reduced-static" : "paused");
    }
    player = createPlayer({
      root: el, total: 4,
      stepLabel: (n) => ["尚未开始", "源坐标系 +Z-up", "刚体旋转到 +Y-up", "叠加实测 AABB", "核心范围与离群点"][n] || "",
      applyStep,
      buildTimeline(tl) {
        if (!global.gsap) return;
        [1, 2, 3, 4].forEach((g) => {
          const grp = stage.querySelector('.sb-step[data-step-group="' + g + '"]');
          if (grp) tl.fromTo(grp, { opacity: 0.15 }, { opacity: 1, duration: 0.45, ease: "power1.out" }, g - 1 + 0.1);
        });
      },
      onReset() { selected = null; renderOverview(); }
    });
    renderOverview();
    mount();
    if (player.tl) { if (reducedMotion()) player.jump(4, "reduced-static"); else player.play(); }
    const obs = new ResizeObserver(() => { const next = el.clientWidth > 0 && el.clientWidth < 760; if (next !== mobile) { mobile = next; mount(); } });
    obs.observe(el);
    const ctrl = { destroy() { obs.disconnect(); player.destroy(); } };
    controllers.push(ctrl); root.__spController = ctrl; return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 6. Roadmap flow — Stage 0..4 with real gate nodes and stage details
   * ------------------------------------------------------------------------- */
  function mountRoadmapFlow(root, data) {
    const stages = data.stages || [];
    const vctx = vs204Context(Object.assign({}, data, { stages }));
    const doneNums = stages.filter((s) => s.status === "DONE").map((s) => String(s.id).replace("Stage ", ""));
    const nextStage = stages.find((s) => s.status !== "DONE");
    const hasInProgress = stages.some((s) => s.status === "IN_PROGRESS");
    const doneLabel = doneNums.length ? "Stage " + doneNums.join("/") : "尚无阶段";
    const progressLabel = hasInProgress
      ? "当前 " + stages.filter((s) => s.status === "IN_PROGRESS").map((s) => s.id).join("/") + " 进行中"
      : "当前 " + doneLabel + " 已完成" + (nextStage ? " · " + nextStage.id + " 待开工授权" : "");
    const shell = figureShell("roadmap", "阶段路线与 Gate：Stage 0–4", "五个阶段按交付顺序排列，阶段间的菱形是出口 Gate：PASS 表示已有真实证据通过；NOT_PASSED 表示仍有条件未满足（" + progressLabel + "）。点击阶段或 Gate 查看依赖、交付、测试与证据。", "", "", true);
    root.innerHTML = shell.html;
    const el = root.querySelector(".sp-diagram"), stage = el.querySelector(".sp-stage");
    let mobile = el.clientWidth > 0 && el.clientWidth < 760, svg = null, selected = null;

    function gateState(st) {
      if (st.status === "DONE") return { code: "PASS", label: "已通过", tone: "done", glyph: "✓" };
      if (st.status === "IN_PROGRESS") return { code: "NOT_PASSED", label: "尚未通过", tone: "blocked", glyph: "!" };
      return { code: "PLANNED", label: "未开始", tone: "planned", glyph: "·" };
    }

    function wrapWords(text, maxChars, maxLines) {
      const raw = String(text || "").trim();
      if (!raw) return [];
      const tokens = raw.includes(" ") ? raw.split(/\s+/) : Array.from(raw);
      const lines = [];
      let cur = "";
      for (const tok of tokens) {
        const sep = raw.includes(" ") && cur ? " " : "";
        if ((cur + sep + tok).length <= maxChars) { cur = cur + sep + tok; continue; }
        if (cur) { lines.push(cur); cur = ""; }
        if (tok.length > maxChars) {
          for (let i = 0; i < tok.length && lines.length < maxLines; i += maxChars) {
            const chunk = tok.slice(i, i + maxChars);
            if (i + maxChars < tok.length) lines.push(chunk); else cur = chunk;
          }
        } else cur = tok;
        if (lines.length >= maxLines) break;
      }
      if (cur && lines.length < maxLines) lines.push(cur);
      if (lines.length === maxLines) {
        const consumed = lines.join("").replace(/\s/g, "").length;
        if (consumed < raw.replace(/\s/g, "").length) lines[lines.length - 1] = lines[lines.length - 1].slice(0, maxChars - 1) + "…";
      }
      return lines;
    }

    function buildSvg() {
      const tones = { done: "#3ddc97", active: "#38bdf8", wait: "#f2b65a", blocked: "#f87171", planned: "#94a3b8" };
      const W = 196, PITCH = 246, GY = 176, CY = 88, CH = 176;
      let s = "<defs>" + Object.entries(tones).map(([k, c]) => '<marker id="rm-arr-' + k + "-" + shell.id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="' + c + '"/></marker>').join("") + "</defs>";
      s += '<g class="rm-connectors">';
      stages.forEach((st, i) => {
        const x = 20 + i * PITCH, gx = x + W + 25;
        const gs = gateState(st), tone = gs.tone;
        s += '<line class="rm-conn" data-conn="cg-' + i + '" data-conn-step="' + (i + 1) + '" x1="' + (x + W) + '" y1="' + GY + '" x2="' + (gx - 18) + '" y2="' + GY + '" stroke="' + tones[tone] + '" stroke-width="1.6" marker-end="url(#rm-arr-' + tone + "-" + shell.id + ')"/>';
        if (i < stages.length - 1) {
          s += '<line class="rm-conn" data-conn="gn-' + i + '" data-conn-step="' + (i + 2) + '" x1="' + (gx + 18) + '" y1="' + GY + '" x2="' + (x + PITCH) + '" y2="' + GY + '" stroke="' + tones[tone] + '" stroke-width="1.6" marker-end="url(#rm-arr-' + tone + "-" + shell.id + ')"/>';
        }
      });
      s += "</g>";
      s += '<g class="rm-gates">';
      stages.forEach((st, i) => {
        const gx = 20 + i * PITCH + W + 25, gs = gateState(st), tone = gs.tone;
        s += '<g class="rm-gate tone-' + tone + '" data-gate-index="' + i + '" tabindex="0" role="button" aria-label="' + esc(st.id + " Gate " + gs.code) + '">' +
          '<text x="' + gx + '" y="70" text-anchor="middle" font-size="9.5" class="rm-gate-code tone-' + tone + '">' + gs.code + "</text>" +
          '<polygon class="rm-gate-box" points="' + gx + "," + (GY - 18) + " " + (gx + 18) + "," + GY + " " + gx + "," + (GY + 18) + " " + (gx - 18) + "," + GY + '"/>' +
          '<text x="' + gx + '" y="' + (GY + 4) + '" text-anchor="middle" font-size="13" font-weight="700" class="rm-gate-glyph">' + gs.glyph + "</text></g>";
      });
      s += "</g>";
      s += '<g class="rm-stages">';
      stages.forEach((st, i) => {
        const x = 20 + i * PITCH, tone = toneOf(st.status);
        let c = '<g class="rm-stage tone-' + tone + (st.status === "IN_PROGRESS" ? " is-current-stage" : "") + '" data-stage-index="' + i + '" tabindex="0" role="button" aria-label="' + esc(st.id + " " + st.title + " " + st.status) + '" transform="translate(' + x + "," + CY + ')">' +
          '<rect class="rm-stage-box" width="' + W + '" height="' + CH + '" rx="10"/>' +
          '<rect x="0" y="0" width="4" height="' + CH + '" rx="2" fill="' + tones[tone] + '"/>' +
          '<text x="16" y="26" font-size="11" font-weight="700" class="rm-stage-id">' + esc(String(st.id).toUpperCase()) + "</text>" +
          '<text x="' + (W - 12) + '" y="26" text-anchor="end" font-size="9" class="rm-stage-status tone-' + tone + '">' + esc(st.status) + "</text>";
        wrapWords(st.title, 16, 2).forEach((ln, li) => { c += '<text x="16" y="' + (48 + li * 16) + '" font-size="12" font-weight="700" class="rm-stage-title">' + esc(ln) + "</text>"; });
        wrapWords(st.goal, 18, 2).forEach((ln, li) => { c += '<text x="16" y="' + (90 + li * 15) + '" font-size="10.2" class="rm-stage-goal">' + esc(ln) + "</text>"; });
        c += '<text x="16" y="' + (CH - 28) + '" font-size="10" class="rm-stage-meta">' + esc(st.status_label) + " · " + esc(st.status) + "</text>" +
          '<text x="16" y="' + (CH - 12) + '" font-size="9.5" class="rm-stage-meta">交付 ' + ((st.deliverables || []).length) + " 项 · 测试 " + ((st.tests || []).length) + " 项</text>" +
          '<rect class="rm-hit" width="' + W + '" height="' + CH + '" fill="transparent"/></g>';
        s += c;
      });
      s += "</g>";
      return '<svg class="sp-svg rm-svg" viewBox="0 0 1260 300" role="group" aria-label="Stage 0 至 Stage 4 交付路线与 Gate">' + s + "</svg>";
    }

    function buildMobile() {
      return '<div class="sp-m-acc" role="group" aria-label="阶段路线纵向列表">' + stages.map((st, i) => {
        const open = selected === st.id, gs = gateState(st);
        return '<div class="sp-m-layer" data-stage="' + esc(st.id) + '"><button type="button" class="sp-m-layer-head" data-rm-mobile="' + esc(st.id) + '" aria-expanded="' + open + '">' +
          '<span class="sp-layer-code">S' + i + '</span><span class="sp-m-layer-title"><b>' + esc(st.id + " · " + st.title) + "</b><small>" + esc(st.status_label + " · " + st.status + " · Gate " + gs.code) + '</small></span><span class="sp-m-layer-meta">' + esc(st.status) + "</span></button>" +
          (open ? '<div class="sp-m-layer-body"><p class="sp-m-node-role">' + esc(st.goal) + "</p></div>" : "") + "</div>";
      }).join("") + "</div>";
    }

    function renderStage(st) {
      if (!st) return;
      selected = st.id;
      const gs = gateState(st);
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Roadmap / ' + esc(st.id) + "</span>" + badge(st.status, st.status_label) + "</div>" +
        "<h3>" + esc(st.id + " · " + st.title) + "</h3>" +
        '<p class="sp-status-note">' + esc(st.status_explanation || "") + "</p>" +
        '<div class="sp-detail-grid"><div><h4>为什么做</h4><p>' + esc(st.goal) + "</p><p>" + esc(st.why || "") + "</p>" +
        "<h4>关键工作</h4>" + list(st.work) + "<h4>主要交付</h4>" + list(st.deliverables) + "<h4>测试与验证</h4>" + list(st.tests) + "</div>" +
        "<div><h4>出口 Gate：" + esc(gs.code + " · " + gs.label) + "</h4><p>" + esc(st.gate || "") + "</p>" +
        "<h4>前置依赖</h4>" + list(st.depends_on) + "<h4>输入与模块</h4>" + list(st.inputs) + list(st.modules) +
        "<h4>证据</h4>" + list(st.evidence) + "<h4>许可 / 风险 / 不做</h4><p>" + esc(st.license || "") + "</p>" + list(st.risks) + list(st.not_scope) +
        ((st.sources || []).length ? "<h4>权威来源</h4>" + evidenceLinks(st.sources) : "") + "</div></div>");
      if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); }
    }

    function renderGate(st, idx) {
      const gs = gateState(st);
      selected = st.id;
      let gateNote;
      if (st.status === "DONE" && st.id === "Stage 2") {
        gateNote = "Gate 是出口条件而不是进度条装饰。Stage 2 已完成（DONE），出口 Gate = PASS：通过范围是 VS001 只读审查切片，VS2-04 人工审查任务已完成（" + vctx.humanStatus + "，" + vctx.date + "，第 " + vctx.passNums + " 项 PASS）；第 " + vctx.partialNums + " 项点云/Mesh 已知限制已由负责人正式接受并保留质量 PARTIAL，R-001（known_pose / independent_sfm 与 Mesh gate）仍为 " + vctx.r001Status + "，Issue #27 与 Issue #4 保持 OPEN。VS2-05/06 仍 DEFERRED，Stage 3/4 未获准开工。";
      } else if (st.status === "DONE") {
        gateNote = "Gate 是出口条件而不是进度条装饰。" + st.id + " 已完成（DONE），出口条件已有真实证据通过（" + gs.code + "）。";
      } else if (st.status === "IN_PROGRESS") {
        gateNote = "Gate 是出口条件而不是进度条装饰。" + st.id + " 仍在进行中，出口条件尚未全部满足（Gate = NOT_PASSED），需在完成审查与负责人决策后再评估。";
      } else {
        gateNote = "Gate 是出口条件而不是进度条装饰。" + st.id + " 当前为 " + st.status + "（规划方向），未获准开工；只有前置阶段完成并经项目负责人明确批准后才可启动。";
      }
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Gate after ' + esc(st.id) + "</span>" + badge(gs.code === "PASS" ? "DONE" : gs.code === "NOT_PASSED" ? "NOT_PASSED" : "PLANNED", gs.label) + "</div>" +
        "<h3>" + esc(st.id) + " 出口 Gate：" + esc(gs.code) + "</h3>" +
        "<p><b>阶段状态：</b>" + esc(st.status + " · " + st.status_label) + "</p>" +
        '<p class="sp-status-note">' + esc(st.gate || "") + "</p>" +
        "<h4>Gate 证据</h4>" + list(st.evidence) +
        "<h4>说明</h4><p>" + esc(gateNote) + "</p>");
    }

    function renderOverview() {
      selected = null;
      const nextText = nextStage ? nextStage.id + " 待开工授权" : "全部阶段已完成";
      const badgeClass = hasInProgress ? "badge active" : "badge done";
      const overviewNote = !hasInProgress
        ? "Stage 0/1 已完成契约与真实包构建/接入；Stage 2（VS001 真实场景审查）已完成，VS2-01–04 均为 DONE，VS2-04 人工审查于 " + vctx.date + " 记录为 " + vctx.humanStatus + "，Stage 2 Gate = PASS（已通过）。第 " + vctx.partialNums + " 项点云/Mesh 已知限制已正式接受并保留质量 PARTIAL，R-001 仍为 PARTIAL，VS2-05/06 仍 DEFERRED，Issue #27 与 Issue #4 保持 OPEN；Stage 3/4 仅为规划方向（PLANNED），未获准开工，需负责人明确授权后方可启动。"
        : "Stage 0–4 按依赖顺序推进，当前进行中阶段为 " + stages.filter((s) => s.status === "IN_PROGRESS").map((s) => s.id).join("、") + "（Stage 2 Gate = " + vctx.gate + "）；未完成的 PLANNED 阶段仅为规划方向，不代表已获准开工。";
      setDetail(el, '<div class="sp-detail-head"><span class="sp-detail-id">Roadmap / Stage 0–4</span><span class="' + badgeClass + '">' + esc(hasInProgress ? "当前阶段进行中 · " + vctx.gate : "当前 " + doneLabel + " 已完成 · " + nextText) + '</span></div>' +
        "<h3>路线以垂直切片推进，每个阶段都必须有真实场景、模块与证据</h3>" +
        "<p>" + esc(overviewNote) + "</p>" +
        "<h4>如何读图</h4>" + list(["播放 / 单步按 Stage 0 → 4 顺序点亮阶段并绘制 Gate 连线；菱形颜色表示 PASS / NOT_PASSED / PLANNED。", "点击阶段卡片查看工作、交付、测试、依赖、许可、风险与不做事项；点击菱形查看该 Gate 的出口条件与证据。", "移动端为可展开纵向列表。"], ""));
    }

    function bindMobile() {
      stage.querySelectorAll("[data-rm-mobile]").forEach((b) => b.addEventListener("click", () => renderStage(stages.find((s) => s.id === b.dataset.rmMobile))));
    }

    let player = null;
    function applyStep(step) {
      stage.querySelectorAll(".rm-stage").forEach((g) => {
        const i = Number(g.dataset.stageIndex);
        g.classList.toggle("is-lit", i < step);
        g.classList.toggle("is-current", i === step - 1);
      });
      stage.querySelectorAll(".rm-gate").forEach((g) => {
        const i = Number(g.dataset.gateIndex);
        g.classList.toggle("is-lit", i < step);
      });
      stage.querySelectorAll(".rm-conn").forEach((c) => {
        c.classList.toggle("is-lit", step >= Number(c.dataset.connStep || 0));
      });
    }
    function mount() {
      mobile = el.clientWidth > 0 && el.clientWidth < 760;
      if (mobile) { stage.innerHTML = buildMobile(); svg = null; bindMobile(); }
      else {
        stage.innerHTML = buildSvg(); svg = stage.querySelector("svg");
        stage.querySelectorAll(".rm-stage").forEach((g) => {
          g.addEventListener("click", () => renderStage(stages[Number(g.dataset.stageIndex)]));
          g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderStage(stages[Number(g.dataset.stageIndex)]); } });
        });
        stage.querySelectorAll(".rm-gate").forEach((g) => {
          g.addEventListener("click", () => renderGate(stages[Number(g.dataset.gateIndex)], Number(g.dataset.gateIndex)));
          g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); renderGate(stages[Number(g.dataset.gateIndex)], Number(g.dataset.gateIndex)); } });
        });
      }
      player.build();
      player.jump(stages.length, reducedMotion() ? "reduced-static" : "paused");
    }
    player = createPlayer({
      root: el, total: stages.length,
      stepLabel: (n) => n === 0 ? "尚未开始" : (stages[n - 1] ? stages[n - 1].id + " " + stages[n - 1].title + " · " + stages[n - 1].status : ""),
      applyStep,
      buildTimeline(tl) {
        if (!global.gsap) return;
        stages.forEach((st, i) => {
          const g = stage.querySelector('.rm-stage[data-stage-index="' + i + '"]');
          if (g) tl.fromTo(g, { opacity: 0.15 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, i + 0.05);
          const gate = stage.querySelector('.rm-gate[data-gate-index="' + i + '"]');
          if (gate) tl.fromTo(gate, { opacity: 0.15 }, { opacity: 1, duration: 0.35 }, i + 0.2);
        });
      },
      onReset() { selected = null; renderOverview(); if (mobile) { stage.innerHTML = buildMobile(); bindMobile(); } }
    });
    renderOverview();
    mount();
    if (player.tl) { if (reducedMotion()) player.jump(stages.length, "reduced-static"); else player.play(); }
    const obs = new ResizeObserver(() => { const next = el.clientWidth > 0 && el.clientWidth < 760; if (next !== mobile) { mobile = next; mount(); } });
    obs.observe(el);
    const ctrl = { destroy() { obs.disconnect(); player.destroy(); } };
    controllers.push(ctrl); root.__spController = ctrl; return ctrl;
  }

  global.KynorbitPrinciples = {
    mountGeometryCompare, mountRepresentationFlow, mountSequence, mountStateMachine, mountSpatialBounds, mountRoadmapFlow,
    destroyAll() { controllers.forEach((c) => { try { c.destroy(); } catch (_) {} }); controllers.length = 0; }
  };
})(typeof window !== "undefined" ? window : globalThis);
