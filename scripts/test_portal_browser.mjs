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
const screenshotDir = process.env.PORTAL_EVIDENCE_DIR || path.join(process.env.RUNNER_TEMP || process.cwd(), "kynorbit-portal-preview");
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
  ["projects.html", "项目组合", "projects"],
  ["delivery.html", "当前交付", "delivery"],
  ["glossary.html", "术语与 FAQ", "glossary"],
];

async function progressText(page, selector = ".dg-progress") {
  return (await page.locator(selector).first().innerText()).trim();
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
      if (["index.html", "roadmap.html", "experiments.html", "projects.html", "delivery.html"].includes(route)) {
        assert.ok(info.badgeCount > 0, `${route}: expected status badges`);
        assert.ok(info.badgeCodeCount > 0, `${route}: status badges must show machine status codes`);
      }
      await shot(route.replace(".html", "-desktop.png"));
    }

    async function assertParticleMotion(scope, playing) {
      const readPos = async () => page.locator(`${scope} .sp-particle`).first().evaluate((el) => `${el.getAttribute("cx")},${el.getAttribute("cy")}`);
      const p1 = await readPos();
      await page.waitForTimeout(650);
      const p2 = await readPos();
      if (playing) assert.notEqual(p2, p1, "data flow particle must move along connector while playing");
      else assert.equal(p2, p1, "data flow particle must stop when paused");
    }

    // ---------- Home (blueprint sample) ----------
    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="loop"]');
    assert.equal(await page.locator('body[data-sheet="spatial"]').count(), 1, "home must use blueprint sheet");
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-engine"), "gsap", "home loop must use GSAP engine");
    assert.equal(await page.locator('.sp-diagram[data-engine="gsap"]').count(), 2, "home must mount two GSAP diagrams (work loop + stage roadmap)");
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"] .sp-node').count(), 7, "loop must have 7 stations");
    assert.equal(await page.locator(".capability-card").count(), 0, "home must not render old capability card grid");
    assert.equal(await page.locator(".stage-card").count(), 0, "home must not render old stage cards");
    assert.equal(await page.locator(".hero-specimen").count(), 0, "home must not use old hero-specimen composition");
    const homeText = await page.locator("#main").innerText();
    assert.ok(homeText.includes("VS001") && homeText.includes("Stage 2 Gate"), "home must explain VS001 and Stage 2 Gate");
    const tbText = await page.locator(".sp-titleblock").innerText();
    for (const needle of ["NOT_PASSED", "WAITING_USER", "PARTIAL"]) assert.ok(tbText.includes(needle), `home titleblock missing ${needle}`);

    // Loop GSAP timeline controls: reset -> step -> step -> play/pause/replay + particles
    await page.locator('.sp-diagram[data-sp-diagram="loop"] [data-action="reset"]').click();
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-step"), "0");
    await page.locator('.sp-diagram[data-sp-diagram="loop"] [data-action="step"]').click();
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-step"), "1", "loop single-step must advance to 1");
    await page.waitForTimeout(380);
    await page.locator('.sp-diagram[data-sp-diagram="loop"] [data-action="step"]').click();
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-step"), "2", "loop consecutive single-step must reach 2");
    await page.locator('.sp-diagram[data-sp-diagram="loop"] [data-action="play"]').click();
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-state"), "playing");
    await assertParticleMotion(".sp-diagram", true);
    await page.locator('.sp-diagram[data-sp-diagram="loop"] [data-action="pause"]').click();
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-state"), "paused");
    await assertParticleMotion(".sp-diagram", false);

    await page.locator('.sp-node[data-id="execute"]').click();
    const loopDetail = await page.locator('.sp-diagram .sp-detail').innerText();
    assert.ok(loopDetail.includes("专业工具执行") && loopDetail.includes("PARTIAL") && loopDetail.includes("输入") && loopDetail.includes("输出") && loopDetail.includes("证据"), "loop node detail incomplete");
    await page.locator('.sp-node[data-id="organize"]').focus();
    await page.keyboard.press("Enter");
    assert.ok((await page.locator('.sp-diagram .sp-detail').innerText()).includes("场景组织"), "keyboard Enter must open loop node detail");

    await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i && i.complete && i.naturalWidth > 0; });
    await page.locator('[data-specimen-view="pc"]').click();
    await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i.src.includes("fused-pointcloud.png") && i.complete && i.naturalWidth > 0; });
    assert.equal(await page.locator(".ledger-table tbody tr").count(), 7, "home experiment ledger must list 7 experiments");
    assert.equal(await page.locator(".sp-ruler-svg").count(), 0, "old static stage ruler replaced by interactive stage component");
    const stgDiag = page.locator('.sp-diagram[data-sp-diagram="stages"]');
    assert.equal(await stgDiag.count(), 1, "home must mount interactive GSAP stage roadmap");
    assert.equal(await stgDiag.locator(".sp-stage-mark").count(), 5, "stage roadmap must show Stage 0-4");
    await stgDiag.locator('[data-action="pause"]').click();
    await stgDiag.locator('.sp-stage-mark[data-id="Stage 2"]').click();
    assert.equal(await stgDiag.locator('[data-stage-detail="Stage-2"]').getAttribute("open"), null, "clicking an already-open stage must collapse it");
    await stgDiag.locator('.sp-stage-mark[data-id="Stage 2"]').click();
    assert.equal(await stgDiag.locator('[data-stage-detail="Stage-2"]').getAttribute("open") !== null, true, "clicking Stage 2 mark must expand its details");
    const stgDetailText = await stgDiag.locator('[data-stage-detail="Stage-2"]').innerText();
    assert.ok(stgDetailText.includes("出口 Gate") && stgDetailText.includes("前置依赖") && stgDetailText.includes("Stage 1"), "Stage 2 expanded detail must include gate and dependencies");

    // ---------- Architecture Layered Topology Map (GSAP, no isometric slabs) ----------
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await page.locator('body[data-sheet="spatial"]').count(), 1);
    assert.equal(await page.locator('.dg[data-diagram="architecture"]').count(), 0, "architecture must not use old horizontal band list");
    const archDiag = page.locator('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await archDiag.locator('.sp-slab, .sp-slabs').count(), 0, "isometric slabs must be fully removed from architecture");
    assert.equal(await archDiag.locator('.sp-band').count(), 6, "architecture must render six horizontal topology bands");
    assert.equal(await archDiag.locator('.sp-layer-tag').count(), 6, "architecture must render six layer tags");
    assert.equal(await archDiag.locator('.sp-node').count(), 25, "architecture must show all 25 modules");
    assert.equal(await archDiag.locator('.sp-dep-edge').count(), 31, "architecture must draw all 31 depends_on edges");
    assert.equal(await archDiag.locator('.sp-arch-main-edges .sp-flow-seg').count(), 7, "architecture must draw 7 cross-layer flow edges");
    // Connectors must be visually lighter than nodes; feedback/constraint dashed differs from main flow
    const lineStyles = await page.evaluate(() => {
      const main = document.querySelector('.sp-arch-main-edges .sp-flow-seg:not(.sp-edge-feedback):not(.sp-edge-dashed)');
      const fb = document.querySelector('.sp-edge-feedback');
      const nodeBox = document.querySelector('.sp-node-box');
      return { mainDash: getComputedStyle(main).strokeDasharray, fbDash: getComputedStyle(fb).strokeDasharray, nodeStrokeW: parseFloat(getComputedStyle(nodeBox).strokeWidth) || 1.2, mainStrokeW: parseFloat(getComputedStyle(main).strokeWidth) || 1.6 };
    });
    assert.ok(lineStyles.mainDash !== lineStyles.fbDash && lineStyles.fbDash.includes(","), "feedback path must use distinct dashed line style");
    assert.ok(lineStyles.mainStrokeW <= lineStyles.nodeStrokeW + 0.6, "cross-layer connectors must not dominate module nodes");

    const archStatuses = (await archDiag.locator('.sp-node-status').allTextContents()).map((t) => t.trim());
    for (const expected of ["PARTIAL", "REJECTED", "PLANNED", "DEFERRED", "BLOCKED_LICENSE", "DONE"]) {
      assert.ok(archStatuses.includes(expected), `architecture diagram must show real module status ${expected}`);
    }

    await archDiag.locator('[data-action="reset"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 0 \/ 6/);
    await archDiag.locator('[data-action="step"]').click();
    assert.equal(await archDiag.getAttribute("data-step"), "1", "architecture step did not advance");
    assert.ok((await archDiag.locator(".sp-band.is-lit").count()) >= 1, "architecture step did not light layer band");
    await archDiag.locator('[data-action="play"]').click();
    await page.waitForTimeout(2300);
    assert.ok(Number(await archDiag.getAttribute("data-step")) >= 2, "architecture play did not advance GSAP timeline");
    await assertParticleMotion(".sp-diagram", true);
    await shot("architecture-playing-desktop.png");
    await archDiag.locator('[data-action="pause"]').click();
    const archPaused = await progressText(page, ".sp-progress");
    await page.waitForTimeout(900);
    assert.equal(await progressText(page, ".sp-progress"), archPaused, "architecture pause did not stop playback");
    await archDiag.locator('[data-action="replay"]').click();
    assert.equal(await archDiag.getAttribute("data-state"), "playing", "architecture replay must start GSAP playback");
    await archDiag.locator('[data-action="pause"]').click();

    // Toggle dependency lines visibility
    await archDiag.locator('[data-action="toggle-deps"]').click();
    assert.equal(await archDiag.locator('.sp-deps.is-hidden').count(), 1, "toggle-deps must hide dependency curves");
    await archDiag.locator('[data-action="toggle-deps"]').click();
    assert.equal(await archDiag.locator('.sp-deps.is-hidden').count(), 0, "toggle-deps must restore dependency curves");

    await archDiag.locator('.sp-node[data-id="colmap"]').click();
    const archDetail = await page.locator(".sp-detail").innerText();
    assert.ok(archDetail.includes("COLMAP") && archDetail.includes("PARTIAL"), "module detail must show COLMAP and PARTIAL");
    assert.ok(archDetail.includes("输入") && archDetail.includes("输出") && archDetail.includes("上游依赖") && archDetail.includes("证据与契约文件"), "module detail missing fields");
    assert.ok((await archDiag.locator(".sp-dep-edge.is-emphasis").count()) >= 2, "selecting module must highlight depends_on topology edges");
    await page.locator('[data-select-node="preflight"]').first().click();
    assert.equal(await archDiag.getAttribute("data-selected"), "preflight", "dependency chip must jump to dependency module");
    await shot("architecture-selected-desktop.png");

    await archDiag.locator('.sp-layer-tag[data-layer-id="L2"]').click();
    await page.waitForTimeout(500);
    assert.equal(await archDiag.getAttribute("data-focus-layer"), "L2");
    assert.equal(await archDiag.locator(".sp-band.is-collapsed").count(), 5, "focusing a layer must collapse the other five layers");
    assert.equal(await archDiag.locator(".sp-node").count(), 7, "focused L2 view must render only the 7 modules of the expanded L2 band");
    const layerDetail = await page.locator(".sp-detail").innerText();
    assert.ok(layerDetail.includes("已展开本层") && layerDetail.includes("本层模块") && layerDetail.includes("Specialist Capabilities"), "layer focus must explain the focused layer in the detail panel");
    await shot("architecture-focus-desktop.png");
    await archDiag.locator('[data-action="reset"]').click();
    await page.waitForTimeout(300);
    assert.equal(await archDiag.locator(".sp-band.is-collapsed").count(), 0, "reset must expand all layers");
    assert.equal(await archDiag.getAttribute("data-focus-layer"), "");
    assert.ok((await page.locator(".sp-detail").innerText()).includes("25 个模块"), "reset must restore the architecture overview in the detail panel");

    await archDiag.locator('.sp-node[data-id="viewer"]').focus();
    await page.keyboard.press("Enter");
    assert.equal(await archDiag.getAttribute("data-selected"), "viewer", "keyboard Enter must select the module node");
    await archDiag.locator('[data-action="play"]').click();
    await page.waitForFunction(() => Number(document.querySelector('.sp-diagram[data-sp-diagram="architecture"]').dataset.step) >= 1);
    await archDiag.locator('[data-action="pause"]').click();
    const finalEdgeOffset = await page.locator('.sp-flow-seg.is-lit').first().evaluate((el) => parseFloat(getComputedStyle(el).strokeDashoffset || "0"));
    assert.ok(Math.abs(finalEdgeOffset) < 0.05, "drawn connector stroke-dashoffset must reach 0");

    // ---------- Delivery pipeline (GSAP + real intermediate media) ----------
    await page.goto(base + "delivery.html", { waitUntil: "networkidle" });
    await page.waitForSelector('.sp-diagram[data-sp-diagram="pipeline"]');
    assert.equal(await page.locator('.dg[data-diagram="flow"]').count(), 0, "delivery must not use old CSS grid flow");
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="pipeline"] .sp-station').count(), 7, "delivery pipeline must show seven stations");
    const flowStatuses = (await page.locator('.sp-diagram[data-sp-diagram="pipeline"] .sp-node-status').allTextContents()).map((t) => t.trim());
    for (const expected of ["DONE", "PARTIAL", "WAITING_USER"]) assert.ok(flowStatuses.includes(expected), `delivery flow must show status ${expected}`);
    assert.equal(await page.locator('.sp-diagram[data-sp-diagram="pipeline"] .sp-station.tone-wait').count(), 2, "quality (PARTIAL) and human acceptance (WAITING_USER) must stay unfinished");

    await page.locator('.sp-diagram [data-action="reset"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 0 \/ 7/);
    await page.locator('.sp-diagram [data-action="step"]').click();
    assert.match(await progressText(page, ".sp-progress"), /步骤 1 \/ 7/);

    await page.locator('.sp-station[data-id="quality"]').click();
    const qualityDetail = await page.locator(".sp-detail").innerText();
    assert.ok(qualityDetail.includes("F1 @ 5 cm") && qualityDetail.includes("0.824972") && qualityDetail.includes("仅 fused point cloud"), "quality node must show real fused point-cloud F1");
    assert.ok(qualityDetail.includes("PARTIAL"), "quality node must stay PARTIAL");
    await page.waitForFunction(() => { const i = document.querySelector(".sp-detail img[data-evidence-img]"); return i && i.complete && i.naturalWidth > 0; });
    await page.locator('[data-media-tab="alt"]').click();
    await page.waitForFunction(() => { const i = document.querySelector(".sp-detail img[data-evidence-img]"); return i.src.includes("quality-mesh.png") && i.complete && i.naturalWidth > 0; });

    await page.locator('.sp-station[data-id="preprocessing"]').click();
    assert.equal(await page.locator(".sp-detail [data-align-chart]").count(), 1, "preprocessing must render real alignment error SVG");
    assert.ok((await page.locator(".sp-detail").innerText()).includes("3.522"), "preprocessing alignment chart must show real median residual");

    await page.locator('.sp-station[data-id="human_acceptance"]').click();
    const humanDetail = await page.locator(".sp-detail").innerText();
    assert.ok(humanDetail.includes("WAITING_USER") && humanDetail.includes("NOT_PASSED") && humanDetail.includes("PARTIAL"), "human acceptance node must show real unfinished state");
    await shot("delivery-node-selected-desktop.png");

    assert.equal(await page.locator(".sp-film-card").count(), 7, "pipeline must render 7 real-material filmstrip thumbnails");
    for (const img of await page.locator(".sp-film-thumb img").all()) {
      await img.scrollIntoViewIfNeeded();
      await img.evaluate((el) => el.decode());
      assert.ok(await img.evaluate((el) => el.naturalWidth > 0), "filmstrip real evidence image failed to load");
    }
    await page.locator('.sp-film-card[data-film-id="input"]').click();
    assert.equal(await page.locator(".sp-diagram").getAttribute("data-selected"), "input", "filmstrip click must select stage");

    // Auto-follow playback switches evidence panel + particle flow
    await page.locator('.sp-diagram [data-action="replay"]').click();
    await page.waitForTimeout(2400);
    const deliveryPlaying = await progressText(page, ".sp-progress");
    assert.ok(!/步骤 [01] \/ 7/.test(deliveryPlaying), `delivery play did not advance (${deliveryPlaying})`);
    assert.equal(await page.locator(".sp-diagram").getAttribute("data-state"), "playing");
    await assertParticleMotion(".sp-diagram", true);
    await shot("delivery-flow-playing-desktop.png");
    await page.locator('.sp-diagram [data-action="pause"]').click();
    const deliveryPaused = await progressText(page, ".sp-progress");
    await page.waitForTimeout(1100);
    assert.equal(await progressText(page, ".sp-progress"), deliveryPaused, "delivery pause did not stop playback");
    await assertParticleMotion(".sp-diagram", false);

    const deliveryText = await page.locator("#main").innerText();
    for (const needle of ["VS2-01", "VS2-02", "VS2-03", "VS2-04", "VS2-05", "VS2-06", "五类状态必须分开理解", "Stage 2 Gate", "WAITING_USER", "HUMAN-ACCEPTANCE.json", "真实运行测量", "951.0 ms", "0 / 0", "99.251%"]) {
      assert.ok(deliveryText.includes(needle), `delivery page missing: ${needle}`);
    }
    const deliveryImg = page.locator(".evidence-figure img").first();
    assert.equal(await deliveryImg.count(), 1, "delivery page must show the real VS001 viewer screenshot");
    await deliveryImg.scrollIntoViewIfNeeded();
    await deliveryImg.evaluate((el) => el.decode());

    // ---------- Roadmap interactive timeline ----------
    await page.goto(base + "roadmap.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator('.dg[data-diagram="roadmap"] .dg-node').count(), 5, "roadmap timeline must show Stage 0–4");
    await page.locator('.dg-node[data-id="Stage 2"]').click();
    const stageDetail = await page.locator(".dg-detail").innerText();
    assert.ok(stageDetail.includes("Stage 2") && stageDetail.includes("为什么做") && stageDetail.includes("出口 Gate") && stageDetail.includes("VS2-04"), "Stage 2 detail must show real status and fields");
    assert.equal(await page.locator('details[id^="detail-Stage-"]').count(), 5, "roadmap must keep five static text detail panels");
    await page.evaluate(() => document.querySelectorAll('details[id^="detail-Stage-"]').forEach((el) => { el.open = true; }));
    const roadmapText = await page.locator("#main").innerText();
    for (const needle of ["为什么做", "前置依赖", "测试与验证", "许可与权利", "风险", "出口 Gate", "明确不做"]) {
      assert.ok(roadmapText.includes(needle), `roadmap detail missing section: ${needle}`);
    }

    // ---------- Experiments principle diagram ----------
    await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator('.dg[data-diagram="experiment"] .dg-node').count(), 5, "experiment principle diagram must show five stages");
    await page.locator('.dg-node[data-id="pointcloud"]').click();
    const pcDetail = await page.locator(".dg-detail").innerText();
    assert.ok(pcDetail.includes("F1 @ 5 cm") && pcDetail.includes("0.824972") && pcDetail.includes("仅 fused point cloud"), "point cloud stage must show real fused F1 with representation boundary");
    await page.locator('.dg-node[data-id="mesh"]').click();
    const meshDetail = await page.locator(".dg-detail").innerText();
    assert.ok(meshDetail.includes("没有官方 F1") && meshDetail.includes("PARTIAL"), "mesh stage must stay PARTIAL and state no official F1");
    assert.ok(!/F1 @/.test(meshDetail), "mesh stage must not display point-cloud F1 metric chips");
    assert.ok(meshDetail.includes("4,820,312") && meshDetail.includes("false"), "mesh stage must show real Poisson diagnostics");
    await shot("experiments-mesh-desktop.png");

    // Experiments cards + filters.
    assert.equal(await page.locator(".experiment-card").count(), 7, "expected seven experiment cards");
    await page.locator("#experiment-status").selectOption("REJECTED");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "REJECTED filter should return one pilot");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /C-001/);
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

    // ---------- Projects / strategy / glossary ----------
    await page.goto(base + "strategy.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".capability-card").count(), 5, "strategy must show A–E capability domains");

    await page.goto(base + "projects.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".project-card").count(), 6, "projects page must show six specialist project cards");
    assert.ok((await page.locator("#main").innerText()).includes("KYN-PROGRAM"), "projects page must show the program");

    await page.goto(base + "glossary.html", { waitUntil: "networkidle" });
    assert.ok((await page.locator(".glossary-item").count()) >= 20, "glossary must contain at least 20 terms");
    assert.ok((await page.locator(".faq-list details").count()) >= 5, "glossary must contain at least five FAQs");
    await page.locator("#glossary-search").fill("Runtime Scene");
    assert.ok(await page.locator(".glossary-item:visible").count() >= 1, "glossary search returned no result");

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
    // Mobile blueprint diagrams switch to vertical layouts and remain interactive.
    for (const route of ["index.html", "delivery.html"]) {
      await page.goto(base + route, { waitUntil: "networkidle" });
      await page.waitForSelector(".sp-svg");
      assert.equal(await page.locator(".sp-svg").first().getAttribute("data-orientation"), "mobile", `${route} must render mobile diagram layout`);
      const box = await page.locator(".sp-svg").first().evaluate((svg) => ({ w: svg.viewBox.baseVal.width, h: svg.viewBox.baseVal.height }));
      assert.ok(box.h > box.w, `${route} mobile SVG must be taller than wide`);
    }
    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await page.waitForSelector(".sp-m-acc");
    assert.equal(await page.locator(".sp-m-layer").count(), 6, "mobile architecture must render six expandable layers");
    assert.equal(await page.locator('.sp-m-layer[data-layer="L0"] .sp-m-layer-head').getAttribute("aria-expanded"), "true", "mobile L0 layer open by default");
    await page.locator('.sp-m-layer-head[data-m-layer="L2"]').click();
    assert.equal(await page.locator('.sp-m-layer-head[data-m-layer="L2"]').getAttribute("aria-expanded"), "true", "mobile L2 layer must expand on tap");
    await page.locator('.sp-m-node[data-m-node="colmap"]').click();
    assert.ok((await page.locator(".sp-detail").innerText()).includes("COLMAP"), "mobile accordion module tap must open module details");
    await shot("architecture-mobile-accordion.png");
    await page.goto(base + "delivery.html", { waitUntil: "networkidle" });
    await page.locator('.sp-station[data-id="input"]').click();
    assert.ok((await page.locator(".sp-detail").innerText()).includes("输入素材"), "mobile node tap must open details");
    await shot("delivery-mobile-diagram.png");

    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.locator("#nav-toggle").click();
    assert.equal(await page.locator("#site-nav").evaluate((el) => el.classList.contains("open")), true);
    assert.equal(await page.locator("#nav-toggle").getAttribute("aria-expanded"), "true");
    await page.locator("#site-nav a").filter({ hasText: "实验地图" }).click();
    await page.waitForURL("**/experiments.html");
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
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="pipeline"]');
    assert.equal(await reducedPage.locator(".sp-diagram").getAttribute("data-step"), "7", "reduced motion must render complete static state immediately");
    assert.equal(await reducedPage.locator(".sp-diagram").getAttribute("data-state"), "reduced-static");
    const particleDisplay = await reducedPage.locator(".sp-particle-layer").evaluate((el) => getComputedStyle(el).display);
    assert.equal(particleDisplay, "none", "reduced motion must hide flowing particles");
    await reducedPage.locator('.sp-diagram [data-action="reset"]').click();
    assert.equal(await reducedPage.locator(".sp-diagram").getAttribute("data-step"), "0");
    await reducedPage.locator('.sp-diagram [data-action="play"]').click();
    assert.match(await progressText(reducedPage, ".sp-progress"), /步骤 7 \/ 7/, "reduced motion play must jump to the final step without animation");
    assert.notEqual(await reducedPage.locator(".sp-diagram").getAttribute("data-state"), "playing", "reduced motion play must not run continuous GSAP playback");
    await reducedPage.locator('.sp-station[data-id="quality"]').click();
    assert.ok((await reducedPage.locator(".sp-detail").innerText()).includes("PARTIAL"), "reduced motion must keep node details interactive");
    await shot("delivery-reduced-motion.png");
    await reducedPage.goto(base + "index.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="loop"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="loop"]').getAttribute("data-step"), "7", "reduced motion loop must show full loop");
    await reducedPage.goto(base + "architecture.html", { waitUntil: "networkidle" });
    await reducedPage.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
    assert.equal(await reducedPage.locator('.sp-diagram[data-sp-diagram="architecture"]').getAttribute("data-step"), "6", "reduced motion architecture must show full stack");
    await reducedContext.close();

    // No-script fallback: key project status and docs remain readable without JavaScript.
    const noJsContext = await browser.newContext({ javaScriptEnabled: false });
    const noJsPage = await noJsContext.newPage();
    await noJsPage.goto(base + "index.html", { waitUntil: "domcontentloaded" });
    const noJsText = await noJsPage.locator("body").innerText();
    assert.ok(noJsText.includes("无脚本模式") && noJsText.includes("Stage 2 Gate") && noJsText.includes("PARTIAL") && noJsText.includes("CC BY-NC-SA 4.0"), "no-script fallback must expose key project facts");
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
      contrastCheck: "WCAG AA ratio >= 4.5 (dark spatial graphite sheet on sample pages, dark V3 theme on remaining pages)",
      architecture: { layers: 6, modules: 25, composition: "Layered Topology Map (horizontal bands + dependency curves)", controls: "play/pause/step/replay + layer expand/collapse + reset + keyboard", statuses: "verified real PARTIAL/REJECTED/PLANNED/DEFERRED/BLOCKED_LICENSE/DONE" },
      deliveryFlow: { nodes: 7, controls: "play/pause/step/replay + real media filmstrip + pointcloud/mesh tabs + alignment SVG", unfinishedStates: "PARTIAL + WAITING_USER verified" },
      roadmap: { stages: 5, detailPanel: "PASS", staticBackup: "PASS" },
      experimentPrinciple: { stages: 5, pointCloudF1: "0.824972 only fused point cloud", mesh: "no official F1; PARTIAL" },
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
