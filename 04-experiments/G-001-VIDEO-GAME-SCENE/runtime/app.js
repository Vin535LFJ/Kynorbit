// G-001 M4-A code-native runtime: 2D compositor over the source-view image plane.
// Default materials are real build-frame pixels (ADR-0014); colour overrides are explicit
// NON_REAL overrides, recorded in the edit history, and can be restored to the real texture.
const $ = (id) => document.getElementById(id);
const canvas = $("view");
const ctx = canvas.getContext("2d", { alpha: false });

let scene = null;
const images = new Map();       // uri -> HTMLImageElement
const masks = new Map();        // uri -> ImageData (alpha hit-test)
const tinted = new Map();       // `${uri}|${colour}` -> HTMLCanvasElement
const edit = new Map();         // object_id -> { dx, dy, rot, scale, color }
const CAT_ID = "cat";
let selected = null;
let catState = "idle";
let catTime = 0;
let catPlaying = true;
let catVisible = true;
let shadowVisible = true;
let viewMode = "source";
let zoom = 1;
let pan = { x: 0, y: 0 };
let spaceDown = false;
let dragging = null;
let lastMouse = { x: 0, y: 0 };
let lastFrameTime = performance.now();
let fps = 0;
let frameMs = 0;
let history = [];
let statusText = "G-001 M4-A · loading scene.json…";

function setStatus(text) {
  statusText = text;
  $("status").textContent = text;
}
function logHistory(entry) {
  history.push(entry);
  if (history.length > 40) history.shift();
  $("history").textContent = "编辑记录：" + (history.length ? history.slice(-6).join(" · ") : "（空）");
}
function loadImage(uri) {
  if (images.has(uri)) return images.get(uri);
  const img = new Image();
  img.src = uri;
  images.set(uri, img);
  return img;
}

function ensureMask(uri) {
  if (masks.has(uri)) return masks.get(uri);
  const img = images.get(uri);
  if (!img || !img.complete || !img.naturalWidth) return null;
  const c = document.createElement("canvas");
  c.width = img.naturalWidth;
  c.height = img.naturalHeight;
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  const data = g.getImageData(0, 0, c.width, c.height);
  masks.set(uri, data);
  return data;
}

function allObjectIds() {
  return scene.objects.map((o) => o.object_id).concat([CAT_ID]);
}
function getEdit(id) {
  if (!edit.has(id)) edit.set(id, { dx: 0, dy: 0, rot: 0, scale: 1, color: null });
  return edit.get(id);
}
function objectPlacement(id) {
  if (id === CAT_ID) return scene.dynamic.cat.source_cat_bbox_xyxy.slice();
  return scene.objects.find((o) => o.object_id === id).source_crop_bbox_xyxy.slice();
}
function currentCatFrameUri() {
  const info = scene.dynamic.cat.states[catState];
  const n = info.frames.length;
  let i = Math.floor((catTime / info.duration_s) * n);
  if (!info.loop) i = Math.min(i, n - 1);
  i = Math.max(0, i % n);
  return info.frames[i].uri;
}

function viewTransform() {
  const base = viewMode === "source" ? 1 : 0.78;
  return { s: base * zoom, ox: pan.x + (viewMode === "source" ? 0 : (1280 * (1 - base * zoom)) / 2), oy: pan.y + (viewMode === "source" ? 0 : (720 * (1 - base * zoom)) / 2) };
}

function drawObject(id, bbox, uri, colour) {
  const e = getEdit(id);
  const cx = (bbox[0] + bbox[2]) / 2;
  const cy = (bbox[1] + bbox[3]) / 2;
  const img = images.get(uri);
  if (!img || !img.complete || !img.naturalWidth) return;
  ctx.save();
  ctx.translate(cx + e.dx, cy + e.dy);
  ctx.rotate((e.rot * Math.PI) / 180);
  ctx.scale(e.scale, e.scale);
  let source = img;
  if (colour) {
    const key = uri + "|" + colour;
    if (!tinted.has(key)) {
      const c = document.createElement("canvas");
      c.width = img.naturalWidth;
      c.height = img.naturalHeight;
      const g = c.getContext("2d");
      g.drawImage(img, 0, 0);
      g.globalCompositeOperation = "source-atop";
      g.fillStyle = colour;
      g.globalAlpha = 0.45;
      g.fillRect(0, 0, c.width, c.height);
      tinted.set(key, c);
    }
    source = tinted.get(key);
  }
  ctx.drawImage(source, bbox[0] - cx, bbox[1] - cy, bbox[2] - bbox[0] + 1, bbox[3] - bbox[1] + 1);
  ctx.restore();
  if (selected === id) {
    ctx.save();
    ctx.strokeStyle = "#2f6fbf";
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    const w = bbox[2] - bbox[0] + 1;
    const h = bbox[3] - bbox[1] + 1;
    ctx.translate(cx + e.dx, cy + e.dy);
    ctx.rotate((e.rot * Math.PI) / 180);
    ctx.scale(e.scale, e.scale);
    ctx.strokeRect(bbox[0] - cx - 3, bbox[1] - cy - 3, w + 6, h + 6);
    ctx.restore();
  }
}

