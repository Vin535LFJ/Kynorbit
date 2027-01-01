#!/usr/bin/env node
// Portal V3 browser verification: pages, layout, diagrams, motion controls, reduced-motion,
// no-script fallback, keyboard, filters, links and screenshots.
import assert from "node:assert/strict";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("../viewer/node_modules/playwright-core");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "docs");
const localEvidenceRoot = process.env.RUNNER_TEMP || path.join(process.cwd(), ".scratch");
const screenshotDir = process.env.PORTAL_EVIDENCE_DIR || path.join(localEvidenceRoot, "kynorbit-portal-preview");
const mime = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
};

function serve() {
  const server = http.createServer((req, res) => {
    let relative;
    try {
      relative = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
    } catch {
      res.writeHead(400).end("Bad request");
      return;
    }
    if (relative === "/favicon.ico") {
      res.writeHead(204).end();
      return;
    }
    if (relative === "/") relative = "/index.html";
    const target = path.resolve(root, "." + relative);
    if (!target.startsWith(root + path.sep) && target !== path.join(root, "index.html")) {
      res.writeHead(403).end("Forbidden");
      return;
    }
    fs.stat(target, (statError, stat) => {
      const file = statError ? target : stat.isDirectory() ? path.join(target, "index.html") : target;
      fs.readFile(file, (error, bytes) => {
        if (error) {
          res.writeHead(404).end("Not found");
          return;
        }
        res.writeHead(200, { "content-type": mime[path.extname(file)] || "application/octet-stream" });
        res.end(bytes);
      });
    });
  });
  return server;
}

function parseRgb(color) {
  const match = String(color).match(/rgba?\(([^)]+)\)/);
  if (!match) return null;
  const parts = match[1].split(",").map((value) => parseFloat(value.trim()));
  return parts.slice(0, 3);
}

const routes = [
  ["index.html", "项目介绍", "home"],
  ["strategy.html", "目标与战略", "strategy"],
  ["roadmap.html", "总体路线", "roadmap"],
  ["architecture.html", "技术架构", "architecture"],
  ["experiments.html", "实验地图", "experiments"],
  ["projects.html", "项目状态", "projects"],
  ["delivery.html", "当前交付", "delivery"],
  ["glossary.html", "术语与 FAQ", "glossary"],
];

async function progressText(page, selector = ".sp-progress") {
  return (await page.locator(selector).first().innerText()).trim();
}

async function waitDiagram(page, kind) {
  await page.waitForFunction((k) => {
    const d = document.querySelector('.sp-diagram[data-sp-diagram="' + k + '"]');
    return Boolean(d && d.dataset.total && Number(d.dataset.step) >= Number(d.dataset.total) && d.dataset.state !== "playing" && d.dataset.state !== "stepping");
  }, kind, { timeout: 25000 });
}

