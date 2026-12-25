/* Kynorbit Portal V3 Correction — GSAP Diagram Engine (blueprint sample pages)
 * Exposes window.KynorbitBlueprint = { mountLoop, mountArchitecture, mountPipeline, destroyAll }.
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
      done: "#157347", active: "#0b4ea2", wait: "#b7791f", blocked: "#b42318", planned: "#64788a"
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
      : '<p class="bp-detail-empty">暂无记录</p>';
  }

  function evidenceHtml(paths) {
    if (!paths || !paths.length) return '<p class="bp-detail-empty">暂无记录</p>';
    return '<div class="bp-evidence">' + paths.map((path) => {
      const clean = String(path);
      return '<a href="' + esc(repoLinkUrl(clean)) + '" target="_blank" rel="noopener" title="' + esc(clean) + '">' + esc(clean.split("/").filter(Boolean).pop()) + "</a>";
    }).join("") + "</div>" + '<p class="bp-evidence-paths">' + paths.map((p) => "<span>" + esc(p) + "</span>").join("") + "</p>";
  }

  function svgArrowDef(id, color) {
    return '<marker id="' + id + '" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
      '<path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="' + color + '"/></marker>';
  }

  /* Shared diagram shell with delegated controls */
  function buildShell(root, opts) {
    const id = "bp-" + (++uidCounter);
    root.innerHTML =
      '<div class="bp-diagram" id="' + id + '" data-bp-diagram="' + esc(opts.kind) + '" data-engine="' + (global.gsap ? "gsap" : "css-fallback") + '" data-step="0" data-state="idle">' +
        '<div class="bp-head"><div><h2>' + esc(opts.title) + '</h2><p>' + esc(opts.note || "") + '</p></div>' +
          '<div class="bp-legend" aria-label="状态图例">' +
            [["DONE / 完成", "done"], ["ACTIVE / 活动中", "active"], ["PARTIAL / WAITING", "wait"], ["REJECTED / BLOCKED", "blocked"], ["PLANNED", "planned"]].map((pair) =>
              '<span class="bp-legend-item"><i class="bp-dot tone-' + pair[1] + '"></i>' + esc(pair[0]) + "</span>").join("") +
          "</div></div>" +
        '<div class="bp-toolbar" role="group" aria-label="时间轴与视图控制">' +
          '<button type="button" class="bp-btn" data-action="play" aria-pressed="false">播放</button>' +
          '<button type="button" class="bp-btn" data-action="pause">暂停</button>' +
          '<button type="button" class="bp-btn" data-action="step">单步</button>' +
          '<button type="button" class="bp-btn" data-action="replay">重播</button>' +
          '<button type="button" class="bp-btn" data-action="reset">复位</button>' +
          (opts.extraToolbar || "") +
          '<span class="bp-progress" aria-live="polite"></span>' +
        "</div>" +
        '<div class="bp-body' + (opts.withSide ? " bp-side-body" : "") + '">' +
          '<div class="bp-stage"></div>' +
          (opts.withSide ? '<aside class="bp-side"><div class="bp-detail" aria-live="polite"></div></aside>' : "") +
        "</div>" +
        (opts.withSide ? "" : '<div class="bp-detail-full"><div class="bp-detail" aria-live="polite"></div></div>') +
        '<details class="bp-a11y"><summary>文字版节点清单（无动画也可读取全部节点状态）</summary><ul class="bp-a11y-list">' +
          (opts.a11yItems || []).map((item) => "<li><b>" + esc(item.label) + "</b>：" + esc(item.status) + "</li>").join("") +
        "</ul></details>" +
      "</div>";

    return {
      id,
      diagramEl: root.querySelector(".bp-diagram"),
      stageEl: root.querySelector(".bp-stage"),
      detailEl: root.querySelector(".bp-detail"),
      progressEl: root.querySelector(".bp-progress")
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
      layer.setAttribute("class", "bp-particle-layer");
      cfg.getSvg().appendChild(layer);
      particleLayer = layer;
      paths.forEach((path, index) => {
        const circle = document.createElementNS(ns, "circle");
        circle.setAttribute("r", index % 2 === 0 ? "4.4" : "3.4");
        circle.setAttribute("class", "bp-particle");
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
      const layerTag = event.target.closest(".bp-layer-tag");
      if (layerTag && handlers.layer) { handlers.layer(layerTag.dataset.layerId); return; }
      const node = event.target.closest(".bp-node");
      if (node && handlers.node) handlers.node(node.dataset.id);
    });

    shell.stageEl.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      const layerTag = event.target.closest(".bp-layer-tag");
      if (layerTag && handlers.layer) { event.preventDefault(); handlers.layer(layerTag.dataset.layerId); return; }
      const node = event.target.closest(".bp-node");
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
      let inner = "<defs>" + svgArrowDef(arrowMain, "#0b4ea2") + svgArrowDef(arrowRet, "#d9481f") + "</defs>";

      if (!mobile) {
        inner += '<g class="bp-hub-ornament" aria-hidden="true">' +
          '<circle cx="' + L.cx + '" cy="' + L.cy + '" r="' + (L.ry - 78) + '" fill="none" stroke="#c9d7e3" stroke-width="1" stroke-dasharray="3 5"/>';
        inner += '<ellipse cx="' + L.cx + '" cy="' + L.cy + '" rx="' + L.rx + '" ry="' + L.ry + '" fill="none" stroke="#d6e1eb" stroke-width="1"/>';
        inner += '<g class="bp-hub-ticks">';
        for (let deg = 0; deg < 360; deg += 15) {
          const rad = deg * Math.PI / 180;
          const r1 = L.ry - 68, r2 = deg % 45 === 0 ? L.ry - 55 : L.ry - 60;
          inner += '<line x1="' + (L.cx + r1 * Math.cos(rad)).toFixed(1) + '" y1="' + (L.cy + r1 * Math.sin(rad) * 0.86).toFixed(1) +
            '" x2="' + (L.cx + r2 * Math.cos(rad)).toFixed(1) + '" y2="' + (L.cy + r2 * Math.sin(rad) * 0.86).toFixed(1) + '" stroke="#8aa2b7" stroke-width="1"/>';
        }
        inner += "</g></g>";
      }

      inner += '<g class="bp-loop-edges">';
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
        inner += '<path class="bp-edge bp-flow-seg' + (isReturn ? " bp-return-seg" : "") + '" data-index="' + i + '" pathLength="1" d="' + d + '" style="stroke-dasharray:1" marker-end="url(#' + (isReturn ? arrowRet : arrowMain) + ')"/>';
      }
      if (!mobile) {
        const lx = L.cx + (L.rx + 46) * Math.cos(-2.02), ly = L.cy + (L.ry + 34) * Math.sin(-2.02);
        inner += '<text x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="end" font-size="11" fill="#d9481f" font-weight="700">反馈修正闭环</text>';
      } else {
        const last = L.pts[total - 1], first = L.pts[0];
        inner += '<text x="18" y="' + ((first.y + last.y) / 2) + '" transform="rotate(-90 18 ' + ((first.y + last.y) / 2) + ')" text-anchor="middle" font-size="11" fill="#d9481f" font-weight="700">迭代反馈回到目标</text>';
      }
      inner += "</g>";

      // Hub: central multi-ring status dial (desktop) or top engineering status plate (mobile)
      if (mobile) {
        inner += '<g class="bp-hub bp-hub-plate">' +
          '<rect x="14" y="16" width="392" height="52" rx="6" fill="#0b4ea2"/>' +
          '<text class="bp-hub-text" x="30" y="39" font-size="16">' + esc(center.label) + '</text>' +
          '<text class="bp-hub-text" x="30" y="57" font-size="11">' + esc(center.status) + '</text>' +
          '<text class="bp-hub-sub" x="392" y="45" text-anchor="end">' + esc(center.sub) + "</text></g>";
      } else {
        inner += '<g class="bp-hub" transform="translate(' + L.cx + ',' + L.cy + ')">' +
          '<circle r="86" fill="#f3f8fd" stroke="#0b4ea2" stroke-width="1.4" stroke-dasharray="4 4"/>' +
          '<circle class="bp-hub-ring" r="66"/>' +
          '<text class="bp-hub-text" y="-12" text-anchor="middle" font-size="22">' + esc(center.label) + "</text>" +
          '<text class="bp-hub-text" y="9" text-anchor="middle" font-size="12">' + esc(center.status) + "</text>" +
          '<text class="bp-hub-sub" y="28" text-anchor="middle">' + esc(center.sub) + "</text>" +
          "</g>";
      }

      inner += '<g class="bp-loop-nodes">';
      nodes.forEach((node, i) => {
        const p = L.pts[i];
        inner += '<g class="bp-node tone-' + toneOf(node.status) + '" data-id="' + esc(node.id) + '" tabindex="0" role="button" aria-label="' + esc(node.name + " " + node.status) + '" transform="translate(' + (p.x - L.boxW / 2).toFixed(1) + ',' + (p.y - L.boxH / 2).toFixed(1) + ')">' +
          '<rect class="bp-node-box" width="' + L.boxW + '" height="' + L.boxH + '" rx="6"/>' +
          '<circle cx="17" cy="21" r="5" fill="' + statusDotColor(node.status) + '"/>' +
          '<text class="bp-node-title" x="30" y="25" font-size="13">' + esc(node.name) + "</text>" +
          '<text class="bp-node-status" x="16" y="45">' + esc(node.status) + "</text>" +
          '<text x="' + (L.boxW - 12) + '" y="45" text-anchor="end" font-family="monospace" font-size="12" fill="#556b7f">0' + (i + 1) + "</text>" +
          '<rect x="0" y="0" width="' + L.boxW + '" height="' + L.boxH + '" fill="transparent" style="pointer-events:all"/>' +
          "</g>";
      });
      inner += "</g>";

      return '<svg class="bp-svg bp-svg-loop" data-orientation="' + (mobile ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="' + esc(data.title || "Kynorbit 核心工作闭环") + '">' + inner + "</svg>";
    }

    let svgEl = null;
    let engine = null;

    function renderDetail(node) {
      if (!node) return;
      selectedId = node.id;
      shell.detailEl.innerHTML =
        '<div class="bp-detail-grid">' +
          '<div><div class="bp-detail-head"><span class="bp-detail-id">Loop node / ' + esc(node.id) + '</span><span class="badge ' + toneOf(node.status) + '" data-status="' + esc(node.status) + '">' + esc(node.status_label || node.status) + "：" + esc(node.status) + "</span></div>" +
          "<h3>" + esc(node.name) + "</h3>" +
          '<p><b>职责：</b>' + esc(node.role) + "</p>" +
          '<p class="bp-status-note">' + esc(node.status_explanation || "") + "</p>" +
          '<p class="bp-field-title">证据来源</p>' + evidenceHtml(node.evidence) + "</div>" +
          '<div><p class="bp-field-title">输入</p>' + listItems(node.inputs) + '<p class="bp-field-title">输出</p>' + listItems(node.outputs) + "</div>" +
        "</div>";
      shell.diagramEl.dataset.selected = node.id;
      shell.stageEl.querySelectorAll(".bp-node").forEach((el) => el.classList.toggle("is-selected", el.dataset.id === node.id));
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "待启动" : (nodes[Math.min(total, step) - 1] || {}).name || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const nodeEls = Array.from(shell.stageEl.querySelectorAll(".bp-node"));
        const edgeEls = Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg"));
        nodeEls.forEach((el) => { gsap.set(el, { opacity: 0.42 }); });
        edgeEls.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        nodes.forEach((_, i) => {
          tl.to(nodeEls[i], { opacity: 1, duration: 0.45, ease: "power2.out" }, i);
          if (edgeEls[i]) tl.to(edgeEls[i], { strokeDashoffset: 0, duration: 0.85, ease: "power1.inOut" }, i + 0.1);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".bp-node").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".bp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step));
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
   * 2. Architecture — Isometric 6-layer stack + real depends_on topology
   * ------------------------------------------------------------------------- */
  function mountArchitecture(root, data) {
    const layers = data.layers || [];
    const total = layers.length;
    const shell = buildShell(root, {
      kind: "architecture",
      title: data.title || "六层技术架构：等距分层与模块依赖",
      note: data.note || "",
      withSide: true,
      a11yItems: layers.flatMap((layer) => layer.modules.map((m) => ({ label: layer.id + " / " + m.name, status: m.status })))
    });
    const moduleIndex = new Map();
    layers.forEach((layer) => layer.modules.forEach((m) => moduleIndex.set(m.id, Object.assign({ layerId: layer.id, layerName: layer.name }, m))));
    let mobile = shell.stageEl.clientWidth > 0 ? shell.stageEl.clientWidth < 720 : window.innerWidth < 860;
    let selectedId = null;
    let focusLayerId = null;
    let L = null;
    let currentVb = { x: 0, y: 0, w: 0, h: 0 };

    function layout() {
      if (mobile) {
        let y = 28;
        const layerBoxes = {}, nodePos = {};
        layers.forEach((layer) => {
          const cols = 2, boxW = 172, boxH = 52, gapX = 12, gapY = 12;
          const rows = Math.ceil(layer.modules.length / cols);
          const bandH = 46 + rows * (boxH + gapY) + 10;
          layerBoxes[layer.id] = { x: 14, y, w: 392, h: bandH, labelX: 26, labelY: y + 29 };
          layer.modules.forEach((m, j) => {
            const c = j % cols, r = Math.floor(j / cols);
            nodePos[m.id] = { x: 26 + c * (boxW + gapX), y: y + 42 + r * (boxH + gapY), w: boxW, h: boxH, cx: 26 + c * (boxW + gapX) + boxW / 2, cy: y + 42 + r * (boxH + gapY) + boxH / 2 };
          });
          y += bandH + 30;
        });
        return { vbW: 420, vbH: y + 6, layerBoxes, nodePos };
      }
      const cx = 640, slabHalfW = 400, slabHalfH = 118;
      const layerBoxes = {}, nodePos = {};
      layers.forEach((layer, i) => {
        const cy = 126 + i * 162;
        layerBoxes[layer.id] = { cx, cy, halfW: slabHalfW, halfH: slabHalfH, thick: 14, labelX: 16, labelY: cy - 21 };
        const ms = layer.modules;
        const rows = ms.length > 4 ? [ms.slice(0, 4), ms.slice(4)] : [ms];
        rows.forEach((rowItems, r) => {
          const rowOffsetY = rows.length > 1 ? (r === 0 ? -28 : 28) : -6;
          rowItems.forEach((m, j) => {
            const delta = j - (rowItems.length - 1) / 2;
            const mx = cx + delta * 106;
            const my = cy + rowOffsetY + delta * 8;
            nodePos[m.id] = { x: mx - 52, y: my - 22, cx: mx, cy: my, w: 104, h: 44 };
          });
        });
      });
      return { vbW: 1280, vbH: 1110, layerBoxes, nodePos };
    }

    function slabPolygon(box) {
      const { cx, cy, halfW, halfH, thick } = box;
      return {
        top: `${cx},${cy - halfH} ${cx + halfW},${cy} ${cx},${cy + halfH} ${cx - halfW},${cy}`,
        leftSide: `${cx - halfW},${cy} ${cx},${cy + halfH} ${cx},${cy + halfH + thick} ${cx - halfW},${cy + thick}`,
        rightSide: `${cx},${cy + halfH} ${cx + halfW},${cy} ${cx + halfW},${cy + thick} ${cx},${cy + halfH + thick}`
      };
    }

    function buildSvgMarkup() {
      L = layout();
      currentVb = { x: 0, y: 0, w: L.vbW, h: L.vbH };
      const arrowMain = "arr-arch-" + shell.id, arrowFb = "arr-arch-fb-" + shell.id;
      let s = "<defs>" + svgArrowDef(arrowMain, "#0b4ea2") + svgArrowDef(arrowFb, "#d9481f") + "</defs>";

      if (!mobile) {
        s += '<g class="bp-reg-marks" stroke="#b9c9d8" stroke-width="1">';
        for (let x = 80; x < L.vbW - 40; x += 160) {
          for (let y = 40; y < L.vbH - 20; y += 160) s += `<path d="M${x - 4} ${y}H${x + 4}M${x} ${y - 4}V${y + 4}"/>`;
        }
        s += "</g>";
      }

      s += '<g class="bp-slabs">';
      layers.forEach((layer) => {
        const b = L.layerBoxes[layer.id];
        if (mobile) {
          s += `<g class="bp-slab" data-layer="${layer.id}">` +
            `<rect class="bp-slab-face" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="7"/>` +
            `<line x1="${b.x}" y1="${b.y + 38}" x2="${b.x + b.w}" y2="${b.y + 38}" stroke="#b7c8d8" stroke-width="1"/>` +
            `<text x="${b.labelX}" y="${b.labelY}" class="bp-slab-id">${layer.id}</text>` +
            `<text x="${b.labelX + 32}" y="${b.labelY}" class="bp-slab-title" font-size="12">${esc(layer.name)}</text></g>`;
        } else {
          const poly = slabPolygon(b);
          s += `<g class="bp-slab" data-layer="${layer.id}">` +
            `<polygon class="bp-slab-side" points="${poly.leftSide}"/>` +
            `<polygon class="bp-slab-side" points="${poly.rightSide}" fill="#c9d6e2"/>` +
            `<polygon class="bp-slab-face" points="${poly.top}"/>` +
            `<text x="${b.cx + b.halfW - 22}" y="${b.cy + 4}" text-anchor="end" font-family="monospace" font-size="11" fill="#6b879f">${layer.modules.length} MODULES</text></g>`;
          s += `<g class="bp-layer-tag" data-layer-id="${layer.id}" tabindex="0" role="button" aria-label="聚焦层 ${layer.id} ${esc(layer.name)}" transform="translate(${b.labelX},${b.labelY - 16})">` +
            `<rect x="0" y="0" width="168" height="42" rx="4" fill="#e7eff7" stroke="#b6c8d8" class="bp-layer-tag-bg"/>` +
            `<text x="9" y="16" class="bp-slab-id">${layer.id}</text>` +
            `<text x="36" y="16" font-size="11" font-weight="700">${esc(layer.name.split(" ").slice(0, 2).join(" "))}</text>` +
            `<text x="9" y="33" class="bp-node-sub">点击聚焦 / 双击画布复位</text>` +
            `<rect class="bp-layer-hit" x="0" y="0" width="168" height="42" fill="transparent" style="pointer-events:all"/></g>`;
        }
      });
      s += "</g>";

      // Main inter-layer flow edges (ad.edges)
      s += '<g class="bp-arch-main-edges">';
      (data.edges || []).forEach((edge) => {
        const fromBox = L.layerBoxes[edge.from], toBox = L.layerBoxes[edge.to];
        if (!fromBox || !toBox) return;
        let d, extra = "", dashStyle = "1", marker = arrowMain;
        if (edge.feedback) { extra = " bp-edge-feedback"; dashStyle = "6 5"; marker = arrowFb; }
        else if (edge.dashed) { extra = " bp-edge-dashed"; dashStyle = "4 4"; }
        if (!mobile) {
          const portX = fromBox.cx - fromBox.halfW;
          if (edge.feedback) {
            const y1 = fromBox.cy + 22, y2 = toBox.cy - 22, xRight = 1122;
            d = `M ${fromBox.cx + fromBox.halfW - 12} ${y1} C ${xRight - 40} ${y1}, ${xRight} ${y1 - 20}, ${xRight} ${y1 - 60} L ${xRight} ${y2 + 60} C ${xRight} ${y2 + 20}, ${xRight - 40} ${y2}, ${toBox.cx + toBox.halfW - 12} ${y2}`;
          } else if (edge.dashed) {
            const y1 = fromBox.cy - 26, y2 = toBox.cy + 6, xFar = 1206;
            d = `M ${fromBox.cx + fromBox.halfW - 20} ${y1} C ${xFar} ${y1 + 20}, ${xFar} ${y2 - 40}, ${xFar} ${y2 - 120} L ${xFar} ${y2 - 40} C ${xFar} ${y2 - 10}, ${fromBox.cx + fromBox.halfW + 60} ${y2}, ${toBox.cx + toBox.halfW - 8} ${y2}`;
          } else {
            const spineX = 222, startY = fromBox.cy + 18, endY = toBox.cy - 18;
            d = `M ${portX + 30} ${startY} L ${spineX} ${startY + 10} L ${spineX} ${endY - 10} L ${portX + 20} ${endY}`;
          }
        } else {
          const sx = fromBox.x + 16, tx = toBox.x + 16, midX = 6;
          d = `M ${sx} ${fromBox.y + fromBox.h} L ${midX} ${fromBox.y + fromBox.h + 15} L ${midX} ${toBox.y - 15} L ${tx} ${toBox.y}`;
        }
        s += `<path class="bp-edge bp-flow-seg${extra}" data-from="${edge.from}" data-to="${edge.to}" pathLength="1" d="${d}" style="stroke-dasharray:${dashStyle}" marker-end="url(#${marker})"/>`;
      });
      s += "</g>";

      // Module depends_on topology edges (subtle default, highlighted on select)
      s += '<g class="bp-deps" aria-hidden="true">';
      layers.forEach((layer) => layer.modules.forEach((m) => {
        (m.depends_on || []).forEach((depId) => {
          const a = L.nodePos[depId], b = L.nodePos[m.id];
          if (!a || !b) return;
          let d;
          if (mobile) {
            const my = (a.y + a.h + b.y) / 2;
            d = `M ${a.cx} ${a.y + a.h} C ${a.cx} ${my}, ${b.cx} ${my}, ${b.cx} ${b.y}`;
          } else {
            const liA = layers.findIndex((l) => l.modules.some((mm) => mm.id === depId));
            const liB = layers.findIndex((l) => l.modules.some((mm) => mm.id === m.id));
            if (Math.abs(liB - liA) > 1) {
              const sx = a.x + a.w, sy = a.cy, tx = b.x + b.w, ty = b.cy, chX = 1076;
              d = `M ${sx} ${sy} C ${sx + 26} ${sy}, ${chX - 14} ${sy}, ${chX} ${sy + 18} L ${chX} ${ty - 18} C ${chX} ${ty - 6}, ${tx + 26} ${ty}, ${tx} ${ty}`;
            } else {
              const sx = a.cx, sy = a.y + a.h + 6, tx = b.cx, ty = b.y - 3;
              d = `M ${sx.toFixed(1)} ${sy.toFixed(1)} C ${sx.toFixed(1)} ${(sy + 20).toFixed(1)}, ${tx.toFixed(1)} ${(ty - 20).toFixed(1)}, ${tx.toFixed(1)} ${ty.toFixed(1)}`;
            }
          }
          s += `<path class="bp-dep-edge" data-from="${depId}" data-to="${m.id}" d="${d}" fill="none" stroke="#6f8da8" stroke-width="1.2"/>`;
        });
      }));
      s += "</g>";

      s += '<g class="bp-arch-nodes">';
      layers.forEach((layer) => layer.modules.forEach((m) => {
        const p = L.nodePos[m.id];
        s += `<g class="bp-node tone-${toneOf(m.status)}" data-id="${esc(m.id)}" data-layer="${layer.id}" tabindex="0" role="button" aria-label="${esc(m.name + " " + m.status)}" transform="translate(${p.x.toFixed(1)},${p.y.toFixed(1)})">` +
          (!mobile ? `<polygon points="0,${p.h} 7,${p.h + 6} ${p.w + 7},${p.h + 6} ${p.w},${p.h}" fill="#b8cad9"/>` : "") +
          `<rect class="bp-node-box" width="${p.w}" height="${p.h}" rx="5"/>` +
          `<circle cx="11" cy="14" r="4" fill="${statusDotColor(m.status)}"/>` +
          `<text class="bp-node-title" x="19" y="18" style="font-size:11px">${esc(m.short || m.name.slice(0, 8))}</text>` +
          `<text class="bp-node-status" x="10" y="${mobile ? 42 : 36}" style="font-size:8.5px">${esc(m.status)}</text>` +
          `<rect class="bp-node-hit" x="0" y="0" width="${p.w}" height="${p.h + (mobile ? 0 : 6)}" fill="transparent" style="pointer-events:all"/></g>`;
      }));
      s += "</g>";

      if (!mobile) {
        s += '<text x="1144" y="470" transform="rotate(90 1094 470)" font-size="11" fill="#d9481f" font-weight="700">L5 → L1 修复 / 重跑反馈闭环</text>';
        s += '<text x="1228" y="470" transform="rotate(90 1190 470)" font-size="11" fill="#0b4ea2">L0 → L5 验收目标约束</text>';
      }

      return '<svg class="bp-svg bp-svg-architecture" data-orientation="' + (mobile ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="Kynorbit 六层技术架构图">' + s + "</svg>";
    }

    function highlightDependencies(id) {
      const m = moduleIndex.get(id);
      const related = new Set();
      if (m) (m.depends_on || []).forEach((d) => related.add(d));
      const dependents = [];
      moduleIndex.forEach((candidate) => {
        if ((candidate.depends_on || []).includes(id)) { related.add(candidate.id); dependents.push(candidate.id); }
      });
      shell.stageEl.querySelectorAll(".bp-node").forEach((el) => {
        const nid = el.dataset.id;
        if (!focusLayerId || el.classList.contains("is-dim")) {
          el.classList.toggle("is-dim", Boolean(m && nid !== id && !related.has(nid)));
        }
      });
      shell.stageEl.querySelectorAll(".bp-dep-edge").forEach((edge) => {
        const match = m && (edge.dataset.to === id || edge.dataset.from === id);
        edge.classList.toggle("is-emphasis", Boolean(match));
        edge.classList.toggle("is-dim", Boolean(m && !match));
      });
      return { dependencies: m ? (m.depends_on || []) : [], dependents };
    }

    function clearModuleHighlight() {
      shell.stageEl.querySelectorAll(".bp-dep-edge.is-emphasis, .bp-dep-edge.is-dim").forEach((el) => el.classList.remove("is-emphasis", "is-dim"));
    }

    function renderDetail(id) {
      const m = moduleIndex.get(id);
      if (!m) return;
      selectedId = id;
      const rel = highlightDependencies(id);
      const depButtons = (list) => list.length
        ? '<div class="bp-dep-buttons">' + list.map((did) => {
            const target = moduleIndex.get(did);
            return '<button type="button" class="bp-btn bp-dep-btn" data-select-node="' + esc(did) + '">' + esc(target ? (target.short || target.name) : did) + "</button>";
          }).join("") + "</div>"
        : '<p class="bp-detail-empty">无直接依赖</p>';
      shell.detailEl.innerHTML =
        '<div class="bp-detail-head"><span class="bp-detail-id">' + esc(m.layerId + " / " + m.id.toUpperCase()) + "</span>" + badgeHtml(m.status, m.status_label) + "</div>" +
        "<h3>" + esc(m.name) + "</h3>" +
        '<p><b>所属层：</b>' + esc(m.layerName) + "</p>" +
        "<h4>职责</h4><p>" + esc(m.role) + "</p>" +
        '<p class="bp-status-note">' + esc(m.status_explanation || m.status_note || "") + "</p>" +
        "<h4>输入</h4>" + listItems(m.inputs) +
        "<h4>输出</h4>" + listItems(m.outputs) +
        "<h4>上游依赖模块（点击跳转并高亮拓扑）</h4>" + depButtons(rel.dependencies) +
        "<h4>下游依赖本模块</h4>" + depButtons(rel.dependents) +
        "<h4>证据与契约文件</h4>" + evidenceHtml(m.evidence);
      shell.diagramEl.dataset.selected = id;
      shell.stageEl.querySelectorAll(".bp-node").forEach((el) => el.classList.toggle("is-selected", el.dataset.id === id));
    }

    function applyClasses(step) {
      layers.forEach((layer, li) => {
        const lit = li < step, cur = step > 0 && li === step - 1;
        const slab = shell.stageEl.querySelector(`.bp-slab[data-layer="${layer.id}"]`);
        if (slab) {
          slab.classList.toggle("is-lit", lit);
          slab.classList.toggle("is-current", cur);
        }
        layer.modules.forEach((m) => {
          const nodeEl = shell.stageEl.querySelector(`.bp-node[data-id="${m.id}"]`);
          if (nodeEl) {
            nodeEl.classList.toggle("is-lit", lit);
            nodeEl.classList.toggle("is-current", cur);
          }
        });
      });
      shell.stageEl.querySelectorAll(".bp-arch-main-edges .bp-flow-seg").forEach((edgeEl) => {
        if (edgeEl.classList.contains("bp-edge-feedback") || edgeEl.classList.contains("bp-edge-dashed")) return;
        const fromIdx = layers.findIndex((l) => l.id === edgeEl.dataset.from);
        edgeEl.classList.toggle("is-lit", fromIdx >= 0 && fromIdx < step);
      });
    }

    let svgEl = null;
    let engine = null;

    function applyVb() {
      if (svgEl) svgEl.setAttribute("viewBox", [currentVb.x, currentVb.y, currentVb.w, currentVb.h].map((v) => v.toFixed(1)).join(" "));
    }

    function tweenViewBox(target, animate) {
      const gsap = global.gsap;
      if (animate && gsap && !reducedMotion()) {
        gsap.to(currentVb, { x: target.x, y: target.y, w: target.w, h: target.h, duration: 0.5, ease: "power2.inOut", overwrite: true, onUpdate: applyVb });
      } else {
        Object.assign(currentVb, target);
        applyVb();
      }
    }

    function resetFocus() {
      focusLayerId = null;
      shell.diagramEl.dataset.focusLayer = "";
      shell.stageEl.querySelectorAll(".bp-slab.is-dim, .bp-layer-tag.is-dim").forEach((el) => el.classList.remove("is-dim"));
      shell.stageEl.querySelectorAll(".bp-flow-seg.is-emphasis").forEach((el) => el.classList.remove("is-emphasis"));
      if (selectedId) {
        const keep = moduleIndex.get(selectedId);
        const related = new Set(keep ? (keep.depends_on || []) : []);
        related.add(selectedId);
        moduleIndex.forEach((c) => { if ((c.depends_on || []).includes(selectedId)) related.add(c.id); });
        shell.stageEl.querySelectorAll(".bp-node").forEach((el) => el.classList.toggle("is-dim", !related.has(el.dataset.id)));
      } else {
        shell.stageEl.querySelectorAll(".bp-node.is-dim").forEach((el) => el.classList.remove("is-dim"));
      }
      tweenViewBox({ x: 0, y: 0, w: L.vbW, h: L.vbH }, true);
      renderOverview();
    }

    function renderLayerDetail(layer) {
      if (!layer) return;
      shell.detailEl.innerHTML =
        '<div class="bp-detail-head"><span class="bp-detail-id">Layer / ' + esc(layer.id) + '</span><span class="badge active">聚焦单层</span></div>' +
        "<h3>" + esc(layer.id) + "：" + esc(layer.name) + "</h3>" +
        '<p class="bp-status-note">' + esc(layer.role || "") + "</p>" +
        "<h4>本层模块（" + layer.modules.length + "）</h4>" +
        '<div class="bp-dep-buttons">' + layer.modules.map((m) => {
          const cur = moduleIndex.get(m.id) || m;
          return '<button type="button" class="bp-btn bp-dep-btn" data-select-node="' + esc(m.id) + '">' + esc(cur.short || cur.name) + "：" + esc(cur.status) + "</button>";
        }).join("") + "</div>" +
        '<p class="bp-detail-empty" style="margin-top:12px">点击上方模块查看职责、输入、输出、上下游依赖与证据；再次点击左侧层标签、双击空白画布或点击“复位”回到总览。</p>';
    }

    function focusLayer(layerId) {
      if (focusLayerId === layerId) { resetFocus(); return; }
      focusLayerId = layerId;
      shell.diagramEl.dataset.focusLayer = layerId;
      clearModuleHighlight();
      shell.stageEl.querySelectorAll(".bp-node").forEach((el) => el.classList.remove("is-selected"));
      layers.forEach((layer) => {
        const isTarget = layer.id === layerId;
        const slab = shell.stageEl.querySelector(`.bp-slab[data-layer="${layer.id}"]`);
        if (slab) slab.classList.toggle("is-dim", !isTarget);
        layer.modules.forEach((m) => {
          const nodeEl = shell.stageEl.querySelector(`.bp-node[data-id="${m.id}"]`);
          if (nodeEl) nodeEl.classList.toggle("is-dim", !isTarget);
        });
      });
      shell.stageEl.querySelectorAll(".bp-flow-seg").forEach((el) => {
        el.classList.toggle("is-emphasis", el.dataset.from === layerId || el.dataset.to === layerId);
      });
      if (!mobile) {
        const b = L.layerBoxes[layerId];
        // Keep the left layer tags in frame (x=0) while cropping vertically around the focused slab.
        const w = 880, h = 480;
        const x = 0;
        const y = Math.max(0, Math.min(L.vbH - h, b.cy - h * 0.5));
        tweenViewBox({ x, y, w, h }, true);
      }
      renderLayerDetail(layers.find((l) => l.id === layerId));
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "蓝图底稿" : (layers[step - 1] || {}).id + " " + (layers[step - 1] || {}).name,
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const mainEdges = Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg:not(.bp-edge-feedback):not(.bp-edge-dashed)"));
        layers.forEach((layer, li) => {
          const at = li;
          const slab = shell.stageEl.querySelector(`.bp-slab[data-layer="${layer.id}"]`);
          const tag = shell.stageEl.querySelector(`.bp-layer-tag[data-layer-id="${layer.id}"]`);
          const nodes = Array.from(shell.stageEl.querySelectorAll(`.bp-node[data-layer="${layer.id}"]`));
          if (slab) tl.fromTo(slab, { opacity: 0.34 }, { opacity: 1, duration: 0.5, ease: "power1.out" }, at);
          if (tag) tl.fromTo(tag, { opacity: 0.35 }, { opacity: 1, duration: 0.35 }, at);
          if (nodes.length) tl.fromTo(nodes, { opacity: 0.36 }, { opacity: 1, duration: 0.45, stagger: 0.055, ease: "power2.out" }, at + 0.06);
          const edge = mainEdges[li];
          if (edge) tl.fromTo(edge, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.85, ease: "none" }, at + 0.15);
        });
        const extraEdges = shell.stageEl.querySelectorAll(".bp-edge-feedback, .bp-edge-dashed");
        if (extraEdges.length) tl.fromTo(extraEdges, { opacity: 0.2 }, { opacity: 0.95, duration: 0.6 }, total - 0.5);
      },
      applyClasses,
      onReset() {
        focusLayerId = null;
        shell.diagramEl.dataset.focusLayer = "";
        resetFocus();
        clearModuleHighlight();
        selectedId = null;
        shell.diagramEl.dataset.selected = "";
        shell.stageEl.querySelectorAll(".bp-node").forEach((el) => { el.classList.remove("is-selected", "is-dim"); });
        renderOverview();
      }
    });

    bindShellEvents(shell, {
      action: (a) => engine.runAction(a),
      node: (id) => { if (focusLayerId) resetFocus(); renderDetail(id); },
      layer: (layerId) => focusLayer(layerId)
    });

    shell.stageEl.addEventListener("dblclick", (event) => {
      if (event.target.closest(".bp-slab") || event.target.tagName === "svg") resetFocus();
    });

    function renderOverview() {
      const counts = {};
      moduleIndex.forEach((m) => { counts[m.status] = (counts[m.status] || 0) + 1; });
      shell.detailEl.innerHTML =
        '<div class="bp-detail-head"><span class="bp-detail-id">Architecture / L0 至 L5</span>' + badgeHtml("ACTIVE", "逻辑分层") + "</div>" +
        "<h3>25 个模块的等距分层拓扑</h3>" +
        '<p>点击任意模块（或 Tab 聚焦后按 Enter），右侧将显示其职责、输入、输出、上下游依赖与真实证据文件，并在图上高亮依赖拓扑、弱化无关节点。</p>' +
        '<p>点击左侧 L0 至 L5 标签可放大聚焦单层，其余层自动弱化；“复位”恢复全图并回到时间轴起点。</p>' +
        "<h4>真实模块状态分布</h4>" +
        '<div class="bp-media-metrics">' + Object.entries(counts).map(([s, n]) => '<div class="bp-mm"><small>' + esc(s) + '</small><b>' + n + " 个模块</b></div>").join("") + "</div>" +
        "<h4>读图约定</h4>" + listItems([
          "蓝色实线 + 左侧主干：跨层数据流（目标/约束 → 执行 → 原生资产 → 场景包 → Runtime → 评价）。",
          "橙色虚线（右侧内环）：L5 → L1 修复与重跑反馈闭环。",
          "蓝色虚线（最右外环）：L0 → L5 验收目标约束。",
          "细灰曲线：模块级 depends_on 关系；选中模块后橙/蓝色高亮相关依赖。"
        ]);
    }

    mountSvg();
    renderOverview();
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
        if (selectedId) renderDetail(selectedId);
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
      input: '<rect x="-15" y="-10" width="30" height="21" rx="3" class="bp-glyph"/><path d="M-7 -10 l3 -5 h8 l3 5" class="bp-glyph"/><circle cx="0" cy="0.5" r="7" class="bp-glyph"/><circle cx="10" cy="-5" r="1.4" class="bp-glyph-fill"/>',
      preprocessing: '<rect x="-13" y="-13" width="16" height="16" class="bp-glyph"/><rect x="-3" y="-3" width="16" height="16" class="bp-glyph"/><path d="M-16 -13 h6 M-13 -16 v6 M16 13 h-6 M13 16 v-6" class="bp-glyph"/>',
      reconstruction: '<path d="M0 -15 L14 -7 L14 8 L0 16 L-14 8 L-14 -7 Z" class="bp-glyph"/><path d="M-14 -7 L0 1 L14 -7 M0 1 V16" class="bp-glyph"/><circle cx="-5" cy="-3" r="1.4" class="bp-glyph-fill"/><circle cx="6" cy="4" r="1.4" class="bp-glyph-fill"/>',
      quality: '<path d="M-15 8 A16 16 0 0 1 15 8" class="bp-glyph"/><path d="M-13 2 l3 2 M-6 -5 l2 3 M6 -5 l-2 3 M13 2 l-3 2" class="bp-glyph"/><path d="M0 7 L9 -6" class="bp-glyph"/><circle cx="0" cy="7" r="2.6" class="bp-glyph-fill"/>',
      scene_package: '<path d="M0 -15 L14 -7 L0 1 L-14 -7 Z M-14 -7 V8 L0 16 L14 8 V-7 M0 1 V16" class="bp-glyph"/><path d="M-7 -11 L7 -3" class="bp-glyph"/>',
      runtime_viewer: '<rect x="-15" y="-13" width="30" height="21" rx="2" class="bp-glyph"/><path d="M-5 8 L-7 14 H7 L5 8 M-10 3 L-3 -4 L4 1 L10 -6" class="bp-glyph"/>',
      human_acceptance: '<circle cx="0" cy="0" r="14" class="bp-glyph"/><path d="M-7 0.5 L-2 6 L8 -5.5" class="bp-glyph"/>'
    };
    return glyphs[id] || glyphs.input;
  }

  function alignmentChartSvg() {
    const rows = [["median", 3.522, "#0b4ea2"], ["mean", 3.877, "#0d6e6e"], ["max", 8.999, "#d9481f"]];
    let ticks = "";
    for (let mm = 0; mm <= 10; mm += 2) {
      const x = 78 + mm * 22;
      ticks += `<line x1="${x}" y1="24" x2="${x}" y2="118" stroke="#d5dfe9" stroke-width="1"/><text x="${x}" y="134" text-anchor="middle" font-family="monospace" font-size="12" fill="#3d5366">${mm}</text>`;
    }
    const bars = rows.map((r, i) => {
      const y = 38 + i * 26, w = r[1] * 22;
      return `<rect x="78" y="${y}" width="${w.toFixed(1)}" height="16" rx="2" fill="${r[2]}"/>` +
        `<text x="70" y="${y + 12}" text-anchor="end" font-size="11" fill="#102334">${r[0]}</text>` +
        `<text x="${(82 + w).toFixed(1)}" y="${y + 12}" font-size="11" font-weight="700" fill="#102334">${r[1].toFixed(3)} mm</text>`;
    }).join("");
    return '<svg class="bp-align-svg" data-align-chart="1" viewBox="0 0 360 176" role="img" aria-label="相机对齐误差：中位数 3.522 毫米，均值 3.877 毫米，最大 8.999 毫米">' +
      '<rect x="0" y="0" width="360" height="176" fill="#f8fbfd"/>' +
      '<text x="14" y="18" font-size="13" font-weight="700" fill="#102334">相机中心对齐残差 · 44/44 注册</text>' +
      ticks + bars +
      '<text x="186" y="134" font-size="14" fill="#3d5366">单位：毫米（0 至 10）</text>' +
      '<text x="14" y="164" font-size="14" fill="#3d5366">Independent SfM 对齐至 ETH3D 参考坐标（米制）</text></svg>';
  }

  function mountPipeline(root, data) {
    const nodes = data.nodes || [];
    const total = nodes.length;
    const shell = buildShell(root, {
      kind: "pipeline",
      title: "VS001 重建流水线：真实材料与中间结果",
      note: data.note || "",
      withSide: false,
      extraToolbar: '<span class="bp-toolbar-hint">点击节点固定证据，双击画布恢复跟随</span>',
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
      let s = "<defs>" + svgArrowDef(arrowId, "#0b4ea2") + "</defs>";

      s += '<g class="bp-pipe-edges">';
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
        s += `<path class="bp-edge bp-flow-seg" data-index="${i}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${arrowId})"/>`;
        s += `<text x="${labelX}" y="${labelY}" ${mobile ? "" : 'text-anchor="middle"'} font-size="11" fill="#3d5366" font-family="monospace">${esc(artifact)}</text>`;
      }
      s += "</g>";

      s += '<g class="bp-stations">';
      nodes.forEach((node, i) => {
        const x = L.xs[i], y = L.ys[i];
        const textX = mobile ? 106 : x, anchor = mobile ? "start" : "middle";
        const statusY = mobile ? y + 28 : y + 138;
        const statusW = 124;
        const rectX = mobile ? textX - 8 : x - statusW / 2;
        s += `<g class="bp-node bp-station tone-${toneOf(node.status)}" data-id="${esc(node.id)}" tabindex="0" role="button" aria-label="${esc(node.cn + " " + node.status)}">` +
          `<circle cx="${x}" cy="${y}" r="49" fill="none" stroke="#cbd8e4" stroke-width="1" stroke-dasharray="3 4"/>` +
          `<circle class="bp-station-ring" cx="${x}" cy="${y}" r="40"/>` +
          `<g class="bp-glyph-group" transform="translate(${x},${y}) scale(1.22)">${glyphSvg(node.id)}</g>` +
          `<text x="${textX}" y="${mobile ? y - 18 : y + 96}" text-anchor="${anchor}" font-size="13" font-weight="700" fill="#102334">${esc(node.cn)}</text>` +
          `<text x="${textX}" y="${mobile ? y - 2 : y + 112}" text-anchor="${anchor}" font-size="14" fill="#556b7f">${esc(STATION_SHORT_EN[node.id] || node.title)}</text>` +
          `<rect class="bp-station-status-pill" x="${rectX}" y="${statusY - 14}" width="${statusW}" height="22" rx="11" fill="#f3f7fb" stroke="#c3d0dc"/>` +
          `<circle cx="${rectX + 14}" cy="${statusY - 3}" r="4" fill="${statusDotColor(node.status)}"/>` +
          `<text class="bp-node-status" x="${rectX + 23}" y="${statusY + 1}" style="font-size:11px">${esc(node.status)}</text>` +
          `<rect class="bp-node-hit" x="${mobile ? 4 : x - 66}" y="${mobile ? y - 44 : y - 46}" width="${mobile ? 404 : 132}" height="${mobile ? 92 : 194}" fill="transparent" style="pointer-events:all"/></g>`;
      });
      s += "</g>";

      return '<svg class="bp-svg bp-svg-pipeline" data-orientation="' + (mobile ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="VS001 端到端重建流水线">' + s + "</svg>";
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
          '<div class="bp-media-tabs" role="group" aria-label="报告视图切换">' +
            '<button type="button" class="bp-media-tab' + (!showAlt ? " is-active" : "") + '" data-media-tab="main">' + esc(node.media_label || "点云报告") + "</button>" +
            '<button type="button" class="bp-media-tab' + (showAlt ? " is-active" : "") + '" data-media-tab="alt">' + esc(node.media_alt_label || "Mesh 报告") + "</button></div>" +
          '<figure class="bp-media-frame"><img data-evidence-img="1" src="' + esc(src) + '" alt="' + esc(showAlt ? (node.media_alt_label || "Mesh 诊断报告") : (node.media_label || "点云质量报告")) + '">' +
          '<figcaption class="bp-media-cap">' + esc(showAlt ? "Mesh 拓扑/几何诊断面板：Poisson Mesh 非水密（87 边界环），Mesh 无官方 F1。" : (node.media_caption || "")) + "</figcaption></figure>";
      } else if (node.media) {
        mediaHtml = '<figure class="bp-media-frame' + (node.id === "scene_package" ? " paper-img" : "") + '"><img data-evidence-img="1" src="./' + esc(node.media) + '" alt="' + esc(node.cn + " 真实证据图") + '">' +
          '<figcaption class="bp-media-cap">' + esc(node.media_caption || "") + "</figcaption></figure>";
      } else if (node.id === "preprocessing") {
        mediaHtml = '<figure class="bp-media-frame paper-img">' + alignmentChartSvg() +
          '<figcaption class="bp-media-cap">对齐残差实测值（相机中心到 ETH3D 参考坐标）：median 3.522 mm / mean 3.877 mm / max 8.999 mm；44/44 图像注册。</figcaption></figure>';
      }

      const metricsHtml = '<div class="bp-media-metrics">' + (node.metrics || []).map((m) =>
        '<div class="bp-mm"><small>' + esc(m.label) + '</small><b>' + esc(m.value) + "</b></div>").join("") + "</div>";

      shell.detailEl.innerHTML =
        '<div class="bp-detail-grid">' +
          "<div>" + mediaHtml + metricsHtml + "</div>" +
          '<div><div class="bp-detail-head"><span class="bp-detail-id">Stage / ' + esc(node.id) + "</span>" + badgeHtml(node.status, node.status_label) + "</div>" +
          "<h3>" + esc(node.cn) + "：" + esc(node.title) + "</h3>" +
          '<p class="bp-status-note">' + esc(node.status_explanation || "") + "</p>" +
          "<h4>阶段说明</h4><p>" + esc(node.summary) + "</p>" +
          "<h4>输入</h4>" + listItems(node.inputs) +
          "<h4>输出</h4>" + listItems(node.outputs) +
          '<div class="bp-pill-row" style="margin-top:10px">' + (node.components || []).map((c) => '<span class="pill">' + esc(c) + "</span>").join("") + "</div>" +
          "<h4>证据链接</h4>" + evidenceHtml(node.evidence) +
          (userPinned ? '<p style="margin-top:12px"><button type="button" class="bp-btn" data-action="follow">恢复跟随播放进度</button></p>' : "") + "</div>" +
        "</div>";

      shell.diagramEl.dataset.selected = id;
      shell.stageEl.querySelectorAll(".bp-node").forEach((el) => el.classList.toggle("is-selected", el.dataset.id === id));
      shell.diagramEl.querySelectorAll("[data-film-id]").forEach((el) => {
        el.classList.toggle("is-active", el.dataset.filmId === id);
        el.setAttribute("aria-pressed", String(el.dataset.filmId === id));
      });
    }

    let svgEl = null;
    let engine = null;

    function filmstripHtml() {
      return '<div class="bp-filmstrip" aria-label="各阶段真实材料与中间结果预览">' + nodes.map((node) => {
        const thumb = node.media
          ? '<img src="./' + esc(node.media) + '" alt="" loading="lazy">'
          : '<div class="bp-film-bars"><i style="width:39.2%"></i><i style="width:43.1%"></i><i style="width:99.9%"></i><small>3.522 / 8.999 mm</small></div>';
        return '<button type="button" class="bp-film-card" data-film-id="' + esc(node.id) + '" data-status="' + esc(node.status) + '" aria-pressed="false" aria-label="' + esc(node.cn + "，状态 " + node.status) + '">' +
          '<span class="bp-film-thumb">' + thumb + "</span>" +
          '<span class="bp-film-meta"><i class="bp-dot tone-' + toneOf(node.status) + '"></i>' + esc(node.cn) + "</span></button>";
      }).join("") + "</div>";
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup() + filmstripHtml();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".bp-pipe-edges .bp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "准备输入" : (nodes[step - 1] || {}).cn || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const stations = Array.from(shell.stageEl.querySelectorAll(".bp-station"));
        const edges = Array.from(shell.stageEl.querySelectorAll(".bp-pipe-edges .bp-flow-seg"));
        stations.forEach((el) => { gsap.set(el, { opacity: 0.44 }); });
        edges.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        nodes.forEach((_, i) => {
          tl.to(stations[i], { opacity: 1, duration: 0.4, ease: "power2.out" }, i);
          const g = stations[i].querySelectorAll(".bp-glyph");
          if (g.length) tl.fromTo(g, { opacity: 0.25 }, { opacity: 1, duration: 0.5, stagger: 0.03 }, i + 0.05);
          if (edges[i]) tl.to(edges[i], { strokeDashoffset: 0, duration: 0.85, ease: "power1.inOut" }, i + 0.15);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".bp-station").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".bp-pipe-edges .bp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step - 1));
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
      let s = "<defs>" + svgArrowDef(arrowId, "#0b4ea2") + "</defs>";
      if (L.vertical) {
        s += '<line x1="66" y1="24" x2="66" y2="' + (L.vbH - 20) + '" stroke="#8aa2b7" stroke-width="2"/>';
        for (let y = 26; y < L.vbH - 16; y += 14) s += '<line x1="52" y1="' + y + '" x2="60" y2="' + y + '" stroke="#b0c1d0"/>';
      } else {
        s += '<line x1="36" y1="108" x2="1144" y2="108" stroke="#102334" stroke-width="2"/>';
        for (let x = 36; x <= 1144; x += 20) {
          const major = (x - 36) % 100 === 0;
          s += '<line x1="' + x + '" y1="' + (major ? 122 : 118) + '" x2="' + x + '" y2="130" stroke="#8aa2b7" stroke-width="' + (major ? 1.3 : 1) + '"/>';
        }
      }
      s += '<g class="bp-stage-deps">';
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
        s += `<path class="bp-edge bp-flow-seg" data-index="${idx}" pathLength="1" d="${d}" style="stroke-dasharray:1" marker-end="url(#${arrowId})"/>`;
      });
      s += "</g>";

      s += '<g class="bp-stage-marks">';
      stages.forEach((stage, i) => {
        const p = L.pts[i];
        const tone = toneOf(stage.status);
        const col = statusDotColor(stage.status);
        if (L.vertical) {
          s += `<g class="bp-node bp-stage-mark tone-${tone}" data-id="${esc(stage.id)}" data-index="${i}" tabindex="0" role="button" aria-expanded="false" aria-label="展开 ${esc(stage.id)} ${esc(stage.status)}">` +
            `<circle class="bp-station-ring" cx="${p.x}" cy="${p.y}" r="20" stroke="${col}" stroke-width="3"/>` +
            `<circle cx="${p.x}" cy="${p.y}" r="6" fill="${col}"/>` +
            `<text x="${p.x + 36}" y="${p.y - 4}" font-family="monospace" font-weight="700" font-size="13" fill="#0b4ea2">${esc(stage.id)}</text>` +
            `<text x="${p.x + 36}" y="${p.y + 15}" font-size="12" font-weight="700" fill="#102334">${esc(stage.status)}</text>` +
            `<rect x="10" y="${p.y - 26}" width="396" height="52" fill="transparent" style="pointer-events:all"/></g>`;
        } else {
          s += `<g class="bp-node bp-stage-mark tone-${tone}" data-id="${esc(stage.id)}" data-index="${i}" tabindex="0" role="button" aria-expanded="false" aria-label="展开 ${esc(stage.id)} ${esc(stage.status)}">` +
            `<circle class="bp-station-ring" cx="${p.x}" cy="${p.y}" r="21" stroke="${col}" stroke-width="3"/>` +
            `<circle cx="${p.x}" cy="${p.y}" r="6.5" fill="${col}"/>` +
            `<text x="${p.x}" y="${p.y - 42}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="14" fill="#0b4ea2">${esc(stage.id)}</text>` +
            `<text x="${p.x}" y="${p.y + 48}" text-anchor="middle" font-size="12" font-weight="700" fill="#102334">${esc(stage.status)}</text>` +
            `<text x="${p.x}" y="${p.y + 68}" text-anchor="middle" font-family="monospace" font-size="12" fill="#3d5366">${esc(stage.id === "Stage 2" ? "Gate NOT_PASSED" : stage.id === "Stage 1" ? "Gate PASS" : stage.id === "Stage 0" ? "Contract merged" : "未获准开工")}</text>` +
            `<rect x="${p.x - 95}" y="${p.y - 64}" width="190" height="140" fill="transparent" style="pointer-events:all"/></g>`;
        }
      });
      s += "</g>";

      return '<svg class="bp-svg bp-svg-stages" data-orientation="' + (L.vertical ? "mobile" : "desktop") + '" viewBox="0 0 ' + L.vbW + " " + L.vbH + '" role="group" aria-label="Stage 0 到 Stage 4 阶段依赖与进度时间轴">' + s + "</svg>";
    }

    let svgEl = null, engine = null;
    const expands = {};

    function renderExpands() {
      const html = '<div class="bp-stage-expands">' + stages.map((s) => {
        const key = s.id.replaceAll(" ", "-");
        expands[key] = true;
        return `<details class="bp-stage-detail" data-stage-detail="${esc(key)}">` +
          `<summary><span class="bp-slab-id">${esc(s.id)}</span><strong>${esc(s.title)}</strong><span class="bp-stage-summary-badges"><span class="badge ${toneOf(s.status)}" data-status="${esc(s.status)}">${esc(s.status_label || s.status)}</span></span></summary>` +
          `<div class="bp-stage-detail-body"><p>${esc(s.goal)}</p>` +
          '<p class="bp-field-title">出口 Gate</p><p>' + esc(s.gate) + "</p>" +
          '<p class="bp-field-title">前置依赖（原文）</p>' + listItems(s.depends_on) +
          '<p class="bp-field-title">关键模块 / 能力</p>' + listItems(s.modules) +
          '<p class="bp-field-title">主要交付</p>' + listItems(s.deliverables) +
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
      shell.stageEl.querySelectorAll(".bp-stage-mark").forEach((el) => {
        if (el.dataset.id === id) el.setAttribute("aria-expanded", String(open));
      });
      shell.diagramEl.dataset.expandedStage = open ? id : "";
    }

    function mountSvg() {
      shell.stageEl.innerHTML = buildSvgMarkup();
      svgEl = shell.stageEl.querySelector("svg");
      engine.rebuild();
      engine.buildParticles(Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg")));
    }

    engine = createTimelineEngine({
      shell,
      total,
      stepLabel: (step) => step === 0 ? "未展开" : (stages[step - 1] || {}).id || "",
      getSvg: () => svgEl,
      buildTimeline(tl) {
        const gsap = global.gsap;
        const marks = Array.from(shell.stageEl.querySelectorAll(".bp-stage-mark"));
        const edges = Array.from(shell.stageEl.querySelectorAll(".bp-flow-seg"));
        marks.forEach((el) => { gsap.set(el, { opacity: 0.42 }); });
        edges.forEach((el) => { gsap.set(el, { strokeDashoffset: 1 }); });
        stages.forEach((_, i) => {
          tl.to(marks[i], { opacity: 1, duration: 0.4 }, i);
          if (edges[i]) tl.to(edges[i], { strokeDashoffset: 0, duration: 0.8, ease: "power1.inOut" }, i + 0.1);
        });
      },
      applyClasses(step) {
        shell.stageEl.querySelectorAll(".bp-stage-mark").forEach((el, i) => {
          el.classList.toggle("is-lit", i < step);
          el.classList.toggle("is-current", step > 0 && i === step - 1);
        });
        shell.stageEl.querySelectorAll(".bp-flow-seg").forEach((el, i) => el.classList.toggle("is-lit", i < step));
      },
      onStepPreview(idx) { if (stages[idx]) toggleStage(stages[idx].id, true); },
      onTick(step, state) { if (state === "playing" && step >= 1 && stages[step - 1]) toggleStage(stages[step - 1].id, true); },
      onReset() {
        shell.diagramEl.querySelectorAll(".bp-stage-detail").forEach((d) => { d.open = false; });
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

    const emptyDetail = shell.diagramEl.querySelector(".bp-detail-full");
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

  global.KynorbitBlueprint = {
    mountLoop,
    mountArchitecture,
    mountPipeline,
    mountStages,
    destroyAll() { controllers.slice().forEach((c) => c.destroy()); controllers.length = 0; }
  };
})(window);