function render(now) {
  const dt = Math.min((now - lastFrameTime) / 1000, 0.25);
  lastFrameTime = now;
  frameMs = dt * 1000;
  fps = fps ? fps * 0.9 + (1 / Math.max(dt, 1e-4)) * 0.1 : 1 / Math.max(dt, 1e-4);
  if (catPlaying && catVisible) {
    catTime += dt;
    const info = scene.dynamic.cat.states[catState];
    if (info.loop && catTime > info.duration_s) catTime %= info.duration_s;
    if (!info.loop && catTime > info.duration_s) catTime = info.duration_s;
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = "#e9e6e0";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  const vt = viewTransform();
  ctx.setTransform(vt.s, 0, 0, vt.s, vt.ox, vt.oy);

  // static layers (object_id = pivot; defaults tile the canonical frame exactly)
  for (const obj of scene.objects) {
    const e = getEdit(obj.object_id);
    drawObject(obj.object_id, obj.source_crop_bbox_xyxy, obj.asset_uri, e.color);
  }
  // dynamic: observed shadow, cat flipbook, hand cut-out
  if (catVisible) {
    const cat = scene.dynamic.cat;
    const shadowImg = images.get(cat.shadow.asset_uri);
    if (shadowVisible && shadowImg && shadowImg.complete) {
      const cb = cat.shadow.cat_bbox_xyxy;
      const h = cb[3] - cb[1] + 1;
      const a = cat.shadow.anchor;
      const w = a.shadow_w_over_cat_h * h;
      const sh = a.shadow_h_over_cat_h * h;
      const cx = (cb[0] + cb[2]) / 2 + a.offset_shadow_center_x_over_cat_h * h;
      const cy = (cb[1] + cb[3]) / 2 + a.offset_shadow_center_y_over_cat_h * h;
      drawObject("__shadow", [Math.round(cx - w / 2), Math.round(cy - sh / 2), Math.round(cx + w / 2), Math.round(cy + sh / 2)], cat.shadow.asset_uri, null);
    }
    const catUri = currentCatFrameUri();
    canvas.dataset.catFrame = catUri;
    drawObject(CAT_ID, cat.source_cat_bbox_xyxy, catUri, getEdit(CAT_ID).color);
    if (catState !== "idle") {
      const hand = cat.hand;
      drawObject("__hand", hand.source_window_bbox_xyxy, hand.asset_uri, null);
    }
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (viewMode !== "source") {
    ctx.fillStyle = "rgba(20,22,28,0.75)";
    ctx.fillRect(6, 6, 310, 24);
    ctx.fillStyle = "#fff";
    ctx.font = "12px sans-serif";
    ctx.fillText("M4-A overview (2D layout) · not a metric 3D view", 12, 23);
  }
  if (Math.floor(now / 500) !== Math.floor((now - dt * 1000) / 500)) {
    $("perf").textContent = `FPS ${fps.toFixed(0)} / frame ${frameMs.toFixed(1)} ms`;
    setStatus(`G-001 M4-A · ${scene.objects.length} objects ready · ${allObjectIds().length} selectable · state=${catState} · view=${viewMode} · zoom=${zoom.toFixed(2)} · frame=${currentCatFrameUri().split("/").pop()}`);
  }
  requestAnimationFrame(render);
}

function selectObject(id) {
  selected = id;
  for (const el of document.querySelectorAll("#objList .obj")) el.classList.toggle("active", el.dataset.id === id);
  const e = getEdit(id);
  $("selInfo").textContent = `${id} · ${id === CAT_ID ? "dynamic cat rig" : scene.objects.find((o) => o.object_id === id).label}`;
  $("pxn").value = String(e.dx.toFixed(1));
  $("pyn").value = String(e.dy.toFixed(1));
  $("ryn").value = String(e.rot.toFixed(1));
  $("scn").value = String(e.scale.toFixed(2));
  $("col").value = e.color || "#c88754";
  setStatus(`G-001 M4-A · selected ${id} · ADR-0014 real texture by default`);
}

function updateBadge() {
  const overrides = allObjectIds().filter((id) => getEdit(id).color);
  const badge = $("adrBadge");
  if (overrides.length) {
    badge.textContent = `ADR-0014 · NON_REAL 覆盖 ${overrides.length}（可恢复）`;
    badge.className = "badge warn";
  } else {
    badge.textContent = "ADR-0014 · 默认真实纹理";
    badge.className = "badge ok";
  }
}

function exportState() {
  const objs = {};
  for (const id of allObjectIds()) {
    const e = getEdit(id);
    if (e.dx || e.dy || e.rot || e.scale !== 1 || e.color) objs[id] = { dx: e.dx, dy: e.dy, rot: e.rot, scale: e.scale, color: e.color };
  }
  const payload = {
    scene_id: scene.scene_id,
    object_ids: allObjectIds(),
    edited_ids: Object.keys(objs),
    objects: objs,
    cat: { state: catState, visible: catVisible, frame_count: scene.dynamic.cat.states[catState].frames.length },
    shadow: shadowVisible,
    view: viewMode,
    adr0014: { real_texture_default: true, non_real_overrides: Object.entries(objs).filter(([, v]) => v.color).map(([k]) => k) },
  };
  $("stateBox").value = JSON.stringify(payload, null, 2);
  logHistory("export state");
  return payload;
}

function importState(payload) {
  if (!payload || !Array.isArray(payload.object_ids)) throw new Error("missing object_ids");
  const ids = allObjectIds();
  const identityOk = ids.every((id) => payload.object_ids.includes(id));
  if (!identityOk) throw new Error("object identity mismatch");
  edit.clear();
  for (const [id, values] of Object.entries(payload.objects || {})) {
    if (!ids.includes(id)) continue;
    edit.set(id, { dx: Number(values.dx) || 0, dy: Number(values.dy) || 0, rot: Number(values.rot) || 0, scale: Number(values.scale) || 1, color: values.color || null });
  }
  if (payload.cat && scene.dynamic.cat.states[payload.cat.state]) {
    catState = payload.cat.state;
    catVisible = payload.cat.visible !== false;
    catTime = 0;
    for (const b of document.querySelectorAll(".stateBtn")) b.classList.toggle("active", b.dataset.state === catState);
  }
  shadowVisible = payload.shadow !== false;
  $("btnShadow").textContent = shadowVisible ? "阴影：开" : "阴影：关";
  viewMode = payload.view === "overview" ? "overview" : "source";
  $("btnSource").classList.toggle("active", viewMode === "source");
  $("btnOverview").classList.toggle("active", viewMode === "overview");
  updateBadge();
  if (selected) selectObject(selected);
  setStatus(`G-001 M4-A · import identity OK: ${ids.length} object_ids match · edited ${payload.edited_ids ? payload.edited_ids.length : 0}`);
  logHistory("import state / identity OK");
  return identityOk;
}

function bindInputs() {
  const apply = (key, value) => {
    if (!selected) return;
    const e = getEdit(selected);
    e[key] = value;
    if (key === "color") {
      logHistory(`NON_REAL material override ${selected}=${value} (real texture preserved)`);
      updateBadge();
    } else {
      logHistory(`edit ${selected}.${key}=${value}`);
    }
  };
  for (const [id, key, parse] of [
    ["pxn", "dx", Number], ["pyn", "dy", Number], ["ryn", "rot", Number], ["scn", "scale", Number],
  ]) {
    $(id).addEventListener("input", (ev) => apply(key, parse(ev.target.value)));
  }
  $("col").addEventListener("input", (ev) => apply("color", ev.target.value));
  $("btnReset").addEventListener("click", () => {
    if (!selected) return;
    const e = getEdit(selected);
    Object.assign(e, { dx: 0, dy: 0, rot: 0, scale: 1 });
    selectObject(selected);
    logHistory(`reset transform ${selected}`);
  });
  $("btnRestoreReal").addEventListener("click", () => {
    if (!selected) return;
    getEdit(selected).color = null;
    $("col").value = "#c88754";
    updateBadge();
    logHistory(`restore real build-frame texture ${selected}`);
    setStatus(`G-001 M4-A · ${selected} restored to real build-frame texture (ADR-0014)`);
  });
  $("btnExport").addEventListener("click", () => {
    const p = exportState();
    setStatus(`G-001 M4-A · exported ${p.edited_ids.length} edited objects · ${p.object_ids.length} ids`);
  });
  $("btnImport").addEventListener("click", () => {
    try { importState(JSON.parse($("stateBox").value)); } catch (err) { setStatus("G-001 M4-A · import failed: " + err.message); }
  });
  $("btnSave").addEventListener("click", () => {
    localStorage.setItem("g001m4a-state", JSON.stringify(exportState()));
    setStatus("G-001 M4-A · saved to localStorage");
  });
  $("btnLoad").addEventListener("click", () => {
    const raw = localStorage.getItem("g001m4a-state");
    if (!raw) { setStatus("G-001 M4-A · no saved state"); return; }
    $("stateBox").value = raw;
    try { importState(JSON.parse(raw)); } catch (err) { setStatus("G-001 M4-A · load failed: " + err.message); }
  });
  for (const b of document.querySelectorAll(".stateBtn")) {
    b.addEventListener("click", () => {
      catState = b.dataset.state;
      catTime = 0;
      for (const x of document.querySelectorAll(".stateBtn")) x.classList.toggle("active", x === b);
      setStatus(`G-001 M4-A · state=${catState} · clip ${scene.dynamic.cat.states[catState].frames.length} frames · ${scene.dynamic.cat.states[catState].duration_s}s`);
      logHistory(`trigger cat state ${catState}`);
    });
  }
  $("btnPlay").addEventListener("click", () => {
    catPlaying = !catPlaying;
    $("btnPlay").textContent = catPlaying ? "暂停" : "播放";
  });
  $("btnCatVisible").addEventListener("click", () => {
    catVisible = !catVisible;
    $("btnCatVisible").textContent = catVisible ? "隐藏猫" : "显示猫";
  });
  $("btnShadow").addEventListener("click", () => {
    shadowVisible = !shadowVisible;
    $("btnShadow").textContent = shadowVisible ? "阴影：开" : "阴影：关";
  });
  $("btnSource").addEventListener("click", () => {
    viewMode = "source"; zoom = 1; pan = { x: 0, y: 0 };
    $("btnSource").classList.add("active"); $("btnOverview").classList.remove("active");
  });
  $("btnOverview").addEventListener("click", () => {
    viewMode = "overview"; zoom = 1; pan = { x: 0, y: 0 };
    $("btnOverview").classList.add("active"); $("btnSource").classList.remove("active");
  });
}

function canvasPoint(ev) {
  const rect = canvas.getBoundingClientRect();
  return { x: ((ev.clientX - rect.left) / rect.width) * canvas.width, y: ((ev.clientY - rect.top) / rect.height) * canvas.height };
}
function worldPoint(p) {
  const vt = viewTransform();
  return { x: (p.x - vt.ox) / vt.s, y: (p.y - vt.oy) / vt.s };
}
function hitTest(world) {
  const ids = allObjectIds().slice().reverse();
  for (const id of ids) {
    if (id === CAT_ID && !catVisible) continue;
    const bbox = objectPlacement(id);
    const uri = id === CAT_ID ? currentCatFrameUri() : scene.objects.find((o) => o.object_id === id).asset_uri;
    const e = getEdit(id);
    const cx = (bbox[0] + bbox[2]) / 2;
    const cy = (bbox[1] + bbox[3]) / 2;
    const rad = (-e.rot * Math.PI) / 180;
    const dx = world.x - (cx + e.dx);
    const dy = world.y - (cy + e.dy);
    const lx = (dx * Math.cos(rad) - dy * Math.sin(rad)) / e.scale + cx;
    const ly = (dx * Math.sin(rad) + dy * Math.cos(rad)) / e.scale + cy;
    const mask = ensureMask(uri);
    if (!mask) continue;
    const ix = Math.floor(lx - bbox[0]);
    const iy = Math.floor(ly - bbox[1]);
    if (ix < 0 || iy < 0 || ix >= mask.width || iy >= mask.height) continue;
    if (mask.data[(iy * mask.width + ix) * 4 + 3] > 40) return id;
  }
  return null;
}

function bindPointer() {
  canvas.addEventListener("pointerdown", (ev) => {
    const p = canvasPoint(ev);
    lastMouse = p;
    if (spaceDown) { dragging = { type: "pan" }; return; }
    const id = hitTest(worldPoint(p));
    if (id) {
      selectObject(id);
      dragging = { type: "object", id };
    } else {
      dragging = { type: "pan" };
    }
    canvas.setPointerCapture(ev.pointerId);
  });
  canvas.addEventListener("pointermove", (ev) => {
    const p = canvasPoint(ev);
    if (!dragging) return;
    const d = { x: p.x - lastMouse.x, y: p.y - lastMouse.y };
    if (dragging.type === "pan") { pan.x += d.x; pan.y += d.y; }
    else {
      const e = getEdit(dragging.id);
      const vt = viewTransform();
      e.dx += d.x / vt.s;
      e.dy += d.y / vt.s;
      $("pxn").value = String(e.dx.toFixed(1));
      $("pyn").value = String(e.dy.toFixed(1));
    }
    lastMouse = p;
  });
  canvas.addEventListener("pointerup", () => {
    if (dragging && dragging.type === "object") logHistory(`drag ${dragging.id}`);
    dragging = null;
  });
  canvas.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    zoom = Math.max(0.4, Math.min(2.5, zoom * (ev.deltaY > 0 ? 0.92 : 1.08)));
  }, { passive: false });
  window.addEventListener("keydown", (ev) => {
    if (ev.code === "Space") { spaceDown = true; ev.preventDefault(); }
    if (!selected || ["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
    const e = getEdit(selected);
    if (ev.key === "ArrowLeft") e.dx -= 2;
    else if (ev.key === "ArrowRight") e.dx += 2;
    else if (ev.key === "ArrowUp") e.dy -= 2;
    else if (ev.key === "ArrowDown") e.dy += 2;
    else if (ev.key.toLowerCase() === "q") e.rot -= 2;
    else if (ev.key.toLowerCase() === "e") e.rot += 2;
    else if (ev.key === "+" || ev.key === "=") e.scale = Math.min(5, e.scale * 1.05);
    else if (ev.key === "-") e.scale = Math.max(0.1, e.scale / 1.05);
    else return;
    $("pxn").value = String(e.dx.toFixed(1));
    $("pyn").value = String(e.dy.toFixed(1));
    $("ryn").value = String(e.rot.toFixed(1));
    $("scn").value = String(e.scale.toFixed(2));
    logHistory(`keyboard edit ${selected}`);
  });
  window.addEventListener("keyup", (ev) => { if (ev.code === "Space") spaceDown = false; });
}

async function init() {
  try {
    const res = await fetch("scene.json");
    if (!res.ok) throw new Error(`scene.json HTTP ${res.status}`);
    scene = await res.json();
    const uris = scene.objects.map((o) => o.asset_uri)
      .concat(Object.values(scene.dynamic.cat.states).flatMap((s) => s.frames.map((f) => f.uri)))
      .concat([scene.dynamic.cat.hand.asset_uri, scene.dynamic.cat.shadow.asset_uri]);
    await Promise.all(uris.map((uri) => new Promise((resolve) => {
      const img = loadImage(uri);
      if (img.complete) resolve();
      else { img.onload = resolve; img.onerror = resolve; }
    })));
    const list = $("objList");
    for (const obj of scene.objects) {
      const btn = document.createElement("button");
      btn.className = "obj";
      btn.dataset.id = obj.object_id;
      btn.innerHTML = `${obj.object_id}<span class="id">${obj.label}</span>`;
      btn.addEventListener("click", () => selectObject(obj.object_id));
      list.appendChild(btn);
    }
    const catBtn = document.createElement("button");
    catBtn.className = "obj";
    catBtn.dataset.id = CAT_ID;
    catBtn.innerHTML = `cat<span class="id">dynamic rig · idle/walk/pet/roll</span>`;
    catBtn.addEventListener("click", () => selectObject(CAT_ID));
    list.appendChild(catBtn);
    bindInputs();
    bindPointer();
    selectObject(scene.objects[0].object_id);
    setStatus(`G-001 M4-A · ${scene.objects.length} objects ready · ${allObjectIds().length} selectable · state=idle · view=source · real textures by default`);
    requestAnimationFrame(render);
  } catch (err) {
    setStatus("G-001 M4-A · init failed: " + err.message);
  }
}
init();
