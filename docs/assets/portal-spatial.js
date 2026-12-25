/* Kynorbit Portal V3 Correction — GSAP Diagram Engine (blueprint sample pages)
 * Exposes window.KynorbitSpatial = { mountLoop, mountArchitecture, mountPipeline, destroyAll }.
 * Real GSAP timelines (vendored GSAP 3.13.0), SVG stroke drawing, path-following particles,
 * play/pause/step/replay/reset controls, node detail inspectors, layer focus and reduced-motion support.
 */
(function (global) {
  "use strict";

  const REPO_BLOB = "https://github.com/Vin535LFJ/Kynorbit/blob/master/";
  const REPO_TREE = "https://github.com/Vin535LFJ/Kynorbit/tree/master/";
  const controllers = [];
  let uidCounter = 0;

  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[ch]));

  function repoLinkUrl(path) {
    const p = String(path || "");
    if (/^https?:\/\//.test(p)) return p;
    return (p.endsWith("/") || !/\.[a-z0-9]+$/i.test(p.split("/").pop()) ? REPO_TREE : REPO_BLOB) + p;
  }

  function toneOf(status) {
    const s = String(status || "UNKNOWN").toUpperCase();
    if (["DONE", "ACCEPTED", "PASS", "METRIC_VERIFIED"].includes(s)) return "done";
    if (["IN_PROGRESS", "ACTIVE"].includes(s)) return "active";
    if (["WAITING_USER", "PARTIAL", "BASELINE_ONLY", "READY"].includes(s)) return "wait";
    if (["REJECTED", "BLOCKED", "BLOCKED_LICENSE", "FAILED", "NOT_PASSED"].includes(s)) return "blocked";
    return "planned";
  }

  function statusDotColor(status) {
    return {
      done: "#3ddc97", active: "#38bdf8", wait: "#f2b65a", blocked: "#f87171", planned: "#94a3b8"
    }[toneOf(status)];
  }

  function badgeHtml(status, label) {
    const s = String(status || "UNKNOWN").toUpperCase();
    const text = label || s.replaceAll("_", " ");
    return '<span class="badge ' + toneOf(s) + '" data-status="' + esc(s) + '">' + esc(text) +
      (text !== s ? '<span class="badge-code">' + esc(s) + "</span>" : "") + "</span>";
  }

  function reducedMotion() {
    return Boolean(global.matchMedia && global.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function listItems(items) {
    return (items && items.length)
      ? "<ul>" + items.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>"
      : '<p class="sp-detail-empty">暂无记录</p>';
  }

  function evidenceHtml(paths) {
    if (!paths || !paths.length) return '<p class="sp-detail-empty">暂无记录</p>';
    return '<div class="sp-evidence">' + paths.map((path) => {
      const clean = String(path);
      return '<a href="' + esc(repoLinkUrl(clean)) + '" target="_blank" rel="noopener" title="' + esc(clean) + '">' + esc(clean.split("/").filter(Boolean).pop()) + "</a>";
    }).join("") + "</div>" + '<p class="sp-evidence-paths">' + paths.map((p) => "<span>" + esc(p) + "</span>").join("") + "</p>";
  }

  function svgArrowDef(id, color) {
    return '<marker id="' + id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
      '<path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="' + color + '"/></marker>';
  }

  /* Shared diagram shell with delegated controls */
  function buildShell(root, opts) {
    const id = "sp-" + (++uidCounter);
    root.innerHTML =
      '<div class="sp-diagram" id="' + id + '" data-sp-diagram="' + esc(opts.kind) + '" data-engine="' + (global.gsap ? "gsap" : "css-fallback") + '" data-step="0" data-state="idle">' +
        '<div class="sp-head"><div><h2>' + esc(opts.title) + '</h2><p>' + esc(opts.note || "") + '</p></div>' +
          '<div class="sp-legend" aria-label="状态图例">' +
            [["DONE / 完成", "done"], ["ACTIVE / 活动中", "active"], ["PARTIAL / WAITING", "wait"], ["REJECTED / BLOCKED", "blocked"], ["PLANNED", "planned"]].map((pair) =>
              '<span class="sp-legend-item"><i class="sp-dot tone-' + pair[1] + '"></i>' + esc(pair[0]) + "</span>").join("") +
          "</div></div>" +
        '<div class="sp-toolbar" role="group" aria-label="时间轴与视图控制">' +
          '<button type="button" class="sp-btn" data-action="play" aria-pressed="false">播放</button>' +
          '<button type="button" class="sp-btn" data-action="pause">暂停</button>' +
          '<button type="button" class="sp-btn" data-action="step">单步</button>' +
          '<button type="button" class="sp-btn" data-action="replay">重播</button>' +
          '<button type="button" class="sp-btn" data-action="reset">复位</button>' +
          (opts.extraToolbar || "") +
          '<span class="sp-progress" aria-live="polite"></span>' +
        "</div>" +
        '<div class="sp-body' + (opts.withSide ? " sp-side-body" : "") + '">' +
          '<div class="sp-stage"></div>' +
          (opts.withSide ? '<aside class="sp-side"><div class="sp-detail" aria-live="polite"></div></aside>' : "") +
        "</div>" +
        (opts.withSide ? "" : '<div class="sp-detail-full"><div class="sp-detail" aria-live="polite"></div></div>') +
        '<details class="sp-a11y"><summary>文字版节点清单（无动画也可读取全部节点状态）</summary><ul class="sp-a11y-list">' +
          (opts.a11yItems || []).map((item) => "<li><b>" + esc(item.label) + "</b>：" + esc(item.status) + "</li>").join("") +
        "</ul></details>" +
      "</div>";

    return {
      id,
      diagramEl: root.querySelector(".sp-diagram"),
      stageEl: root.querySelector(".sp-stage"),
      detailEl: root.querySelector(".sp-detail"),
      progressEl: root.querySelector(".sp-progress")
    };
  }

  /* Reusable GSAP timeline controller; step i completes at integer timeline time i */
  function createTimelineEngine(cfg) {
    const gsap = global.gsap || null;
    const { diagramEl, progressEl } = cfg.shell;
    const total = cfg.total;
    let tl = null;
    let playheadTween = null;
    let stepping = false;
    let lastStep = -1;
    let displayStep = 0;
    let particleTweens = [];
    let particleLayer = null;
    let destroyed = false;

    function setParticles(run) {
      particleTweens.forEach((tween) => { if (run) tween.play(); else tween.pause(); });
    }

    function buildParticles(paths) {
      particleTweens.forEach((t) => t.kill());
      particleTweens = [];
      if (particleLayer && particleLayer.parentNode) particleLayer.parentNode.removeChild(particleLayer);
      particleLayer = null;
      if (!gsap || !paths.length) return;
      const ns = "http://www.w3.org/2000/svg";
      const layer = document.createElementNS(ns, "g");
      layer.setAttribute("class", "sp-particle-layer");
      cfg.getSvg().appendChild(layer);
      particleLayer = layer;
      paths.forEach((path, index) => {
        const circle = document.createElementNS(ns, "circle");
        circle.setAttribute("r", index % 2 === 0 ? "3.2" : "2.4");
        circle.setAttribute("class", "sp-particle");
        layer.appendChild(circle);
        const startOffset = (index * 0.21) % 1;
        const state = { p: startOffset };
        const len = path.getTotalLength();
        const place = () => {
          const frac = ((state.p % 1) + 1) % 1;
          const pt = path.getPointAtLength(frac * len);
          circle.setAttribute("cx", pt.x.toFixed(2));
          circle.setAttribute("cy", pt.y.toFixed(2));
        };
        place();
        const tween = gsap.to(state, {
          p: startOffset + 1,
          duration: 2.4 + (index % 3) * 0.4,
          ease: "none",
          repeat: -1,
          paused: true,
          onUpdate: place
        });
        particleTweens.push(tween);
      });
    }

    function updateProgressUi(step) {
      displayStep = step;
      const label = cfg.stepLabel ? cfg.stepLabel(step) : "";
      diagramEl.dataset.step = String(step);
      diagramEl.dataset.total = String(total);
      progressEl.textContent = "步骤 " + step + " / " + total + (label ? "：" + label : "");
    }

    function applyStepClasses(step, state) {
      cfg.applyClasses(step, state);
      lastStep = step;
    }

    function syncFromTimeline() {
      if (destroyed || !tl) return;
      const raw = tl.time();
      const step = Math.min(total, Math.max(0, Math.floor(raw + 1e-4)));
      if (!stepping) updateProgressUi(step);
      const effectiveStep = stepping ? displayStep : step;
      applyStepClasses(effectiveStep, diagramEl.dataset.state);
      if (cfg.onTick) cfg.onTick(effectiveStep, diagramEl.dataset.state);
    }

    function rebuildTimeline() {
      killPlayheadTween();
      if (tl) tl.kill();
      tl = null;
      lastStep = -1;
      if (gsap) {
        tl = gsap.timeline({
          paused: true,
          onUpdate: syncFromTimeline,
          onComplete: function () {
            if (destroyed || diagramEl.dataset.state !== "playing") return;
            diagramEl.dataset.state = "complete";
            setPlayUi(false);
            setParticles(false);
            syncFromTimeline();
          }
        });
        cfg.buildTimeline(tl);
        // Zero-duration callback anchor guarantees exact duration === total.
        tl.call(function () {}, null, total);
      }
    }

    function killPlayheadTween() {
      if (playheadTween) {
        playheadTween.kill();
        playheadTween = null;
      }
      stepping = false;
    }

    function jumpTo(step, stateName) {
      killPlayheadTween();
      const state = stateName || "paused";
      diagramEl.dataset.state = state;
      if (tl) {
        tl.pause();
        tl.time(step, false);
      }
      setPlayUi(false);
      updateProgressUi(step);
      applyStepClasses(step, state);
    }

    function setPlayUi(playing) {
      const playBtn = diagramEl.querySelector('[data-action="play"]');
      if (playBtn) {
        playBtn.classList.toggle("is-playing", playing);
        playBtn.setAttribute("aria-pressed", String(playing));
      }
    }

    function play() {
      killPlayheadTween();
      if (reducedMotion() || !tl) {
        setParticles(false);
        jumpTo(total, "reduced-static");
        if (cfg.onFinal) cfg.onFinal();
        return;
      }
      if (tl.time() >= total - 0.001) {
        tl.time(0, false);
        lastStep = -1;
      }
      diagramEl.dataset.state = "playing";
      setPlayUi(true);
      tl.timeScale(1.2);
      tl.play();
      setParticles(true);
      syncFromTimeline();
    }

    function pause() {
      killPlayheadTween();
      if (tl) tl.pause();
      setParticles(false);
      diagramEl.dataset.state = "paused";
      setPlayUi(false);
      syncFromTimeline();
    }

    function step() {
      killPlayheadTween();
      if (tl) tl.pause();
      setParticles(false);
      setPlayUi(false);
      const current = Math.min(total, Number(diagramEl.dataset.step || 0));
      const next = current >= total ? 1 : current + 1;
      updateProgressUi(next);
      applyStepClasses(next, "stepping");
      if (cfg.onStepPreview) cfg.onStepPreview(next - 1);
      if (reducedMotion() || !tl) {
        if (tl) tl.time(next, false);
        diagramEl.dataset.state = "paused";
        applyStepClasses(next, "paused");
        return;
      }
      const proxy = { t: tl.time() };
      stepping = true;
      diagramEl.dataset.state = "stepping";
      playheadTween = gsap.to(proxy, {
        t: next,
        duration: 0.32,
        ease: "power2.out",
        onUpdate: function () { if (tl) tl.time(proxy.t, false); },
        onComplete: function () {
          stepping = false;
          playheadTween = null;
          diagramEl.dataset.state = "paused";
          if (tl) tl.time(next, false);
          updateProgressUi(next);
          applyStepClasses(next, "paused");
          if (cfg.onTick) cfg.onTick(next, "paused");
        }
      });
    }

    function replay() {
      killPlayheadTween();
      if (cfg.onReplayStart) cfg.onReplayStart();
      if (reducedMotion() || !tl) {
        jumpTo(total, "reduced-static");
        return;
      }
      diagramEl.dataset.state = "playing";
      setPlayUi(true);
      tl.pause(0);
      tl.timeScale(1.2);
      tl.play(0);
      setParticles(true);
      syncFromTimeline();
    }

    function reset() {
      pause();
      jumpTo(0, "idle");
      if (cfg.onReset) cfg.onReset();
    }

    function runAction(action) {
      if (action === "play") play();
      else if (action === "pause") pause();
      else if (action === "step") step();
      else if (action === "replay") replay();
      else if (action === "reset") reset();
      else if (cfg.onExtraAction) cfg.onExtraAction(action);
    }

    return {
      get tl() { return tl; },
      get particles() { return particleTweens; },
      buildParticles,
      rebuild: rebuildTimeline,
      play, pause, step, replay, reset, runAction, jumpTo, sync: syncFromTimeline,
      destroy() {
        destroyed = true;
        killPlayheadTween();
        particleTweens.forEach((t) => t.kill());
        particleTweens = [];
        if (particleLayer && particleLayer.parentNode) particleLayer.parentNode.removeChild(particleLayer);
        if (tl) tl.kill();
      }
    };
  }

  function bindShellEvents(shell, handlers) {
    shell.diagramEl.addEventListener("click", (event) => {
      const actionEl = event.target.closest("[data-action]");
      if (actionEl && shell.diagramEl.contains(actionEl)) {
        event.preventDefault();
        handlers.action(actionEl.dataset.action);
        return;
      }
      const mediaTab = event.target.closest("[data-media-tab]");
      if (mediaTab) {
        event.preventDefault();
        if (handlers.mediaTab) handlers.mediaTab(mediaTab.dataset.mediaTab);
        return;
      }
      const nodePick = event.target.closest("[data-select-node]");
      if (nodePick) {
        event.preventDefault();
        if (handlers.node) handlers.node(nodePick.dataset.selectNode);
      }
    });

    shell.stageEl.addEventListener("click", (event) => {
      const layerTag = event.target.closest(".sp-layer-tag");
      if (layerTag && handlers.layer) { handlers.layer(layerTag.dataset.layerId); return; }
      const node = event.target.closest(".sp-node");
      if (node && handlers.node) handlers.node(node.dataset.id);
    });

    shell.stageEl.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      const layerTag = event.target.closest(".sp-layer-tag");
      if (layerTag && handlers.layer) { event.preventDefault(); handlers.layer(layerTag.dataset.layerId); return; }
      const node = event.target.closest(".sp-node");
      if (node && handlers.node) { event.preventDefault(); handlers.node(node.dataset.id); }
    });
  }

  function observeLayout(stageEl, onChange) {
    if (typeof ResizeObserver === "undefined") return { disconnect() {} };
    let timer = null;
    const observer = new ResizeObserver(() => {
      if (timer) clearTimeout(timer);
      timer = setTimeout(onChange, 140);
    });
    observer.observe(stageEl);
    return { disconnect() { observer.disconnect(); if (timer) clearTimeout(timer); } };
  }

  /* -------------------------------------------------------------------------
   * 1. Home — Core Work Loop (circular closed loop, 7 status-bound stations)
   * ------------------------------------------------------------------------- */
  function mountLoop(root, data) {
    const nodes = data.nodes || [];
    const total = nodes.length;
    const center = data.center || { label: "Stage 2", status: "IN_PROGRESS", sub: "Gate NOT_PASSED" };
    const shell = buildShell(root, {
      kind: "loop",
      title: data.title || "Kynorbit 核心工作闭环",
      note: data.note || "",
      withSide: false,
      a11yItems: nodes.map((n) => ({ label: n.name, status: n.status + " " + n.status_label }))
    });
    let mobile = window.innerWidth < 760;
    let selectedId = nodes[0] ? nodes[0].id : null;

    function layout() {
      if (mobile) {
        const top = 96, gap = 88;
        return {
          vbW: 420, vbH: top + gap * (total - 1) + 58,
          boxW: 230, boxH: 54,
          pts: nodes.map((_, i) => ({ x: 132, y: top + i * gap }))
        };
      }
      const cx = 560, cy = 340, rx = 345, ry = 228;
      const pts = nodes.map((_, i) => {
        const angle = (-90 + i * 360 / total) * Math.PI / 180;
        return { x: cx + rx * Math.cos(angle), y: cy + ry * Math.sin(angle), angle };
      });
      return { vbW: 1120, vbH: 680, cx, cy, rx, ry, boxW: 168, boxH: 60, pts };
    }

    function buildSvgMarkup() {
      const L = layout();
      const arrowMain = "arr-loop-" + shell.id, arrowRet = "arr-loop-ret-" + shell.id;
      let inner = "<defs>" + svgArrowDef(arrowMain, "#3d8bff") + svgArrowDef(arrowRet, "#f97316") + "</defs>";

      if (!mobile) {
        inner += '<g class="sp-hub-ornament" aria-hidden="true">' +
          '<circle cx="' + L.cx + '" cy="' + L.cy + '" r="' + (L.ry - 78) + '" fill="none" stroke="#2a3d55" stroke-width="1" stroke-dasharray="3 5"/>';
        inner += '<ellipse cx="' + L.cx + '" cy="' + L.cy + '" rx="' + L.rx + '" ry="' + L.ry + '" fill="none" stroke="#1b2b3f" stroke-width="1"/>';
        inner += '<g class="sp-hub-ticks">';
        for (let deg = 0; deg < 360; deg += 15) {
          const rad = deg * Math.PI / 180;
          const r1 = L.ry - 68, r2 = deg % 45 === 0 ? L.ry - 55 : L.ry - 60;
          inner += '<line x1="' + (L.cx + r1 * Math.cos(rad)).toFixed(1) + '" y1="' + (L.cy + r1 * Math.sin(rad) * 0.86).toFixed(1) +
            '" x2="' + (L.cx + r2 * Math.cos(rad)).toFixed(1) + '" y2="' + (L.cy + r2 * Math.sin(rad) * 0.86).toFixed(1) + '" stroke="#4c6480" stroke-width="1"/>';
        }
        inner += "</g></g>";
      }

      inner += '<g class="sp-loop-edges">';
      for (let i = 0; i < total; i += 1) {
        const next = (i + 1) % total;
        const isReturn = i === total - 1;
        let d;
        if (!mobile) {
          const a = L.pts[i].angle, b = L.pts[next].angle;
          const startAng = a + 0.33;
          let endAng = b - 0.33;
          if (endAng <= startAng) endAng += Math.PI * 2;
          const x1 = L.cx + L.rx * Math.cos(startAng), y1 = L.cy + L.ry * Math.sin(startAng);
          const x2 = L.cx + L.rx * Math.cos(endAng), y2 = L.cy + L.ry * Math.sin(endAng);
          d = "M " + x1.toFixed(1) + " " + y1.toFixed(1) + " A " + L.rx + " " + L.ry + " 0 0 1 " + x2.toFixed(1) + " " + y2.toFixed(1);
        } else if (isReturn) {
          d = "M 102 " + (L.pts[i].y + 12) + " L 32 " + (L.pts[i].y + 12) + " L 32 " + L.pts[0].y + " L 100 " + L.pts[0].y;
        } else {
          d = "M " + L.pts[i].x + " " + (L.pts[i].y + 29) + " L " + L.pts[next].x + " " + (L.pts[next].y - 31);
        }
        inner += '<path class="sp-edge sp-flow-seg' + (isReturn ? " sp-return-seg" : "") + '" data-index="' + i + '" pathLength="1" d="' + d + '" style="stroke-dasharray:1" marker-end="url(#' + (isReturn ? arrowRet : arrowMain) + ')"/>';
      }
      if (!mobile) {
        const lx = L.cx + (L.rx + 46) * Math.cos(-2.02), ly = L.cy + (L.ry + 34) * Math.sin(-2.02);
        inner += '<text x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="end" font-size="11" fill="#f97316" font-weight="700">反馈修正闭环</text>';
      } else {
        const last = L.pts[total - 1], first = L.pts[0];
        inner += '<text x="18" y="' + ((first.y + last.y) / 2) + '" transform="rotate(-90 18 ' + ((first.y + last.y) / 2) + ')" text-anchor="middle" font-size="11" fill="#f97316" font-weight="700">迭代反馈回到目标</text>';
      }
      inner += "</g>";

      // Hub: central multi-ring status dial (desktop) or top engineering status plate (mobile)
      if (mobile) {
        inner += '<g class="sp-hub sp-hub-plate">' +
          '<rect x="14" y="16" width="392" height="52" rx="6" fill="#3d8bff"/>' +
          '<text class="sp-hub-text" x="30" y="39" font-size="16">' + esc(center.label) + '</text>' +
          '<text class="sp-hub-text" x="30" y="57" font-size="11">' + esc(center.status) + '</text>' +
          '<text class="sp-hub-sub" x="392" y="45" text-anchor="end">' + esc(center.sub) + "</text></g>";
      } else {
        inner += '<g class="sp-hub" transform="translate(' + L.cx + ',' + L.cy + ')">' +
          '<circle r="86" fill="#0c1828" stroke="#3d8bff" stroke-width="1.4" stroke-dasharray="4 4"/>' +
          '<circle class="sp-hub-ring" r="66"/>' +
          '<text class="sp-hub-text" y="-12" text-anchor="middle" font-size="22">' + esc(center.label) + "</text>" +
          '<text class="sp-hub-text" y="9" text-anchor="middle" font-size="12">' + esc(center.status) + "</text>" +
          '<text class="sp-hub-sub" y="28" text-anchor="middle">' + esc(center.sub) + "</text>" +
          "</g>";
      }

      inner += '<g class="sp-loop-nodes">';
      nodes.forEach((node, i) => {
        const p = L.pts[i];
        inner += '<g class="sp-node tone-' + toneOf(node.status) + '" data-id="' + esc(node.id) + '" tabindex="0" role="button" aria-label="' + esc(node.name + " " + node.status) + '" transform="translate(' + (p.x - L.boxW / 2).toFixed(1) + ',' + (p.y - L.boxH / 2).toFixed(1) + ')">' +
          '<rect class="sp-node-box" width="' + L.boxW + '" height="' + L.boxH + '" rx="6"/>' +
          '<circle cx="17" cy="21" r="5" fill="' + statusDotColor(node.status) + '"/>' +
          '<text class="sp-node-title" x="30" y="25" font-size="13">' + esc(node.name) + "</text>" +
          '<text class="sp-node-status" x="16" y="45">' + esc(node.status) + "</text>" +
          '<text x="' + (L.boxW - 12) + '" y="45" text-anchor="end" font-family="monospace" font-size="12" fill="#9bb2c9">0' + (i + 1) + "</text>" +
          '<rect x="0" y="0" width="' + L.boxW + '" height="' + L.boxH + '" fill="transparent" style="pointer-events:all"/>' +
          "</g>";
      });
      inner += "</g>";

      return '<svg class="sp-svg sp-svg-loop" data-orientation="' + (mobile ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="' + esc(data.title || "Kynorbit 核心工作闭环") + '">' + inner + "</svg>";
    }

    let svgEl = null;
    let engine = null;

    function renderDetail(node) {
      if (!node) return;
      selectedId = node.id;
      shell.detailEl.innerHTML =
        '<div class="sp-detail-grid">' +
          '<div><div class="sp-detail-head"><span class="sp-detail-id">Loop node / ' + esc(node.id) + '</span><span class="badge ' + toneOf(node.status) + '" data-status="' + esc(node.status) + '">' + esc(node.status_label || node.status) + "：" + esc(node.status) + "</span></div>" +
          "<h3>" + esc(node.name) + "</h3>" +
          '<p><b>职责：</b>' + esc(node.role) + "</p>" +
          '<p class="sp-status-note">' + esc(node.status_explanation || "") + "</p>" +
          '<p class="sp-field-title">证据来源</p>' + evidenceHtml(node.evidence) + "</div>" +
          '<div><p class="sp-field-title">输入</p>' + listItems(node.inputs) + '<p class="sp-field-title">输出</p>' + listItems(node.outputs) + "</div>" +
        "</div>";
      shell.diagramEl.dataset.selected = node.id;
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => el.classList.toggle("is-selected", el.dataset.id === node.id));
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".sp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "待启动" : (nodes[Math.min(total, step) - 1] || {}).name || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const nodeEls = Array.from(shell.stageEl.querySelectorAll(".sp-node"));
        const edgeEls = Array.from(shell.stageEl.querySelectorAll(".sp-flow-seg"));
        nodeEls.forEach((el) => { gsap.set(el, { opacity: 0.42 }); });
        edgeEls.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        nodes.forEach((_, i) => {
          tl.to(nodeEls[i], { opacity: 1, duration: 0.45, ease: "power2.out" }, i);
          if (edgeEls[i]) tl.to(edgeEls[i], { strokeDashoffset: 0, duration: 0.85, ease: "power1.inOut" }, i + 0.1);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".sp-node").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".sp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step));
      },
      onReset() { if (nodes[0]) renderDetail(nodes[0]); }
    });

    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => { const n = nodes.find((x) => x.id === id); if (n) renderDetail(n); }
    });

    mountSvg();
    if (nodes[0]) renderDetail(nodes[0]);
    if (engine.tl) {
      if (reducedMotion()) engine.jumpTo(total, "reduced-static");
      else engine.play();
    } else {
      engine.jumpTo(total, "static-fallback");
    }

    const observer = observeLayout(shell.stageEl, () => {
      const nextMobile = window.innerWidth < 760;
      if (nextMobile !== mobile) {
        const wasPlaying = shell.diagramEl.dataset.state === "playing";
        mobile = nextMobile;
        mountSvg();
        if (reducedMotion()) engine.jumpTo(total, "reduced-static");
        else if (wasPlaying) engine.play();
        else engine.jumpTo(Number(shell.diagramEl.dataset.step || 0), "paused");
        renderDetail(nodes.find((n) => n.id === selectedId) || nodes[0]);
      }
    });

    const ctrl = { destroy() { observer.disconnect(); engine.destroy(); } };
    controllers.push(ctrl);
    root.__bpController = ctrl;
    return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 2. Architecture — Layered Topology Map (no isometric slabs; real topology)
   * ------------------------------------------------------------------------- */
  function wrapChars(text, width) {
    const s = String(text || "");
    const lines = [];
    for (let i = 0; i < s.length && lines.length < 2; i += width) lines.push(s.slice(i, i + width));
    if (s.length > width * 2) lines[1] = lines[1].slice(0, width - 1) + "…";
    return lines;
  }

  function mountArchitecture(root, data) {
    const layers = data.layers || [];
    const total = layers.length;
    const shell = buildShell(root, {
      kind: "architecture",
      title: data.title || "六层技术架构：分层拓扑与真实依赖",
      note: data.note || "",
      withSide: false,
      extraToolbar: '<button type="button" class="sp-btn" data-action="toggle-deps" aria-pressed="true">依赖连线</button>',
      a11yItems: layers.flatMap((layer) => layer.modules.map((m) => ({ label: layer.id + " / " + m.name, status: m.status })))
    });
    const moduleIndex = new Map();
    layers.forEach((layer, li) => layer.modules.forEach((m) => moduleIndex.set(m.id, Object.assign({ layerId: layer.id, layerName: layer.name, layerIndex: li }, m))));
    let mobile = shell.stageEl.clientWidth > 0 ? shell.stageEl.clientWidth < 720 : window.innerWidth < 860;
    let selectedId = null;
    let focusLayerId = null; // non-null = other layers collapsed (expanded accordion focus)
    let depsShown = true;
    let L = null;
    let currentVb = { x: 0, y: 0, w: 0, h: 0 };
    let vbTween = null;

    function layout() {
      const vbW = 1220;
      const tagX = 24, tagW = 170, bandX = 214, bandW = 970;
      const layerBoxes = {}, nodePos = {};
      let y = 30;
      layers.forEach((layer, i) => {
        const collapsed = Boolean(focusLayerId && layer.id !== focusLayerId);
        const h = collapsed ? 34 : 112;
        layerBoxes[layer.id] = { x: bandX, y, w: bandW, h, cy: y + h / 2, tagX, tagW, collapsed, bottom: y + h };
        if (!collapsed) {
          const n = layer.modules.length;
          const innerLeft = bandX + 18, innerW = bandW - 34;
          const w = Math.min(150, (innerW - (n - 1) * 14) / n);
          const gap = n > 1 ? Math.min(14, (innerW - n * w) / (n - 1)) : 0;
          const rowW = n * w + (n - 1) * gap;
          const startX = innerLeft + (innerW - rowW) / 2;
          layer.modules.forEach((m, j) => {
            const x = startX + j * (w + gap), ny = y + 34, nh = 56;
            nodePos[m.id] = { x, y: ny, w, h: nh, cx: x + w / 2, cy: ny + nh / 2 };
          });
        }
        y += h + 30;
      });
      return { vbW, vbH: y + 6, layerBoxes, nodePos };
    }

    function buildSvgMarkup() {
      L = layout();
      currentVb = { x: 0, y: 0, w: L.vbW, h: L.vbH };
      const arrowMain = "arr-t-main-" + shell.id, arrowFb = "arr-t-fb-" + shell.id, arrowCon = "arr-t-con-" + shell.id;
      let s = "<defs>" + svgArrowDef(arrowMain, "#3d8bff") + svgArrowDef(arrowFb, "#f97316") + svgArrowDef(arrowCon, "#8b7cf6") + "</defs>";

      // Subtle horizontal reference lines in gaps (technical datum lines)
      s += '<g class="sp-datum" aria-hidden="true">';
      layers.forEach((layer, i) => {
        const b = L.layerBoxes[layer.id];
        s += `<line x1="${b.tagX}" y1="${b.bottom + 15}" x2="${L.vbW - 34}" y2="${b.bottom + 15}" stroke="rgba(125,160,200,0.05)" stroke-width="1"/>`;
      });
      s += "</g>";

      // Layer bands + left tags
      s += '<g class="sp-bands">';
      layers.forEach((layer) => {
        const b = L.layerBoxes[layer.id];
        s += `<g class="sp-band${b.collapsed ? " is-collapsed" : ""}" data-layer="${layer.id}">` +
          `<rect class="sp-band-bg" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="10"/>` +
          `<rect class="sp-band-divider" x="${b.x + 8}" y="${b.y + (b.collapsed ? 6 : 12)}" width="${b.w - 16}" height="0"/>` +
          `<text x="${b.x + 22}" y="${b.y + (b.collapsed ? 22 : 20)}" class="sp-band-caption" font-size="11">${b.collapsed ? esc(layer.modules.length + " 个模块已折叠 · 点击左侧标签展开") : esc(layer.modules.length + " MODULES")}</text></g>`;
      });
      s += "</g>";

      s += '<g class="sp-layer-tags">';
      layers.forEach((layer) => {
        const b = L.layerBoxes[layer.id];
        const x = b.tagX, y = b.y, w = b.tagW, h = b.h;
        const isFocus = focusLayerId === layer.id;
        if (b.collapsed) {
          s += `<g class="sp-layer-tag${isFocus ? " is-focus" : ""}" data-layer-id="${layer.id}" tabindex="0" role="button" aria-label="展开层 ${layer.id} ${esc(layer.name)}">` +
            `<rect class="sp-layer-tag-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="8"/>` +
            `<text x="${x + 12}" y="${y + 22}" class="sp-layer-code" font-size="13" font-weight="700">${layer.id}</text>` +
            `<text x="${x + 46}" y="${y + 22}" class="sp-layer-mini-name" font-size="11">${esc(layer.name.length > 14 ? layer.name.slice(0, 14) : layer.name)}</text>` +
            `<rect class="sp-layer-hit" x="${x}" y="${y}" width="${w}" height="${h}" fill="transparent"/></g>`;
          return;
        }
        const roleLines = wrapChars(layer.role, 14);
        s += `<g class="sp-layer-tag is-open${isFocus ? " is-focus" : ""}" data-layer-id="${layer.id}" tabindex="0" role="button" aria-expanded="true" aria-label="聚焦层 ${layer.id} ${esc(layer.name)}">` +
          `<rect class="sp-layer-tag-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="10"/>` +
          `<text x="${x + 12}" y="${y + 24}" class="sp-layer-code" font-size="14" font-weight="700">${layer.id}</text>` +
          `<text x="${x + w - 12}" y="${y + 24}" text-anchor="end" font-size="11" class="sp-layer-count">${layer.modules.length} 模块</text>` +
          `<text x="${x + 12}" y="${y + 45}" class="sp-layer-name" font-size="${layer.name.length > 21 ? 11 : 12}" font-weight="700">${esc(layer.name)}</text>` +
          roleLines.map((line, ri) => `<text x="${x + 12}" y="${y + 63 + ri * 15}" class="sp-layer-role" font-size="11">${esc(line)}</text>`).join("") +
          `<rect class="sp-layer-hit" x="${x}" y="${y}" width="${w}" height="${h}" fill="transparent"/></g>`;
      });
      s += "</g>";

      // Module depends_on topology curves (subtle by default; emphasized on selection)
      s += '<g class="sp-deps' + (depsShown ? "" : " is-hidden") + '">';
      layers.forEach((layer) => layer.modules.forEach((m) => {
        (m.depends_on || []).forEach((depId) => {
          const a = L.nodePos[depId], b = L.nodePos[m.id];
          if (!a || !b) return;
          const liA = (moduleIndex.get(depId) || {}).layerIndex || 0;
          const liB = (moduleIndex.get(m.id) || {}).layerIndex || 0;
          let d, kind = "adj";
          if (liA === liB) {
            kind = "same";
            const arcH = Math.min(22, 6 + Math.abs(b.cx - a.cx) * 0.06);
            d = `M ${a.cx.toFixed(1)} ${a.y} C ${a.cx.toFixed(1)} ${(a.y - arcH).toFixed(1)}, ${b.cx.toFixed(1)} ${(b.y - arcH).toFixed(1)}, ${b.cx.toFixed(1)} ${b.y}`;
          } else {
            const up = a.cy < b.cy;
            const sy = up ? a.y + a.h : a.y, ty = up ? b.y : b.y + b.h;
            const dy = Math.abs(ty - sy);
            kind = Math.abs(liB - liA) > 1 ? "far" : "adj";
            d = `M ${a.cx.toFixed(1)} ${sy.toFixed(1)} C ${a.cx.toFixed(1)} ${(sy + (up ? dy * 0.45 : -dy * 0.45)).toFixed(1)}, ${b.cx.toFixed(1)} ${(ty - (up ? dy * 0.45 : -dy * 0.45)).toFixed(1)}, ${b.cx.toFixed(1)} ${ty.toFixed(1)}`;
          }
          s += `<path class="sp-dep-edge dep-${kind}" data-from="${depId}" data-to="${m.id}" d="${d}" fill="none" stroke="#6f8ea8" stroke-width="1"/>`;
        });
      }));
      s += "</g>";

      // Cross-layer flow edges: main flow (left bus U-conduits), feedback (right), constraint (far left)
      s += '<g class="sp-arch-main-edges">';
      const mainLabels = [];
      (data.edges || []).forEach((edge) => {
        const fromBox = L.layerBoxes[edge.from], toBox = L.layerBoxes[edge.to];
        if (!fromBox || !toBox) return;
        let d, extra = "", marker = arrowMain;
        if (edge.feedback) {
          extra = " sp-edge-feedback"; marker = arrowFb;
          const xr = 1202;
          d = `M ${fromBox.x + fromBox.w} ${fromBox.cy} L ${xr} ${fromBox.cy} L ${xr} ${toBox.cy} L ${fromBox.x + fromBox.w} ${toBox.cy}`;
        } else if (edge.dashed) {
          extra = " sp-edge-dashed"; marker = arrowCon;
          const xl = 10;
          d = `M ${fromBox.tagX} ${fromBox.cy} L ${xl} ${fromBox.cy} L ${xl} ${toBox.cy} L ${fromBox.tagX} ${toBox.cy}`;
        } else {
          const bx = 204;
          d = `M ${fromBox.x + 12} ${fromBox.bottom} L ${bx} ${fromBox.bottom} L ${bx} ${toBox.y} L ${fromBox.x + 12} ${toBox.y}`;
          const midY = (fromBox.bottom + toBox.y) / 2 + 4;
          mainLabels.push(`<text x="226" y="${midY}" class="sp-flow-label" font-size="11">${esc(edge.label)}</text>`);
        }
        if (extra) {
          s += `<path class="sp-edge sp-flow-seg${extra}" data-from="${edge.from}" data-to="${edge.to}" d="${d}" style="stroke-dasharray:7 5" marker-end="url(#${marker})"/>`;
        } else {
          s += `<path class="sp-edge sp-flow-seg${extra}" data-from="${edge.from}" data-to="${edge.to}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${marker})"/>`;
        }
      });
      s += mainLabels.join("");
      s += "</g>";

      // Module nodes (compact, information-first)
      s += '<g class="sp-arch-nodes">';
      layers.forEach((layer) => {
        if (L.layerBoxes[layer.id].collapsed) return;
        layer.modules.forEach((m, j) => {
          const p = L.nodePos[m.id];
          const title = m.short || m.name;
          s += `<g class="sp-node tone-${toneOf(m.status)}" data-id="${esc(m.id)}" data-layer="${layer.id}" tabindex="0" role="button" aria-label="${esc(m.name + " " + m.status)}" transform="translate(${p.x.toFixed(1)},${p.y.toFixed(1)})">` +
            `<rect class="sp-node-box" width="${p.w.toFixed(1)}" height="${p.h}" rx="8"/>` +
            `<circle cx="14" cy="20" r="4" fill="${statusDotColor(m.status)}"/>` +
            `<text class="sp-node-title" x="24" y="24" font-size="13" font-weight="600">${esc(title)}</text>` +
            `<text class="sp-node-status" x="14" y="45" font-size="11">${esc(m.status)}</text>` +
            `<rect class="sp-node-hit" x="0" y="0" width="${p.w.toFixed(1)}" height="${p.h}" fill="transparent"/></g>`;
        });
      });
      s += "</g>";

      return '<svg class="sp-svg sp-svg-architecture" data-orientation="desktop" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="Kynorbit 六层 Layered Topology Map">' + s + "</svg>";
    }

    // Mobile expandable vertical layer accordion (HTML, real data)
    function buildMobileMarkup() {
      const openId = focusLayerId || layers[0].id;
      return '<div class="sp-m-acc" data-orientation="mobile" role="group" aria-label="六层架构纵向可展开分层">' +
        layers.map((layer) => {
          const open = layer.id === openId;
          return `<div class="sp-m-layer" data-layer="${layer.id}">` +
            `<button type="button" class="sp-m-layer-head" data-m-layer="${layer.id}" aria-expanded="${open}">` +
              `<span class="sp-layer-code">${layer.id}</span><span class="sp-m-layer-title"><b>${esc(layer.name)}</b><small>${esc(layer.role)}</small></span>` +
              `<span class="sp-m-layer-meta">${layer.modules.length} 模块</span></button>` +
            (open ? `<div class="sp-m-layer-body">` + layer.modules.map((m) =>
              `<button type="button" class="sp-m-node tone-${toneOf(m.status)}${m.id === selectedId ? " is-selected" : ""}" data-m-node="${m.id}"><span class="sp-m-node-name"><i class="sp-dot tone-${toneOf(m.status)}"></i>${esc(m.short || m.name)}</span><span class="sp-m-node-status">${esc(m.status)}</span></button>` +
              `<p class="sp-m-node-role">${esc(m.role)}</p>`
            ).join("") + "</div>" : "") +
          "</div>";
        }).join("") + "</div>";
    }

    function highlightDependencies(id) {
      const m = moduleIndex.get(id);
      const related = new Set();
      if (m) (m.depends_on || []).forEach((d) => related.add(d));
      const dependents = [];
      moduleIndex.forEach((candidate) => {
        if ((candidate.depends_on || []).includes(id)) { related.add(candidate.id); dependents.push(candidate.id); }
      });
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => {
        const nid = el.dataset.id;
        el.classList.toggle("is-dim", Boolean(m && nid !== id && !related.has(nid)));
      });
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        const match = m && (edge.dataset.to === id || edge.dataset.from === id);
        edge.classList.toggle("is-emphasis", Boolean(match));
        edge.classList.toggle("is-dim", Boolean(m && !match));
      });
      return { dependencies: m ? (m.depends_on || []) : [], dependents };
    }

    function clearModuleHighlight() {
      shell.stageEl.querySelectorAll(".sp-dep-edge.is-emphasis, .sp-dep-edge.is-dim").forEach((el) => el.classList.remove("is-emphasis", "is-dim"));
      shell.stageEl.querySelectorAll(".sp-node.is-dim").forEach((el) => el.classList.remove("is-dim"));
    }

    function renderDetail(id) {
      const m = moduleIndex.get(id);
      if (!m) return;
      selectedId = id;
      const rel = highlightDependencies(id);
      const depButtons = (list) => list.length
        ? '<div class="sp-dep-buttons">' + list.map((did) => {
            const target = moduleIndex.get(did);
            return '<button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(did) + '">' + esc(target ? (target.short || target.name) : did) + "</button>";
          }).join("") + "</div>"
        : '<p class="sp-detail-empty">无直接依赖</p>';
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">' + esc(m.layerId + " / " + m.id) + "</span>" + badgeHtml(m.status, m.status_label) + "</div>" +
        "<h3>" + esc(m.name) + "</h3>" +
        '<div class="sp-detail-grid"><div>' +
          '<p><b>所属层：</b>' + esc(m.layerId + " / " + m.layerName) + "</p>" +
          "<h4>职责</h4><p>" + esc(m.role) + "</p>" +
          '<p class="sp-status-note">' + esc(m.status_explanation || m.status_note || "") + "</p>" +
          "<h4>输入</h4>" + listItems(m.inputs) +
          "<h4>输出</h4>" + listItems(m.outputs) + "</div>" +
          "<div><h4>上游依赖（点击跳转并高亮拓扑）</h4>" + depButtons(rel.dependencies) +
          "<h4>下游依赖本模块</h4>" + depButtons(rel.dependents) +
          "<h4>证据与契约文件</h4>" + evidenceHtml(m.evidence) + "</div></div>";
      shell.diagramEl.dataset.selected = id;
      shell.stageEl.querySelectorAll(".sp-node, .sp-m-node").forEach((el) => el.classList.toggle("is-selected", (el.dataset.id || el.dataset.mNode) === id));
    }

    function renderOverview() {
      const counts = {};
      moduleIndex.forEach((m) => { counts[m.status] = (counts[m.status] || 0) + 1; });
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">Topology / L0 至 L5</span><span class="badge active">Layered Topology Map</span></div>' +
        "<h3>25 个模块 / 31 条真实依赖</h3>" +
        "<p>每层横向排列真实模块：层号与职责在左侧标签，连接线比节点更轻。点击模块查看输入、输出、上下游依赖与证据；点击左侧层标签展开并只看该层（其余层折叠），再次点击或复位恢复全部六层。</p>" +
        "<h4>真实模块状态分布</h4>" +
        '<div class="sp-media-metrics">' + Object.entries(counts).map(([s, n]) => '<div class="sp-mm"><small>' + esc(s) + '</small><b>' + n + " 个模块</b></div>").join("") + "</div>" +
        "<h4>线型约定</h4>" + listItems([
          "蓝色实线（左侧通道）：跨层主数据流（目标与约束 → 执行 → 原生资产 → 场景包 → Runtime → 评价）。",
          "橙色虚线（右侧外环）：L5 至 L1 修复与重跑反馈闭环。",
          "紫色虚线（最左外环）：L0 至 L5 验收目标约束。",
          "细灰曲线：模块 depends_on；选中模块后相关依赖高亮为冰青色。顶部“依赖连线”按钮可整体开关依赖曲线。"
        ]);
    }

    function renderLayerDetail(layer) {
      if (!layer) return;
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">Layer / ' + esc(layer.id) + '</span><span class="badge active">已展开本层</span></div>' +
        "<h3>" + esc(layer.id) + "：" + esc(layer.name) + "</h3>" +
        '<p class="sp-status-note">' + esc(layer.role || "") + "</p>" +
        "<h4>本层模块（" + layer.modules.length + "）</h4>" +
        '<div class="sp-dep-buttons">' + layer.modules.map((m) => {
          const cur = moduleIndex.get(m.id) || m;
          return '<button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(m.id) + '">' + esc(cur.short || cur.name) + "：" + esc(cur.status) + "</button>";
        }).join("") + "</div>" +
        '<p class="sp-detail-empty">再次点击层标签、双击空白画布或点击“复位”可展开全部六层。</p>';
    }

    function applyClasses(step) {
      layers.forEach((layer, li) => {
        const lit = li < step, cur = step > 0 && li === step - 1;
        shell.stageEl.querySelectorAll(`.sp-band[data-layer="${layer.id}"]`).forEach((band) => {
          band.classList.toggle("is-lit", lit);
          band.classList.toggle("is-current", cur);
        });
        layer.modules.forEach((m) => {
          const nodeEl = shell.stageEl.querySelector(`.sp-node[data-id="${m.id}"]`);
          if (nodeEl) {
            nodeEl.classList.toggle("is-lit", lit);
            nodeEl.classList.toggle("is-current", cur);
          }
        });
      });
      shell.stageEl.querySelectorAll(".sp-arch-main-edges .sp-flow-seg").forEach((edgeEl) => {
        if (edgeEl.classList.contains("sp-edge-feedback") || edgeEl.classList.contains("sp-edge-dashed")) return;
        const fromIdx = layers.findIndex((l) => l.id === edgeEl.dataset.from);
        edgeEl.classList.toggle("is-lit", fromIdx >= 0 && fromIdx < step);
      });
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((dep) => {
        const fromLayer = (moduleIndex.get(dep.dataset.from) || {}).layerIndex || 0;
        dep.classList.toggle("is-lit", fromLayer < step);
      });
    }

    let svgEl = null;
    let engine = null;

    function applyVb() {
      if (svgEl) svgEl.setAttribute("viewBox", currentVb.x.toFixed(1) + " " + currentVb.y.toFixed(1) + " " + currentVb.w.toFixed(1) + " " + currentVb.h.toFixed(1));
    }

    function tweenViewBox(target, animate) {
      const gsap = global.gsap;
      if (vbTween) vbTween.kill();
      if (animate && gsap && !reducedMotion()) {
        vbTween = gsap.to(currentVb, { x: target.x, y: target.y, w: target.w, h: target.h, duration: 0.35, ease: "power2.out", onUpdate: applyVb });
      } else {
        Object.assign(currentVb, target);
        applyVb();
      }
    }

    function mountSvg(preserveStep) {
      const keepStep = typeof preserveStep === "number" ? preserveStep : Number(shell.diagramEl.dataset.step || 0);
      if (mobile) {
        shell.stageEl.innerHTML = buildMobileMarkup();
        svgEl = null;
        bindMobileLayerHeads();
        engine.rebuild();
        engine.buildParticles([]);
        engine.jumpTo(keepStep || total, reducedMotion() ? "reduced-static" : "paused");
        return;
      }
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".sp-arch-main-edges .sp-flow-seg:not(.sp-edge-feedback):not(.sp-edge-dashed)")));
      engine.jumpTo(keepStep, reducedMotion() ? "reduced-static" : "paused");
      if (selectedId) renderDetail(selectedId);
      else if (focusLayerId) renderLayerDetail(layers.find((l) => l.id === focusLayerId));
    }

    function bindMobileLayerHeads() {
      shell.stageEl.querySelectorAll("[data-m-layer]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.mLayer;
          focusLayerId = focusLayerId === id ? null : id;
          shell.diagramEl.dataset.focusLayer = focusLayerId || "";
          shell.stageEl.innerHTML = buildMobileMarkup();
          bindMobileLayerHeads();
        });
      });
      shell.stageEl.querySelectorAll("[data-m-node]").forEach((btn) => {
        btn.addEventListener("click", () => renderDetail(btn.dataset.mNode));
      });
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "蓝图底稿" : (layers[step - 1] || {}).id + " " + (layers[step - 1] || {}).name,
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        layers.forEach((layer, li) => {
          const at = li;
          const band = shell.stageEl.querySelector(`.sp-band[data-layer="${layer.id}"]`);
          const tag = shell.stageEl.querySelector(`.sp-layer-tag[data-layer-id="${layer.id}"]`);
          const nodes = Array.from(shell.stageEl.querySelectorAll(`.sp-node[data-layer="${layer.id}"]`));
          if (band && !band.classList.contains("is-collapsed")) tl.fromTo(band, { opacity: 0.55 }, { opacity: 1, duration: 0.4, ease: "power1.out" }, at);
          if (tag) tl.fromTo(tag, { opacity: 0.45 }, { opacity: 1, duration: 0.35 }, at);
          if (nodes.length) tl.fromTo(nodes, { opacity: 0.2 }, { opacity: 1, duration: 0.4, stagger: 0.05, ease: "power2.out" }, at + 0.04);
          const flowEdges = Array.from(shell.stageEl.querySelectorAll(`.sp-flow-seg[data-from="${layer.id}"]:not(.sp-edge-feedback):not(.sp-edge-dashed)`));
          flowEdges.forEach((edge) => { tl.fromTo(edge, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.9, ease: "power1.inOut" }, at + 0.1); });
        });
      },
      applyClasses,
      onExtraAction(action) {
        if (action === "toggle-deps") {
          depsShown = !depsShown;
          shell.stageEl.querySelectorAll(".sp-deps").forEach((g) => g.classList.toggle("is-hidden", !depsShown));
          const btn = shell.diagramEl.querySelector('[data-action="toggle-deps"]');
          if (btn) { btn.setAttribute("aria-pressed", String(depsShown)); btn.classList.toggle("is-playing", depsShown); }
        }
      },
      onReset() {
        const wasFocus = Boolean(focusLayerId);
        focusLayerId = null;
        shell.diagramEl.dataset.focusLayer = "";
        clearModuleHighlight();
        selectedId = null;
        shell.diagramEl.dataset.selected = "";
        if (wasFocus || mobile) mountSvg(0);
        renderOverview();
      }
    });

    // Re-attach module selection on top of shell handlers (shell handles clicks on .sp-node via bindShellEvents)
    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => { if (focusLayerId) { focusLayerId = null; shell.diagramEl.dataset.focusLayer = ""; mountSvg(Number(shell.diagramEl.dataset.step || total)); } renderDetail(id); },
      layer: (layerId) => {
        if (mobile) return;
        focusLayerId = focusLayerId === layerId ? null : layerId;
        shell.diagramEl.dataset.focusLayer = focusLayerId || "";
        mountSvg(Number(shell.diagramEl.dataset.step || total));
        tweenViewBox({ x: 0, y: 0, w: L.vbW, h: L.vbH }, true);
        if (focusLayerId) renderLayerDetail(layers.find((l) => l.id === focusLayerId));
        else renderOverview();
      }
    });

    shell.stageEl.addEventListener("dblclick", (event) => {
      if (event.target.closest(".sp-layer-tag")) return;
      if (focusLayerId || selectedId) {
        focusLayerId = null;
        shell.diagramEl.dataset.focusLayer = "";
        mountSvg(Number(shell.diagramEl.dataset.step || total));
        renderOverview();
      }
    });

    mountSvg(total);
    renderOverview();
    const depsBtn = shell.diagramEl.querySelector('[data-action="toggle-deps"]');
    if (depsBtn) { depsBtn.setAttribute("aria-pressed", "true"); depsBtn.classList.add("is-playing"); }
    if (engine.tl) {
      if (reducedMotion()) engine.jumpTo(total, "reduced-static");
      else engine.play();
    } else {
      engine.jumpTo(total, "static-fallback");
    }

    const observer = observeLayout(shell.stageEl, () => {
      const nextMobile = shell.stageEl.clientWidth > 0 && shell.stageEl.clientWidth < 720;
      if (nextMobile !== mobile) {
        mobile = nextMobile;
        focusLayerId = null;
        shell.diagramEl.dataset.focusLayer = "";
        mountSvg(total);
        if (!mobile && !reducedMotion()) engine.play();
        renderOverview();
      }
    });

    const ctrl = { destroy() { observer.disconnect(); engine.destroy(); } };
    controllers.push(ctrl);
    root.__bpController = ctrl;
    return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 3. Delivery — Reconstruction pipeline with real intermediate media
   * ------------------------------------------------------------------------- */
  const STATION_SHORT_EN = {
    input: "Input Assets", preprocessing: "Preprocessing", reconstruction: "Reconstruction",
    quality: "Quality Eval", scene_package: "Scene Package", runtime_viewer: "Runtime Viewer",
    human_acceptance: "Human Acceptance"
  };

  const EDGE_ARTIFACT_LABEL = {
    "input-preprocessing": "44 JPG",
    "preprocessing-reconstruction": "位姿+稀疏",
    "reconstruction-quality": "PLY/Mesh",
    "quality-scene_package": "质量报告",
    "scene_package-runtime_viewer": "Scene Pkg",
    "runtime_viewer-human_acceptance": "运行证据"
  };

  function glyphSvg(id) {
    const glyphs = {
      input: '<rect x="-15" y="-10" width="30" height="21" rx="3" class="sp-glyph"/><path d="M-7 -10 l3 -5 h8 l3 5" class="sp-glyph"/><circle cx="0" cy="0.5" r="7" class="sp-glyph"/><circle cx="10" cy="-5" r="1.4" class="sp-glyph-fill"/>',
      preprocessing: '<rect x="-13" y="-13" width="16" height="16" class="sp-glyph"/><rect x="-3" y="-3" width="16" height="16" class="sp-glyph"/><path d="M-16 -13 h6 M-13 -16 v6 M16 13 h-6 M13 16 v-6" class="sp-glyph"/>',
      reconstruction: '<path d="M0 -15 L14 -7 L14 8 L0 16 L-14 8 L-14 -7 Z" class="sp-glyph"/><path d="M-14 -7 L0 1 L14 -7 M0 1 V16" class="sp-glyph"/><circle cx="-5" cy="-3" r="1.4" class="sp-glyph-fill"/><circle cx="6" cy="4" r="1.4" class="sp-glyph-fill"/>',
      quality: '<path d="M-15 8 A16 16 0 0 1 15 8" class="sp-glyph"/><path d="M-13 2 l3 2 M-6 -5 l2 3 M6 -5 l-2 3 M13 2 l-3 2" class="sp-glyph"/><path d="M0 7 L9 -6" class="sp-glyph"/><circle cx="0" cy="7" r="2.6" class="sp-glyph-fill"/>',
      scene_package: '<path d="M0 -15 L14 -7 L0 1 L-14 -7 Z M-14 -7 V8 L0 16 L14 8 V-7 M0 1 V16" class="sp-glyph"/><path d="M-7 -11 L7 -3" class="sp-glyph"/>',
      runtime_viewer: '<rect x="-15" y="-13" width="30" height="21" rx="2" class="sp-glyph"/><path d="M-5 8 L-7 14 H7 L5 8 M-10 3 L-3 -4 L4 1 L10 -6" class="sp-glyph"/>',
      human_acceptance: '<circle cx="0" cy="0" r="14" class="sp-glyph"/><path d="M-7 0.5 L-2 6 L8 -5.5" class="sp-glyph"/>'
    };
    return glyphs[id] || glyphs.input;
  }

  function alignmentChartSvg() {
    const rows = [["median", 3.522, "#3d8bff"], ["mean", 3.877, "#2dd4bf"], ["max", 8.999, "#f97316"]];
    let ticks = "";
    for (let mm = 0; mm <= 10; mm += 2) {
      const x = 78 + mm * 22;
      ticks += `<line x1="${x}" y1="24" x2="${x}" y2="118" stroke="#1e2f45" stroke-width="1"/><text x="${x}" y="134" text-anchor="middle" font-family="monospace" font-size="12" fill="#9bb2c9">${mm}</text>`;
    }
    const bars = rows.map((r, i) => {
      const y = 38 + i * 26, w = r[1] * 22;
      return `<rect x="78" y="${y}" width="${w.toFixed(1)}" height="16" rx="2" fill="${r[2]}"/>` +
        `<text x="70" y="${y + 12}" text-anchor="end" font-size="11" fill="#eaf2fb">${r[0]}</text>` +
        `<text x="${(82 + w).toFixed(1)}" y="${y + 12}" font-size="11" font-weight="700" fill="#eaf2fb">${r[1].toFixed(3)} mm</text>`;
    }).join("");
    return '<svg class="sp-align-svg" data-align-chart="1" viewBox="0 0 360 176" role="img" aria-label="相机对齐误差：中位数 3.522 毫米，均值 3.877 毫米，最大 8.999 毫米">' +
      '<rect x="0" y="0" width="360" height="176" fill="#0a1422"/>' +
      '<text x="14" y="18" font-size="13" font-weight="700" fill="#eaf2fb">相机中心对齐残差 · 44/44 注册</text>' +
      ticks + bars +
      '<text x="186" y="134" font-size="14" fill="#9bb2c9">单位：毫米（0 至 10）</text>' +
      '<text x="14" y="164" font-size="14" fill="#9bb2c9">Independent SfM 对齐至 ETH3D 参考坐标（米制）</text></svg>';
  }

  function mountPipeline(root, data) {
    const nodes = data.nodes || [];
    const total = nodes.length;
    const shell = buildShell(root, {
      kind: "pipeline",
      title: "VS001 重建流水线：真实材料与中间结果",
      note: data.note || "",
      withSide: false,
      extraToolbar: '<span class="sp-toolbar-hint">点击节点固定证据，双击画布恢复跟随</span>',
      a11yItems: nodes.map((n) => ({ label: n.cn + " (" + n.title + ")", status: n.status }))
    });
    let mobile = shell.stageEl.clientWidth > 0 ? shell.stageEl.clientWidth < 720 : window.innerWidth < 860;
    let selectedId = nodes[0] ? nodes[0].id : null;
    let userPinned = false;
    const mediaTabState = {};

    function layout() {
      if (mobile) return { vbW: 420, vbH: total * 108 + 24, xs: nodes.map(() => 48), ys: nodes.map((_, i) => 66 + i * 108) };
      return { vbW: 1240, vbH: 326, xs: nodes.map((_, i) => 98 + i * 174), ys: nodes.map(() => 104) };
    }

    function buildSvgMarkup() {
      const L = layout();
      const arrowId = "arr-pipe-" + shell.id;
      let s = "<defs>" + svgArrowDef(arrowId, "#3d8bff") + "</defs>";

      s += '<g class="sp-pipe-edges">';
      for (let i = 0; i < total - 1; i += 1) {
        let d, labelX, labelY;
        if (mobile) {
          d = `M 48 ${L.ys[i] + 44} L 48 ${L.ys[i + 1] - 46}`;
          labelX = 102; labelY = (L.ys[i] + L.ys[i + 1]) / 2 + 22;
        } else {
          const x1 = L.xs[i] + 51, x2 = L.xs[i + 1] - 51, y1 = L.ys[i], midY = y1 + 32;
          d = `M ${x1} ${y1} C ${x1 + 26} ${y1}, ${x2 - 26} ${midY}, ${x2} ${midY}`;
          labelX = (x1 + x2) / 2; labelY = midY + 18;
        }
        const artifact = EDGE_ARTIFACT_LABEL[nodes[i].id + "-" + nodes[i + 1].id] || "";
        s += `<path class="sp-edge sp-flow-seg" data-index="${i}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${arrowId})"/>`;
        s += `<text x="${labelX}" y="${labelY}" ${mobile ? "" : 'text-anchor="middle"'} font-size="11" fill="#9bb2c9" font-family="monospace">${esc(artifact)}</text>`;
      }
      s += "</g>";

      s += '<g class="sp-stations">';
      nodes.forEach((node, i) => {
        const x = L.xs[i], y = L.ys[i];
        const textX = mobile ? 106 : x, anchor = mobile ? "start" : "middle";
        const statusY = mobile ? y + 28 : y + 138;
        const statusW = 124;
        const rectX = mobile ? textX - 8 : x - statusW / 2;
        s += `<g class="sp-node sp-station tone-${toneOf(node.status)}" data-id="${esc(node.id)}" tabindex="0" role="button" aria-label="${esc(node.cn + " " + node.status)}">` +
          `<circle cx="${x}" cy="${y}" r="49" fill="none" stroke="#2a3d55" stroke-width="1" stroke-dasharray="3 4"/>` +
          `<circle class="sp-station-ring" cx="${x}" cy="${y}" r="40"/>` +
          `<g class="sp-glyph-group" transform="translate(${x},${y}) scale(1.22)">${glyphSvg(node.id)}</g>` +
          `<text x="${textX}" y="${mobile ? y - 18 : y + 96}" text-anchor="${anchor}" font-size="13" font-weight="700" fill="#eaf2fb">${esc(node.cn)}</text>` +
          `<text x="${textX}" y="${mobile ? y - 2 : y + 112}" text-anchor="${anchor}" font-size="14" fill="#9bb2c9">${esc(STATION_SHORT_EN[node.id] || node.title)}</text>` +
          `<rect class="sp-station-status-pill" x="${rectX}" y="${statusY - 14}" width="${statusW}" height="22" rx="11" fill="#0c1828" stroke="#2a3d55"/>` +
          `<circle cx="${rectX + 14}" cy="${statusY - 3}" r="4" fill="${statusDotColor(node.status)}"/>` +
          `<text class="sp-node-status" x="${rectX + 23}" y="${statusY + 1}" style="font-size:11px">${esc(node.status)}</text>` +
          `<rect class="sp-node-hit" x="${mobile ? 4 : x - 66}" y="${mobile ? y - 44 : y - 46}" width="${mobile ? 404 : 132}" height="${mobile ? 92 : 194}" fill="transparent" style="pointer-events:all"/></g>`;
      });
      s += "</g>";

      return '<svg class="sp-svg sp-svg-pipeline" data-orientation="' + (mobile ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="VS001 端到端重建流水线">' + s + "</svg>";
    }

    function renderDetail(id) {
      const node = nodes.find((n) => n.id === id);
      if (!node) return;
      selectedId = id;
      const mode = mediaTabState[node.id] || "main";
      let mediaHtml = "";
      if (node.media && node.media_alt) {
        const showAlt = mode === "alt";
        const src = "./" + (showAlt ? node.media_alt : node.media);
        mediaHtml =
          '<div class="sp-media-tabs" role="group" aria-label="报告视图切换">' +
            '<button type="button" class="sp-media-tab' + (!showAlt ? " is-active" : "") + '" data-media-tab="main">' + esc(node.media_label || "点云报告") + "</button>" +
            '<button type="button" class="sp-media-tab' + (showAlt ? " is-active" : "") + '" data-media-tab="alt">' + esc(node.media_alt_label || "Mesh 报告") + "</button></div>" +
          '<figure class="sp-media-frame"><img data-evidence-img="1" src="' + esc(src) + '" alt="' + esc(showAlt ? (node.media_alt_label || "Mesh 诊断报告") : (node.media_label || "点云质量报告")) + '">' +
          '<figcaption class="sp-media-cap">' + esc(showAlt ? "Mesh 拓扑/几何诊断面板：Poisson Mesh 非水密（87 边界环），Mesh 无官方 F1。" : (node.media_caption || "")) + "</figcaption></figure>";
      } else if (node.media) {
        mediaHtml = '<figure class="sp-media-frame' + (node.id === "scene_package" ? " paper-img" : "") + '"><img data-evidence-img="1" src="./' + esc(node.media) + '" alt="' + esc(node.cn + " 真实证据图") + '">' +
          '<figcaption class="sp-media-cap">' + esc(node.media_caption || "") + "</figcaption></figure>";
      } else if (node.id === "preprocessing") {
        mediaHtml = '<figure class="sp-media-frame paper-img">' + alignmentChartSvg() +
          '<figcaption class="sp-media-cap">对齐残差实测值（相机中心到 ETH3D 参考坐标）：median 3.522 mm / mean 3.877 mm / max 8.999 mm；44/44 图像注册。</figcaption></figure>';
      }

      const metricsHtml = '<div class="sp-media-metrics">' + (node.metrics || []).map((m) =>
        '<div class="sp-mm"><small>' + esc(m.label) + '</small><b>' + esc(m.value) + "</b></div>").join("") + "</div>";

      shell.detailEl.innerHTML =
        '<div class="sp-detail-grid">' +
          "<div>" + mediaHtml + metricsHtml + "</div>" +
          '<div><div class="sp-detail-head"><span class="sp-detail-id">Stage / ' + esc(node.id) + "</span>" + badgeHtml(node.status, node.status_label) + "</div>" +
          "<h3>" + esc(node.cn) + "：" + esc(node.title) + "</h3>" +
          '<p class="sp-status-note">' + esc(node.status_explanation || "") + "</p>" +
          "<h4>阶段说明</h4><p>" + esc(node.summary) + "</p>" +
          "<h4>输入</h4>" + listItems(node.inputs) +
          "<h4>输出</h4>" + listItems(node.outputs) +
          '<div class="sp-pill-row" style="margin-top:10px">' + (node.components || []).map((c) => '<span class="pill">' + esc(c) + "</span>").join("") + "</div>" +
          "<h4>证据链接</h4>" + evidenceHtml(node.evidence) +
          (userPinned ? '<p style="margin-top:12px"><button type="button" class="sp-btn" data-action="follow">恢复跟随播放进度</button></p>' : "") + "</div>" +
        "</div>";

      shell.diagramEl.dataset.selected = id;
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => el.classList.toggle("is-selected", el.dataset.id === id));
      shell.diagramEl.querySelectorAll("[data-film-id]").forEach((el) => {
        el.classList.toggle("is-active", el.dataset.filmId === id);
        el.setAttribute("aria-pressed", String(el.dataset.filmId === id));
      });
    }

    let svgEl = null;
    let engine = null;

    function filmstripHtml() {
      return '<div class="sp-filmstrip" aria-label="各阶段真实材料与中间结果预览">' + nodes.map((node) => {
        const thumb = node.media
          ? '<img src="./' + esc(node.media) + '" alt="" loading="lazy">'
          : '<div class="sp-film-bars"><i style="width:39.2%"></i><i style="width:43.1%"></i><i style="width:99.9%"></i><small>3.522 / 8.999 mm</small></div>';
        return '<button type="button" class="sp-film-card" data-film-id="' + esc(node.id) + '" data-status="' + esc(node.status) + '" aria-pressed="false" aria-label="' + esc(node.cn + "，状态 " + node.status) + '">' +
          '<span class="sp-film-thumb">' + thumb + "</span>" +
          '<span class="sp-film-meta"><i class="sp-dot tone-' + toneOf(node.status) + '"></i>' + esc(node.cn) + "</span></button>";
      }).join("") + "</div>";
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup() + filmstripHtml();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".sp-pipe-edges .sp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "准备输入" : (nodes[step - 1] || {}).cn || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const stations = Array.from(shell.stageEl.querySelectorAll(".sp-station"));
        const edges = Array.from(shell.stageEl.querySelectorAll(".sp-pipe-edges .sp-flow-seg"));
        stations.forEach((el) => { gsap.set(el, { opacity: 0.44 }); });
        edges.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        nodes.forEach((_, i) => {
          tl.to(stations[i], { opacity: 1, duration: 0.4, ease: "power2.out" }, i);
          const g = stations[i].querySelectorAll(".sp-glyph");
          if (g.length) tl.fromTo(g, { opacity: 0.25 }, { opacity: 1, duration: 0.5, stagger: 0.03 }, i + 0.05);
          if (edges[i]) tl.to(edges[i], { strokeDashoffset: 0, duration: 0.85, ease: "power1.inOut" }, i + 0.15);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".sp-station").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".sp-pipe-edges .sp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step - 1));
      },
      onTick(stepNow) {
        if (!userPinned && stepNow >= 1) {
          const target = nodes[stepNow - 1];
          if (target && target.id !== selectedId) renderDetail(target.id);
        }
      },
      onStepPreview(idx) { if (!userPinned && nodes[idx]) renderDetail(nodes[idx].id); },
      onReset() { userPinned = false; if (nodes[0]) renderDetail(nodes[0].id); },
      onFinal() { if (!userPinned && nodes[total - 1]) renderDetail(nodes[total - 1].id); },
      onExtraAction(action) {
        if (action === "follow") {
          userPinned = false;
          const cur = Number(shell.diagramEl.dataset.step || 1);
          if (nodes[cur - 1]) renderDetail(nodes[cur - 1].id);
        }
      }
    });

    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => { userPinned = true; renderDetail(id); },
      mediaTab: (tab) => { mediaTabState[selectedId] = tab; renderDetail(selectedId); }
    });
    shell.diagramEl.addEventListener("click", (event) => {
      const card = event.target.closest("[data-film-id]");
      if (card) { userPinned = true; renderDetail(card.dataset.filmId); }
    });

    shell.stageEl.addEventListener("dblclick", () => {
      userPinned = false;
      const cur = Number(shell.diagramEl.dataset.step || 1);
      if (nodes[cur - 1]) renderDetail(nodes[cur - 1].id);
    });

    mountSvg();
    if (nodes[0]) renderDetail(nodes[0].id);
    if (engine.tl) {
      if (reducedMotion()) engine.jumpTo(total, "reduced-static");
      else engine.play();
    } else {
      engine.jumpTo(total, "static-fallback");
    }

    const observer = observeLayout(shell.stageEl, () => {
      const nextMobile = shell.stageEl.clientWidth > 0 && shell.stageEl.clientWidth < 720;
      if (nextMobile !== mobile) {
        const wasPlaying = shell.diagramEl.dataset.state === "playing";
        mobile = nextMobile;
        mountSvg();
        if (reducedMotion()) engine.jumpTo(total, "reduced-static");
        else if (wasPlaying) engine.play();
        else engine.jumpTo(Number(shell.diagramEl.dataset.step || 0), "paused");
        renderDetail(nodes.find((n) => n.id === selectedId) || nodes[0]);
      }
    });

    const ctrl = { destroy() { observer.disconnect(); engine.destroy(); } };
    controllers.push(ctrl);
    root.__bpController = ctrl;
    return ctrl;
  }

  /* -------------------------------------------------------------------------
   * 4. Home — Stage 0–4 roadmap ruler with GSAP playback, expand & dependencies
   * ------------------------------------------------------------------------- */
  function mountStages(root, stages) {
    const total = stages.length;
    const shell = buildShell(root, {
      kind: "stages",
      title: "Stage 0 至 Stage 4 阶段路线与依赖展开",
      note: "阶段顺序与依赖来自权威交付路线图配置。点击刻度节点或下方条目可展开出口 Gate、前置依赖、模块与交付物；A 至 E 是能力域，不是 Stage 编号。",
      withSide: false,
      a11yItems: stages.map((s) => ({ label: s.id + " " + s.title, status: s.status }))
    });
    let mobile = window.innerWidth < 760;

    function layout() {
      if (mobile) {
        return { vbW: 420, vbH: total * 86 + 30, pts: stages.map((_, i) => ({ x: 66, y: 50 + i * 86 })), vertical: true };
      }
      return { vbW: 1180, vbH: 218, pts: stages.map((_, i) => ({ x: 120 + i * 235, y: 108 })), vertical: false };
    }

    function buildSvgMarkup() {
      const L = layout();
      const arrowId = "arr-stg-" + shell.id;
      let s = "<defs>" + svgArrowDef(arrowId, "#3d8bff") + "</defs>";
      if (L.vertical) {
        s += '<line x1="66" y1="24" x2="66" y2="' + (L.vbH - 20) + '" stroke="#4c6480" stroke-width="2"/>';
        for (let y = 26; y < L.vbH - 16; y += 14) s += '<line x1="52" y1="' + y + '" x2="60" y2="' + y + '" stroke="#33495f"/>';
      } else {
        s += '<line x1="36" y1="108" x2="1144" y2="108" stroke="#eaf2fb" stroke-width="2"/>';
        for (let x = 36; x <= 1144; x += 20) {
          const major = (x - 36) % 100 === 0;
          s += '<line x1="' + x + '" y1="' + (major ? 122 : 118) + '" x2="' + x + '" y2="130" stroke="#4c6480" stroke-width="' + (major ? 1.3 : 1) + '"/>';
        }
      }
      s += '<g class="sp-stage-deps">';
      const edges = [];
      stages.forEach((stage, i) => {
        (stage.depends_on || []).forEach((depText) => {
          const m = String(depText).match(/Stage\s+(\d)/i);
          if (m) {
            const depIdx = Number(m[1]);
            if (depIdx >= 0 && depIdx < i) edges.push({ from: depIdx, to: i, label: depText });
          }
        });
      });
      edges.forEach((e, idx) => {
        const a = L.pts[e.from], b = L.pts[e.to];
        const d = L.vertical
          ? `M ${a.x} ${a.y + 22} L ${b.x} ${b.y - 24}`
          : `M ${a.x + 24} ${a.y} L ${b.x - 26} ${b.y}`;
        s += `<path class="sp-edge sp-flow-seg" data-index="${idx}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${arrowId})"/>`;
      });
      s += "</g>";

      s += '<g class="sp-stage-marks">';
      stages.forEach((stage, i) => {
        const p = L.pts[i];
        const tone = toneOf(stage.status);
        const col = statusDotColor(stage.status);
        if (L.vertical) {
          s += `<g class="sp-node sp-stage-mark tone-${tone}" data-id="${esc(stage.id)}" data-index="${i}" tabindex="0" role="button" aria-expanded="false" aria-label="展开 ${esc(stage.id)} ${esc(stage.status)}">` +
            `<circle class="sp-station-ring" cx="${p.x}" cy="${p.y}" r="20" stroke="${col}" stroke-width="3"/>` +
            `<circle cx="${p.x}" cy="${p.y}" r="6" fill="${col}"/>` +
            `<text x="${p.x + 36}" y="${p.y - 4}" font-family="monospace" font-weight="700" font-size="13" fill="#3d8bff">${esc(stage.id)}</text>` +
            `<text x="${p.x + 36}" y="${p.y + 15}" font-size="12" font-weight="700" fill="#eaf2fb">${esc(stage.status)}</text>` +
            `<rect x="10" y="${p.y - 26}" width="396" height="52" fill="transparent" style="pointer-events:all"/></g>`;
        } else {
          s += `<g class="sp-node sp-stage-mark tone-${tone}" data-id="${esc(stage.id)}" data-index="${i}" tabindex="0" role="button" aria-expanded="false" aria-label="展开 ${esc(stage.id)} ${esc(stage.status)}">` +
            `<circle class="sp-station-ring" cx="${p.x}" cy="${p.y}" r="21" stroke="${col}" stroke-width="3"/>` +
            `<circle cx="${p.x}" cy="${p.y}" r="6.5" fill="${col}"/>` +
            `<text x="${p.x}" y="${p.y - 42}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="14" fill="#3d8bff">${esc(stage.id)}</text>` +
            `<text x="${p.x}" y="${p.y + 48}" text-anchor="middle" font-size="12" font-weight="700" fill="#eaf2fb">${esc(stage.status)}</text>` +
            `<text x="${p.x}" y="${p.y + 68}" text-anchor="middle" font-family="monospace" font-size="12" fill="#9bb2c9">${esc(stage.id === "Stage 2" ? "Gate NOT_PASSED" : stage.id === "Stage 1" ? "Gate PASS" : stage.id === "Stage 0" ? "Contract merged" : "未获准开工")}</text>` +
            `<rect x="${p.x - 95}" y="${p.y - 64}" width="190" height="140" fill="transparent" style="pointer-events:all"/></g>`;
        }
      });
      s += "</g>";

      return '<svg class="sp-svg sp-svg-stages" data-orientation="' + (L.vertical ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="Stage 0 到 Stage 4 阶段依赖与进度时间轴">' + s + "</svg>";
    }

    let svgEl = null, engine = null;
    const expands = {};

    function renderExpands() {
      const html = '<div class="sp-stage-expands">' + stages.map((s) => {
        const key = s.id.replaceAll(" ", "-");
        expands[key] = true;
        return `<details class="sp-stage-detail" data-stage-detail="${esc(key)}">` +
          `<summary><span class="sp-slab-id">${esc(s.id)}</span><strong>${esc(s.title)}</strong><span class="sp-stage-summary-badges"><span class="badge ${toneOf(s.status)}" data-status="${esc(s.status)}">${esc(s.status_label || s.status)}</span></span></summary>` +
          `<div class="sp-stage-detail-body"><p>${esc(s.goal)}</p>` +
          '<p class="sp-field-title">出口 Gate</p><p>' + esc(s.gate) + "</p>" +
          '<p class="sp-field-title">前置依赖（原文）</p>' + listItems(s.depends_on) +
          '<p class="sp-field-title">关键模块 / 能力</p>' + listItems(s.modules) +
          '<p class="sp-field-title">主要交付</p>' + listItems(s.deliverables) +
          '<p style="margin-top:10px"><a class="btn ghost" href="roadmap.html#detail-' + esc(key) + '">打开总体路线完整详情</a></p></div></details>';
      }).join("") + "</div>";
      const holder = document.createElement("div");
      holder.innerHTML = html;
      shell.diagramEl.appendChild(holder.firstChild);
    }

    function toggleStage(id, forceOpen) {
      const key = id.replaceAll(" ", "-");
      const detail = shell.diagramEl.querySelector(`[data-stage-detail="${key}"]`);
      if (!detail) return;
      const open = typeof forceOpen === "boolean" ? forceOpen : !detail.open;
      detail.open = open;
      shell.stageEl.querySelectorAll(".sp-stage-mark").forEach((el) => {
        if (el.dataset.id === id) el.setAttribute("aria-expanded", String(open));
      });
      shell.diagramEl.dataset.expandedStage = open ? id : "";
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".sp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "未展开" : (stages[step - 1] || {}).id || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const marks = Array.from(shell.stageEl.querySelectorAll(".sp-stage-mark"));
        const edges = Array.from(shell.stageEl.querySelectorAll(".sp-flow-seg"));
        marks.forEach((el) => { gsap.set(el, { opacity: 0.42 }); });
        edges.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        stages.forEach((_, i) => {
          tl.to(marks[i], { opacity: 1, duration: 0.4 }, i);
          if (edges[i]) tl.to(edges[i], { strokeDashoffset: 0, duration: 0.8, ease: "power1.inOut" }, i + 0.1);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".sp-stage-mark").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".sp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step));
      },
      onStepPreview(idx) { if (stages[idx]) toggleStage(stages[idx].id, true); },
      onTick(step, state) { if (state === "playing" && step >= 1 && stages[step - 1]) toggleStage(stages[step - 1].id, true); },
      onReset() {
        shell.diagramEl.querySelectorAll(".sp-stage-detail").forEach((d) => { d.open = false; });
        shell.diagramEl.dataset.expandedStage = "";
      }
    });

    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => toggleStage(id),
      layer: null
    });
    // Dependency chips inside expanded stage body
    shell.detailEl && (shell.detailEl.innerHTML = "");
    shell.diagramEl.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-jump-stage]");
      if (btn) toggleStage(btn.dataset.jumpStage, true);
    });

    const emptyDetail = shell.diagramEl.querySelector(".sp-detail-full");
    if (emptyDetail) emptyDetail.remove();
    renderExpands();
    mountSvg();
    // Open current IN_PROGRESS stage by default so Gate NOT_PASSED is immediately readable
    const activeIdx = stages.findIndex((s) => s.status === "IN_PROGRESS");
    if (activeIdx >= 0) toggleStage(stages[activeIdx].id, true);
    if (engine.tl) {
      if (reducedMotion()) engine.jumpTo(total, "reduced-static");
      else engine.play();
    } else {
      engine.jumpTo(total, "static-fallback");
    }

    const observer = observeLayout(shell.stageEl, () => {
      const nextMobile = window.innerWidth < 760;
      if (nextMobile !== mobile) { mobile = nextMobile; mountSvg(); engine.jumpTo(total, reducedMotion() ? "reduced-static" : "paused"); }
    });

    const ctrl = { destroy() { observer.disconnect(); engine.destroy(); } };
    controllers.push(ctrl);
    root.__bpController = ctrl;
    return ctrl;
  }

  global.KynorbitSpatial = {
    mountLoop,
    mountArchitecture,
    mountPipeline,
    mountStages,
    destroyAll() { controllers.slice().forEach((c) => c.destroy()); controllers.length = 0; }
  };
})(window);
