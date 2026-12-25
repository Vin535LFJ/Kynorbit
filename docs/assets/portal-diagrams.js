/* Kynorbit Portal V3 — Diagram & Motion Engine (zero dependencies)
 * Renders data-driven SVG technical diagrams with playback controls, node details,
 * keyboard support, responsive layouts and prefers-reduced-motion fallback.
 * Exposes window.KynorbitDiagrams = { mountArchitecture, mountFlow, mountRoadmap, mountExperimentPrinciple }.
 */
(function (global) {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";
  var controllers = [];

  var STATUS_ZH = {
    DONE: "已完成", IN_PROGRESS: "进行中", PLANNED: "已规划", READY: "可开始",
    WAITING_USER: "等待项目负责人", BLOCKED: "阻塞", BLOCKED_LICENSE: "许可审查阻塞",
    DEFERRED: "已延后", PARTIAL: "部分通过 / 带保留", REJECTED: "未通过，需要返工",
    NOT_RUN: "尚未运行", BASELINE_ONLY: "历史基线已完成", ACTIVE: "活动中", UNKNOWN: "状态未归类"
  };

  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }

  function statusTone(status) {
    var s = String(status || "UNKNOWN").toUpperCase();
    if (s === "DONE" || s === "ACCEPTED") return "done";
    if (s === "IN_PROGRESS" || s === "BASELINE_ONLY") return "active";
    if (s === "WAITING_USER" || s === "PARTIAL" || s === "READY") return "wait";
    if (s === "REJECTED" || s === "BLOCKED" || s === "BLOCKED_LICENSE") return "blocked";
    return "planned";
  }

  function badge(status, label) {
    var s = String(status || "UNKNOWN").toUpperCase();
    var text = label || STATUS_ZH[s] || s.replace(/_/g, " ");
    return '<span class="badge ' + statusTone(s) + '" data-status="' + esc(s) + '">' + esc(text) +
      (text !== s ? '<span class="badge-code">' + esc(s) + "</span>" : "") + "</span>";
  }

  function reducedMotion() {
    return !!(global.matchMedia && global.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function isVertical(root) {
    var width = root.clientWidth || (root.getBoundingClientRect ? root.getBoundingClientRect().width : 0) || 1000;
    return width > 0 && width < 720;
  }

  function repoLink(path) {
    return "https://github.com/Vin535LFJ/Kynorbit/blob/master/" + path;
  }

  function evidenceLinks(paths, limit) {
    var list = paths || [];
    var shown = list.slice(0, limit || 6);
    return '<div class="dg-evidence">' + shown.map(function (path) {
      var label = path.split("/").pop();
      return '<a class="inline-link" href="' + esc(repoLink(path)) + '" target="_blank" rel="noopener">' + esc(label) + " ↗</a>";
    }).join("") + (list.length > shown.length ? '<span class="small muted">+' + (list.length - shown.length) + " 项</span>" : "") + "</div>";
  }

  function metrics(list) {
    if (!list || !list.length) return "";
    return '<div class="dg-metrics">' + list.map(function (m) {
      return '<div class="dg-metric"><small>' + esc(m.label) + "</small><b>" + esc(m.value) + "</b></div>";
    }).join("") + "</div>";
  }

  function wrapLines(text, maxChars, maxLines) {
    var value = String(text || "");
    var lines = [];
    var current = "";
    for (var i = 0; i < value.length; i += 1) {
      current += value[i];
      if (current.length >= maxChars) { lines.push(current); current = ""; }
      if (lines.length >= (maxLines || 2)) break;
    }
    if (current && lines.length < (maxLines || 2)) lines.push(current);
    if (lines.length === (maxLines || 2) && value.length > lines.join("").length) {
      lines[lines.length - 1] = lines[lines.length - 1].slice(0, Math.max(1, maxChars - 1)) + "…";
    }
    return lines;
  }

  function svgText(lines, x, y, cls, lineHeight) {
    var lh = lineHeight || 13;
    return '<text class="' + cls + '" x="' + x + '" y="' + y + '">' + lines.map(function (line, index) {
      return '<tspan x="' + x + '" dy="' + (index === 0 ? 0 : lh) + '">' + esc(line) + "</tspan>";
    }).join("") + "</text>";
  }

  function createController(root, kind) {
    var state = {
      root: root, kind: kind, current: -1, selectedId: null, selectedLayer: null,
      focusLayer: null, timer: null, playing: false, nodes: [], layout: null
    };
    function clearTimer() {
      if (state.timer) { global.clearTimeout(state.timer); state.timer = null; }
      state.playing = false;
    }
    var controller = {
      state: state,
      clearTimer: clearTimer,
      destroy: function () {
        clearTimer();
        var index = controllers.indexOf(controller);
        if (index >= 0) controllers.splice(index, 1);
        if (state.resizeObserver) state.resizeObserver.disconnect();
      }
    };
    controllers.push(controller);
    return controller;
  }

  function mountShell(root, options) {
    var legend = options.legend || "";
    root.innerHTML =
      '<div class="dg' + (options.stack ? " dg-stack" : "") + '" data-diagram="' + esc(options.kind) + '">' +
        '<div class="dg-head"><div><span class="kicker">' + esc(options.kicker || "INTERACTIVE DIAGRAM") + "</span>" +
          "<h3>" + esc(options.title) + "</h3><p>" + esc(options.note || "") + "</p></div>" +
          (legend ? '<div class="dg-legend">' + legend + "</div>" : "") + "</div>" +
        '<div class="dg-toolbar" role="toolbar" aria-label="' + esc(options.title) + ' 播放控制">' +
          '<button type="button" class="dg-btn dg-play" data-action="play" aria-label="播放图解">▶ 播放</button>' +
          '<button type="button" class="dg-btn" data-action="pause" aria-label="暂停图解">⏸ 暂停</button>' +
          '<button type="button" class="dg-btn" data-action="step" aria-label="单步前进">下一步 →</button>' +
          '<button type="button" class="dg-btn" data-action="replay" aria-label="重播图解">↺ 重播</button>' +
          (options.extraControls || "") +
          '<span class="dg-progress" aria-live="polite">步骤 0 / ' + options.total + "</span>" +
        "</div>" +
        '<div class="dg-body"><div class="dg-stage"><div class="dg-svg-wrap"></div></div>' +
          '<aside class="dg-side"><div class="dg-detail" aria-live="polite"></div>' +
          '<details class="dg-a11y"><summary>文字节点列表（无障碍 / 无脚本阅读）</summary><ol class="dg-a11y-list"></ol></details>' +
        "</aside></div>" +
      "</div>";
    return root.querySelector(".dg");
  }

  function bindToolbar(container, controller, total, onStep, onPlay, onPause, onReplay) {
    container.querySelector('[data-action="play"]').addEventListener("click", onPlay);
    container.querySelector('[data-action="pause"]').addEventListener("click", onPause);
    container.querySelector('[data-action="step"]').addEventListener("click", onStep);
    container.querySelector('[data-action="replay"]').addEventListener("click", onReplay);
    controller.updateProgress = function () {
      var progress = container.querySelector(".dg-progress");
      if (progress) {
        var current = controller.state.current;
        progress.textContent = "步骤 " + (current < 0 ? 0 : current + 1) + " / " + total;
      }
    };
  }

  function schedulePlay(controller, total, advance, delay) {
    controller.state.playing = true;
    function tick() {
      if (!controller.state.playing) return;
      if (controller.state.current >= total - 1) { controller.state.playing = false; return; }
      advance();
      controller.state.timer = global.setTimeout(tick, delay || 950);
    }
    controller.state.timer = global.setTimeout(tick, 320);
  }

  function bindNodeEvents(container, controller, onSelect) {
    var stage = container.querySelector(".dg-svg-wrap");
    if (!stage) return;
    stage.addEventListener("click", function (event) {
      var node = event.target && event.target.closest ? event.target.closest(".dg-node") : null;
      if (node) onSelect(node.getAttribute("data-id"));
    });
    stage.addEventListener("keydown", function (event) {
      var node = event.target && event.target.closest ? event.target.closest(".dg-node") : null;
      if (node && (event.key === "Enter" || event.key === " ")) {
        event.preventDefault();
        onSelect(node.getAttribute("data-id"));
        return;
      }
      if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
        var nodes = Array.prototype.slice.call(container.querySelectorAll(".dg-node"));
        if (!nodes.length) return;
        event.preventDefault();
        var activeId = controller.state.selectedId || (controller.state.nodes[controller.state.current] || {}).id;
        var index = nodes.findIndex(function (n) { return n.getAttribute("data-id") === activeId; });
        if (index < 0) index = 0;
        var next = event.key === "ArrowRight" ? Math.min(nodes.length - 1, index + 1) : Math.max(0, index - 1);
        onSelect(nodes[next].getAttribute("data-id"));
        var target = container.querySelector('.dg-node[data-id="' + nodes[next].getAttribute("data-id") + '"]');
        if (target && target.focus) target.focus();
      }
    });
  }

  function fillA11yList(container, items, onSelect) {
    var list = container.querySelector(".dg-a11y-list");
    if (!list) return;
    list.innerHTML = items.map(function (item) {
      return '<li><button type="button" class="dg-a11y-btn" data-id="' + esc(item.id) + '">' +
        esc(item.label) + " " + badge(item.status) + "</button></li>";
    }).join("");
    list.querySelectorAll(".dg-a11y-btn").forEach(function (button) {
      button.addEventListener("click", function () { onSelect(button.getAttribute("data-id")); });
    });
  }

  /* ------------------------------------------------------------------ *
   * 1) Delivery flow: Input Assets -> ... -> Human Acceptance / Gate
   * ------------------------------------------------------------------ */
  function mountFlow(root, data) {
    if (!root || !data || !data.nodes) return null;
    var controller = createController(root, "flow");
    var nodes = data.nodes;
    var total = nodes.length;
    controller.state.nodes = nodes;
    var legend = ["DONE", "PARTIAL", "WAITING_USER", "IN_PROGRESS", "PLANNED"].map(function (s) { return badge(s); }).join("");
    var container = mountShell(root, {
      kind: "flow", stack: true, kicker: "END-TO-END FLOW · VS001", title: "端到端垂直切片流程",
      note: data.note || "", legend: legend, total: total
    });

    function layout() {
      var vertical = isVertical(root);
      var width = vertical ? 380 : 1120;
      var pad = vertical ? 18 : 36;
      var nodeW = vertical ? 300 : 136;
      var nodeH = vertical ? 62 : 96;
      var gap = vertical ? 34 : 18;
      var startX = vertical ? (width - nodeW) / 2 : pad;
      var startY = vertical ? 18 : 88;
      var positions = nodes.map(function (node, index) {
        return vertical
          ? { x: startX, y: startY + index * (nodeH + gap), w: nodeW, h: nodeH }
          : { x: startX + index * (nodeW + gap), y: startY, w: nodeW, h: nodeH };
      });
      var height = vertical ? startY + total * nodeH + (total - 1) * gap + 24 : 250;
      var edges = [];
      for (var i = 0; i < total - 1; i += 1) {
        var a = positions[i], b = positions[i + 1];
        var d = vertical
          ? "M " + (a.x + a.w / 2) + " " + (a.y + a.h) + " L " + (b.x + b.w / 2) + " " + b.y
          : "M " + (a.x + a.w) + " " + (a.y + a.h / 2) + " L " + b.x + " " + (b.y + b.h / 2);
        edges.push({ from: i, to: i + 1, d: d });
      }
      var svg = '<svg class="dg-svg" viewBox="0 0 ' + width + " " + height + '" role="img" aria-label="VS001 端到端流程：' +
        esc(nodes.map(function (n) { return n.title + "(" + n.status + ")"; }).join(" → ")) + '">' +
        '<defs><marker id="dg-arrow-flow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="dg-arrow"></path></marker></defs>' +
        '<g class="dg-edges">' + edges.map(function (edge) {
          return '<path class="dg-edge" data-edge="' + edge.from + "-" + edge.to + '" d="' + edge.d + '" pathLength="1" marker-end="url(#dg-arrow-flow)"></path>';
        }).join("") + "</g>" +
        '<g class="dg-nodes">' + nodes.map(function (node, index) {
          var p = positions[index];
          var titleLines = vertical ? [node.title + " · " + (node.cn || "")] : wrapLines(node.title, node.title.length > 18 ? 11 : 14, 2);
          var status = String(node.status || "UNKNOWN").toUpperCase();
          return '<g class="dg-node tone-' + statusTone(status) + '" data-id="' + esc(node.id) + '" data-index="' + index + '" tabindex="0" role="button" aria-label="' +
            esc(node.title + " " + (node.cn || "") + "，状态 " + (STATUS_ZH[status] || status) + " " + status) + '">' +
            '<title>' + esc(node.title + " · " + node.status) + "</title>" +
            '<rect class="dg-node-box" x="' + p.x + '" y="' + p.y + '" width="' + p.w + '" height="' + p.h + '" rx="8"></rect>' +
            '<text class="dg-node-index" x="' + (p.x + 12) + '" y="' + (p.y + 20) + '">0' + (index + 1) + "</text>" +
            svgText(titleLines, p.x + (vertical ? 12 : 12), p.y + (vertical ? 36 : 42), "dg-node-title", 13) +
            '<text class="dg-node-status" x="' + (vertical ? p.x + p.w - 12 : p.x + 12) + '" y="' + (vertical ? p.y + 24 : p.y + p.h - 12) + '"' + (vertical ? ' text-anchor="end"' : "") + ">" + esc(status) + "</text>" +
            "</g>";
        }).join("") + "</g></svg>";
      return { svg: svg, vertical: vertical };
    }

    function detailHtml(node) {
      if (!node) return '<p class="muted small">选择一个节点查看真实输入、输出、组件、指标与证据。</p>';
      return '<div class="dg-detail-head"><span class="kicker">' + esc(node.title) + "</span>" + badge(node.status, node.status_label) + "</div>" +
        '<h4>' + esc(node.cn || node.title) + "</h4>" +
        '<p class="dg-summary">' + esc(node.summary) + "</p>" +
        '<p class="small muted">' + esc(node.status_explanation || "") + "</p>" +
        metrics(node.metrics) +
        '<div class="dg-cols"><div><h5>输入</h5><ul>' + (node.inputs || []).map(function (v) { return "<li>" + esc(v) + "</li>"; }).join("") + "</ul></div>" +
        '<div><h5>输出</h5><ul>' + (node.outputs || []).map(function (v) { return "<li>" + esc(v) + "</li>"; }).join("") + "</ul></div></div>" +
        '<h5>技术组件</h5><div class="pill-row">' + (node.components || []).map(function (v) { return '<span class="pill">' + esc(v) + "</span>"; }).join("") + "</div>" +
        '<h5>证据链接</h5>' + evidenceLinks(node.evidence);
    }

    function render() {
      var stage = container.querySelector(".dg-svg-wrap");
      var result = layout();
      controller.state.layout = result;
      stage.innerHTML = result.svg;
      var detail = container.querySelector(".dg-detail");
      var selected = nodes.find(function (n) { return n.id === controller.state.selectedId; });
      var activeIndex = controller.state.current;
      if (!selected && activeIndex >= 0) selected = nodes[activeIndex];
      detail.innerHTML = detailHtml(selected);
      container.querySelectorAll(".dg-node").forEach(function (nodeEl) {
        var index = parseInt(nodeEl.getAttribute("data-index"), 10);
        var isActive = index === activeIndex;
        var isVisited = activeIndex >= 0 && index < activeIndex;
        nodeEl.classList.toggle("is-active", isActive);
        nodeEl.classList.toggle("is-visited", isVisited);
        nodeEl.classList.toggle("is-selected", nodeEl.getAttribute("data-id") === (selected && selected.id));
        nodeEl.setAttribute("aria-current", isActive ? "step" : "false");
      });
      container.querySelectorAll(".dg-edge").forEach(function (edgeEl) {
        var parts = edgeEl.getAttribute("data-edge").split("-");
        edgeEl.classList.toggle("is-active", activeIndex >= 0 && parseInt(parts[1], 10) <= activeIndex);
      });
      controller.updateProgress();
    }

    function selectNode(id) {
      controller.state.selectedId = id;
      var index = nodes.findIndex(function (n) { return n.id === id; });
      if (index >= 0) controller.state.current = Math.max(controller.state.current, index);
      render();
    }

    function setCurrent(index) {
      controller.state.current = Math.max(-1, Math.min(total - 1, index));
      controller.state.selectedId = null;
      render();
    }

    function advance() { setCurrent(controller.state.current + 1); }

    bindToolbar(container, controller, total,
      function onStep() { controller.clearTimer(); advance(); },
      function onPlay() {
        controller.clearTimer();
        if (reducedMotion()) { setCurrent(total - 1); return; }
        if (controller.state.current >= total - 1) controller.state.current = -1;
        schedulePlay(controller, total, advance, 950);
        advance();
      },
      function onPause() { controller.clearTimer(); },
      function onReplay() {
        controller.clearTimer();
        setCurrent(0);
        if (!reducedMotion()) {
          schedulePlay(controller, total, advance, 950);
        }
      });
    bindNodeEvents(container, controller, selectNode);
    fillA11yList(container, nodes.map(function (n) { return { id: n.id, label: n.title + " · " + (n.cn || ""), status: n.status }; }), selectNode);

    controller.state.resizeObserver = typeof ResizeObserver !== "undefined" ? new ResizeObserver(function () {
      var vertical = isVertical(root);
      if (!controller.state.layout || controller.state.layout.vertical !== vertical) render();
    }) : null;
    if (controller.state.resizeObserver) controller.state.resizeObserver.observe(root);

    render();
    return controller;
  }

  /* ------------------------------------------------------------------ *
   * 2) Architecture: six logical layers with modules + feedback edges
   * ------------------------------------------------------------------ */
  function mountArchitecture(root, data) {
    if (!root || !data || !data.layers) return null;
    var controller = createController(root, "architecture");
    var layers = data.layers;
    var allModules = [];
    layers.forEach(function (layer) {
      layer.modules.forEach(function (module) {
        module._layer = layer;
        allModules.push(module);
      });
    });
    controller.state.nodes = allModules;
    var totalSteps = layers.length + 1;
    var legend = ["ACTIVE", "DONE", "PARTIAL", "PLANNED", "DEFERRED", "BLOCKED_LICENSE", "REJECTED"].map(function (s) { return badge(s); }).join("");
    var container = mountShell(root, {
      kind: "architecture", kicker: "SYSTEM ARCHITECTURE · SIX LOGICAL LAYERS", title: data.title || "六层逻辑架构",
      note: data.note || "", legend: legend, total: totalSteps,
      extraControls: '<button type="button" class="dg-btn dg-focus" data-action="focus">聚焦当前层</button><button type="button" class="dg-btn" data-action="reset">全部视图</button>'
    });

    function computeLayout() {
      var vertical = isVertical(root);
      var width = vertical ? 380 : 1140;
      var bands = [];
      var y = vertical ? 14 : 20;
      layers.forEach(function (layer, index) {
        var count = layer.modules.length;
        var cols = vertical ? 2 : count;
        var rows = Math.ceil(count / cols);
        var headerH = vertical ? 30 : 0;
        var boxH = vertical ? 44 : 56;
        var rowGap = vertical ? 8 : 0;
        var bandH = headerH + rows * boxH + (rows - 1) * rowGap + 18;
        bands.push({ layer: layer, index: index, y: y, h: bandH, headerH: headerH, cols: cols, rows: rows, boxH: boxH, rowGap: rowGap });
        y += bandH + (vertical ? 22 : 16);
      });
      var height = y + (vertical ? 8 : 16);
      var labelW = vertical ? 0 : 178;
      var areaX = vertical ? 12 : labelW + 14;
      var areaW = width - areaX - (vertical ? 12 : 54);
      var boxes = [];
      bands.forEach(function (band) {
        var count = band.layer.modules.length;
        var gap = 8;
        var boxW = vertical ? (areaW - gap) / 2 : Math.min(152, (areaW - (count - 1) * gap) / count);
        band.layer.modules.forEach(function (module, mIndex) {
          var row = Math.floor(mIndex / band.cols);
          var col = mIndex % band.cols;
          var bx = vertical ? areaX + col * (boxW + gap) : areaX + mIndex * (boxW + gap);
          var by = vertical ? band.y + band.headerH + row * (band.boxH + band.rowGap) : band.y + 14;
          boxes.push({ module: module, layer: band.layer, x: bx, y: by, w: boxW, h: band.boxH, band: band });
        });
      });
      var edges = [];
      for (var i = 0; i < layers.length - 1; i += 1) {
        var a = bands[i], b = bands[i + 1];
        var x = vertical ? width / 2 : areaX + areaW * 0.5;
        edges.push({
          id: layers[i].id + "->" + layers[i + 1].id, from: layers[i].id, to: layers[i + 1].id,
          d: "M " + x + " " + (a.y + a.h - 6) + " L " + x + " " + (b.y + 4),
          label: (data.edges || []).find(function (e) { return e.from === layers[i].id && e.to === layers[i + 1].id; })
        });
      }
      var feedback = (data.edges || []).find(function (e) { return e.feedback; });
      if (feedback) {
        var fromBand = bands.find(function (b) { return b.layer.id === feedback.from; });
        var toBand = bands.find(function (b) { return b.layer.id === feedback.to; });
        var fx = vertical ? width - 10 : width - 26;
        edges.push({
          id: feedback.from + "->" + feedback.to, from: feedback.from, to: feedback.to, feedback: true,
          d: "M " + (fx - 8) + " " + (fromBand.y + fromBand.h * 0.5) + " C " + (fx + 26) + " " + (fromBand.y + fromBand.h * 0.5) +
             ", " + (fx + 26) + " " + (toBand.y + toBand.h * 0.5) + ", " + (fx - 8) + " " + (toBand.y + toBand.h * 0.5),
          label: feedback
        });
      }
      return { vertical: vertical, width: width, height: height, bands: bands, boxes: boxes, edges: edges };
    }

    function detailHtmlForLayer(layer) {
      return '<div class="dg-detail-head"><span class="kicker">' + esc(layer.id) + " · LAYER</span></div>" +
        "<h4>" + esc(layer.name) + "</h4><p class=\"dg-summary\">" + esc(layer.role) + "</p>" +
        '<h5>模块（' + layer.modules.length + "）</h5><ul class=\"dg-module-list\">" + layer.modules.map(function (m) {
          return "<li><button type=\"button\" class=\"dg-link-btn\" data-module=\"" + esc(m.id) + "\">" + esc(m.name) + "</button> " + badge(m.status, m.status_label) + "</li>";
        }).join("") + "</ul>";
    }

    function detailHtmlForModule(module) {
      var layer = module._layer;
      var depNames = (module.depends_on || []).map(function (id) {
        var found = allModules.find(function (m) { return m.id === id; });
        return found ? found.name : id;
      });
      return '<div class="dg-detail-head"><span class="kicker">' + esc(layer.id) + " · " + esc(layer.name) + "</span>" + badge(module.status, module.status_label) + "</div>" +
        "<h4>" + esc(module.name) + "</h4>" +
        '<p class="dg-summary">' + esc(module.role) + "</p>" +
        '<p class="small muted">' + esc(module.status_explanation || "") + "</p>" +
        '<div class="dg-cols"><div><h5>输入</h5><ul>' + (module.inputs || []).map(function (v) { return "<li>" + esc(v) + "</li>"; }).join("") + "</ul></div>" +
        '<div><h5>输出</h5><ul>' + (module.outputs || []).map(function (v) { return "<li>" + esc(v) + "</li>"; }).join("") + "</ul></div></div>" +
        "<h5>依赖模块</h5>" + (depNames.length ? '<div class="pill-row">' + depNames.map(function (v) { return '<span class="pill">' + esc(v) + "</span>"; }).join("") + "</div>" : '<p class="small muted">无前置模块依赖</p>') +
        "<h5>状态说明</h5><p class=\"small muted\">" + esc(module.status_note || "") + "</p>" +
        "<h5>证据链接</h5>" + evidenceLinks(module.evidence);
    }

    function render() {
      var stage = container.querySelector(".dg-svg-wrap");
      var layout = computeLayout();
      controller.state.layout = layout;
      var activeLayerIndex = controller.state.current >= layers.length ? layers.length - 1 : controller.state.current;
      var feedbackActive = controller.state.current >= layers.length;
      var focusId = controller.state.focusLayer;
      var connected = {};
      if (focusId) {
        connected[focusId] = true;
        (data.edges || []).forEach(function (edge) {
          if (edge.from === focusId) connected[edge.to] = true;
          if (edge.to === focusId) connected[edge.from] = true;
        });
      }
      var svg = '<svg class="dg-svg" viewBox="0 0 ' + layout.width + " " + layout.height + '" role="img" aria-label="Kynorbit 六层逻辑架构交互图：' +
        esc(layers.map(function (l) { return l.name + "(" + l.modules.length + " 模块)"; }).join("，")) + '">' +
        '<defs><marker id="dg-arrow-arch" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="dg-arrow"></path></marker></defs>';
      layout.bands.forEach(function (band) {
        var layer = band.layer;
        var dim = focusId && !connected[layer.id];
        svg += '<g class="dg-band' + (dim ? " is-dim" : "") + '" data-layer="' + esc(layer.id) + '">' +
          '<rect class="dg-band-bg" x="6" y="' + band.y + '" width="' + (layout.width - 12) + '" height="' + band.h + '" rx="10"></rect>';
        if (layout.vertical) {
          svg += '<text class="dg-band-title" x="16" y="' + (band.y + 20) + '">' + esc(layer.id + " · " + layer.name) + "</text>";
        } else {
          svg += '<g class="dg-layer-label" data-layer-label="' + esc(layer.id) + '" tabindex="0" role="button" aria-label="查看 ' + esc(layer.name) + ' 层">' +
            '<rect class="dg-layer-hit" x="10" y="' + (band.y + 4) + '" width="164" height="' + (band.h - 8) + '" rx="6"></rect>' +
            '<text class="dg-band-id" x="18" y="' + (band.y + 28) + '">' + esc(layer.id) + "</text>" +
            svgText(wrapLines(layer.name, 17, 2), 18, band.y + 46, "dg-band-title", 14) +
            '<text class="dg-band-role" x="18" y="' + (band.y + 78) + '">' + esc(String(layer.role).slice(0, 16)) + (String(layer.role).length > 16 ? "…" : "") + "</text></g>";
        }
        svg += "</g>";
      });
      layout.edges.forEach(function (edge) {
        var edgeDim = focusId && !(connected[edge.from] && connected[edge.to] && (edge.from === focusId || edge.to === focusId));
        svg += '<path class="dg-edge' + (edge.feedback ? " is-feedback" : "") + (edgeDim ? " is-dim" : "") + '" data-arch-edge="' + esc(edge.id) + '" d="' + edge.d + '" pathLength="1" marker-end="url(#dg-arrow-arch)"></path>';
        if (edge.label && !layout.vertical && !edge.feedback) {
          var labelX = layout.width * 0.5 + 10;
          var labelY = (layout.bands.find(function (b) { return b.layer.id === edge.to; }).y) - 3;
          svg += '<text class="dg-edge-label" x="' + labelX + '" y="' + labelY + '">' + esc(edge.label.label || "") + "</text>";
        }
      });
      if (!layout.vertical && feedbackLabel()) {
        var fb = feedbackLabel();
        var fromBand = layout.bands.find(function (b) { return b.layer.id === fb.from; });
        var toBand = layout.bands.find(function (b) { return b.layer.id === fb.to; });
        svg += '<text class="dg-edge-label dg-edge-label-feedback" x="' + (layout.width - 6) + '" y="' + ((fromBand.y + toBand.y) / 2) + '" text-anchor="end" transform="rotate(90 ' + (layout.width - 6) + " " + ((fromBand.y + toBand.y) / 2) + ')">' + esc(fb.label || "") + "</text>";
      }
      layout.boxes.forEach(function (box) {
        var module = box.module;
        var status = String(module.status || "UNKNOWN").toUpperCase();
        var dim = focusId && !connected[box.layer.id];
        var titleLines = wrapLines(module.name, box.w > 130 ? 19 : 15, 2);
        svg += '<g class="dg-node tone-' + statusTone(status) + (dim ? " is-dim" : "") + '" data-id="' + esc(module.id) + '" data-layer="' + esc(box.layer.id) + '" tabindex="0" role="button" aria-label="' +
          esc(module.name + "，状态 " + (STATUS_ZH[status] || status) + " " + status) + '">' +
          '<title>' + esc(module.name + " · " + module.status) + "</title>" +
          '<rect class="dg-node-box" x="' + box.x + '" y="' + box.y + '" width="' + box.w + '" height="' + box.h + '" rx="7"></rect>' +
          svgText(titleLines, box.x + 9, box.y + 19, "dg-node-title", 12) +
          '<text class="dg-node-status" x="' + (box.x + 9) + '" y="' + (box.y + box.h - 8) + '">' + esc(status) + "</text>" +
          '<circle class="dg-node-dot" cx="' + (box.x + box.w - 11) + '" cy="' + (box.y + box.h - 12) + '" r="3.5"></circle>' +
          "</g>";
      });
      svg += "</svg>";
      stage.innerHTML = svg;

      var selectedModule = controller.state.selectedId ? allModules.find(function (m) { return m.id === controller.state.selectedId; }) : null;
      var selectedLayer = controller.state.selectedLayer ? layers.find(function (l) { return l.id === controller.state.selectedLayer; }) : null;
      var detail = container.querySelector(".dg-detail");
      if (selectedModule) detail.innerHTML = detailHtmlForModule(selectedModule);
      else if (selectedLayer) detail.innerHTML = detailHtmlForLayer(selectedLayer);
      else if (activeLayerIndex >= 0) detail.innerHTML = detailHtmlForLayer(layers[activeLayerIndex]);
      else detail.innerHTML = '<p class="muted small">点击层标签或模块查看职责、输入输出、依赖与真实状态。</p>';
      detail.querySelectorAll("[data-module]").forEach(function (button) {
        button.addEventListener("click", function () { selectModule(button.getAttribute("data-module")); });
      });

      container.querySelectorAll(".dg-node").forEach(function (nodeEl) {
        var moduleId = nodeEl.getAttribute("data-id");
        var layerId = nodeEl.getAttribute("data-layer");
        var layerIndex = layers.findIndex(function (l) { return l.id === layerId; });
        nodeEl.classList.toggle("is-active", controller.state.current === layerIndex);
        nodeEl.classList.toggle("is-visited", controller.state.current >= 0 && layerIndex < activeLayerIndex);
        nodeEl.classList.toggle("is-selected", moduleId === controller.state.selectedId);
      });
      container.querySelectorAll("[data-layer-label]").forEach(function (labelEl) {
        var layerId = labelEl.getAttribute("data-layer-label");
        var layerIndex = layers.findIndex(function (l) { return l.id === layerId; });
        labelEl.classList.toggle("is-active", controller.state.current === layerIndex);
        labelEl.classList.toggle("is-selected", layerId === controller.state.selectedLayer);
        labelEl.addEventListener("click", function () { selectLayer(layerId, true); });
        labelEl.addEventListener("keydown", function (event) {
          if (event.key === "Enter" || event.key === " ") { event.preventDefault(); selectLayer(layerId, true); }
        });
      });
      container.querySelectorAll(".dg-edge").forEach(function (edgeEl) {
        var edgeId = edgeEl.getAttribute("data-arch-edge");
        var parts = edgeId.split("->");
        var fromIndex = layers.findIndex(function (l) { return l.id === parts[0]; });
        var toIndex = layers.findIndex(function (l) { return l.id === parts[1]; });
        var active = controller.state.current >= 0 && !parts.includes && (
          (toIndex === fromIndex + 1 && controller.state.current >= toIndex) ||
          (fromIndex === layers.length - 1 && toIndex < fromIndex && feedbackActive)
        );
        edgeEl.classList.toggle("is-active", !!active);
      });
      controller.updateProgress();
    }

    function feedbackLabel() {
      return (data.edges || []).find(function (e) { return e.feedback; });
    }

    function selectModule(id) {
      controller.state.selectedId = id;
      controller.state.selectedLayer = null;
      render();
    }

    function selectLayer(id, toggleFocus) {
      controller.state.selectedLayer = id;
      controller.state.selectedId = null;
      if (toggleFocus) {
        controller.state.focusLayer = controller.state.focusLayer === id ? null : id;
      }
      var index = layers.findIndex(function (l) { return l.id === id; });
      if (index >= 0 && controller.state.current < index) controller.state.current = index;
      render();
    }

    function setCurrent(index) {
      controller.state.current = Math.max(-1, Math.min(totalSteps - 1, index));
      controller.state.selectedId = null;
      controller.state.selectedLayer = null;
      render();
    }
    function advance() { setCurrent(controller.state.current + 1); }

    bindToolbar(container, controller, totalSteps,
      function onStep() { controller.clearTimer(); advance(); },
      function onPlay() {
        controller.clearTimer();
        if (reducedMotion()) { setCurrent(totalSteps - 1); return; }
        if (controller.state.current >= totalSteps - 1) controller.state.current = -1;
        schedulePlay(controller, totalSteps, advance, 1050);
        advance();
      },
      function onPause() { controller.clearTimer(); },
      function onReplay() {
        controller.clearTimer();
        controller.state.focusLayer = null;
        setCurrent(0);
        if (!reducedMotion()) schedulePlay(controller, totalSteps, advance, 1050);
      });

    container.querySelector('[data-action="focus"]').addEventListener("click", function () {
      var layerId = controller.state.selectedLayer || (layers[Math.max(0, Math.min(layers.length - 1, controller.state.current))] || layers[0]).id;
      controller.state.focusLayer = layerId;
      controller.state.selectedLayer = layerId;
      controller.state.selectedId = null;
      render();
    });
    container.querySelector('[data-action="reset"]').addEventListener("click", function () {
      controller.state.focusLayer = null;
      render();
    });

    bindNodeEvents(container, controller, selectModule);
    fillA11yList(container, allModules.map(function (m) { return { id: m.id, label: m._layer.id + " · " + m.name, status: m.status }; }), selectModule);

    controller.state.resizeObserver = typeof ResizeObserver !== "undefined" ? new ResizeObserver(function () {
      var vertical = isVertical(root);
      if (!controller.state.layout || controller.state.layout.vertical !== vertical) render();
    }) : null;
    if (controller.state.resizeObserver) controller.state.resizeObserver.observe(root);

    render();
    return controller;
  }

  /* ------------------------------------------------------------------ *
   * 3) Roadmap: Stage 0-4 interactive timeline with dependency edges
   * ------------------------------------------------------------------ */
  function mountRoadmap(root, data) {
    if (!root || !data || !data.stages) return null;
    var controller = createController(root, "roadmap");
    var stages = data.stages;
    var total = stages.length;
    controller.state.nodes = stages;
    var legend = ["DONE", "PASS", "IN_PROGRESS", "PLANNED"].map(function (s) { return badge(s); }).join("");
    var container = mountShell(root, {
      kind: "roadmap", stack: true, kicker: "DELIVERY ROADMAP · STAGE 0–4", title: "Stage 0–4 交互式交付时间轴",
      note: "状态来自路线图、当前项目阶段与活动 Backlog；Stage 3/4 是已排序的后续方向，不代表已获准开工。", legend: legend, total: total
    });

    function layout() {
      var vertical = isVertical(root);
      var width = vertical ? 380 : 1120;
      var pad = vertical ? 18 : 30;
      var nodeW = vertical ? 320 : 194;
      var nodeH = vertical ? 66 : 112;
      var gap = vertical ? 30 : 24;
      var startX = vertical ? (width - nodeW) / 2 : pad;
      var startY = vertical ? 18 : 40;
      var pos = stages.map(function (stage, index) {
        return vertical
          ? { x: startX, y: startY + index * (nodeH + gap), w: nodeW, h: nodeH }
          : { x: startX + index * (nodeW + gap), y: startY, w: nodeW, h: nodeH };
      });
      var height = vertical ? startY + total * nodeH + (total - 1) * gap + 24 : 190;
      var edges = [];
      for (var i = 0; i < total - 1; i += 1) {
        var a = pos[i], b = pos[i + 1];
        edges.push({
          from: i, to: i + 1,
          d: vertical
            ? "M " + (a.x + a.w / 2) + " " + (a.y + a.h) + " L " + (b.x + b.w / 2) + " " + b.y
            : "M " + (a.x + a.w) + " " + (a.y + a.h / 2) + " L " + b.x + " " + (b.y + b.h / 2)
        });
      }
      return { vertical: vertical, width: width, height: height, pos: pos, edges: edges };
    }

    function stageDetail(stage) {
      function list(items) {
        if (!items || !items.length) return '<p class="small muted">—</p>';
        return "<ul>" + items.map(function (item) { return "<li>" + esc(item) + "</li>"; }).join("") + "</ul>";
      }
      var sources = (stage.sources || []).map(function (path) {
        return '<a class="inline-link" href="' + esc(repoLink(path)) + '" target="_blank" rel="noopener">' + esc(path.split("/").pop()) + " ↗</a>";
      }).join("");
      return '<div class="dg-detail-head"><span class="kicker">' + esc(stage.id.toUpperCase()) + " · STAGE</span>" + badge(stage.status, stage.status_label) + "</div>" +
        "<h4>" + esc(stage.title) + "</h4>" +
        '<p class="dg-summary">' + esc(stage.goal) + "</p>" +
        '<p class="small muted">' + esc(stage.status_explanation || "") + "</p>" +
        '<h5>为什么做</h5><p class="small muted">' + esc(stage.why || "") + "</p>" +
        '<div class="dg-cols"><div><h5>前置依赖</h5>' + list(stage.depends_on) + "<h5>输入</h5>" + list(stage.inputs) + "<h5>能力 / 模块</h5>" + list(stage.modules) + "</div>" +
        "<div><h5>主要交付</h5>" + list(stage.deliverables) + "<h5>测试与验证</h5>" + list(stage.tests) + "<h5>证据</h5>" + list(stage.evidence) + "</div></div>" +
        "<h5>出口 Gate</h5><p class=\"small muted\">" + esc(stage.gate || "") + "</p>" +
        "<h5>许可与权利</h5><p class=\"small muted\">" + esc(stage.license || "") + "</p>" +
        "<h5>风险</h5>" + list(stage.risks) +
        "<h5>明确不做</h5>" + list(stage.not_scope) +
        (sources ? '<h5>来源文档</h5><div class="dg-evidence">' + sources + "</div>" : "");
    }

    function render() {
      var stage = container.querySelector(".dg-svg-wrap");
      var l = layout();
      controller.state.layout = l;
      var current = controller.state.current;
      var svg = '<svg class="dg-svg" viewBox="0 0 ' + l.width + " " + l.height + '" role="img" aria-label="Stage 0 到 Stage 4 交付时间轴：' +
        esc(stages.map(function (s) { return s.id + " " + s.status; }).join("，")) + '">' +
        '<defs><marker id="dg-arrow-road" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="dg-arrow"></path></marker></defs>' +
        '<g class="dg-edges">' + l.edges.map(function (edge) {
          return '<path class="dg-edge" data-edge="' + edge.from + "-" + edge.to + '" d="' + edge.d + '" pathLength="1" marker-end="url(#dg-arrow-road)"></path>';
        }).join("") + "</g><g class=\"dg-nodes\">" + stages.map(function (stageItem, index) {
          var p = l.pos[index];
          var status = String(stageItem.status || "UNKNOWN").toUpperCase();
          var titleLines = l.vertical ? [stageItem.id.toUpperCase() + " · " + stageItem.title] : wrapLines(stageItem.title, 22, 2);
          var gateShort = String(stageItem.gate || "").slice(0, l.vertical ? 30 : 34);
          return '<g class="dg-node tone-' + statusTone(status) + '" data-id="' + esc(stageItem.id) + '" data-index="' + index + '" tabindex="0" role="button" aria-label="' +
            esc(stageItem.id + " " + stageItem.title + "，状态 " + (STATUS_ZH[status] || status)) + '">' +
            '<title>' + esc(stageItem.id + " · " + stageItem.status) + "</title>" +
            '<rect class="dg-node-box" x="' + p.x + '" y="' + p.y + '" width="' + p.w + '" height="' + p.h + '" rx="8"></rect>' +
            '<text class="dg-node-index" x="' + (p.x + 12) + '" y="' + (p.y + 20) + '">' + esc(stageItem.id.toUpperCase()) + "</text>" +
            svgText(titleLines, p.x + 12, p.y + (l.vertical ? 38 : 42), "dg-node-title", 13) +
            '<text class="dg-node-status" x="' + (p.x + 12) + '" y="' + (p.y + p.h - 12) + '">' + esc(status) + "</text>" +
            (l.vertical ? "" : '<text class="dg-node-meta" x="' + (p.x + p.w - 10) + '" y="' + (p.y + 20) + '" text-anchor="end">' + esc(gateShort) + "</text>") +
            "</g>";
        }).join("") + "</g></svg>";
      stage.innerHTML = svg;
      var selected = stages.find(function (s) { return s.id === controller.state.selectedId; }) || stages[Math.max(0, current)] || stages[0];
      container.querySelector(".dg-detail").innerHTML = stageDetail(selected);
      container.querySelectorAll(".dg-node").forEach(function (nodeEl) {
        var index = parseInt(nodeEl.getAttribute("data-index"), 10);
        nodeEl.classList.toggle("is-active", index === current);
        nodeEl.classList.toggle("is-visited", current >= 0 && index < current);
        nodeEl.classList.toggle("is-selected", stages[index] && stages[index].id === selected.id);
        nodeEl.setAttribute("aria-current", index === current ? "step" : "false");
      });
      container.querySelectorAll(".dg-edge").forEach(function (edgeEl) {
        var to = parseInt(edgeEl.getAttribute("data-edge").split("-")[1], 10);
        edgeEl.classList.toggle("is-active", current >= 0 && to <= current);
      });
      controller.updateProgress();
    }

    function selectStage(id) {
      controller.state.selectedId = id;
      var index = stages.findIndex(function (s) { return s.id === id; });
      if (index >= 0 && controller.state.current < index) controller.state.current = index;
      render();
    }
    function setCurrent(index) {
      controller.state.current = Math.max(-1, Math.min(total - 1, index));
      controller.state.selectedId = null;
      render();
    }
    function advance() { setCurrent(controller.state.current + 1); }

    bindToolbar(container, controller, total,
      function onStep() { controller.clearTimer(); advance(); },
      function onPlay() {
        controller.clearTimer();
        if (reducedMotion()) { setCurrent(total - 1); return; }
        if (controller.state.current >= total - 1) controller.state.current = -1;
        schedulePlay(controller, total, advance, 1000);
        advance();
      },
      function onPause() { controller.clearTimer(); },
      function onReplay() {
        controller.clearTimer();
        setCurrent(0);
        if (!reducedMotion()) schedulePlay(controller, total, advance, 1000);
      });
    bindNodeEvents(container, controller, selectStage);
    fillA11yList(container, stages.map(function (s) { return { id: s.id, label: s.id + " · " + s.title, status: s.status }; }), selectStage);

    controller.state.resizeObserver = typeof ResizeObserver !== "undefined" ? new ResizeObserver(function () {
      var vertical = isVertical(root);
      if (!controller.state.layout || controller.state.layout.vertical !== vertical) render();
    }) : null;
    if (controller.state.resizeObserver) controller.state.resizeObserver.observe(root);

    render();
    return controller;
  }

  /* ------------------------------------------------------------------ *
   * 4) Experiment principle: Images -> Poses -> Point Cloud -> Mesh -> Evaluation
   * ------------------------------------------------------------------ */
  function mountExperimentPrinciple(root, data) {
    if (!root || !data || !data.stages) return null;
    var controller = createController(root, "experiment");
    var stages = data.stages;
    var total = stages.length;
    controller.state.nodes = stages;
    var legend = ["DONE", "PARTIAL"].map(function (s) { return badge(s); }).join("");
    var container = mountShell(root, {
      kind: "experiment", stack: true, kicker: "RECONSTRUCTION PRINCIPLE · R-001", title: data.title || "R-001 重建原理图",
      note: data.note || "", legend: legend, total: total
    });

    function layout() {
      var vertical = isVertical(root);
      var width = vertical ? 380 : 1120;
      var pad = vertical ? 18 : 34;
      var nodeW = vertical ? 300 : 186;
      var nodeH = vertical ? 62 : 92;
      var gap = vertical ? 30 : 22;
      var startX = vertical ? (width - nodeW) / 2 : pad;
      var startY = vertical ? 18 : 64;
      var pos = stages.map(function (stage, index) {
        return vertical
          ? { x: startX, y: startY + index * (nodeH + gap), w: nodeW, h: nodeH }
          : { x: startX + index * (nodeW + gap), y: startY, w: nodeW, h: nodeH };
      });
      var height = vertical ? startY + total * nodeH + (total - 1) * gap + 24 : 220;
      var edges = [];
      for (var i = 0; i < total - 1; i += 1) {
        var a = pos[i], b = pos[i + 1];
        edges.push({
          from: i, to: i + 1,
          d: vertical
            ? "M " + (a.x + a.w / 2) + " " + (a.y + a.h) + " L " + (b.x + b.w / 2) + " " + b.y
            : "M " + (a.x + a.w) + " " + (a.y + a.h / 2) + " L " + b.x + " " + (b.y + b.h / 2)
        });
      }
      return { vertical: vertical, width: width, height: height, pos: pos, edges: edges };
    }

    function detailHtml(stage) {
      var rep = stage.representation ? '<span class="pill rep-' + esc(stage.representation) + '">representation: ' + esc(stage.representation) + "</span>" : "";
      return '<div class="dg-detail-head"><span class="kicker">' + esc(stage.title) + " · " + esc(stage.cn) + "</span>" + badge(stage.status, stage.status_label) + "</div>" +
        (rep ? '<div class="pill-row">' + rep + "</div>" : "") +
        '<p class="dg-summary">' + esc(stage.summary) + "</p>" +
        metrics(stage.metrics) +
        (stage.details && stage.details.length ? '<h5>关键事实与限制</h5><ul>' + stage.details.map(function (d) { return "<li>" + esc(d) + "</li>"; }).join("") + "</ul>" : "") +
        '<h5>证据链接</h5>' + evidenceLinks(stage.evidence);
    }

    function render() {
      var stage = container.querySelector(".dg-svg-wrap");
      var l = layout();
      controller.state.layout = l;
      var current = controller.state.current;
      var svg = '<svg class="dg-svg" viewBox="0 0 ' + l.width + " " + l.height + '" role="img" aria-label="R-001 重建原理：Images 到 Camera Poses 到 Point Cloud 到 Mesh 到 Evaluation">' +
        '<defs><marker id="dg-arrow-exp" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" class="dg-arrow"></path></marker></defs>' +
        '<g class="dg-edges">' + l.edges.map(function (edge) {
          return '<path class="dg-edge" data-edge="' + edge.from + "-" + edge.to + '" d="' + edge.d + '" pathLength="1" marker-end="url(#dg-arrow-exp)"></path>';
        }).join("") + "</g><g class=\"dg-nodes\">" + stages.map(function (stageItem, index) {
          var p = l.pos[index];
          var status = String(stageItem.status || "UNKNOWN").toUpperCase();
          var titleLines = l.vertical ? [stageItem.title + " · " + stageItem.cn] : [stageItem.title, stageItem.cn];
          return '<g class="dg-node tone-' + statusTone(status) + '" data-id="' + esc(stageItem.id) + '" data-index="' + index + '" tabindex="0" role="button" aria-label="' +
            esc(stageItem.title + " " + stageItem.cn + "，状态 " + (STATUS_ZH[status] || status)) + '">' +
            '<title>' + esc(stageItem.title + " · " + stageItem.status) + "</title>" +
            '<rect class="dg-node-box" x="' + p.x + '" y="' + p.y + '" width="' + p.w + '" height="' + p.h + '" rx="8"></rect>' +
            '<text class="dg-node-index" x="' + (p.x + 12) + '" y="' + (p.y + 20) + '">0' + (index + 1) + "</text>" +
            svgText(titleLines, p.x + 12, p.y + (l.vertical ? 38 : 42), "dg-node-title", 13) +
            '<text class="dg-node-status" x="' + (p.x + 12) + '" y="' + (p.y + p.h - 12) + '">' + esc(status) + "</text>" +
            (stageItem.representation ? '<text class="dg-node-meta" x="' + (p.x + p.w - 10) + '" y="' + (p.y + 20) + '" text-anchor="end">' + esc(stageItem.representation) + "</text>" : "") +
            "</g>";
        }).join("") + "</g></svg>";
      stage.innerHTML = svg;
      var selected = stages.find(function (s) { return s.id === controller.state.selectedId; }) || stages[Math.max(0, current)] || stages[0];
      container.querySelector(".dg-detail").innerHTML = detailHtml(selected);
      container.querySelectorAll(".dg-node").forEach(function (nodeEl) {
        var index = parseInt(nodeEl.getAttribute("data-index"), 10);
        nodeEl.classList.toggle("is-active", index === current);
        nodeEl.classList.toggle("is-visited", current >= 0 && index < current);
        nodeEl.classList.toggle("is-selected", stages[index] && stages[index].id === selected.id);
        nodeEl.setAttribute("aria-current", index === current ? "step" : "false");
      });
      container.querySelectorAll(".dg-edge").forEach(function (edgeEl) {
        var to = parseInt(edgeEl.getAttribute("data-edge").split("-")[1], 10);
        edgeEl.classList.toggle("is-active", current >= 0 && to <= current);
      });
      controller.updateProgress();
    }

    function selectStage(id) {
      controller.state.selectedId = id;
      var index = stages.findIndex(function (s) { return s.id === id; });
      if (index >= 0 && controller.state.current < index) controller.state.current = index;
      render();
    }
    function setCurrent(index) {
      controller.state.current = Math.max(-1, Math.min(total - 1, index));
      controller.state.selectedId = null;
      render();
    }
    function advance() { setCurrent(controller.state.current + 1); }

    bindToolbar(container, controller, total,
      function onStep() { controller.clearTimer(); advance(); },
      function onPlay() {
        controller.clearTimer();
        if (reducedMotion()) { setCurrent(total - 1); return; }
        if (controller.state.current >= total - 1) controller.state.current = -1;
        schedulePlay(controller, total, advance, 1000);
        advance();
      },
      function onPause() { controller.clearTimer(); },
      function onReplay() {
        controller.clearTimer();
        setCurrent(0);
        if (!reducedMotion()) schedulePlay(controller, total, advance, 1000);
      });
    bindNodeEvents(container, controller, selectStage);
    fillA11yList(container, stages.map(function (s) { return { id: s.id, label: s.title + " · " + s.cn, status: s.status }; }), selectStage);

    controller.state.resizeObserver = typeof ResizeObserver !== "undefined" ? new ResizeObserver(function () {
      var vertical = isVertical(root);
      if (!controller.state.layout || controller.state.layout.vertical !== vertical) render();
    }) : null;
    if (controller.state.resizeObserver) controller.state.resizeObserver.observe(root);

    render();
    return controller;
  }

  global.KynorbitDiagrams = {
    mountArchitecture: mountArchitecture,
    mountFlow: mountFlow,
    mountRoadmap: mountRoadmap,
    mountExperimentPrinciple: mountExperimentPrinciple,
    destroyAll: function () { controllers.slice().forEach(function (c) { c.destroy(); }); },
    reducedMotion: reducedMotion
  };
})(window);
