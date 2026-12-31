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
  let architectureController = null;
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
    if (["DONE", "ACCEPTED", "PASS", "PASSED", "METRIC_VERIFIED"].includes(s)) return "done";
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
   * 2. Architecture — Layered Topology Map (blueprint-aligned L0..L5 + FB rail)
   * ------------------------------------------------------------------------- */
  const MATURITY_SHORT = { active: "已接入", research: "实验", planned: "规划", blocked: "阻塞", waiting: "验收" };
  const DEP_KIND_LABEL = { code: "代码实证", schema: "Schema 契约", contract: "文档约定", planned: "规划未实现" };
  const DEP_KIND_COLOR = { code: "#7fb6ff", schema: "#6fd6c8", contract: "#7e95ad", planned: "#a78bfa" };

  function wrapChars(text, width) {
    const s = String(text || "");
    const lines = [];
    for (let i = 0; i < s.length && lines.length < 2; i += width) lines.push(s.slice(i, i + width));
    if (s.length > width * 2) lines[1] = lines[1].slice(0, width - 1) + "…";
    return lines;
  }

  function mountArchitecture(root, data) {
    const layers = data.layers || [];
    const fb = data.feedback_group || null;
    const bands = fb ? layers.concat([fb]) : layers.slice();
    const total = bands.length + 1; // 6 layers + FB (7) + feedback/constraint closure (8)
    const summary = data.summary || { module_count: 0, dependency_count: 0, maturity_counts: {}, dep_kind_counts: {} };
    const shell = buildShell(root, {
      kind: "architecture",
      title: data.title || "六层技术架构：分层拓扑与真实依赖",
      note: data.note || "",
      withSide: false,
      extraToolbar: '<button type="button" class="sp-btn" data-action="toggle-deps" aria-pressed="true">依赖连线</button>' +
        '<button type="button" class="sp-btn" data-action="toggle-planned-deps" aria-pressed="true">规划依赖</button>' +
        '<button type="button" class="sp-btn" data-action="isolate-related" aria-pressed="false" disabled>局部关系</button>',
      a11yItems: bands.flatMap((b) => b.modules.map((m) => ({ label: b.id + " / " + m.name + "（" + (m.maturity_label || "") + "）", status: m.status })))
    });

    // Search & filter bar lives outside .sp-stage so SVG/mobile rebuilds never lose focus.
    const statusesPresent = [...new Set(bands.flatMap((b) => b.modules.map((m) => m.status)))];
    const statusOrder = ["DONE", "ACTIVE", "PARTIAL", "BASELINE_ONLY", "IN_PROGRESS", "PLANNED", "DEFERRED", "BLOCKED_LICENSE", "REJECTED", "WAITING_USER"];
    const statusOptions = statusOrder.filter((s) => statusesPresent.includes(s));
    shell.stageEl.parentNode.insertBefore(
      htmlToElement('<div class="sp-arch-filters" role="search" aria-label="架构模块搜索、过滤与依赖证据筛选">' +
        '<label class="sp-flabel sp-fsearch">模块搜索 <input type="search" class="sp-input sp-module-search" placeholder="模块名 / ID / 职责 / 代码文件" aria-label="搜索架构模块" autocomplete="off"></label>' +
        '<label class="sp-flabel">层级 <select class="sp-select sp-filter-layer" aria-label="按层级过滤"><option value="">全部层级</option>' +
          bands.map((b) => `<option value="${esc(b.id)}">${esc(b.id)} · ${esc(b.id === "FB" ? "反馈闭环" : b.name)}</option>`).join("") + '</select></label>' +
        '<label class="sp-flabel">状态 <select class="sp-select sp-filter-status" aria-label="按状态过滤"><option value="">全部状态</option>' +
          statusOptions.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("") + '</select></label>' +
        '<label class="sp-flabel">依赖高亮 <select class="sp-select sp-dep-mode-select" aria-label="按依赖证据等级高亮">' +
          '<option value="default">全部（代码/Schema 优先）</option><option value="code-schema">仅突出代码与 Schema</option><option value="code">仅突出代码实证</option></select></label>' +
        '<button type="button" class="sp-btn" data-action="clear-filters">清除过滤</button>' +
        '<span class="sp-filter-count" aria-live="polite"></span></div>'),
      shell.stageEl
    );

    function htmlToElement(html) {
      const tpl = document.createElement("template");
      tpl.innerHTML = html.trim();
      return tpl.content.firstElementChild;
    }

    const moduleIndex = new Map();
    bands.forEach((band, bi) => band.modules.forEach((m) => moduleIndex.set(m.id, Object.assign({ bandId: band.id, bandName: band.name, bandIndex: bi, bandKind: band.id === "FB" ? "feedback" : "layer" }, m))));
    const layerById = new Map(bands.map((b) => [b.id, b]));

    let mobile = shell.stageEl.clientWidth > 0 ? shell.stageEl.clientWidth < 760 : window.innerWidth < 900;
    let selectedId = null;
    let selectedRel = null;
    let focusLayerId = null;
    let localOnly = false;
    let depsShown = true;
    let plannedShown = true;
    let searchQ = "";
    let layerFilter = "";
    let statusFilter = "";
    let depMode = "default";
    let mobileOpen = new Set([bands[0].id]);
    let L = null;
    let svgEl = null;
    let engine = null;

    function layout() {
      const vbW = 1410;
      const tagX = 24, tagW = 158, bandX = 214, bandW = 1050; // band right edge = 1264
      const layerBoxes = {}, nodePos = {};
      const bandGap = 62, fbGap = 68, bandH = 116;
      let y = 26;
      bands.forEach((band, i) => {
        const isFb = band.id === "FB";
        const h = bandH;
        layerBoxes[band.id] = { x: bandX, y, w: bandW, h, cy: y + h / 2, tagX, tagW, bottom: y + h, index: i, isFb };
        const n = band.modules.length;
        const innerLeft = bandX + 18, innerW = bandW - 36;
        const gap = 12;
        const w = Math.min(146, (innerW - (n - 1) * gap) / n);
        const rowW = n * w + (n - 1) * gap;
        const startX = innerLeft + (innerW - rowW) / 2;
        band.modules.forEach((m, j) => {
          const x = startX + j * (w + gap), ny = y + 34, nh = 62;
          nodePos[m.id] = { x, y: ny, w, h: nh, cx: x + w / 2, cy: ny + nh / 2, bottom: ny + nh };
        });
        y += h + (i === bands.length - 1 ? 0 : (i === layers.length - 1 ? fbGap : bandGap));
      });
      return { vbW, vbH: y + 8, layerBoxes, nodePos };
    }

    function roundedPolyline(pts, radius) {
      const rMax = radius || 4;
      if (pts.length < 2) return "";
      let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
      for (let i = 1; i < pts.length - 1; i++) {
        const a = pts[i - 1], b = pts[i], c = pts[i + 1];
        const v1x = a[0] - b[0], v1y = a[1] - b[1], v2x = c[0] - b[0], v2y = c[1] - b[1];
        const l1 = Math.hypot(v1x, v1y) || 1, l2 = Math.hypot(v2x, v2y) || 1;
        const r = Math.min(rMax, l1 / 2, l2 / 2);
        const p1 = [b[0] + (v1x / l1) * r, b[1] + (v1y / l1) * r];
        const p2 = [b[0] + (v2x / l2) * r, b[1] + (v2y / l2) * r];
        d += ` L ${p1[0].toFixed(1)} ${p1[1].toFixed(1)} Q ${b[0].toFixed(1)} ${b[1].toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
      }
      const last = pts[pts.length - 1];
      d += ` L ${last[0].toFixed(1)} ${last[1].toFixed(1)}`;
      return d;
    }

    // Build lane-routed paths for all cross-band dependencies:
    // source bottom -> source gap horizontal sub-lane -> dedicated vertical lane in right corridor -> target gap sub-lane -> target top.
    function computeDepRoutes() {
      const cross = [];
      bands.forEach((band) => band.modules.forEach((m) => {
        (m.dep_relations || []).forEach((rel) => {
          const a = L.nodePos[rel.id], b = L.nodePos[m.id];
          const sa = moduleIndex.get(rel.id), sb = moduleIndex.get(m.id);
          if (!a || !b || sa.bandIndex === sb.bandIndex) return;
          cross.push({ from: rel.id, to: m.id, kind: rel.kind, a, b, biA: sa.bandIndex, biB: sb.bandIndex });
        });
      }));
      // Order vertical corridor lanes by average endpoint x to reduce horizontal-line crossings.
      const ordered = cross.slice().sort((x, y) => (x.a.cx + x.b.cx) - (y.a.cx + y.b.cx));
      ordered.forEach((c, idx) => { c.vLane = idx; c.laneX = 1282 + idx * 3.8; });

      const ysFor = new Map();
      for (let k = 0; k < bands.length - 1; k++) {
        const gapTop = L.layerBoxes[bands[k].id].bottom, gapBot = L.layerBoxes[bands[k + 1].id].y;
        const segs = [];
        cross.forEach((c, ci) => {
          if (c.biA === k) {
            const x1 = c.a.cx, x2 = c.laneX;
            segs.push({ ci, role: "src", xStart: Math.min(x1, x2), xEnd: Math.max(x1, x2) });
          }
          if (c.biB === k + 1) {
            const x1 = c.laneX, x2 = c.b.cx;
            segs.push({ ci, role: "dst", xStart: Math.min(x1, x2), xEnd: Math.max(x1, x2) });
          }
        });
        segs.sort((p, q) => p.xStart - q.xStart || (p.role === "src" ? -1 : 1));
        const laneEnds = [];
        const slotOf = new Map();
        segs.forEach((s, si) => {
          let u = laneEnds.findIndex((endX) => endX + 12 < s.xStart);
          if (u === -1) { u = laneEnds.length; laneEnds.push(s.xEnd); } else laneEnds[u] = s.xEnd;
          slotOf.set(si, u);
        });
        const maxU = Math.max(0, laneEnds.length - 1);
        const span = (gapBot - gapTop) - 12;
        segs.forEach((s, si) => {
          const key = s.ci;
          const y = gapTop + 6 + (maxU === 0 ? span / 2 : (slotOf.get(si) / maxU) * span);
          const prev = ysFor.get(key) || {};
          prev[s.role === "src" ? "ySrc" : "yDst"] = y;
          ysFor.set(key, prev);
        });
      }
      const byPair = new Map();
      cross.forEach((c, ci) => {
        const ys = ysFor.get(ci) || {};
        const aDown = c.b.cy > c.a.cy;
        // Handle any upward cross-band edge symmetrically via gap above/below; current graph is strictly downward.
        let pts, routed = true;
        if (c.biA < c.biB) {
          const yS = ys.ySrc != null ? ys.ySrc : (L.layerBoxes[bands[c.biA].id].bottom + 12);
          const yT = ys.yDst != null ? ys.yDst : (L.layerBoxes[bands[c.biB].id].y - 12);
          pts = [[c.a.cx, c.a.bottom], [c.a.cx, yS], [c.laneX, yS], [c.laneX, yT], [c.b.cx, yT], [c.b.cx, c.b.y]];
        } else {
          const yS = ys.yDst != null ? ys.yDst : (L.layerBoxes[bands[c.biA].id].y - 12);
          const yT = ys.ySrc != null ? ys.ySrc : (L.layerBoxes[bands[c.biB].id].bottom + 12);
          pts = [[c.a.cx, c.a.y], [c.a.cx, yT], [c.laneX, yT], [c.laneX, yS], [c.b.cx, yS], [c.b.cx, c.b.bottom]];
        }
        byPair.set(c.from + "\u0000" + c.to, { d: roundedPolyline(pts, 4), routed, vLane: c.vLane, laneX: c.laneX, dir: aDown ? "down" : "up" });
      });
      return byPair;
    }

    function bandTitle(band) {
      if (band.id === "FB") return "评价与反馈闭环";
      return band.tag_name || band.name;
    }

    function buildSvgMarkup() {
      L = layout();
      const routes = computeDepRoutes();
      const arrowMain = "arr-t-main-" + shell.id, arrowFb = "arr-t-fb-" + shell.id, arrowCon = "arr-t-con-" + shell.id;
      let s = "<defs>" + svgArrowDef(arrowMain, "#3d8bff") + svgArrowDef(arrowFb, "#f97316") + svgArrowDef(arrowCon, "#8b7cf6") + "</defs>";

      // Layer bands + tags (no interior caption text so routing lanes stay completely clear)
      s += '<g class="sp-bands">';
      bands.forEach((band, i) => {
        const b = L.layerBoxes[band.id];
        s += `<g class="sp-band${b.isFb ? " sp-band-feedback" : ""}" data-layer="${band.id}" data-band-index="${i}">` +
          `<rect class="sp-band-bg" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="10"/>` +
          `<rect class="sp-band-index-tick" x="${b.x + 8}" y="${b.y + 10}" width="3" height="20" rx="1.5"/>` +
          "</g>";
      });
      s += "</g>";

      s += '<g class="sp-layer-tags">';
      bands.forEach((band, i) => {
        const b = L.layerBoxes[band.id];
        const x = b.tagX, y = b.y, w = b.tagW, h = b.h;
        const roleLines = wrapChars(band.tag_role || band.role || "", 14);
        s += `<g class="sp-layer-tag${b.isFb ? " sp-layer-tag-feedback" : ""}" data-layer-id="${band.id}" data-band-index="${i}" tabindex="0" role="button" aria-label="聚焦 ${band.id} ${esc(band.name)}">` +
          `<rect class="sp-layer-tag-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="10"/>` +
          `<text x="${x + 12}" y="${y + 24}" class="sp-layer-code" font-size="14" font-weight="700">${band.id === "FB" ? "FB" : band.id}</text>` +
          `<text x="${x + w - 12}" y="${y + 24}" text-anchor="end" font-size="10.5" class="sp-layer-count">${band.modules.length} 模块</text>` +
          `<text x="${x + 12}" y="${y + 44}" class="sp-layer-name" font-size="11.5" font-weight="700">${esc(bandTitle(band))}</text>` +
          roleLines.map((line, ri) => `<text x="${x + 12}" y="${y + 63 + ri * 14}" class="sp-layer-role" font-size="10.5">${esc(line)}</text>`).join("") +
          `<rect class="sp-layer-hit" x="${x}" y="${y}" width="${w}" height="${h}" fill="transparent"/></g>`;
      });
      s += "</g>";

      // Module depends_on routes (lane-routed for cross-band; overhead arcs for same-band)
      s += '<g class="sp-deps">';
      bands.forEach((band) => band.modules.forEach((m) => {
        (m.dep_relations || []).forEach((rel) => {
          const a = L.nodePos[rel.id], b = L.nodePos[m.id];
          if (!a || !b) return;
          const src = moduleIndex.get(rel.id), dst = moduleIndex.get(m.id);
          const kind = rel.kind || "contract";
          let d, laneAttr = ' data-lane="same-band"';
          if (src.bandIndex !== dst.bandIndex) {
            const r = routes.get(rel.id + "\u0000" + m.id);
            if (r) { d = r.d; laneAttr = ` data-lane="right-corridor" data-vlane="${r.vLane}"`; }
          }
          if (!d) {
            const arcH = Math.min(22, 10 + Math.abs(b.cx - a.cx) * 0.05);
            d = `M ${a.cx.toFixed(1)} ${a.y} C ${a.cx.toFixed(1)} ${(a.y - arcH).toFixed(1)}, ${b.cx.toFixed(1)} ${(b.y - arcH).toFixed(1)}, ${b.cx.toFixed(1)} ${b.y}`;
            laneAttr = ' data-lane="overhead-arc"';
          }
          const dash = kind === "code" ? "" : kind === "schema" ? ' stroke-dasharray="5 2 1.5 2"' : kind === "planned" ? ' stroke-dasharray="1.5 4.5"' : ' stroke-dasharray="3 4"';
          s += `<path class="sp-dep-edge dep-${kind}" data-from="${esc(rel.id)}" data-to="${esc(m.id)}" data-kind="${kind}" d="${d}" fill="none" stroke="${DEP_KIND_COLOR[kind] || "#7e95ad"}" stroke-width="${kind === "code" ? "1.25" : "1.1"}"${dash}${laneAttr}/>`;
        });
      }));
      s += "</g>";

      // Cross-layer main flow edges
      s += '<g class="sp-arch-main-edges">';
      const mainLabels = [];
      (data.edges || []).forEach((edge) => {
        const fromBox = L.layerBoxes[edge.from], toBox = L.layerBoxes[edge.to];
        if (!fromBox || !toBox) return;
        let d, extra = "", marker = arrowMain, flowStep = 0, cls = "";
        if (edge.feedback) {
          extra = " sp-edge-feedback"; marker = arrowFb; flowStep = total; cls = " sp-edge-feedback";
          const xr = L.vbW - 16; // 1394: outside right lane corridor (max ~1368)
          d = `M ${fromBox.x + fromBox.w} ${fromBox.cy} L ${xr} ${fromBox.cy} L ${xr} ${toBox.cy} L ${fromBox.x + fromBox.w} ${toBox.cy}`;
        } else if (edge.dashed) {
          extra = " sp-edge-dashed"; marker = arrowCon; flowStep = total; cls = " sp-edge-dashed";
          const xl = 10;
          d = `M ${fromBox.tagX} ${fromBox.cy} L ${xl} ${fromBox.cy} L ${xl} ${toBox.cy} L ${fromBox.tagX} ${toBox.cy}`;
        } else {
          const fromIdx = fromBox.index;
          flowStep = toBox.index + 1;
          const bx = 198;
          d = `M ${fromBox.x + 12} ${fromBox.bottom} L ${bx} ${fromBox.bottom} L ${bx} ${toBox.y} L ${toBox.x + 12} ${toBox.y}`;
          const midY = (fromBox.bottom + toBox.y) / 2 + 3;
          mainLabels.push(`<text x="222" y="${midY}" class="sp-flow-label" font-size="10.5">${esc(edge.label)}</text>`);
        }
        if (extra) {
          s += `<path class="sp-edge sp-flow-seg${extra}" data-from="${edge.from}" data-to="${edge.to}" data-kind="${edge.feedback ? "feedback" : "constraint"}" data-flow-step="${flowStep}" d="${d}" style="stroke-dasharray:7 5" marker-end="url(#${marker})"/>`;
        } else {
          s += `<path class="sp-edge sp-flow-seg${extra}" data-from="${edge.from}" data-to="${edge.to}" data-kind="main" data-flow-step="${flowStep}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${marker})"/>`;
        }
      });
      s += mainLabels.join("");
      s += "</g>";

      // Module nodes
      s += '<g class="sp-arch-nodes">';
      bands.forEach((band) => band.modules.forEach((m) => {
        const p = L.nodePos[m.id];
        const title = m.short || m.name;
        const mat = m.maturity || "research";
        s += `<g class="sp-node tone-${toneOf(m.status)}" data-id="${esc(m.id)}" data-layer="${band.id}" data-maturity="${esc(mat)}" tabindex="0" role="button" aria-label="${esc(m.name + " · " + m.status + " · " + (m.maturity_label || ""))}" transform="translate(${p.x.toFixed(1)},${p.y.toFixed(1)})">` +
          `<rect class="sp-node-box" width="${p.w.toFixed(1)}" height="${p.h}" rx="8"/>` +
          `<circle cx="14" cy="20" r="4" fill="${statusDotColor(m.status)}"/>` +
          `<text class="sp-node-title" x="24" y="24" font-size="12.5" font-weight="600">${esc(title)}</text>` +
          `<text class="sp-node-status" x="14" y="45" font-size="10.2">${esc(m.status)}</text>` +
          `<text class="sp-node-maturity" x="${(p.w - 10).toFixed(1)}" y="45" text-anchor="end" font-size="9.5">${esc(MATURITY_SHORT[mat] || mat)}</text>` +
          `<rect class="sp-node-hit" x="0" y="0" width="${p.w.toFixed(1)}" height="${p.h}" fill="transparent"/></g>`;
      }));
      s += "</g>";

      let markup = '<svg class="sp-svg sp-svg-architecture" data-lane-routing="right-corridor" data-orientation="desktop" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="Kynorbit 六层 Layered Topology Map（Lane Routing）">' + s + "</svg>";
      return markup;
    }

    function buildDepHitLayer() {
      if (!svgEl) return;
      const ns = "http://www.w3.org/2000/svg";
      const g = document.createElementNS(ns, "g");
      g.setAttribute("class", "sp-dep-hits");
      g.setAttribute("aria-hidden", "true");
      svgEl.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        const hp = document.createElementNS(ns, "path");
        hp.setAttribute("class", "sp-dep-hit");
        hp.setAttribute("d", edge.getAttribute("d"));
        hp.setAttribute("fill", "none");
        hp.setAttribute("stroke", "transparent");
        hp.setAttribute("stroke-width", "10");
        hp.dataset.from = edge.dataset.from;
        hp.dataset.to = edge.dataset.to;
        g.appendChild(hp);
      });
      // Insert hits below module nodes but above visible edges: place before particle layer / at end of edges group
      const depsGroup = svgEl.querySelector(".sp-deps");
      if (depsGroup && depsGroup.parentNode) depsGroup.parentNode.insertBefore(g, depsGroup.nextSibling);
      else svgEl.appendChild(g);
    }

    function buildMobileMarkup() {
      return '<div class="sp-m-acc" data-orientation="mobile" role="group" aria-label="六层架构与反馈闭环纵向可展开分层">' +
        '<div class="sp-m-tools"><button type="button" class="sp-btn" data-m-toggle-all="open">展开全部层</button><button type="button" class="sp-btn" data-m-toggle-all="close">收起全部层</button></div>' +
        bands.map((band) => {
          const open = mobileOpen.has(band.id);
          const modRows = band.modules.map((m) =>
            `<div class="sp-m-node-row"><button type="button" class="sp-m-node tone-${toneOf(m.status)}" data-maturity="${esc(m.maturity)}" data-m-node="${m.id}"><span class="sp-m-node-name"><i class="sp-dot tone-${toneOf(m.status)}"></i>${esc(m.short || m.name)}</span><span class="sp-m-node-status">${esc(m.status)} · ${esc(MATURITY_SHORT[m.maturity] || "")}</span></button></div>`
          ).join("");
          return `<div class="sp-m-layer${band.id === "FB" ? " sp-m-layer-feedback" : ""}" data-layer="${band.id}">` +
            `<button type="button" class="sp-m-layer-head" data-m-layer="${band.id}" aria-expanded="${open}">` +
              `<span class="sp-layer-code">${band.id === "FB" ? "FB" : band.id}</span><span class="sp-m-layer-title"><b>${esc(bandTitle(band))}</b><small>${esc(band.tag_role || "")}</small></span>` +
              `<span class="sp-m-layer-meta">${band.modules.length} 模块</span></button>` +
            (open ? `<div class="sp-m-layer-body">${modRows}</div>` : "") +
          "</div>";
        }).join("") + "</div>";
    }

    function relatedSet(id) {
      const m = moduleIndex.get(id);
      const related = new Set();
      if (!m) return related;
      (m.dep_relations || []).forEach((r) => related.add(r.id));
      (m.dependents || []).forEach((d) => related.add(d));
      return related;
    }

    function clearHighlights() {
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => el.classList.remove("is-dim", "is-selected", "is-related"));
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((el) => el.classList.remove("is-emphasis", "is-dim", "is-selected-rel", "is-upstream", "is-downstream"));
    }

    function highlightDependencies(id) {
      const m = moduleIndex.get(id);
      const related = relatedSet(id);
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => {
        const nid = el.dataset.id;
        el.classList.toggle("is-dim", Boolean(m && nid !== id && !related.has(nid)));
        el.classList.toggle("is-selected", nid === id);
        el.classList.toggle("is-related", Boolean(m && related.has(nid)));
      });
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        const match = Boolean(m && (edge.dataset.to === id || edge.dataset.from === id));
        edge.classList.toggle("is-emphasis", match);
        edge.classList.toggle("is-upstream", Boolean(match && edge.dataset.to === id));
        edge.classList.toggle("is-downstream", Boolean(match && edge.dataset.from === id));
        edge.classList.toggle("is-dim", Boolean(m && !match));
      });
    }

    function moduleMatches(m) {
      if (layerFilter && m.bandId !== layerFilter) return false;
      if (statusFilter && m.status !== statusFilter) return false;
      if (searchQ) {
        const hay = [m.id, m.name, m.short || "", m.role || "", m.status, m.maturity_label || "", (m.code_files || []).join(" ")].join(" ").toLowerCase();
        if (!hay.includes(searchQ)) return false;
      }
      return true;
    }

    function applyFilters() {
      const active = Boolean(searchQ || layerFilter || statusFilter);
      const matched = new Set();
      moduleIndex.forEach((m, mid) => { if (!active || moduleMatches(m)) matched.add(mid); });
      shell.stageEl.querySelectorAll(".sp-node, .sp-m-node").forEach((el) => {
        const nid = el.dataset.id || el.dataset.mNode;
        el.classList.toggle("is-filter-dim", Boolean(active && !matched.has(nid)));
      });
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        edge.classList.toggle("is-filter-dim", Boolean(active && (!matched.has(edge.dataset.from) || !matched.has(edge.dataset.to))));
      });
      shell.diagramEl.dataset.depMode = depMode;
      shell.diagramEl.dataset.filtersActive = active ? "true" : "";
      const cnt = shell.diagramEl.querySelector(".sp-filter-count");
      if (cnt) {
        cnt.textContent = active
          ? `匹配 ${matched.size} / ${moduleIndex.size} 模块 · 34 条依赖全部保留在图与清单中`
          : `${moduleIndex.size} 个模块 · ${summary.dependency_count || 34} 条依赖（默认突出代码/Schema 实证）`;
      }
      if (mobile && active) {
        const bandsWithMatch = new Set();
        moduleIndex.forEach((m) => { if (moduleMatches(m)) bandsWithMatch.add(m.bandId); });
        if (Array.from(bandsWithMatch).some((b) => !mobileOpen.has(b))) {
          mobileOpen = new Set([...mobileOpen, ...bandsWithMatch]);
          refreshMobile();
        }
      }
    }

    function applyLocalOnly() {
      const diag = shell.diagramEl;
      diag.dataset.local = localOnly && selectedId ? "true" : "";
      const btn = diag.querySelector('[data-action="isolate-related"]');
      if (btn) {
        btn.disabled = !selectedId;
        btn.setAttribute("aria-pressed", String(Boolean(localOnly && selectedId)));
        btn.classList.toggle("is-playing", Boolean(localOnly && selectedId));
      }
      if (!selectedId || !localOnly) {
        shell.stageEl.querySelectorAll(".is-local-hidden, .is-local-empty").forEach((el) => el.classList.remove("is-local-hidden", "is-local-empty"));
        return;
      }
      const related = relatedSet(selectedId);
      const keep = new Set([selectedId, ...related]);
      const visibleBands = new Set();
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => {
        const show = keep.has(el.dataset.id);
        el.classList.toggle("is-local-hidden", !show);
        if (show) visibleBands.add(el.dataset.layer);
      });
      shell.stageEl.querySelectorAll(".sp-band, .sp-layer-tag").forEach((el) => {
        const bandId = el.dataset.layer || el.dataset.layerId;
        el.classList.toggle("is-local-empty", !visibleBands.has(bandId));
      });
      shell.stageEl.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        const show = keep.has(edge.dataset.from) && keep.has(edge.dataset.to) && (edge.dataset.from === selectedId || edge.dataset.to === selectedId);
        edge.classList.toggle("is-local-hidden", !show);
      });
      shell.stageEl.querySelectorAll(".sp-arch-main-edges .sp-flow-seg").forEach((el) => el.classList.add("is-local-hidden"));
    }

    function renderRelationDetail(fromId, toId) {
      const mFrom = moduleIndex.get(fromId), mTo = moduleIndex.get(toId);
      if (!mFrom || !mTo) return;
      const rel = (mTo.dep_relations || []).find((r) => r.id === fromId);
      if (!rel) return;
      selectedRel = fromId + "->" + toId;
      selectedId = null;
      shell.diagramEl.dataset.selectedRel = selectedRel;
      shell.diagramEl.dataset.selected = "";
      localOnly = false;
      clearHighlights();
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => {
        if (el.dataset.id === fromId || el.dataset.id === toId) el.classList.add("is-related");
      });
      shell.stageEl.querySelectorAll(`.sp-dep-edge[data-from="${fromId}"][data-to="${toId}"]`).forEach((el) => el.classList.add("is-selected-rel", "is-emphasis"));
      applyLocalOnly();
      const kindDesc = {
        code: "代码实证：依赖方源码中直接 import / 调用上游模块的实现或函数（生成器已在源码中匹配验证字符串）。",
        schema: "Schema 契约：代码读取或校验上游模块定义的 Schema / 契约绑定，生成器已验证匹配字符串。",
        contract: "文档约定：跨进程、外部工具 argv 或工程流程约定，未在代码中直接 import 对方模块；不冒充代码级依赖。",
        planned: "规划未实现：该声明依赖涉及 PLANNED / DEFERRED 模块，当前尚无可用实现连接。"
      }[rel.kind] || rel.kind;
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">Relation Evidence / ' + esc(fromId + " → " + toId) + "</span>" +
          '<span class="sp-maturity-tag maturity-' + (rel.kind === "planned" ? "planned" : rel.kind === "contract" ? "research" : "active") + '">' + esc(DEP_KIND_LABEL[rel.kind]) + "</span></div>" +
        "<h3>上游：" + esc(mFrom.name) + " → 下游（依赖方）：" + esc(mTo.name) + "</h3>" +
        '<p class="sp-rel-states">' + badgeHtml(mFrom.status, mFrom.status_label) + ' <span class="sp-rel-arrow">──依赖方向→</span> ' + badgeHtml(mTo.status, mTo.status_label) + "</p>" +
        '<p class="sp-status-note"><b>关系性质：</b>' + esc(kindDesc) + "</p>" +
        "<h4>关系说明（为什么存在这条边）</h4><p>" + esc(rel.note) + "</p>" +
        (rel.declared_kind !== rel.kind ? '<p class="sp-status-note">声明时标为「' + esc(DEP_KIND_LABEL[rel.declared_kind]) + '」，因依赖方处于规划/延后状态，实际展示为「' + esc(DEP_KIND_LABEL[rel.kind]) + '」。</p>' : "") +
        (rel.pattern ? "<h4>源码匹配证据（构建时已校验）</h4>" + '<p class="sp-pattern-code"><code>' + esc(rel.pattern) + "</code></p>" : "") +
        "<h4>关系证据来源文件</h4>" + evidenceHtml([rel.file]) +
        '<h4>查看模块详情</h4><div class="sp-dep-buttons">' +
          '<button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(fromId) + '">查看上游模块：' + esc(mFrom.short || mFrom.name) + "</button>" +
          '<button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(toId) + '">查看下游模块：' + esc(mTo.short || mTo.name) + "</button></div>";
    }

    function renderDetail(id) {
      const m = moduleIndex.get(id);
      if (!m) return;
      selectedId = id;
      selectedRel = null;
      shell.diagramEl.dataset.selectedRel = "";
      clearHighlights();
      highlightDependencies(id);
      const renderRelItems = (items, evPairFn) => {
        if (!items.length) return "";
        return '<div class="sp-rel-list">' + items.map((item) => {
          const [evF, evT] = evPairFn(item);
          return '<div class="sp-rel-item"><button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(item.id) + '">' +
              '<span class="sp-dep-kind">' + esc(DEP_KIND_LABEL[item.kind] || item.kind) + "</span>" +
              esc((moduleIndex.get(item.id) || {}).short || item.id) + '<span class="sp-dep-state">' + esc(item.target_status) + "</span></button>" +
            '<button type="button" class="sp-btn sp-rel-evidence-btn" data-rel-from="' + esc(evF) + '" data-rel-to="' + esc(evT) + '" title="' + esc(item.note) + '">关系证据</button></div>';
        }).join("") + "</div>";
      };
      const up = m.dep_relations || [];
      const down = (m.dependents || []).map((did) => {
        const child = moduleIndex.get(did);
        const rel = (child.dep_relations || []).find((r) => r.id === id);
        return rel ? { id: did, kind: rel.kind, note: rel.note, target_status: child.status } : { id: did, kind: "contract", note: "", target_status: child.status };
      });
      const codeBlock = (m.code_files || []).length
        ? '<div class="sp-evidence">' + m.code_files.map((path) => '<a href="' + esc(repoLinkUrl(path)) + '" target="_blank" rel="noopener" title="' + esc(path) + '">' + esc(path.split("/").filter(Boolean).pop()) + "</a>").join("") + "</div>" +
          '<p class="sp-evidence-paths">' + m.code_files.map((x) => "<span>" + esc(x) + "</span>").join("") + "</p>"
        : '<p class="sp-detail-empty">仓库中暂无该模块的实现代码（' + esc(m.maturity_label || "") + '）。</p>';
      const contractBlock = (m.contract_files || []).length ? evidenceHtml(m.contract_files) : '<p class="sp-detail-empty">无独立契约文件记录</p>';
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">' + esc(m.bandId + " / " + m.id) + "</span>" + badgeHtml(m.status, m.status_label) + "</div>" +
        "<h3>" + esc(m.name) + "</h3>" +
        '<div class="sp-detail-grid"><div>' +
          '<p class="sp-maturity-line"><span class="sp-maturity-tag maturity-' + esc(m.maturity) + '">' + esc(m.maturity_label) + "</span> " + esc(m.maturity_note || "") + "</p>" +
          '<p><b>所属分组：</b>' + esc(m.bandId + " / " + m.bandName) + (m.bandKind === "feedback" ? "（跨层闭环，非 L0–L5 编号层）" : "") + "</p>" +
          "<h4>职责</h4><p>" + esc(m.role) + "</p>" +
          '<p class="sp-status-note">' + esc(m.status_explanation || "") + "</p>" +
          "<h4>输入</h4>" + listItems(m.inputs) +
          "<h4>输出</h4>" + listItems(m.outputs) + "</div>" +
          "<div><h4>上游依赖（点击模块跳转；点击「关系证据」查看来源与源码匹配）</h4>" + (up.length ? renderRelItems(up, (it) => [it.id, id]) : '<p class="sp-detail-empty">无上游模块依赖</p>') +
          "<h4>下游依赖本模块</h4>" + (down.length ? renderRelItems(down, (it) => [id, it.id]) : '<p class="sp-detail-empty">无下游模块依赖</p>') +
          "<h4>实现代码（存在 ≠ 已通过验收）</h4>" + codeBlock +
          "<h4>契约 / 验收与报告证据</h4>" + contractBlock + "</div></div>";
      shell.diagramEl.dataset.selected = id;
      applyLocalOnly();
      applyFilters();
    }

    function renderOverview() {
      const mc = summary.maturity_counts || {};
      const kc = summary.dep_kind_counts || {};
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">Topology / Lane Routing</span><span class="badge active">代码/Schema 默认突出</span></div>' +
        "<h3>" + summary.module_count + " 个模块 / " + summary.dependency_count + " 条有证据依赖</h3>" +
        "<p>跨层依赖使用右侧独立纵向 Lane Routing：从源模块底部进入层间通道，沿右侧走廊纵向行进，再由目标层上方通道进入目标模块——不穿过中间层模块盒。同层依赖走模块上方弧线。</p>" +
        "<h4>默认视觉权重（全部 " + summary.dependency_count + " 条保留）</h4>" +
        '<div class="sp-dep-legend-detail">' +
          '<div><span class="sp-line-swatch sw-code"></span><b>代码实证 ' + (kc.code || 0) + " 条</b>：实线高亮（默认突出），源码直接 import/调用</div>" +
          '<div><span class="sp-line-swatch sw-schema"></span><b>Schema 契约 ' + (kc.schema || 0) + " 条</b>：点划线高亮（默认突出），契约校验关系</div>" +
          '<div><span class="sp-line-swatch sw-contract"></span><b>文档约定 ' + (kc.contract || 0) + " 条</b>：低透明度虚线（不冒充代码依赖），点击线或搜索可查看来源</div>" +
          '<div><span class="sp-line-swatch sw-planned"></span><b>规划未实现 ' + (kc.planned || 0) + " 条</b>：低透明度紫色点线（PLANNED/DEFERRED 声明依赖），可用开关隐藏</div>" +
        "</div>" +
        "<h4>模块成熟度分布</h4>" +
        '<div class="sp-media-metrics">' + ["active", "research", "planned", "blocked", "waiting"].map((k) => '<div class="sp-mm"><small>' + esc({ active: "已接入 / 平台活动", research: "实验验证中", planned: "规划 / 延后", blocked: "许可阻塞 / 未通过", waiting: "等待人工验收" }[k]) + "</small><b>" + (mc[k] || 0) + " 个模块</b></div>").join("") + "</div>" +
        "<h4>查询方式</h4>" + listItems([
          "模块搜索 / 层级 / 状态过滤只降低非匹配项的视觉权重，不删除任何模块或依赖。",
          "点击任意连接线（细线周围 10px 内均可点击）打开「关系证据」：查看依赖方向、关系类型、说明、源码匹配字符串与来源文件。",
          "点击模块高亮其直接上游与下游；点击「局部关系」只保留直接相关模块与边。"
        ]);
    }

    function renderLayerDetail(band) {
      if (!band) return;
      const counts = {};
      band.modules.forEach((m) => { counts[m.maturity] = (counts[m.maturity] || 0) + 1; });
      shell.detailEl.innerHTML =
        '<div class="sp-detail-head"><span class="sp-detail-id">' + (band.id === "FB" ? "Feedback Rail / FB" : "Layer / " + band.id) + '</span><span class="badge active">已突出本层 · 其余层已弱化</span></div>' +
        "<h3>" + esc(band.id === "FB" ? "FB：跨层评价与反馈闭环" : band.id + "：" + band.name) + "</h3>" +
        '<p class="sp-status-note">' + esc(band.role || "") + "</p>" +
        '<p class="sp-maturity-line">' + ["active", "research", "planned", "blocked", "waiting"].filter((k) => counts[k]).map((k) => '<span class="sp-maturity-tag maturity-' + k + '">' + esc({ active: "已接入", research: "实验", planned: "规划/延后", blocked: "阻塞/未通过", waiting: "等待验收" }[k]) + " " + counts[k] + "</span>").join(" ") + "</p>" +
        "<h4>本层模块（" + band.modules.length + "）</h4>" +
        '<div class="sp-dep-buttons">' + band.modules.map((m) => '<button type="button" class="sp-btn sp-dep-btn" data-select-node="' + esc(m.id) + '">' + esc(m.short || m.name) + " · " + esc(m.status) + "</button>").join("") + "</div>" +
        '<p class="sp-detail-empty">再次点击该层标签、点击「复位」或双击画布空白可恢复全部层级。</p>';
    }

    function applyClasses(step) {
      bands.forEach((band, i) => {
        const lit = step > i, cur = step > 0 && step - 1 === i;
        shell.stageEl.querySelectorAll(`.sp-band[data-layer="${band.id}"]`).forEach((b) => {
          b.classList.toggle("is-lit", lit);
          b.classList.toggle("is-current", cur);
        });
        band.modules.forEach((m) => {
          const nodeEl = shell.stageEl.querySelector(`.sp-node[data-id="${m.id}"]`);
          if (nodeEl) { nodeEl.classList.toggle("is-lit", lit); nodeEl.classList.toggle("is-current", cur); }
        });
      });
      shell.stageEl.querySelectorAll(".sp-flow-seg").forEach((edgeEl) => {
        const flowStep = Number(edgeEl.dataset.flowStep || 0);
        edgeEl.classList.toggle("is-lit", step >= flowStep && flowStep > 0);
      });
      shell.diagramEl.dataset.feedbackActive = step >= total ? "true" : "";
    }

    function applyLayerFocus() {
      const diag = shell.diagramEl;
      diag.dataset.focusLayer = focusLayerId || "";
      shell.stageEl.querySelectorAll(".sp-band, .sp-layer-tag").forEach((el) => {
        const id = el.dataset.layer || el.dataset.layerId;
        el.classList.toggle("is-focus-layer", Boolean(focusLayerId && id === focusLayerId));
        el.classList.toggle("is-layer-dim", Boolean(focusLayerId && id !== focusLayerId));
      });
      shell.stageEl.querySelectorAll(".sp-node").forEach((el) => {
        const inFocus = Boolean(focusLayerId && el.dataset.layer === focusLayerId);
        el.classList.toggle("is-focus-node", inFocus);
        el.classList.toggle("is-dim-layer-node", Boolean(focusLayerId && !inFocus));
      });
    }

    function refreshMobile() {
      shell.stageEl.innerHTML = buildMobileMarkup();
      bindMobile();
      applyFilters();
    }

    function mountSvg(preserveStep) {
      const keepStep = typeof preserveStep === "number" ? preserveStep : Number(shell.diagramEl.dataset.step || 0);
      if (mobile) {
        refreshMobile();
        svgEl = null;
        engine.rebuild();
        engine.buildParticles([]);
        engine.jumpTo(keepStep || total, reducedMotion() ? "reduced-static" : "paused");
        applyLayerFocus();
        return;
      }
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      buildDepHitLayer();
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll('.sp-flow-seg[data-kind="main"], .sp-flow-seg[data-kind="feedback"]')));
      engine.jumpTo(keepStep, reducedMotion() ? "reduced-static" : "paused");
      applyLayerFocus();
      if (selectedRel) {
        const [f, tId] = selectedRel.split("->");
        renderRelationDetail(f, tId);
      } else if (selectedId) { highlightDependencies(selectedId); applyLocalOnly(); }
      else if (focusLayerId) renderLayerDetail(layerById.get(focusLayerId));
      applyFilters();
    }

    function bindMobile() {
      shell.stageEl.querySelectorAll("[data-m-layer]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.mLayer;
          if (mobileOpen.has(id)) mobileOpen.delete(id); else mobileOpen.add(id);
          refreshMobile();
        });
      });
      shell.stageEl.querySelectorAll("[data-m-toggle-all]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (btn.dataset.mToggleAll === "open") mobileOpen = new Set(bands.map((b) => b.id));
          else mobileOpen = new Set();
          refreshMobile();
        });
      });
      shell.stageEl.querySelectorAll("[data-m-node]").forEach((btn) => {
        btn.addEventListener("click", () => renderDetail(btn.dataset.mNode));
      });
    }

    const haItems = data.human_acceptance || [];
    const vs204Ha = haItems.find((h) => (h.item_id || h.id) === "VS2-04") || {};
    const fbMods = (data.feedback_group && data.feedback_group.modules) || [];
    const fbHaMod = fbMods.find((m) => m.id === "human_acceptance") || {};
    const fbQualityMod = fbMods.find((m) => m.id === "quality_reports") || {};
    const vs204HaStatus = String(vs204Ha.status || "").toUpperCase();
    const fbHaStatus = String(fbHaMod.status || "").toUpperCase();
    const vs204Accepted = vs204HaStatus === "ACCEPTED" || (!vs204HaStatus && (fbHaStatus === "ACCEPTED" || fbHaStatus === "DONE"));
    const r001Status = String(fbQualityMod.status || "PARTIAL").toUpperCase();
    const fbReviewLabel = vs204Accepted
      ? "FB 质量 / CI / 人工验收（VS2-04 ACCEPTED · R-001 " + r001Status + "）"
      : "FB 质量 / CI / 人工验收（VS2-04 " + (vs204HaStatus || fbHaStatus || "PARTIAL") + "）";

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => {
        if (step === 0) return "完整拓扑（尚未激活数据流）";
        if (step <= layers.length) return layers[step - 1].id + " " + layers[step - 1].name;
        if (step === layers.length + 1) return fbReviewLabel;
        return "反馈闭环：缺陷 → 修复重跑";
      },
      getSvg: () => svgEl,
      buildTimeline(tl) {
        if (!global.gsap) return;
        layers.forEach((layer, i) => {
          const band = shell.stageEl.querySelector(`.sp-band[data-layer="${layer.id}"]`);
          const tag = shell.stageEl.querySelector(`.sp-layer-tag[data-layer-id="${layer.id}"]`);
          const nodes = Array.from(shell.stageEl.querySelectorAll(`.sp-node[data-layer="${layer.id}"]`));
          if (band) tl.fromTo(band, { opacity: 0.45 }, { opacity: 1, duration: 0.4, ease: "power1.out" }, i + 0.05);
          if (tag) tl.fromTo(tag, { opacity: 0.5 }, { opacity: 1, duration: 0.35 }, i + 0.05);
          if (nodes.length) tl.fromTo(nodes, { opacity: 0.15 }, { opacity: 1, duration: 0.4, stagger: 0.04, ease: "power2.out" }, i + 0.12);
          const edge = shell.stageEl.querySelector(`.sp-flow-seg[data-kind="main"][data-flow-step="${i + 1}"]`);
          if (edge) tl.fromTo(edge, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.7, ease: "power1.inOut" }, Math.max(0, i - 0.05) + 0.12);
        });
        const fbIdx = layers.length;
        const fbBand = shell.stageEl.querySelector('.sp-band[data-layer="FB"]');
        if (fbBand) tl.fromTo(fbBand, { opacity: 0.4 }, { opacity: 1, duration: 0.45 }, fbIdx + 0.05);
        const fbNodes = Array.from(shell.stageEl.querySelectorAll('.sp-node[data-layer="FB"]'));
        if (fbNodes.length) tl.fromTo(fbNodes, { opacity: 0.2 }, { opacity: 1, duration: 0.4, stagger: 0.06 }, fbIdx + 0.1);
        const toFb = shell.stageEl.querySelector('.sp-flow-seg[data-kind="main"][data-flow-step="' + (fbIdx + 1) + '"]');
        if (toFb) tl.fromTo(toFb, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.7, ease: "power1.inOut" }, fbIdx + 0.12);
        const fbEdge = shell.stageEl.querySelector('.sp-flow-seg[data-kind="feedback"]');
        const conEdge = shell.stageEl.querySelector('.sp-flow-seg[data-kind="constraint"]');
        if (fbEdge) tl.fromTo(fbEdge, { opacity: 0.12 }, { opacity: 0.95, duration: 0.6, ease: "power1.out" }, total - 1 + 0.15);
        if (conEdge) tl.fromTo(conEdge, { opacity: 0.1 }, { opacity: 0.85, duration: 0.6, ease: "power1.out" }, total - 1 + 0.25);
      },
      applyClasses,
      onExtraAction(action) {
        if (action === "toggle-deps") {
          depsShown = !depsShown;
          shell.stageEl.querySelectorAll(".sp-deps, .sp-dep-hits, .sp-arch-main-edges").forEach((g) => g.classList.toggle("is-hidden", !depsShown));
          const btn = shell.diagramEl.querySelector('[data-action="toggle-deps"]');
          if (btn) { btn.setAttribute("aria-pressed", String(depsShown)); btn.classList.toggle("is-playing", depsShown); }
        } else if (action === "toggle-planned-deps") {
          plannedShown = !plannedShown;
          shell.stageEl.querySelectorAll('.sp-dep-edge.dep-planned').forEach((e) => e.classList.toggle("is-planned-hidden", !plannedShown));
          shell.stageEl.querySelectorAll('.sp-dep-hit').forEach((hp) => {
            const e = shell.stageEl.querySelector(`.sp-dep-edge[data-from="${hp.dataset.from}"][data-to="${hp.dataset.to}"]`);
            if (e && e.classList.contains("dep-planned")) hp.classList.toggle("is-planned-hidden", !plannedShown);
          });
          const btn = shell.diagramEl.querySelector('[data-action="toggle-planned-deps"]');
          if (btn) { btn.setAttribute("aria-pressed", String(plannedShown)); btn.classList.toggle("is-playing", plannedShown); }
        } else if (action === "isolate-related") {
          if (!selectedId) return;
          localOnly = !localOnly;
          applyLocalOnly();
        } else if (action === "clear-filters") {
          searchQ = ""; layerFilter = ""; statusFilter = ""; depMode = "default";
          const si = shell.diagramEl.querySelector(".sp-module-search");
          const lf = shell.diagramEl.querySelector(".sp-filter-layer");
          const sf = shell.diagramEl.querySelector(".sp-filter-status");
          const dm = shell.diagramEl.querySelector(".sp-dep-mode-select");
          if (si) si.value = "";
          if (lf) lf.value = "";
          if (sf) sf.value = "";
          if (dm) dm.value = "default";
          applyFilters();
        }
      },
      onReset() {
        focusLayerId = null;
        localOnly = false;
        selectedId = null;
        selectedRel = null;
        shell.diagramEl.dataset.selected = "";
        shell.diagramEl.dataset.selectedRel = "";
        shell.diagramEl.dataset.focusLayer = "";
        applyLayerFocus();
        applyLocalOnly();
        clearHighlights();
        applyFilters();
        renderOverview();
      }
    });

    // Filter inputs (attached once; live outside .sp-stage)
    shell.diagramEl.querySelector(".sp-module-search").addEventListener("input", (e) => { searchQ = e.target.value.trim().toLowerCase(); applyFilters(); });
    shell.diagramEl.querySelector(".sp-filter-layer").addEventListener("change", (e) => { layerFilter = e.target.value; applyFilters(); });
    shell.diagramEl.querySelector(".sp-filter-status").addEventListener("change", (e) => { statusFilter = e.target.value; applyFilters(); });
    shell.diagramEl.querySelector(".sp-dep-mode-select").addEventListener("change", (e) => { depMode = e.target.value; applyFilters(); });

    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => {
        if (focusLayerId) { focusLayerId = null; applyLayerFocus(); }
        localOnly = false;
        renderDetail(id);
      },
      layer: (layerId) => {
        if (mobile) return;
        focusLayerId = focusLayerId === layerId ? null : layerId;
        selectedId = null;
        selectedRel = null;
        localOnly = false;
        shell.diagramEl.dataset.selected = "";
        shell.diagramEl.dataset.selectedRel = "";
        clearHighlights();
        applyLayerFocus();
        applyLocalOnly();
        applyFilters();
        if (focusLayerId) renderLayerDetail(layerById.get(focusLayerId));
        else renderOverview();
      }
    });

    // Relation evidence clicks on dependency hit paths and detail evidence buttons
    shell.diagramEl.addEventListener("click", (event) => {
      const relBtn = event.target.closest("[data-rel-from]");
      if (relBtn) { renderRelationDetail(relBtn.dataset.relFrom, relBtn.dataset.relTo); return; }
      const hit = event.target.closest(".sp-dep-hit");
      if (hit) renderRelationDetail(hit.dataset.from, hit.dataset.to);
    });

    shell.stageEl.addEventListener("dblclick", (event) => {
      if (event.target.closest(".sp-layer-tag") || event.target.closest(".sp-dep-hit")) return;
      if (focusLayerId || selectedId || selectedRel || localOnly) {
        focusLayerId = null; selectedId = null; selectedRel = null; localOnly = false;
        shell.diagramEl.dataset.selected = "";
        shell.diagramEl.dataset.selectedRel = "";
        applyLayerFocus();
        applyLocalOnly();
        clearHighlights();
        applyFilters();
        renderOverview();
      }
    });

    mountSvg(total);
    renderOverview();
    applyLayerFocus();
    applyFilters();
    const depsBtn = shell.diagramEl.querySelector('[data-action="toggle-deps"]');
    if (depsBtn) { depsBtn.setAttribute("aria-pressed", "true"); depsBtn.classList.add("is-playing"); }
    const plannedBtn = shell.diagramEl.querySelector('[data-action="toggle-planned-deps"]');
    if (plannedBtn) { plannedBtn.setAttribute("aria-pressed", "true"); plannedBtn.classList.add("is-playing"); }
    if (engine.tl) {
      if (reducedMotion()) engine.jumpTo(total, "reduced-static");
      else engine.play();
    } else {
      engine.jumpTo(total, "static-fallback");
    }

    const observer = observeLayout(shell.stageEl, () => {
      const nextMobile = shell.stageEl.clientWidth > 0 && shell.stageEl.clientWidth < 760;
      if (nextMobile !== mobile) {
        mobile = nextMobile;
        focusLayerId = null;
        shell.diagramEl.dataset.focusLayer = "";
        mountSvg(total);
        if (!mobile && !reducedMotion()) engine.play();
        if (!mobile) renderOverview();
      }
    });

    const ctrl = {
      destroy() { observer.disconnect(); engine.destroy(); },
      selectNode(id) {
        if (!moduleIndex.has(id)) return false;
        focusLayerId = null;
        localOnly = false;
        applyLayerFocus();
        applyLocalOnly();
        renderDetail(id);
        return true;
      },
      clearSelection() {
        focusLayerId = null;
        selectedId = null;
        selectedRel = null;
        localOnly = false;
        shell.diagramEl.dataset.selected = "";
        shell.diagramEl.dataset.selectedRel = "";
        shell.diagramEl.dataset.focusLayer = "";
        applyLayerFocus();
        applyLocalOnly();
        clearHighlights();
        applyFilters();
        renderOverview();
      }
    };
    controllers.push(ctrl);
    root.__spController = ctrl;
    architectureController = ctrl;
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
            `<text x="${p.x}" y="${p.y + 68}" text-anchor="middle" font-family="monospace" font-size="12" fill="#9bb2c9">${esc(stage.id === "Stage 0" ? "Contract merged" : stage.status === "DONE" ? "Gate PASS" : stage.status === "IN_PROGRESS" ? "Gate NOT_PASSED" : "未获准开工")}</text>` +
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
    // Open current IN_PROGRESS stage by default, or fall back to the last DONE stage when all completed stages are DONE
    const inProgressIdx = stages.findIndex((s) => s.status === "IN_PROGRESS");
    const lastDoneIdx = stages.reduce((acc, s, idx) => (s.status === "DONE" ? idx : acc), -1);
    const activeIdx = inProgressIdx >= 0 ? inProgressIdx : lastDoneIdx;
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
    selectArchitectureModule(id) { return architectureController ? architectureController.selectNode(id) : false; },
    destroyAll() { controllers.slice().forEach((c) => c.destroy()); controllers.length = 0; }
  };
})(window);