async function main() {
  const executablePath = process.env.CHROME_PATH;
  const server = serve();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = server.address().port;
  const base = "http://127.0.0.1:" + port + "/";
  const browser = await chromium.launch({
    headless: true,
    executablePath,
    args: process.platform === "linux" ? ["--no-sandbox", "--disable-dev-shm-usage"] : [],
  });
  const errors = [];
  const layoutChecks = [];
  const screenshots = [];
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
    const page = await context.newPage();
    page.on("pageerror", (error) => errors.push(String(error)));
    page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });

    fs.mkdirSync(screenshotDir, { recursive: true });
    const internalLinks = new Set();

    async function shot(name, fullPage = true) {
      const file = path.join(screenshotDir, name);
      await page.screenshot({ path: file, fullPage });
      screenshots.push(name);
    }

    async function checkLayout(route, viewport) {
      const info = await page.evaluate(() => {
        const rootStyle = getComputedStyle(document.documentElement);
        const bodyStyle = getComputedStyle(document.body);
        const main = document.querySelector("#main");
        const firstHeading = main?.querySelector("h1, h2");
        const badges = [...document.querySelectorAll(".badge")];
        const parseC = (s) => { const m = String(s).match(/rgba?\(([^)]+)\)/); return m ? m[1].split(",").map(Number).slice(0, 3) : [0, 0, 0]; };
        const relLum = (c) => c.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
        const bgRgb = parseC(bodyStyle.backgroundColor);
        const fgRgb = parseC(bodyStyle.color);
        const l1 = relLum(fgRgb), l2 = relLum(bgRgb);
        const cr = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
        const hl1 = firstHeading ? relLum(parseC(getComputedStyle(firstHeading).color)) : 0;
        const headingContrast = firstHeading ? (Math.max(hl1, l2) + 0.05) / (Math.min(hl1, l2) + 0.05) : 21;
        return {
          contrastRatio: cr,
          headingContrast,
          bodyBg: bodyStyle.backgroundColor,
          textColorVar: rootStyle.getPropertyValue("--text").trim(),
          bgColorVar: rootStyle.getPropertyValue("--bg").trim(),
          bodyColor: bodyStyle.color,
          headingColor: firstHeading ? getComputedStyle(firstHeading).color : null,
          mainTextLength: main ? main.innerText.trim().length : 0,
          docWidth: document.documentElement.scrollWidth,
          winWidth: window.innerWidth,
          badgeCount: badges.length,
          badgeCodeCount: badges.filter((badge) => badge.querySelector(".badge-code")).length,
          hasNav: Boolean(document.querySelector("#site-nav")),
          hasFooter: Boolean(document.querySelector("footer.site-footer")),
          footerText: document.querySelector("footer.site-footer")?.innerText || "",
          internalHrefs: [...document.querySelectorAll('a[href$=".html"]')].map((link) => link.getAttribute("href")),
        };
      });
      assert.ok(info.textColorVar && info.bgColorVar, `${route} (${viewport}): CSS variables are not defined`);
      const rgb = parseRgb(info.bodyColor);
      assert.ok(rgb, `${route} (${viewport}): body color not computed: ${info.bodyColor}`);
      assert.ok(info.contrastRatio >= 4.5, `${route} (${viewport}): body text contrast ratio ${info.contrastRatio.toFixed(2)} below WCAG AA 4.5 (fg=${info.bodyColor}, bg=${info.bodyBg})`);
      if (info.headingColor) assert.ok(info.headingContrast >= 4.5, `${route} (${viewport}): heading contrast below 4.5 (${info.headingColor} on ${info.bodyBg})`);
      assert.ok(info.mainTextLength > 200, `${route} (${viewport}): rendered main content too short (${info.mainTextLength})`);
      assert.ok(info.docWidth <= info.winWidth + 1, `${route} (${viewport}): horizontal overflow ${info.docWidth} > ${info.winWidth}`);
      assert.ok(info.hasNav && info.hasFooter, `${route} (${viewport}): navigation or footer missing`);
      assert.ok(/构建提交|部署提交|构建信息在部署时注入/.test(info.footerText), `${route} (${viewport}): footer build identity missing`);
      info.internalHrefs.forEach((href) => internalLinks.add(href));
      layoutChecks.push({ route, viewport, docWidth: info.docWidth, winWidth: info.winWidth, badgeCount: info.badgeCount, badgeCodeCount: info.badgeCodeCount });
      return info;
    }

    // Desktop pass: all routes, layout assertions and screenshots.
    for (const [route] of routes) {
      const response = await page.goto(base + route, { waitUntil: "networkidle" });
      assert.equal(response.status(), 200, route + " did not load");
      await page.waitForSelector("#main");
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 80);
      const info = await checkLayout(route, "desktop");
      assert.equal(await page.locator(".page-guide").count(), 1, `${route}: V4 page guide missing`);
      const guideFacts = await page.locator(".page-guide").evaluate((el) => ({
        purpose: el.querySelector(".page-guide-purpose")?.textContent.trim().length || 0,
        decision: el.querySelector(".page-guide-decision")?.textContent.trim().length || 0,
        links: [...el.querySelectorAll("a[href^='#']")].map((a) => a.getAttribute("href")),
        missing: [...el.querySelectorAll("a[href^='#']")].filter((a) => !document.querySelector(a.getAttribute("href"))).map((a) => a.getAttribute("href")),
      }));
      assert.ok(guideFacts.purpose > 25 && guideFacts.decision > 25, `${route}: page guide must state purpose and reading decision`);
      assert.ok(guideFacts.links.length >= 3, `${route}: page guide needs at least three direct anchors`);
      assert.deepEqual(guideFacts.missing, [], `${route}: page guide contains dead anchors`);
      if (["index.html", "roadmap.html", "experiments.html", "projects.html", "delivery.html"].includes(route)) {
        assert.ok(info.badgeCount > 0, `${route}: expected status badges`);
        assert.ok(info.badgeCodeCount > 0, `${route}: status badges must show machine status codes`);
      }
      await shot(route.replace(".html", "-desktop.png"));
    }

    // ---------- V4 shared wayfinding, global search and architecture evidence controls ----------
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await page.locator("#global-search-trigger").count(), 1, "global search trigger missing");
    await page.locator("#global-search-trigger").click();
    assert.equal(await page.locator("#command-palette").isVisible(), true, "command palette must open");
    assert.equal(await page.locator("#cmd-input").evaluate((el) => el === document.activeElement), true, "command palette input must receive focus");
    await page.locator("#cmd-input").fill("COLMAP");
    await page.waitForFunction(() => document.querySelectorAll("#cmd-results .cmd-result").length >= 2);
    const paletteResults = await page.locator("#cmd-results .cmd-result").allInnerTexts();
    assert.ok(paletteResults.some((text) => text.includes("架构模块") && text.includes("COLMAP")), "global search must index architecture modules");
    assert.ok(paletteResults.some((text) => text.includes("实验") && text.includes("R-001")), "global search must index experiments");
    await page.keyboard.press("ArrowDown");
    assert.ok((await page.locator("#cmd-input").getAttribute("aria-activedescendant"))?.startsWith("cmd-option-"), "arrow keys must move active search result");
    await page.keyboard.press("Escape");
    assert.equal(await page.locator("#command-palette").isHidden(), true, "Escape must close command palette");
    assert.equal(await page.evaluate(() => document.activeElement?.id), "global-search-trigger", "closing search must restore focus to its trigger");

    // Same-page module result: close, jump to evidence row and focus topology detail.
    await page.keyboard.press("Control+k");
    await page.locator("#cmd-input").fill("Viewer");
    await page.locator('#cmd-results .cmd-result').filter({ hasText: "架构模块" }).filter({ hasText: "viewer" }).first().click();
    await page.waitForFunction(() => document.querySelector('.sp-diagram[data-sp-diagram="architecture"]')?.dataset.selected === "viewer");
    assert.ok((await page.locator('.sp-diagram[data-sp-diagram="architecture"] .sp-detail').innerText()).includes("Viewer"), "module search result must focus the real topology detail");

    const totalTraceRows = await page.locator("#module-trace tbody tr[data-module-id]").count();
    assert.equal(totalTraceRows, 25, "architecture evidence table must expose 25 module rows");
    await page.locator("#module-trace-search").fill("Viewer Runtime");
    await page.waitForFunction(() => [...document.querySelectorAll("#module-trace tbody tr[data-module-id]")].some((row) => !row.hidden));
    const filteredTraceRows = await page.locator("#module-trace tbody tr[data-module-id]:visible").count();
    assert.ok(filteredTraceRows >= 1 && filteredTraceRows < totalTraceRows, "architecture evidence search must narrow the table");
    await page.locator("#module-trace-layer").selectOption("L5");
    assert.equal(await page.locator("#module-trace tbody tr[data-module-id]:visible").count(), 1, "architecture evidence filters must compose");
    await page.locator("#module-trace-reset").click();
    assert.equal(await page.locator("#module-trace tbody tr[data-module-id]:visible").count(), 25, "architecture evidence reset must restore all rows");
    assert.match(await page.locator("#module-trace-count").innerText(), /25\s*\/\s*25/, "architecture evidence count must return to 25 / 25 after reset");
    await page.locator('[data-arch-select="viewer"]').click();
    await page.waitForFunction(() => document.querySelector('.sp-diagram[data-sp-diagram="architecture"]')?.dataset.selected === "viewer");
    assert.ok((await page.locator('.sp-diagram[data-sp-diagram="architecture"] .sp-detail').innerText()).includes("Viewer"), "evidence row action must focus the topology module");

    // Cross-page navigation from the command palette.
    await page.keyboard.press("Control+k");
    await page.locator("#cmd-input").fill("Runtime Scene");
    await page.locator('#cmd-results .cmd-result').filter({ hasText: "术语" }).filter({ hasText: "Runtime Scene" }).first().click();
    await page.waitForURL(/glossary\.html#term-runtime-scene$/);
    await page.waitForSelector("#term-runtime-scene");
    assert.ok((await page.locator("#term-runtime-scene").innerText()).includes("Runtime Scene"), "global search must deep-link to glossary terms");
    await page.keyboard.press("Control+k");
    await page.locator("#cmd-input").fill("G05");
    await page.waitForFunction(() => document.querySelectorAll("#cmd-results .cmd-result").length >= 1);
    assert.ok((await page.locator("#cmd-results .cmd-result").allInnerTexts()).some((text) => text.includes("目标") && text.includes("G05")), "global search must index G01-G12 goals");
    await page.locator("#cmd-input").fill("G03-02");
    await page.waitForFunction(() => document.querySelectorAll("#cmd-results .cmd-result").length >= 1);
    assert.ok((await page.locator("#cmd-results .cmd-result").allInnerTexts()).some((text) => text.includes("目标任务") && text.includes("G03-02")), "global search must index first-phase goal tasks");
    await page.locator("#cmd-input").fill("G05");
    await page.locator('#cmd-results .cmd-result').filter({ hasText: "目标" }).filter({ hasText: "G05" }).first().click();
    await page.waitForURL(/strategy\.html#goal-G05$/);
    await page.waitForFunction(() => {
      const el = document.getElementById("goal-G05");
      if (!el?.open) return false;
      const rect = el.getBoundingClientRect();
      return rect.top >= 0 && rect.top < window.innerHeight * 0.85;
    });

    async function assertParticleMotion(scope, playing) {
      const readPos = async () => page.locator(`${scope} .sp-particle`).first().evaluate((el) => `${el.getAttribute("cx")},${el.getAttribute("cy")}`);
      const p1 = await readPos();
      await page.waitForTimeout(650);
      const p2 = await readPos();
      if (playing) assert.notEqual(p2, p1, "data flow particle must move along connector while playing");
      else assert.equal(p2, p1, "data flow particle must stop when paused");
    }

    // ---------- Home (V3.2 product narrative) ----------
    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="loop"]');
    assert.equal(await page.locator('body[data-sheet="spatial"]').count(), 1, "home must use spatial sheet");
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-engine"), "gsap", "home loop must use GSAP engine");
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"] .sp-node').count(), 7, "loop must have 7 stations");
    assert.equal(await page.locator(".capability-card").count(), 0, "home must not render old capability card grid");
    assert.equal(await page.locator(".stage-card").count(), 0, "home must not render old stage cards");
    assert.equal(await page.locator(".sp-cap-item").count(), 4, "home must map Create/Reconstruct/Organize/Experience to real status");
    const homeText = await page.locator("#main").innerText();
    for (const needle of ["它解决什么问题", "愿景、当前交付与下一目标", "C-001", "REJECTED", "VS2-04", "PARTIAL", "Stage 2 Gate", "PASSED", "PR #41", "仅 fused point cloud"]) {
      assert.ok(homeText.includes(needle), `home missing narrative fact: ${needle}`);
    }
    assert.ok(!homeText.includes("Stage 2 Gate 仍为 NOT_PASSED") && !homeText.includes("Gate NOT_PASSED"), "home must not present Stage 2 Gate as NOT_PASSED");
    assert.ok(!homeText.includes("PR #41 尚未合并") && !homeText.includes("等待负责人复验且尚未合并"), "home must not retain stale pre-merge PR #41 status wording");
    assert.equal(await page.locator(".sp-exp-chip").count(), 7, "home must show all seven experiment statuses as compact links");
    const tbText = await page.locator(".sp-titleblock").innerText();
    for (const needle of ["PASSED", "VS2-04", "ACCEPTED", "PARTIAL"]) assert.ok(tbText.includes(needle), `home titleblock missing ${needle}`);
    assert.ok(!tbText.includes("NOT_PASSED"), "home titleblock must not show NOT_PASSED after Stage 2 Gate passes");

    // Loop GSAP timeline controls: reset -> step -> step -> play/pause/replay + particles
    const loop = page.locator('.sp-diagram[data-sp-diagram="loop"]');
    await loop.locator('[data-action="reset"]').click();
    assert.equal(await loop.getAttribute("data-step"), "0");
    await loop.locator('[data-action="step"]').click();
    assert.equal(await loop.getAttribute("data-step"), "1", "loop single-step must advance to 1");
    await page.waitForTimeout(380);
    await loop.locator('[data-action="step"]').click();
    assert.equal(await loop.getAttribute("data-step"), "2", "loop consecutive single-step must reach 2");
    await loop.locator('[data-action="play"]').click();
    assert.equal(await loop.getAttribute("data-state"), "playing");
    await assertParticleMotion('.sp-diagram[data-sp-diagram="loop"]', true);
    await loop.locator('[data-action="pause"]').click();
    assert.equal(await loop.getAttribute("data-state"), "paused");
    await assertParticleMotion('.sp-diagram[data-sp-diagram="loop"]', false);

    await loop.locator('.sp-node[data-id="execute"]').click();
    const loopDetail = await loop.locator(".sp-detail").innerText();
    assert.ok(loopDetail.includes("专业工具执行") && loopDetail.includes("PARTIAL") && loopDetail.includes("输入") && loopDetail.includes("输出") && loopDetail.includes("证据"), "loop node detail incomplete");
    await loop.locator('.sp-node[data-id="organize"]').focus();
    await page.keyboard.press("Enter");
    assert.ok((await loop.locator(".sp-detail").innerText()).includes("场景组织"), "keyboard Enter must open loop node detail");

    await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i && i.complete && i.naturalWidth > 0; });
    await page.locator('[data-specimen-view="pc"]').click();
    await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i.src.includes("pc-front.png") && i.complete && i.naturalWidth > 0; });
    assert.ok(homeText.includes("STATIC CAPTURE") && homeText.includes("静态采集 · 非实时三维交互"), "home specimen must be labelled static capture, never LIVE");
    assert.ok(!homeText.includes("LIVE SCENE"), "home must not claim static images are LIVE SCENE");
    assert.equal(await page.locator(".sp-sc-step").count(), 5, "home must show 5-step input->reconstruction->package->viewer->review chain");
    await page.locator(".sp-local-viewer summary").click();
    assert.ok((await page.locator(".sp-local-viewer").innerText()).includes("server/serve.mjs"), "home must document local real Viewer serve command");
    await page.locator('[data-specimen-view="glb"]').click();
    await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i.src.includes("glb-front.png") && i.complete && i.naturalWidth > 0; });
    const camTextPcGlb = await page.locator("[data-specimen-meta]").innerText();
    assert.ok(camTextPcGlb.includes("机位"), "specimen meta must show camera position/target");
    for (const img of await page.locator(".sp-notes-grid .sp-media-frame img").all()) {
      await img.scrollIntoViewIfNeeded();
      await img.evaluate((el) => el.decode());
      assert.ok(await img.evaluate((el) => el.naturalWidth > 0), "home evidence chain image failed to load");
    }

    // ---------- Architecture: blueprint-aligned Layered Topology Map + evidence grades ----------
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await page.locator('body[data-sheet="spatial"]').count(), 1);
    assert.equal(await page.locator('.dg[data-diagram="architecture"]').count(), 0, "architecture must not use old horizontal band list");
    const archDiag = page.locator('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await archDiag.locator('.sp-slab, .sp-slabs').count(), 0, "isometric slabs must be fully removed from architecture");
    assert.equal(await archDiag.locator('.sp-band').count(), 7, "architecture must render six layer bands plus one cross-layer feedback band");
    assert.equal(await archDiag.locator('.sp-band[data-layer="FB"]').count(), 1, "architecture must expose the non-numbered FB feedback band");
    assert.equal(await archDiag.locator('.sp-layer-tag').count(), 7, "architecture must render six layer tags plus FB tag");
    assert.equal(await archDiag.locator('.sp-node').count(), 25, "architecture must show all 25 modules");
    assert.equal(await archDiag.locator('.sp-dep-edge').count(), 34, "architecture must draw all 34 evidence-backed dependencies");
    assert.equal(await archDiag.locator('.sp-dep-edge.dep-code').count(), 8, "architecture must draw 8 code-verified dependencies");
    assert.equal(await archDiag.locator('.sp-dep-edge.dep-schema').count(), 3, "architecture must draw 3 schema dependencies");
    assert.equal(await archDiag.locator('.sp-dep-edge.dep-contract').count(), 18, "architecture must draw 18 documented contract dependencies");
    assert.equal(await archDiag.locator('.sp-dep-edge.dep-planned').count(), 5, "architecture must draw 5 planned (unimplemented) dependencies distinctly");
    assert.equal(await archDiag.locator('.sp-arch-main-edges .sp-flow-seg').count(), 8, "architecture must draw 6 main flow edges + feedback + constraint");
    // Blueprint alignment: L0..L5 assignments and maturity classes
    const layerOf = async (id) => archDiag.locator(`.sp-node[data-id="${id}"]`).getAttribute("data-layer");
    assert.equal(await layerOf("brief"), "L0");
    assert.equal(await layerOf("runner"), "L1");
    assert.equal(await layerOf("colmap"), "L2");
    assert.equal(await layerOf("scene_package"), "L3");
    assert.equal(await layerOf("pointcloud_glb"), "L4");
    assert.equal(await layerOf("viewer"), "L5");
    assert.equal(await layerOf("editing"), "L5");
    assert.equal(await layerOf("quality_reports"), "FB");
    assert.equal(await layerOf("human_acceptance"), "FB");
    assert.equal(await archDiag.locator('.sp-node[data-maturity="planned"]').count(), 4, "four planned/deferred modules must be visually distinct");
    assert.equal(await archDiag.locator('.sp-node[data-maturity="blocked"]').count(), 3, "three blocked/rejected modules must be visually distinct");
    assert.equal(await archDiag.locator('.sp-node[data-maturity="waiting"]').count(), 0, "no module remains waiting-user after VS2-04 is completed");
    assert.equal(await archDiag.locator('.sp-node[data-maturity="active"]').count(), 14);
    assert.equal(await archDiag.locator('.sp-node[data-maturity="research"]').count(), 4, "human_acceptance moves to active/DONE while quality modules remain research/PARTIAL");
    const lineStyles = await page.evaluate(() => {
      const main = document.querySelector('.sp-arch-main-edges .sp-flow-seg[data-kind="main"]');
      const fb = document.querySelector('.sp-edge-feedback');
      const nodeBox = document.querySelector('.sp-node-box');
      return { mainDash: getComputedStyle(main).strokeDasharray, fbDash: getComputedStyle(fb).strokeDasharray, nodeStrokeW: parseFloat(getComputedStyle(nodeBox).strokeWidth) || 1.2, mainStrokeW: parseFloat(getComputedStyle(main).strokeWidth) || 1.6 };
    });
    assert.ok(lineStyles.mainDash !== lineStyles.fbDash && lineStyles.fbDash.includes(","), "feedback path must use distinct dashed line style");
    assert.ok(lineStyles.mainStrokeW <= lineStyles.nodeStrokeW + 0.6, "cross-layer connectors must not dominate module nodes");
    const archStatuses = (await archDiag.locator('.sp-node-status').allTextContents()).map((t) => t.trim());
    for (const expected of ["DONE", "PARTIAL", "REJECTED", "PLANNED", "DEFERRED", "BLOCKED_LICENSE", "BASELINE_ONLY"]) {
      assert.ok(archStatuses.includes(expected), `architecture diagram must show real module status ${expected}`);
    }
    // Traceability table
    assert.equal(await page.locator("#module-trace tbody tr").count(), 25, "architecture must list all 25 modules in the traceability table");
    const traceText = await page.locator("#module-trace").innerText();
    for (const needle of ["kynorbit_runner.py", "scene_package.py", "ARCHITECTURE-BLUEPRINT-v0.2.md", "仓库中暂无实现代码", "VGGT"]) {
      assert.ok(traceText.includes(needle), `traceability table missing: ${needle}`);
    }

    await archDiag.locator('[data-action="reset"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 0 \/ 8/);
    await archDiag.locator('[data-action="step"]').click();
    assert.equal(await archDiag.getAttribute("data-step"), "1", "architecture step did not advance");
    assert.ok((await archDiag.locator(".sp-band.is-lit").count()) >= 1, "architecture step did not light layer band");
    await archDiag.locator('[data-action="play"]').click();
    await page.waitForFunction(() => Number(document.querySelector('.sp-diagram[data-sp-diagram="architecture"]').dataset.step) >= 2, null, { timeout: 12000 });
    await assertParticleMotion('.sp-diagram[data-sp-diagram="architecture"]', true);
    await shot("architecture-playing-desktop.png");
    await archDiag.locator('[data-action="pause"]').click();
    const archPaused = await progressText(page, ".sp-progress");
    await page.waitForTimeout(900);
    assert.equal(await progressText(page, ".sp-progress"), archPaused, "architecture pause did not stop playback");
    await archDiag.locator('[data-action="replay"]').click();
    assert.equal(await archDiag.getAttribute("data-state"), "playing", "architecture replay must start GSAP playback");
    await archDiag.locator('[data-action="pause"]').click();

    // Toggle dependency lines and planned-only dependencies
    await archDiag.locator('[data-action="toggle-deps"]').click();
    assert.equal(await archDiag.locator('.sp-deps.is-hidden').count(), 1, "toggle-deps must hide dependency curves");
    assert.equal(await archDiag.locator('.sp-arch-main-edges.is-hidden').count(), 1, "toggle-deps must hide flow edges");
    await archDiag.locator('[data-action="toggle-deps"]').click();
    assert.equal(await archDiag.locator('.sp-deps.is-hidden').count(), 0, "toggle-deps must restore dependency curves");
    await archDiag.locator('[data-action="toggle-planned-deps"]').click();
    assert.equal(await archDiag.locator('.sp-dep-edge.dep-planned.is-planned-hidden').count(), 5, "planned-deps toggle must hide planned dependency curves");
    await archDiag.locator('[data-action="toggle-planned-deps"]').click();

    await archDiag.locator('.sp-node[data-id="colmap"]').click();
    const archDetail = await archDiag.locator(".sp-detail").innerText();
    assert.ok(archDetail.includes("COLMAP") && archDetail.includes("PARTIAL"), "module detail must show COLMAP and PARTIAL");
    assert.ok(archDetail.includes("输入") && archDetail.includes("输出") && archDetail.includes("上游依赖") && archDetail.includes("实现代码") && archDetail.includes("契约 / 验收与报告证据"), "module detail missing fields");
    assert.ok(archDetail.includes("文档约定"), "COLMAP dependency must be shown as documented contract (not code-verified)");
    assert.ok((await archDiag.locator(".sp-dep-edge.is-emphasis").count()) >= 2, "selecting module must highlight dependency edges");
    // Local relation view
    await archDiag.locator('[data-action="isolate-related"]').click();
    assert.equal(await archDiag.getAttribute("data-local"), "true", "local relation view must activate");
    assert.equal(await archDiag.locator(".sp-node:not(.is-local-hidden)").count(), 5, "COLMAP local view must keep COLMAP + preflight + gaussian + pointcloud_glb + quality_reports");
    assert.equal(await archDiag.locator(".sp-dep-edge:not(.is-local-hidden)").count(), 4, "COLMAP local view must keep only its 4 direct edges");
    await archDiag.locator('[data-action="isolate-related"]').click();
    assert.equal(await archDiag.locator(".sp-node:not(.is-local-hidden)").count(), 25, "closing local view must restore full architecture");
    await archDiag.locator('.sp-dep-btn[data-select-node="preflight"]').first().click();
    assert.equal(await archDiag.getAttribute("data-selected"), "preflight", "dependency chip must jump to dependency module");
    await shot("architecture-selected-desktop.png");

    // Layer focus: highlight layer, dim others (does not delete context)
    await archDiag.locator('.sp-layer-tag[data-layer-id="L2"]').click();
    await page.waitForTimeout(400);
    assert.equal(await archDiag.getAttribute("data-focus-layer"), "L2");
    assert.equal(await archDiag.locator(".sp-band.is-focus-layer").count(), 1, "focused layer must be highlighted");
    assert.equal(await archDiag.locator(".sp-band.is-layer-dim").count(), 6, "other six bands must be dimmed, not removed");
    assert.equal(await archDiag.locator(".sp-node").count(), 25, "layer focus must keep all 25 modules in context");
    const focusOpacities = await page.evaluate(() => {
      const f = document.querySelector('.sp-band.is-focus-layer');
      const d = document.querySelector('.sp-band.is-layer-dim');
      const n = document.querySelector('.sp-node[data-layer="L2"]');
      return { focusBand: f ? parseFloat(getComputedStyle(f).opacity) : 0, dimBand: d ? parseFloat(getComputedStyle(d).opacity) : 1, focusNode: n ? parseFloat(getComputedStyle(n).opacity) : 0 };
    });
    assert.ok(focusOpacities.focusBand > 0.9 && focusOpacities.focusNode > 0.9, `focused layer and its nodes must stay fully visible (${JSON.stringify(focusOpacities)})`);
    assert.ok(focusOpacities.dimBand < 0.4, `non-focused layers must be visibly dimmed (${JSON.stringify(focusOpacities)})`);
    const layerDetail = await archDiag.locator(".sp-detail").innerText();
    assert.ok(layerDetail.includes("已突出本层") && layerDetail.includes("本层模块") && layerDetail.includes("Pipelines / Adapters") && layerDetail.includes("COLMAP"), "layer focus must explain the focused layer in the detail panel");
    await shot("architecture-focus-desktop.png");
    await archDiag.locator('[data-action="reset"]').click();
    await page.waitForTimeout(300);
    assert.equal(await archDiag.locator(".sp-band.is-layer-dim").count(), 0, "reset must restore all layers");
    assert.equal(await archDiag.getAttribute("data-focus-layer"), "");
    assert.ok((await archDiag.locator(".sp-detail").innerText()).includes("25 个模块"), "reset must restore the architecture overview in the detail panel");

    await archDiag.locator('.sp-node[data-id="viewer"]').focus();
    await page.keyboard.press("Enter");
    assert.equal(await archDiag.getAttribute("data-selected"), "viewer", "keyboard Enter must select the module node");
    const viewerDetail = await archDiag.locator(".sp-detail").innerText();
    assert.ok(viewerDetail.includes("代码实证") && viewerDetail.includes("PLY/GLB") && viewerDetail.includes("viewer/src/main.ts") && viewerDetail.includes("viewer/src/runtime-scene-adapter.ts"), "Viewer detail must show code-verified dependencies and implementation files");
    await archDiag.locator('[data-action="reset"]').click();
    await archDiag.locator('[data-action="play"]').click();
    await page.waitForFunction(() => Number(document.querySelector('.sp-diagram[data-sp-diagram="architecture"]').dataset.step) >= 2, null, { timeout: 12000 });
    await archDiag.locator('[data-action="pause"]').click();
    const finalEdgeOffset = await archDiag.locator('.sp-flow-seg[data-kind="main"].is-lit').first().evaluate((el) => parseFloat(getComputedStyle(el).strokeDashoffset || "0"));
    assert.ok(Math.abs(finalEdgeOffset) < 0.05, "drawn connector stroke-dashoffset must reach 0");

    // ---------- V3.3 WP-01: lane routing geometry, search/filters, relation evidence ----------
    assert.equal(await archDiag.locator(".sp-svg-architecture").getAttribute("data-lane-routing"), "right-corridor", "architecture must declare right-corridor lane routing");
    assert.equal(await archDiag.locator('.sp-dep-edge[data-lane="right-corridor"]').count(), 23, "23 cross-band dependencies must use lane routing");
    assert.equal(await archDiag.locator(".sp-dep-hit").count(), 34, "all 34 dependencies must have clickable hit paths");
    assert.equal(await archDiag.locator(".sp-dep-edge").count(), 34, "all 34 dependencies must remain in DOM");
    const defaultWeights = await page.evaluate(() => {
      const op = (s) => parseFloat(getComputedStyle(document.querySelector(s)).opacity);
      return { code: op(".sp-deps .sp-dep-edge.dep-code"), schema: op(".sp-deps .sp-dep-edge.dep-schema"), contract: op(".sp-deps .sp-dep-edge.dep-contract"), planned: op(".sp-deps .sp-dep-edge.dep-planned") };
    });
    assert.ok(defaultWeights.code > 0.3 && defaultWeights.schema > 0.3 && defaultWeights.code > defaultWeights.contract * 2 && defaultWeights.schema > defaultWeights.planned * 2,
      `default must emphasize code/schema over contract/planned (${JSON.stringify(defaultWeights)})`);

    const nodeViolations = await page.evaluate(() => {
      const svg = document.querySelector(".sp-svg-architecture");
      const boxes = [...svg.querySelectorAll(".sp-node")].map((n) => {
        const m = n.getAttribute("transform").match(/translate\(([^,]+),([^\)]+)\)/);
        const r = n.querySelector(".sp-node-box");
        return { id: n.dataset.id, x: parseFloat(m[1]), y: parseFloat(m[2]), w: parseFloat(r.getAttribute("width")), h: parseFloat(r.getAttribute("height")) };
      });
      const bad = [];
      svg.querySelectorAll(".sp-dep-edge").forEach((edge) => {
        const len = edge.getTotalLength();
        for (let i = 0; i <= 100; i++) {
          const pt = edge.getPointAtLength((len * i) / 100);
          const hit = boxes.find((b) => b.id !== edge.dataset.from && b.id !== edge.dataset.to && pt.x > b.x + 2 && pt.x < b.x + b.w - 2 && pt.y > b.y + 2 && pt.y < b.y + b.h - 2);
          if (hit) { bad.push(`${edge.dataset.from}->${edge.dataset.to} crosses ${hit.id}`); break; }
        }
      });
      return bad;
    });
    assert.deepEqual(nodeViolations, [], "no dependency path may cross non-endpoint module boxes (lane routing)");

    await archDiag.locator('[data-action="reset"]').click();
    const laneBoxes = await archDiag.locator(".sp-node").count();
    await archDiag.locator(".sp-module-search").fill("viewer");
    const dimAfterSearch = await archDiag.locator(".sp-node.is-filter-dim").count();
    const visAfterSearch = laneBoxes - dimAfterSearch;
    assert.ok(visAfterSearch >= 1 && visAfterSearch < 25, "search 'viewer' must narrow matching modules");
    assert.equal(await archDiag.locator(".sp-dep-edge").count(), 34, "search must not delete dependencies from DOM");
    await archDiag.locator('[data-action="clear-filters"]').click();
    assert.equal(await archDiag.locator(".sp-node.is-filter-dim").count(), 0, "clear filters must remove dimming");

    await archDiag.locator(".sp-filter-layer").selectOption("L2");
    assert.equal(await archDiag.locator(".sp-node:not(.is-filter-dim)").count(), 7, "L2 layer filter must match 7 modules");
    await archDiag.locator(".sp-filter-layer").selectOption("");
    const plannedCount = await archDiag.locator('.sp-node .sp-node-status').evaluateAll((els) => els.filter((e) => e.textContent.trim() === "PLANNED").length);
    await archDiag.locator(".sp-filter-status").selectOption("PLANNED");
    assert.equal(await archDiag.locator(".sp-node:not(.is-filter-dim)").count(), plannedCount, "status filter PLANNED must match all PLANNED modules");
    assert.equal(await archDiag.locator(".sp-dep-edge").count(), 34, "status filter must keep all 34 dependency elements");
    await archDiag.locator('[data-action="clear-filters"]').click();

    await archDiag.locator(".sp-dep-mode-select").selectOption("code-schema");
    assert.equal(await archDiag.getAttribute("data-dep-mode"), "code-schema");
    await archDiag.locator(".sp-dep-mode-select").selectOption("default");

    // Click a dependency line at a real point on the path to open relation evidence
    const clickPt = await page.evaluate(() => {
      const path = document.querySelector('.sp-dep-edge[data-from="viewer"][data-to="ci_tests"]');
      const svg = path.closest("svg");
      svg.scrollIntoView({ block: "center", behavior: "instant" });
      const vb = svg.viewBox.baseVal;
      const rect = svg.getBoundingClientRect();
      const sx = rect.width / vb.width, sy = rect.height / vb.height;
      const pt = path.getPointAtLength(path.getTotalLength() * 0.5);
      const x = rect.left + (pt.x - vb.x) * sx, y = rect.top + (pt.y - vb.y) * sy;
      const topEl = document.elementFromPoint(x, y);
      return { x, y, topClass: topEl ? topEl.getAttribute("class") : null };
    });
    assert.ok(clickPt.topClass === "sp-dep-hit", `point on path midpoint must hit dep hit-path, got ${clickPt.topClass}`);
    await page.mouse.click(clickPt.x, clickPt.y);
    assert.equal(await archDiag.getAttribute("data-selected-rel"), "viewer->ci_tests", "clicking dependency line must select that relation");
    const relDetail = await archDiag.locator(".sp-detail").innerText();
    assert.ok(relDetail.includes("关系性质") && relDetail.includes("关系证据来源文件") && relDetail.includes("来源文件") && relDetail.includes("文档约定"), "relation detail must show kind, note and evidence source file");
    // Evidence button from module detail opens same relation view
    await archDiag.locator('[data-action="reset"]').click();
    await archDiag.locator('.sp-node[data-id="colmap"]').click();
    const colmapSelOp = await page.evaluate(() => {
      const sel = parseFloat(getComputedStyle(document.querySelector('.sp-node.is-selected')).opacity);
      const rels = [...document.querySelectorAll('.sp-node.is-related')].map((n) => parseFloat(getComputedStyle(n).opacity));
      return { sel, minRel: rels.length ? Math.min(...rels) : 1 };
    });
    assert.ok(colmapSelOp.sel > 0.9 && colmapSelOp.minRel > 0.9, `selected and directly related nodes must stay visible even after timeline reset (${JSON.stringify(colmapSelOp)})`);
    await archDiag.locator(".sp-rel-evidence-btn").first().click();
    assert.ok((await archDiag.getAttribute("data-selected-rel")), "module detail evidence button must open relation evidence");

    await page.locator("#dep-ledger summary").click();
    assert.equal(await page.locator("#dep-ledger tbody tr").count(), 34, "dependency ledger must list all 34 dependencies");
    assert.equal(await page.locator('#dep-ledger tbody tr[data-kind="code"]').count(), 8);

    // ---------- Delivery: VS001 pipeline (GSAP + real media) + system sequence ----------
    await page.goto(base + "delivery.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="pipeline"]');
    assert.equal(await page.locator('.dg[data-diagram="flow"]').count(), 0, "delivery must not use old CSS grid flow");
    const pipe = page.locator('.sp-diagram[data-sp-diagram="pipeline"]');
    assert.equal(await pipe.locator(".sp-station").count(), 7, "delivery pipeline must show seven stations");
    const flowStatuses = (await pipe.locator(".sp-node-status").allTextContents()).map((t) => t.trim());
    for (const expected of ["DONE", "PARTIAL"]) assert.ok(flowStatuses.includes(expected), `delivery flow must show status ${expected}`);
    assert.equal(await pipe.locator(".sp-station.tone-wait").count(), 1, "only the quality station stays PARTIAL (tone-wait); human acceptance is DONE");

    await pipe.locator('[data-action="reset"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 0 \/ 7/);
    await pipe.locator('[data-action="step"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 1 \/ 7/);

    await pipe.locator('.sp-station[data-id="quality"]').click();
    const qualityDetail = await pipe.locator(".sp-detail").innerText();
    assert.ok(qualityDetail.includes("F1 @ 5 cm") && qualityDetail.includes("0.824972") && qualityDetail.includes("仅 fused point cloud"), "quality node must show real fused point-cloud F1");
    assert.ok(qualityDetail.includes("PARTIAL"), "quality node must stay PARTIAL");
    await page.waitForFunction(() => { const i = document.querySelector('.sp-diagram[data-sp-diagram="pipeline"] .sp-detail img[data-evidence-img]'); return i && i.complete && i.naturalWidth > 0; });
    await pipe.locator('[data-media-tab="alt"]').click();
    await page.waitForFunction(() => { const i = document.querySelector('.sp-diagram[data-sp-diagram="pipeline"] .sp-detail img[data-evidence-img]'); return i.src.includes("quality-mesh.png") && i.complete && i.naturalWidth > 0; });

    await pipe.locator('.sp-station[data-id="preprocessing"]').click();
    assert.equal(await pipe.locator(".sp-detail [data-align-chart]").count(), 1, "preprocessing must render real alignment error SVG");
    assert.ok((await pipe.locator(".sp-detail").innerText()).includes("3.522"), "preprocessing alignment chart must show real median residual");

    await pipe.locator('.sp-station[data-id="human_acceptance"]').click();
    const humanDetail = await pipe.locator(".sp-detail").innerText();
    assert.ok(humanDetail.includes("Stage 2 Gate 已通过（PASSED）") && humanDetail.includes("VS2-04 = DONE") && humanDetail.includes("第 4、5 项保留 PARTIAL") && humanDetail.includes("R-001 维持 PARTIAL"), "human acceptance node must show Stage 2 Gate PASSED, VS2-04 DONE and retained PARTIAL limits");
    await shot("delivery-node-selected-desktop.png");

    assert.equal(await pipe.locator(".sp-film-card").count(), 7, "pipeline must render 7 real-material filmstrip thumbnails");
    for (const img of await pipe.locator(".sp-film-thumb img").all()) {
      await img.scrollIntoViewIfNeeded();
      await img.evaluate((el) => el.decode());
      assert.ok(await img.evaluate((el) => el.naturalWidth > 0), "filmstrip real evidence image failed to load");
    }
    await pipe.locator('.sp-film-card[data-film-id="input"]').click();
    assert.equal(await pipe.getAttribute("data-selected"), "input", "filmstrip click must select stage");

    await pipe.locator('[data-action="replay"]').click();
    await page.waitForTimeout(2400);
    const deliveryPlaying = await progressText(page, ".sp-progress");
    assert.ok(!/步骤 [01] \/ 7/.test(deliveryPlaying), `delivery play did not advance (${deliveryPlaying})`);
    assert.equal(await pipe.getAttribute("data-state"), "playing");
    await assertParticleMotion('.sp-diagram[data-sp-diagram="pipeline"]', true);
    await shot("delivery-flow-playing-desktop.png");
    await pipe.locator('[data-action="pause"]').click();
    const deliveryPaused = await progressText(page, ".sp-progress");
    await page.waitForTimeout(1100);
    assert.equal(await progressText(page, ".sp-progress"), deliveryPaused, "delivery pause did not stop playback");
    await assertParticleMotion('.sp-diagram[data-sp-diagram="pipeline"]', false);

    // System sequence template: observed interactions vs pending human gate
    const seq = page.locator('.sp-diagram[data-sp-diagram="sequence"]');
    await page.waitForSelector('.sp-diagram[data-sp-diagram="sequence"]');
    assert.equal(await seq.locator(".sq-lane").count(), 6, "sequence must show 6 collaboration lanes");
    assert.equal(await seq.locator(".sq-msg").count(), 8, "sequence must show 8 ordered VS001 messages");
    assert.equal(await seq.locator(".sq-msg:not(.is-pending)").count(), 8, "sequence must show 8 executed messages");
    assert.equal(await seq.locator(".sq-msg.is-pending").count(), 0, "sequence must not mark any message as pending after VS2-04 is recorded");
    const m8Text = await seq.locator('.sq-msg[data-idx="7"]').textContent();
    assert.ok(m8Text.includes("已执行（有运行证据）") && m8Text.includes("DONE") && m8Text.includes("VS2-04") && !m8Text.includes("已执行但带保留"), "m8 must state executed/completed VS2-04 review");
    await waitDiagram(page, "sequence");
    assert.equal(await seq.getAttribute("data-step"), "8", "sequence must complete at step 8");
    await seq.locator('.sq-msg[data-idx="7"]').click();
    const seqDetail = await seq.locator(".sp-detail").innerText();
    assert.ok(seqDetail.includes("已执行（有运行证据）") && seqDetail.includes("（DONE）") && seqDetail.includes("VS2-04") && seqDetail.includes("第 4、5 项保留 PARTIAL") && seqDetail.includes("HUMAN-ACCEPTANCE.json"), "m8 detail must explain the completed VS2-04 review with retained item 4/5 PARTIAL limits and cite evidence");
    await seq.locator('.sq-lane[data-lane="viewer"]').click();
    const laneDetail = await seq.locator(".sp-detail").innerText();
    assert.ok(laneDetail.includes("Viewer Runtime") && laneDetail.includes("DONE") && laneDetail.includes("viewer/src/main.ts"), "lane click must show module role, status and code files");
    await seq.locator('[data-action="reset"]').click();
    assert.match(await seq.locator(".sp-progress").innerText(), /步骤 0 \/ 8/);
    await seq.locator('[data-action="step"]').click();
    await page.waitForTimeout(380);
    assert.equal(await seq.getAttribute("data-step"), "1", "sequence single-step must advance");
    await seq.locator('[data-action="replay"]').click();
    assert.equal(await seq.getAttribute("data-state"), "playing", "sequence replay must start GSAP playback");
    await seq.locator('[data-action="pause"]').click();
    await shot("delivery-sequence-desktop.png");

    const deliveryText = await page.locator("#main").innerText();
    for (const needle of ["VS2-01", "VS2-02", "VS2-03", "VS2-04", "VS2-05", "VS2-06", "五类状态必须分开理解", "Stage 2 Gate", "PARTIAL", "HUMAN-ACCEPTANCE.json", "真实运行测量", "951.0 ms", "0 / 0", "99.251%", "VS001 系统协作时序"]) {
      assert.ok(deliveryText.includes(needle), `delivery page missing: ${needle}`);
    }
    const deliveryImg = page.locator(".evidence-figure img").first();
    assert.equal(await deliveryImg.count(), 1, "delivery page must show the real VS001 viewer screenshot");
    await deliveryImg.scrollIntoViewIfNeeded();
    await deliveryImg.evaluate((el) => el.decode());

    // ---------- Roadmap: stage flow + gate nodes + task dependency chain ----------
    await page.goto(base + "roadmap.html", { waitUntil: "networkidle" });
    const rm = page.locator('.sp-diagram[data-sp-diagram="roadmap"]');
    await rm.waitFor();
    assert.equal(await page.locator(".goal-phase-card[data-goal-phase]").count(), 4, "roadmap must show four overall G01-G12 phases");
    assert.equal(await page.locator(".goal-node[data-topology-goal]").count(), 12, "roadmap goal topology must show all 12 goals");
    assert.equal(await page.locator("[data-goal-task]").count(), 9, "roadmap must show nine first-phase goal tasks");
    assert.equal(await page.locator(".goal-dependency-detail tbody tr").count(), 39, "roadmap must list all 39 typed goal dependencies");
    assert.deepEqual(
      await page.locator("[data-goal-guidance]").evaluateAll((els) => els.map((el) => el.getAttribute("data-goal-guidance"))),
      ["foundation_goals", "parallel_work_packages", "hard_dependency_sequences", "route_decisions", "real_data_or_gpu_work", "owner_acceptance_or_authorization"],
      "roadmap must expose all six dependency guidance categories",
    );
    assert.ok(await page.locator("[data-goal-guidance-item]").count() >= 6, "roadmap must expose concrete guidance items with IDs, goals and descriptions");
    assert.equal(await page.locator("[data-goal-gate-detail]").count(), 4, "each overall phase must expose a collapsible detailed Gate");
    const goalGateDetailStates = await page.locator("[data-goal-gate-detail]").evaluateAll((els) => els.map((el) => el.open));
    assert.ok(goalGateDetailStates.every((open) => open === false), "phase Gate details must start collapsed to avoid page bloat");
    assert.equal(await page.locator("[data-goal-gate-dimension]").count(), 40, "four overall phases must expose all ten Gate dimensions each");
    for (const phase of await page.locator("[data-goal-phase]").all()) {
      assert.equal(await phase.locator("[data-goal-gate-dimension]").count(), 10, "each overall phase must expose exactly ten Gate dimensions");
    }
    for (const key of ["risks", "cross_stage_constraints", "parallel_research_tasks"]) {
      assert.equal(await page.locator(`[data-goal-stage-list="${key}"]`).count(), 4, `each overall phase must expose ${key}`);
      assert.ok(await page.locator(`[data-goal-stage-list="${key}"] li`).count() >= 4, `${key} must contain concrete non-empty entries`);
    }
    const goalPhaseGates = (await page.locator(".goal-phase-gate").allInnerTexts()).map((text) => text.trim());
    assert.equal(goalPhaseGates.length, 4, "each overall goal phase must show an exit Gate");
    assert.ok(goalPhaseGates.every((text) => text.includes("NOT_PASSED")), "all four overall goal phase Gates must remain NOT_PASSED");
    assert.equal(await page.locator('.dg[data-diagram="roadmap"]').count(), 0, "roadmap must not use legacy dg diagram");
    assert.equal(await rm.locator(".rm-stage").count(), 5, "roadmap must show Stage 0–4 cards");
    assert.equal(await rm.locator(".rm-gate").count(), 5, "roadmap must show a Gate diamond per stage");
    assert.equal(await rm.locator(".rm-conn").count(), 9, "roadmap must draw 9 stage/gate connectors");
    await waitDiagram(page, "roadmap");
    assert.equal(await rm.getAttribute("data-step"), "5", "roadmap must complete at step 5");
    await rm.locator('.rm-stage[data-stage-index="2"]').click();
    const stageDetail = await rm.locator(".sp-detail").innerText();
    assert.ok(stageDetail.includes("Stage 2") && stageDetail.includes("为什么做") && stageDetail.includes("出口 Gate") && stageDetail.includes("VS2-04") && stageDetail.includes("前置依赖"), "Stage 2 detail must show real status and fields");
    await rm.locator('.rm-gate[data-gate-index="2"] .rm-gate-box').click();
    const gateDetail = await rm.locator(".sp-detail").innerText();
    assert.ok(gateDetail.includes("PASS") && gateDetail.includes("Stage 2 出口 Gate：PASS") && !gateDetail.includes("NOT_PASSED"), "Stage 2 gate detail must show PASS");
    assert.equal(await page.locator(".sp-task-chain .tc-node").count(), 6, "roadmap must render the VS2 task dependency chain");
    assert.equal(await page.locator('details[id^="detail-Stage-"]').count(), 5, "roadmap must keep five static text detail panels");
    await page.evaluate(() => document.querySelectorAll('details[id^="detail-Stage-"]').forEach((el) => { el.open = true; }));
    const roadmapText = await page.locator("#main").innerText();
    for (const needle of ["为什么做", "前置依赖", "测试与验证", "许可与权利", "风险", "出口 Gate", "明确不做", "VS2-04", "PARTIAL", "PR #41"]) {
      assert.ok(roadmapText.includes(needle), `roadmap detail missing section: ${needle}`);
    }
    assert.ok(!roadmapText.includes("PR #41 尚未合并") && !roadmapText.includes("PR #41 候选未合并"), "roadmap must not retain stale pre-merge PR #41 status wording");
    await shot("roadmap-desktop.png");

    // ---------- Experiments: branching representation flow + geometry compare + spatial bounds ----------
    await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
    const rep = page.locator('.sp-diagram[data-sp-diagram="representation"]');
    await rep.waitFor();
    assert.equal(await page.locator('.dg[data-diagram="experiment"]').count(), 0, "experiments must not use legacy dg principle diagram");
    assert.equal(await rep.locator(".rp-node").count(), 5, "representation flow must show five stages");
    assert.equal(await rep.locator(".rp-edge").count(), 5, "representation flow must draw 5 branching edges (poses splits into point cloud and mesh)");
    await waitDiagram(page, "representation");
    assert.equal(await rep.getAttribute("data-step"), "5");
    await rep.locator('.rp-node[data-id="pointcloud"]').click();
    const pcDetail = await rep.locator(".sp-detail").innerText();
    assert.ok(pcDetail.includes("F1") && pcDetail.includes("0.824972") && pcDetail.includes("仅适用于 fused point cloud"), "point cloud stage must show real fused F1 with representation boundary");
    await rep.locator('.rp-node[data-id="mesh"]').click();
    const meshDetail = await rep.locator(".sp-detail").innerText();
    assert.ok(meshDetail.includes("没有官方 F1") && meshDetail.includes("PARTIAL"), "mesh stage must stay PARTIAL and state no official F1");
    assert.ok(!/F1 @/.test(meshDetail), "mesh stage must not display point-cloud F1 metric chips");
    assert.ok(meshDetail.includes("4,820,312"), "mesh stage must show real Poisson vertex count");
    await rep.locator('.rp-node[data-id="evaluation"]').click();
    const evaluationDetail = await rep.locator(".sp-detail").innerText();
    assert.ok(evaluationDetail.includes("VS2-04：ACCEPTED"), "evaluation detail must show current VS2-04 ACCEPTED status");
    assert.ok(evaluationDetail.includes("R-001") && evaluationDetail.includes("PARTIAL"), "evaluation detail must preserve the independent R-001 PARTIAL verdict");
    await shot("experiments-mesh-desktop.png");

    // Geometry compare: real same-camera screenshots with synchronized zoom / loupe / layer switch
    const geo = page.locator('.sp-diagram[data-sp-diagram="geometry"]');
    await geo.waitFor();
    assert.equal(await geo.locator(".gp-pane").count(), 2, "geometry compare must render two synchronized panes");
    assert.equal(await geo.locator("[data-gp-view]").count(), 4, "geometry compare must expose 4 real camera presets");
    await page.waitForFunction(() => [...document.querySelectorAll(".gp-canvas img")].every((i) => i.complete && i.naturalWidth > 0));
    await geo.locator('[data-gp-view="iso"]').click();
    await page.waitForFunction(() => { const imgs = [...document.querySelectorAll(".gp-canvas img")]; return imgs.length === 2 && imgs.every((i) => i.complete && i.naturalWidth > 0 && i.src.includes("-iso.png")); });
    const isoSrcs = await geo.locator(".gp-canvas img").evaluateAll((els) => els.map((e) => e.getAttribute("src")));
    assert.deepEqual(isoSrcs, ["./assets/evidence/pc-iso.png", "./assets/evidence/glb-iso.png"], "default panes must show real pc/glb iso captures");
    await geo.locator('[data-gp="zoom-in"]').click();
    assert.equal(await geo.getAttribute("data-zoom"), "1.5", "zoom control must update geometry compare scale");
    await geo.locator('[data-gp="loupe"]').click();
    assert.equal(await geo.locator(".gp-loupe:not([hidden])").count(), 2, "loupe must be active on both panes");
    await geo.locator('[data-gp-layer="left:both"]').click();
    await page.waitForFunction(() => { const i = document.querySelector(".gp-pane[data-side=\"left\"] .gp-canvas img"); return i && i.complete && i.naturalWidth > 0 && i.src.includes("both-iso.png"); });
    await geo.locator('[data-gp="reset"]').click();
    assert.equal(await geo.getAttribute("data-zoom"), "1", "reset must restore geometry zoom");
    assert.equal(await geo.getAttribute("data-view"), "front", "reset must restore front camera preset");
    const capCamParts = await geo.locator(".gp-pane-cap").evaluateAll((els) => els.map((e) => (e.textContent.split("pos ")[1] || "")));
    assert.equal(capCamParts.length, 2, "both panes must show camera info");
    assert.equal(capCamParts[0], capCamParts[1], "point cloud and GLB panes must share identical camera position and target");
    assert.ok(capCamParts[0].includes("→ target ["), "camera position and target must be displayed");
    const geoTable = await geo.locator(".gp-table").innerText();
    for (const needle of ["3,368,012 点", "43,873 顶点 / 79,999 三角形", "0.824972", "无官方 F1", "PARTIAL", "VS2-04"]) {
      assert.ok(geoTable.includes(needle), `geometry compare table missing: ${needle}`);
    }
    await shot("experiments-geometry-compare-desktop.png");

    // Spatial bounds: real audit numbers to scale
    const sb = page.locator('.sp-diagram[data-sp-diagram="bounds"]');
    await sb.waitFor();
    assert.equal(await sb.locator(".sb-box").count(), 3, "spatial bounds must draw fused, poisson and GLB AABBs from audit");
    assert.equal(await sb.locator(".sb-step").count(), 4, "spatial bounds must have four explainable steps");
    await waitDiagram(page, "bounds");
    assert.equal(await sb.getAttribute("data-step"), "4");
    const boundsOverview = await sb.locator(".sp-detail").innerText();
    assert.ok(boundsOverview.includes("25,217") && boundsOverview.includes("0.9944") && boundsOverview.includes("METRIC_VERIFIED"), "spatial bounds must cite real outliers, IoU and scale status");
    await sb.locator('[data-sb="fused"]').click({ position: { x: 24, y: 26 } });
    const fusedDetail = await sb.locator(".sp-detail").innerText();
    assert.ok(fusedDetail.includes("74.27") && fusedDetail.includes("51.95") && fusedDetail.includes("3,368,012"), "fused AABB detail must show real audit dimensions");
    await shot("experiments-spatial-bounds-desktop.png");

    // Experiments cards + filters.
    assert.equal(await page.locator(".experiment-card").count(), 7, "expected seven experiment cards");
    await page.locator("#experiment-status").selectOption("REJECTED");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "REJECTED filter should return one pilot");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /C-001/);
    assert.match(await page.locator("#experiment-result-count").innerText(), /1\s*\/\s*7/, "experiment filter count must reflect the narrowed result");
    await page.locator("#experiment-status").selectOption("");
    await page.locator("#experiment-priority").selectOption("P0");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "P0 filter should return R-001");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /R-001/);
    await page.locator("#experiment-priority").selectOption("");
    await page.locator("#experiment-capability").selectOption("C");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "capability C filter should return H-001");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /H-001/);
    await page.locator("#experiment-capability").selectOption("");
    await page.locator("#experiment-search").fill("VGGT-Omega");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "experiment search should narrow to R-002");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /R-002/);
    await page.locator("#experiment-filter-reset").click();
    assert.equal(await page.locator(".experiment-card:visible").count(), 7, "experiment reset must restore all seven cards");
    assert.equal(await page.locator("#experiment-search").inputValue(), "", "experiment reset must clear search");
    assert.match(await page.locator("#experiment-result-count").innerText(), /7\s*\/\s*7/, "experiment reset count must return to 7 / 7");
    assert.equal(await page.locator(".sp-exp-toc").count(), 1, "experiments must render a table of contents");
    assert.equal(await page.locator(".sp-toc-chip").count(), 7, "TOC must link to all 7 experiments");
    for (const href of await page.locator(".sp-toc-chip").evaluateAll((els) => els.map((e) => e.getAttribute("href")))) {
      assert.ok(href.startsWith("#exp-") && (await page.locator(href).count()) === 1, `TOC anchor target must exist: ${href}`);
    }
    assert.equal(await page.locator(".exp-more").count(), 7, "each experiment card must have progressive details");
    assert.equal(await page.locator(".exp-more[open]").count(), 0, "technical details must start collapsed");
    assert.equal(await page.locator(".exp-key-results:visible").count(), 7, "key results must be visible by default on all 7 cards");
    await page.locator('#exp-R-001 .exp-more summary').click();
    assert.equal(await page.locator('#exp-R-001 .exp-more').getAttribute("open") !== null, true, "clicking summary expands details");
    assert.ok((await page.locator("#exp-R-001 .exp-more").innerText()).includes("数据与许可"), "expanded details must include data & licence");
    const scopeTexts = (await page.locator(".metric-scope").allTextContents()).map((s) => s.trim());
    assert.ok(scopeTexts.length > 0 && scopeTexts.every((s) => s.length >= 6), "every metric chip must show an explicit applicability scope");
    assert.ok(scopeTexts.some((s) => s.includes("fused point cloud") || s.includes("融合点云")), "F1 scope must mention fused point cloud");
    await page.locator('.sp-toc-chip[href="#exp-R-003"]').click();
    await page.waitForTimeout(400);
    assert.equal(await page.evaluate(() => location.hash), "#exp-R-003", "TOC click must navigate to experiment anchor");

    // ---------- Projects (status page): state machine + task chain + acceptance records ----------
    await page.goto(base + "strategy.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".capability-card").count(), 5, "strategy must show A–E capability domains");
    assert.equal(await page.locator(".goal-line").count(), 4, "strategy must show four G01-G12 construction lines");
    assert.equal(await page.locator(".goal-row").count(), 12, "strategy must show all 12 goals");
    const goalNextSteps = page.locator("[data-goal-next-step]");
    assert.equal(await goalNextSteps.count(), 12, "strategy must expose one machine-derived next step for every goal");
    assert.deepEqual(
      await goalNextSteps.evaluateAll((els) => els.map((el) => el.getAttribute("data-goal-next-step"))),
      Array.from({ length: 12 }, (_, index) => `G${String(index + 1).padStart(2, "0")}`),
      "goal next-step records must cover G01-G12 exactly once",
    );
    const goalNextStepTexts = (await goalNextSteps.allTextContents()).map((text) => text.replace(/\s+/g, " ").trim());
    assert.ok(goalNextStepTexts.every((text) => text.length > 5), "every goal must render a non-empty next_step instead of a generic fallback");
    const evaluationProtocolLink = page.locator('#goal-baseline a').filter({ hasText: "统一评估协议 v1.0" });
    assert.equal(await evaluationProtocolLink.count(), 1, "strategy must link the unified evaluation protocol");
    assert.equal(await evaluationProtocolLink.getAttribute("href"), "https://github.com/Vin535LFJ/Kynorbit/blob/master/06-quality/evaluation-protocol-v1.0.json", "strategy protocol link must target the canonical machine-readable protocol");
    await page.goto(base + "strategy.html#goal-G05", { waitUntil: "networkidle" });
    await page.waitForFunction(() => {
      const el = document.getElementById("goal-G05");
      if (!el?.open) return false;
      const rect = el.getBoundingClientRect();
      return rect.top >= 0 && rect.top < window.innerHeight * 0.85;
    });
    assert.equal(await page.locator("#goal-G05").evaluate((el) => el.open), true, "goal deep link must expand the selected goal details");
    await page.evaluate(() => { location.hash = "#goal-G07"; });
    await page.waitForFunction(() => {
      const el = document.getElementById("goal-G07");
      if (!el?.open) return false;
      const rect = el.getBoundingClientRect();
      return rect.top >= 0 && rect.top < window.innerHeight * 0.85;
    });
    assert.equal(await page.evaluate(() => location.hash), "#goal-G07", "hashchange must update the selected goal");
    await page.keyboard.press("Control+k");
    await page.locator("#cmd-input").fill("G05");
    await page.locator('#cmd-results .cmd-result').filter({ hasText: "目标" }).filter({ hasText: "G05" }).first().click();
    await page.waitForFunction(() => {
      const el = document.getElementById("goal-G05");
      if (!el?.open) return false;
      const rect = el.getBoundingClientRect();
      return rect.top >= 0 && rect.top < window.innerHeight * 0.85;
    });
    assert.equal(await page.evaluate(() => location.hash), "#goal-G05", "same-page goal search must select and reveal the target");

    await page.goto(base + "projects.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".workspace-entity[data-workspace-entity]").count(), 8, "projects workspace must show eight entity types");
    assert.equal(await page.locator(".workspace-relations > div").count(), 8, "projects workspace must show eight entity relations");
    assert.equal(await page.locator('[data-workspace-trace="VS001-READ-ONLY-REVIEW"]').count(), 1, "projects workspace must show the real VS001 trace");
    const sm = page.locator('.sp-diagram[data-sp-diagram="state"]');
    await sm.waitFor();
    assert.equal(await sm.locator(".sm-node").count(), 8, "state machine must render 8 lifecycle states");
    assert.equal(await sm.locator(".sm-tr").count(), 9, "state machine must render 9 gate transitions");
    assert.equal(await sm.locator(".sm-legend li").count(), 9, "state machine must list all 9 transition conditions");
    assert.equal(await sm.locator(".sm-badge-bg").count(), 9, "state machine must number each transition arrow");
    await waitDiagram(page, "state");
    assert.equal(await sm.getAttribute("data-step"), "9");
    await sm.locator('.sm-node[data-state-id="partial"]').click();
    const partialDetail = await sm.locator(".sp-detail").innerText();
    assert.ok(partialDetail.includes("当前真实项目（1）") && partialDetail.includes("R-001") && partialDetail.includes("PARTIAL") && partialDetail.includes("离开条件"), "PARTIAL state detail must list R-001 (1 item) and exit conditions");
    const partialCurrentItems = await sm.locator(".sp-detail h4", { hasText: "当前真实项目" }).locator("xpath=following-sibling::ul[1]/li").allInnerTexts();
    assert.equal(partialCurrentItems.length, 1, "PARTIAL state current items list must contain exactly one entry (R-001)");
    assert.ok(partialCurrentItems[0].includes("R-001") && !partialCurrentItems[0].includes("VS2-04"), "PARTIAL state current items must not list VS2-04");
    await sm.locator('.sm-node[data-state-id="done"]').click();
    const doneDetail = await sm.locator(".sp-detail").innerText();
    for (const doneId of ["VS2-01", "VS2-02", "VS2-03", "VS2-04"]) {
      assert.ok(doneDetail.includes(doneId), `DONE state detail must include ${doneId}`);
    }
    await sm.locator('.sm-node[data-state-id="waiting_user"]').click();
    const waitDetail = await sm.locator(".sp-detail").innerText();
    assert.ok(waitDetail.includes("WAITING_USER") && waitDetail.includes("当前没有真实项目落在该状态"), "WAITING_USER state must be empty after VS2-04 review completes");
    await shot("projects-state-desktop.png");
    await sm.locator('[data-action="reset"]').click();
    const resetDetail = await sm.locator(".sp-detail").innerText();
    assert.ok(resetDetail.includes("Stage 2 Gate") && resetDetail.includes("R-001"), "state machine reset must restore current project status");
    assert.ok(resetDetail.includes("PR #41 已合并为 eab52bb"), "state machine overview must reflect PR #41 merged status");
    assert.ok(!resetDetail.includes("缺 XYZ 轴指示与图层透明度/颜色控制"), "state machine overview must not present the pre-merge Viewer gap as current");
    assert.equal(await page.locator(".project-card").count(), 6, "projects page must show six specialist project cards");
    assert.equal(await page.locator(".sp-task-chain .tc-node").count(), 6, "projects page must show the VS2 task chain");
    const projText = await page.locator("#main").innerText();
    for (const needle of ["KYN-PROGRAM", "真实验收记录", "HUMAN-ACCEPTANCE.json", "Issue #27", "VS2-04", "PARTIAL", "R-001-VISUAL", "实验状态台账与下一 Gate", "七个专业实验"]) {
      assert.ok(projText.includes(needle), `projects/status page missing: ${needle}`);
    }
    assert.equal(await page.locator("#status-evidence-table tbody tr").count(), 17, "traceability matrix must list 17 mapped modules");
    const haRowText = await page.locator("#status-evidence-table tbody tr").filter({ hasText: "VS2-04" }).first().innerText();
    assert.ok(
      haRowText.includes("VS2-04") && haRowText.includes("ACCEPTED") &&
      haRowText.includes("R-001-VISUAL") && haRowText.includes("PARTIAL") && haRowText.includes("DONE"),
      "matrix human_acceptance row must show VS2-04 task DONE, human ACCEPTED and R-001-VISUAL PARTIAL"
    );
    assert.ok((await page.locator("#status-evidence-table").innerText()).includes("experiment:R-002"), "matrix must include planned VGGT module with its status_source");

    await page.goto(base + "glossary.html", { waitUntil: "networkidle" });
    assert.ok((await page.locator(".glossary-item").count()) >= 20, "glossary must contain at least 20 terms");
    assert.ok((await page.locator(".faq-list details").count()) >= 5, "glossary must contain at least five FAQs");
    assert.equal(await page.locator("#glossary-flow .glossary-flow-stage").count(), 5, "glossary must render the five-stage production-chain relation map");
    assert.equal(await page.locator("#glossary-flow .glossary-flow-terms a").count(), 21, "glossary relation map must place every one of the 21 terms exactly once");
    assert.equal(await page.locator(".glossary-item .glossary-relations").count(), await page.locator(".glossary-item").count(), "every glossary card must expose module/experiment/evidence relations");
    await page.locator('#glossary-flow a[href="#term-runtime-scene"]').click();
    assert.equal(await page.locator("#term-runtime-scene .glossary-rel-group").count(), 3, "Runtime Scene flow chip must reach its module, experiment and evidence links");
    await page.locator("#glossary-search").fill("Runtime Scene");
    const glossaryFiltered = await page.locator(".glossary-item:visible").count();
    assert.ok(glossaryFiltered >= 1, "glossary search returned no result");
    assert.match(await page.locator("#glossary-result-count").innerText(), new RegExp(`${glossaryFiltered}\\s*\\/\\s*${await page.locator(".glossary-item").count()}`), "glossary result count must reflect the search");
    await page.locator("#glossary-search").fill("");
    assert.equal(await page.locator(".glossary-item:visible").count(), await page.locator(".glossary-item").count(), "clearing glossary search must restore every term");
    assert.match(await page.locator("#glossary-result-count").innerText(), /(\d+)\s*\/\s*\1/, "glossary count must return to all / all");

    // Keyboard: first Tab shows a visible focus ring.
    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.keyboard.press("Tab");
    const focusInfo = await page.evaluate(() => {
      const el = document.activeElement;
      const style = el ? getComputedStyle(el) : null;
      return { tag: el?.tagName, outlineStyle: style?.outlineStyle, outlineWidth: style?.outlineWidth };
    });
    assert.ok(focusInfo.tag, "Tab did not focus any element");
    assert.notEqual(focusInfo.outlineStyle, "none", "focused element has no visible focus ring");

    // Mobile pass: every route at 390x844, no horizontal overflow + screenshots.
    await page.setViewportSize({ width: 390, height: 844 });
    for (const [route] of routes) {
      const response = await page.goto(base + route, { waitUntil: "networkidle" });
      assert.equal(response.status(), 200, route + " mobile did not load");
      await page.waitForSelector("#main");
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 80);
      await checkLayout(route, "mobile");
      await shot(route.replace(".html", "-mobile.png"));
    }
    // Mobile diagrams switch to vertical layouts and remain interactive.
    for (const route of ["index.html", "delivery.html"]) {
      await page.goto(base + route, { waitUntil: "networkidle" });
      await page.waitForSelector(".sp-svg");
      assert.equal(await page.locator(".sp-svg").first().getAttribute("data-orientation"), "mobile", `${route} must render mobile diagram layout`);
      const box = await page.locator(".sp-svg").first().evaluate((svg) => ({ w: svg.viewBox.baseVal.width, h: svg.viewBox.baseVal.height }));
      assert.ok(box.h > box.w, `${route} mobile SVG must be taller than wide`);
    }
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector(".sp-m-acc");
    assert.equal(await page.locator(".sp-m-layer").count(), 7, "mobile architecture must render six expandable layers plus feedback rail");
    assert.equal(await page.locator('.sp-m-layer[data-layer="FB"]').count(), 1, "mobile architecture must include the FB feedback rail");
    assert.equal(await page.locator('.sp-m-layer[data-layer="L0"] .sp-m-layer-head').getAttribute("aria-expanded"), "true", "mobile L0 layer open by default");
    await page.locator('.sp-m-layer-head[data-m-layer="L2"]').click();
    assert.equal(await page.locator('.sp-m-layer-head[data-m-layer="L2"]').getAttribute("aria-expanded"), "true", "mobile L2 layer must expand on tap");
    assert.ok((await page.locator('.sp-m-layer[data-layer="L2"] .sp-m-node').first().innerText()).includes("BLOCKED_LICENSE") || (await page.locator('.sp-m-layer[data-layer="L2"] .sp-m-node').first().innerText()).includes("PARTIAL"), "mobile modules must show Chinese maturity and machine status");
    await page.locator('.sp-m-node[data-m-node="colmap"]').click();
    assert.ok((await page.locator(".sp-detail").innerText()).includes("COLMAP"), "mobile accordion module tap must open module details");
    await shot("architecture-mobile-accordion.png");

    await page.goto(base + "delivery.html", { waitUntil: "networkidle" });
    const pipeMobile = page.locator('.sp-diagram[data-sp-diagram="pipeline"]');
    await pipeMobile.waitFor();
    await pipeMobile.locator('.sp-station[data-id="input"]').click();
    assert.ok((await pipeMobile.locator(".sp-detail").innerText()).includes("输入素材"), "mobile pipeline node tap must open details");
    const seqMobile = page.locator('.sp-diagram[data-sp-diagram="sequence"]');
    await seqMobile.waitFor();
    assert.equal(await seqMobile.locator(".sq-m-item").count(), 8, "mobile sequence must list 8 messages");
    await seqMobile.locator('[data-sq-msg="m8"]').click();
    const seqMobileDetail = await seqMobile.locator(".sp-detail").innerText();
    assert.ok(seqMobileDetail.includes("DONE") && seqMobileDetail.includes("VS2-04") && seqMobileDetail.includes("已执行（有运行证据）") && seqMobileDetail.includes("第 4、5 项保留 PARTIAL"), "mobile m8 detail must state completed VS2-04 review with retained item 4/5 PARTIAL limits");
    const deliveryDisclosures = page.locator(".mobile-evidence-disclosure");
    assert.ok(await deliveryDisclosures.count() >= 3, "delivery mobile must progressively disclose evidence tables");
    for (let index = 0; index < await deliveryDisclosures.count(); index += 1) {
      const disclosure = deliveryDisclosures.nth(index);
      assert.equal(await disclosure.evaluate((el) => el.open), false, "delivery mobile disclosures must start collapsed");
      await disclosure.locator(":scope > summary").click();
      assert.equal(await disclosure.evaluate((el) => el.open), true, "delivery mobile disclosures must expand on tap");
    }
    await shot("delivery-mobile-diagram.png");

    await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
    const repMobile = page.locator('.sp-diagram[data-sp-diagram="representation"]');
    await repMobile.waitFor();
    assert.equal(await repMobile.locator(".sp-m-acc .sp-m-layer").count(), 5, "mobile representation flow must stack five stages");
    const boundsMobile = page.locator('.sp-diagram[data-sp-diagram="bounds"]');
    assert.equal(await boundsMobile.locator(".sb-mobile .sb-m-row").count(), 4, "mobile spatial bounds must expose four step summaries");
    const paneTops = await page.locator(".gp-pane").evaluateAll((els) => els.map((e) => Math.round(e.getBoundingClientRect().top)));
    assert.ok(paneTops.length === 2 && paneTops[1] > paneTops[0] + 80, "mobile geometry panes must stack vertically");
    await shot("experiments-mobile-diagram.png");

    await page.goto(base + "roadmap.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator('#roadmap-flow .sp-m-acc .sp-m-layer').count(), 5, "mobile roadmap must list five stages");
    assert.equal(await page.locator("[data-goal-guidance]").count(), 6, "mobile roadmap must keep all dependency guidance categories in the DOM");
    const mobileGoalGate = page.locator("[data-goal-gate-detail]").first();
    assert.equal(await mobileGoalGate.evaluate((el) => el.open), false, "mobile phase Gate details must start collapsed");
    await mobileGoalGate.locator(":scope > summary").click();
    assert.equal(await mobileGoalGate.evaluate((el) => el.open), true, "mobile phase Gate details must expand on tap");
    const mobileGoalLayout = await page.locator(".goal-phase-card").first().evaluate((el) => ({
      sw: el.scrollWidth,
      cw: el.clientWidth,
      docW: document.documentElement.scrollWidth,
      winW: window.innerWidth,
    }));
    assert.ok(mobileGoalLayout.sw <= mobileGoalLayout.cw + 1 && mobileGoalLayout.docW <= mobileGoalLayout.winW + 1, "expanded mobile phase Gate must not create horizontal page overflow");
    const roadmapChain = await page.locator(".sp-task-chain-scroll").first().evaluate((el) => ({ sw: el.scrollWidth, cw: el.clientWidth, docW: document.documentElement.scrollWidth, winW: window.innerWidth }));
    assert.ok(roadmapChain.sw > roadmapChain.cw && roadmapChain.docW <= roadmapChain.winW + 1, "mobile roadmap task chain must scroll inside its container without page overflow");
    await page.goto(base + "projects.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator('#state-machine-diagram .sp-m-acc .sp-m-layer').count(), 8, "mobile state machine must list eight states");
    await page.locator('.sp-m-layer-head[data-sm-mobile="partial"]').click();
    assert.ok((await page.locator('#state-machine-diagram .sp-detail').innerText()).includes("R-001"), "mobile state tap must show real items in detail");
    const projectChain = await page.locator(".sp-task-chain-scroll").first().evaluate((el) => ({ sw: el.scrollWidth, cw: el.clientWidth, docW: document.documentElement.scrollWidth, winW: window.innerWidth }));
    assert.ok(projectChain.sw > projectChain.cw && projectChain.docW <= projectChain.winW + 1, "mobile projects task chain must scroll inside its container without page overflow");

    // Mobile WP-01 search & WP-03 matrix horizontal scroll container
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector(".sp-m-acc");
    await page.locator(".sp-module-search").fill("colmap");
    assert.equal(await page.locator('.sp-m-layer-head[data-m-layer="L2"]').getAttribute("aria-expanded"), "true", "mobile search must auto-expand matching layer L2");
    assert.ok((await page.locator('.sp-filter-count').innerText()).includes("匹配"), "mobile filter count must report matched modules");
    await page.locator('[data-action="clear-filters"]').click();
    await page.goto(base + "projects.html", { waitUntil: "networkidle" });
    const matrixDisclosure = page.locator("#traceability-matrix .mobile-evidence-disclosure");
    await matrixDisclosure.waitFor();
    assert.ok((await matrixDisclosure.locator("summary").innerText()).includes("追溯矩阵（17 行）"), "mobile matrix must use a labelled disclosure");
    assert.equal(await matrixDisclosure.evaluate((el) => el.open), false, "mobile matrix must start collapsed");
    await matrixDisclosure.locator("summary").click();
    assert.equal(await matrixDisclosure.evaluate((el) => el.open), true, "mobile matrix disclosure must expand on tap");
    await page.waitForSelector(".matrix-scroll", { state: "visible" });
    const scrollInfo = await page.evaluate(() => { const el = document.querySelector(".matrix-scroll"); return { sw: el.scrollWidth, cw: el.clientWidth, docW: document.documentElement.scrollWidth, winW: window.innerWidth }; });
    assert.ok(scrollInfo.sw > scrollInfo.cw && scrollInfo.docW <= scrollInfo.winW + 1, "mobile matrix must scroll inside its container without page overflow");
    const projectDisclosures = page.locator(".mobile-evidence-disclosure");
    assert.ok(await projectDisclosures.count() >= 4, "projects mobile must progressively disclose evidence tables and task lists");
    for (let index = 0; index < await projectDisclosures.count(); index += 1) {
      const disclosure = projectDisclosures.nth(index);
      if (!(await disclosure.evaluate((el) => el.open))) await disclosure.locator(":scope > summary").click();
      assert.equal(await disclosure.evaluate((el) => el.open), true, "projects mobile disclosures must expand on tap");
    }

    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.locator("#nav-toggle").click();
    assert.equal(await page.locator("#site-nav").evaluate((el) => el.classList.contains("open")), true);
    assert.equal(await page.locator("#nav-toggle").getAttribute("aria-expanded"), "true");
    await page.locator("#site-nav a").filter({ hasText: "实验地图" }).click();
    await page.waitForURL("**/experiments.html");
    const experimentDisclosure = page.locator("#experiment-list > .container > .mobile-evidence-disclosure");
    await experimentDisclosure.waitFor();
    assert.equal(await experimentDisclosure.evaluate((el) => el.open), false, "mobile experiment cards must start collapsed");
    await experimentDisclosure.locator(":scope > summary").click();
    await page.waitForSelector(".experiment-card", { state: "visible" });
    assert.equal(await page.locator(".experiment-card").count(), 7);

    for (const href of [...internalLinks].sort()) {
      const response = await page.request.get(base + href.replace(/^\.\//, ""));
      assert.equal(response.status(), 200, `internal link ${href} returned ${response.status()}`);
    }

    // Data-load failure must show a readable error box with repository fallback links.
    const errorPage = await context.newPage();
    await errorPage.route("**/data/command-center.json", (route) => route.abort());
    await errorPage.goto(base + "index.html", { waitUntil: "domcontentloaded" });
    await errorPage.waitForSelector(".error-box");
    const errorText = await errorPage.locator(".error-box").innerText();
    assert.ok(errorText.includes("项目资料暂时无法载入"), "error box title missing");
    assert.ok(errorText.includes("仓库状态摘要") && errorText.includes("Start Here"), "error box fallback link text missing");
    assert.ok(await errorPage.locator('.error-box a[href*="PROJECT-OVERVIEW.md"]').count() >= 1, "error fallback link not clickable");
    await errorPage.close();

    // Reduced motion: play jumps to final step, animations disabled, interaction still works.
    const reducedContext = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: "reduce" });
    const reducedPage = await reducedContext.newPage();
    await reducedPage.goto(base + "delivery.html", { waitUntil: "networkidle" });
    const rPipe = reducedPage.locator('.sp-diagram[data-sp-diagram="pipeline"]');
    await rPipe.waitFor();
    assert.equal(await rPipe.getAttribute("data-step"), "7", "reduced motion must render complete pipeline state immediately");
    assert.equal(await rPipe.getAttribute("data-state"), "reduced-static");
    const particleDisplay = await rPipe.locator(".sp-particle-layer").evaluate((el) => getComputedStyle(el).display);
    assert.equal(particleDisplay, "none", "reduced motion must hide flowing particles");
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="sequence"]').getAttribute("data-step"), "8", "reduced motion sequence must show all 8 messages statically");
    await rPipe.locator('[data-action="reset"]').click();
    assert.equal(await rPipe.getAttribute("data-step"), "0");
    await rPipe.locator('[data-action="play"]').click();
    assert.match(await rPipe.locator(".sp-progress").innerText(), /步骤 7 \/ 7/, "reduced motion play must jump to the final step without animation");
    assert.notEqual(await rPipe.getAttribute("data-state"), "playing", "reduced motion play must not run continuous GSAP playback");
    await rPipe.locator('.sp-station[data-id="quality"]').click();
    assert.ok((await rPipe.locator(".sp-detail").innerText()).includes("PARTIAL"), "reduced motion must keep node details interactive");
    await shot("delivery-reduced-motion.png");
    await reducedPage.goto(base + "index.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="loop"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-step"), "7", "reduced motion loop must show full loop");
    await reducedPage.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="architecture"]').getAttribute("data-step"), "8", "reduced motion architecture must show all 8 steps");
    await reducedPage.goto(base + "experiments.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="representation"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="representation"]').getAttribute("data-step"), "5", "reduced motion representation flow must show final step");
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="bounds"]').getAttribute("data-step"), "4", "reduced motion spatial bounds must show final step");
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="geometry"]').getAttribute("data-state"), "static", "geometry compare must stay static under reduced motion");
    await reducedPage.goto(base + "roadmap.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="roadmap"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="roadmap"]').getAttribute("data-step"), "5", "reduced motion roadmap must show final step");
    await reducedPage.goto(base + "projects.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="state"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="state"]').getAttribute("data-step"), "9", "reduced motion state machine must show final step");
    await reducedContext.close();

    // No-script fallback: key project status and docs remain readable without JavaScript.
    const noJsContext = await browser.newContext({ javaScriptEnabled: false });
    const noJsPage = await noJsContext.newPage();
    await noJsPage.goto(base + "index.html", { waitUntil: "domcontentloaded" });
    const noJsText = await noJsPage.locator("body").innerText();
    assert.ok(noJsText.includes("无脚本模式") && noJsText.includes("Stage 2 Gate") && noJsText.includes("PARTIAL") && noJsText.includes("CC BY-NC-SA 4.0"), "no-script fallback must expose key project facts");
    assert.ok(noJsText.includes("Stage 2 Gate 已通过") && noJsText.includes("ACCEPTED"), "no-script fallback must expose Stage 2 Gate pass and VS2-04 acceptance");
    assert.ok(!noJsText.includes("VS2-04 合并后复验与后续授权"), "no-script fallback must not retain stale VS2-04 re-review action");
    assert.ok(!noJsText.includes("PR #41 复验与后续授权"), "no-script fallback must not retain stale pre-merge PR #41 wording");
    assert.ok(await noJsPage.locator('.noscript-fallback a[href*="START_HERE.md"]').count() >= 1, "no-script fallback must link to repository docs");
    await noJsContext.close();
    await context.close();

    assert.deepEqual(errors, [], "portal browser console/page errors");
    console.log(JSON.stringify({
      result: "PASS",
      routes: routes.length,
      desktopScreenshots: routes.length,
      mobileScreenshots: routes.length,
      stateScreenshots: screenshots.filter((name) => /focus|selected|playing|mesh|diagram/.test(name)),
      layoutChecks: layoutChecks.length,
      spatialEngine: "vendored GSAP 3.13.0 (data-engine=gsap verified)",
      contrastCheck: "WCAG AA ratio >= 4.5 (single dark spatial graphite sheet on all 8 pages)",
      v33: { laneRouting: "right-corridor; 23 cross-band routes; 0 non-endpoint node-box crossings verified", searchFilter: "search + layer + status + evidence-mode verified; 34 deps preserved in DOM", relationEvidence: "click path at real midpoint + detail evidence buttons verified", staticSpecimen: "no LIVE SCENE label; STATIC CAPTURE + camera metadata + local Viewer command", progressiveExperiments: "TOC 7 anchors + 7 collapsed details + 7 visible key results + metric scopes + identical camera pos/target", traceMatrix: "17 rows verified against single-source statuses", v32ReportPrState: "corrected to merged PR #37" },
      architecture: { layers: "L0-L5 + non-numbered FB feedback rail", modules: 25, dependencies: 34, dependencyKinds: "8 code / 3 schema / 18 contract / 5 planned", maturity: "14 active / 4 research / 4 planned / 3 blocked / 0 waiting", composition: "blueprint-aligned Layered Topology Map", controls: "play/pause/step/replay + layer highlight/dim + local relation view + dependency toggles + reset + keyboard" },
      deliveryFlow: { nodes: 7, controls: "play/pause/step/replay + real media filmstrip + pointcloud/mesh tabs + alignment SVG", statusBoundary: "quality PARTIAL (R-001) + human acceptance DONE (VS2-04 ACCEPTED, items 4/5 PARTIAL limits) verified; Stage 2 Gate PASSED" },
      roadmap: { stages: 5, gates: 5, taskChainNodes: 6, detailPanel: "PASS", staticBackup: "PASS" },
      experimentPrinciple: { stages: 5, edges: 5, pointCloudF1: "0.824972 only fused point cloud", mesh: "no official F1; PARTIAL" },
      multiTemplateDiagrams: { topology: "architecture", loopFlow: "index", pipeline: "delivery", sequence: "delivery (8 executed, m8 status DONE)", geometryCompare: "experiments (4 real camera presets, zoom/loupe/layer switch)", spatialBounds: "experiments (audit AABB to scale)", stateMachine: "projects (8 states / 9 transitions, live registry items: PARTIAL={R-001}, DONE={VS2-01..04})", roadmap: "roadmap (5 stages + gates)" },
      experimentCards: 7,
      filters: { search: "PASS", status: "PASS", priority: "PASS", capability: "PASS" },
      glossarySearch: "PASS",
      keyboardFocus: focusInfo,
      keyboardNodeActivation: "PASS",
      internalLinksChecked: internalLinks.size,
      errorFallback: "PASS",
      reducedMotion: "PASS (jump to final step, no edge animation, details interactive)",
      noScriptFallback: "PASS",
      mobileNavigation: "PASS",
      consoleErrors: errors,
      browserVersion: browser.version(),
      screenshots: screenshots.sort(),
      outputDir: screenshotDir,
    }, null, 2));
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
