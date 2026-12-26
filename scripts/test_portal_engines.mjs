#!/usr/bin/env node
// Cross-engine portal verification for Portal V3.3 WP-05.
// Runs real browser engines: Chrome (CHROME_PATH), Firefox (Playwright build), WebKit (Playwright build).
// Note: macOS Safari application itself cannot run on Windows; WebKit is the open-source engine port.
// CI (Ubuntu) separately runs the full test_portal_browser.mjs suite on Playwright Chromium.
import assert from "node:assert/strict";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium, firefox, webkit } = require("../viewer/node_modules/playwright-core");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "docs");
const outDir = process.env.PORTAL_ENGINE_OUT || path.resolve(root, "..", "09-dashboard", "portal-preview", "v3.3-precision", "engines");
fs.mkdirSync(outDir, { recursive: true });
const mime = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };

function serve() {
  return http.createServer((req, res) => {
    let rel = decodeURIComponent(new URL(req.url, "http://x").pathname);
    if (rel === "/") rel = "/index.html";
    fs.readFile(path.resolve(root, "." + rel), (err, bytes) => {
      if (err) { res.writeHead(404).end(); return; }
      res.writeHead(200, { "content-type": mime[path.extname(rel)] || "application/octet-stream" });
      res.end(bytes);
    });
  });
}

const engines = [
  { id: "chrome", label: "Chrome (system binary via CHROME_PATH)", type: chromium, opts: { headless: true, executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe" }, note: "桌面 Chrome 浏览器本体" },
  { id: "firefox", label: "Firefox (Playwright Firefox build)", type: firefox, opts: { headless: true }, note: "Playwright 官方 Firefox 构建（Juggler 驱动）" },
  { id: "webkit", label: "WebKit (Playwright WebKit build)", type: webkit, opts: { headless: true }, note: "WebKit 引擎移植版（与 Safari 同源内核，非 macOS Safari 应用本体）" },
];

const routes = ["index.html", "strategy.html", "roadmap.html", "architecture.html", "experiments.html", "projects.html", "delivery.html", "glossary.html"];
const summary = { generatedAt: new Date().toISOString(), results: {}, safariNote: "macOS Safari 应用本体无法在 Windows 上原生运行；本轮用同源 WebKit 引擎做浏览器实测，Safari 真机/macOS Safari 仍列为待补测项。" };

for (const eng of engines) {
  const rec = { label: eng.label, note: eng.note, checks: [], screenshots: [], consoleErrors: [] };
  let browser = null;
  try {
    browser = await eng.type.launch(eng.opts);
  } catch (err) {
    rec.status = "NOT_RUN_LAUNCH_FAILED";
    rec.launchError = String(err).slice(0, 400);
    summary.results[eng.id] = rec;
    console.log(eng.id, "launch failed:", rec.launchError);
    continue;
  }
  try {
    rec.version = browser.version();
    const server = serve();
    await new Promise((r) => server.listen(0, "127.0.0.1", r));
    const base = "http://127.0.0.1:" + server.address().port + "/";
    try {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
      const page = await ctx.newPage();
      page.on("pageerror", (e) => rec.consoleErrors.push(String(e)));
      page.on("console", (m) => { if (m.type() === "error") rec.consoleErrors.push(m.text()); });
      for (const route of routes) {
        const resp = await page.goto(base + route, { waitUntil: "networkidle" });
        assert.equal(resp.status(), 200, `${eng.id} ${route} HTTP`);
        await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 200, null, { timeout: 20000 });
        const info = await page.evaluate(() => {
          const bs = getComputedStyle(document.body);
          const parse = (s) => (String(s).match(/rgba?\(([^)]+)\)/) || [0, "0,0,0"])[1].split(",").map(Number).slice(0, 3);
          const lum = (c) => c.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
          const l1 = lum(parse(bs.color)), l2 = lum(parse(bs.backgroundColor));
          return { contrast: (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05), overflow: document.documentElement.scrollWidth - window.innerWidth, sheet: document.body.dataset.sheet };
        });
        assert.ok(info.contrast >= 4.5, `${eng.id} ${route} contrast ${info.contrast}`);
        assert.ok(info.overflow <= 1, `${eng.id} ${route} overflow ${info.overflow}`);
        assert.equal(info.sheet, "spatial");
      }
      rec.checks.push("8 routes HTTP 200 + rendered + spatial sheet + WCAG AA contrast >=4.5 + no horizontal overflow at 1440px");

      // Architecture: 25 modules, 34 deps, search & relation evidence click
      await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
      await page.waitForFunction(() => document.querySelector('.sp-diagram[data-sp-diagram="architecture"]')?.dataset.state === "complete", null, { timeout: 25000 });
      assert.equal(await page.locator(".sp-node").count(), 25);
      assert.equal(await page.locator(".sp-dep-edge").count(), 34);
      assert.equal(await page.locator('.sp-dep-edge[data-lane="right-corridor"]').count(), 23);
      await page.locator(".sp-module-search").fill("colmap");
      const visCount = await page.locator(".sp-node:not(.is-filter-dim)").count();
      assert.ok(visCount >= 1 && visCount < 25, `${eng.id} search must dim non-matching modules`);
      await page.locator('[data-action="clear-filters"]').click();
      assert.equal(await page.locator(".sp-node.is-filter-dim").count(), 0);
      await page.locator('.sp-node[data-id="viewer"]').click();
      assert.ok((await page.locator(".sp-detail").innerText()).includes("代码实证"));
      await page.addStyleTag({ content: ".site-header{position:static!important}" });
      await page.evaluate(() => window.scrollTo(0, 0));
      const archShot = path.join(outDir, `${eng.id}-architecture-1440.jpg`);
      await page.locator('.sp-diagram[data-sp-diagram="architecture"]').screenshot({ path: archShot, type: "jpeg", quality: 80 });
      rec.screenshots.push(path.basename(archShot));
      rec.checks.push("architecture 25 modules / 34 lane deps / search filter / module detail at 1440px");

      // Home static specimen & experiments progressive disclosure + filter
      await page.goto(base + "index.html", { waitUntil: "networkidle" });
      assert.ok(!(await page.locator("#main").innerText()).includes("LIVE SCENE"));
      await page.locator('[data-specimen-view="glb"]').click();
      await page.waitForFunction(() => { const i = document.querySelector(".sp-specimen-viewport img"); return i && i.src.includes("glb-front.png") && i.complete && i.naturalWidth > 0; });
      const homeShot = path.join(outDir, `${eng.id}-index-1440.jpg`);
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({ path: homeShot, type: "jpeg", quality: 80 });
      rec.screenshots.push(path.basename(homeShot));
      await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
      assert.equal(await page.locator(".experiment-card").count(), 7);
      assert.equal(await page.locator(".exp-more[open]").count(), 0);
      await page.locator("#experiment-status").selectOption("REJECTED");
      assert.equal(await page.locator(".experiment-card:visible").count(), 1);
      rec.checks.push("static specimen switch without LIVE label; progressive experiment cards + filter");

      // Mobile 390px
      const mctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: eng.id !== "firefox", hasTouch: true });
      const mp = await mctx.newPage();
      for (const route of ["index.html", "architecture.html", "experiments.html", "projects.html"]) {
        await mp.goto(base + route, { waitUntil: "networkidle" });
        await mp.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 200);
        const ov = await mp.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
        assert.ok(ov <= 1, `${eng.id} mobile ${route} overflow ${ov}`);
      }
      await mp.goto(base + "architecture.html", { waitUntil: "networkidle" });
      await mp.waitForSelector(".sp-m-acc");
      assert.equal(await mp.locator(".sp-m-layer").count(), 7);
      await mp.locator(".sp-module-search").fill("colmap");
      assert.equal(await mp.locator('.sp-m-layer-head[data-m-layer="L2"]').getAttribute("aria-expanded"), "true");
      await mp.locator('[data-action="clear-filters"]').click();
      await page.addStyleTag({ content: ".site-header{position:static!important}" }).catch(() => {});
      await mp.evaluate(() => window.scrollTo(0, 0));
      const mShot = path.join(outDir, `${eng.id}-architecture-390.jpg`);
      await mp.screenshot({ path: mShot, type: "jpeg", quality: 80, fullPage: false });
      rec.screenshots.push(path.basename(mShot));
      rec.checks.push("mobile 390px no horizontal overflow; 7-layer accordion + search auto-expand");
      await mctx.close();

      // Reduced motion
      const rctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: "reduce" });
      const rp = await rctx.newPage();
      await rp.goto(base + "architecture.html", { waitUntil: "networkidle" });
      await rp.waitForSelector('.sp-diagram[data-sp-diagram="architecture"]');
      assert.equal(await rp.locator('.sp-diagram[data-sp-diagram="architecture"]').getAttribute("data-state"), "reduced-static");
      assert.equal(await rp.locator('.sp-diagram[data-sp-diagram="architecture"]').getAttribute("data-step"), "8");
      await rp.goto(base + "delivery.html", { waitUntil: "networkidle" });
      await rp.waitForSelector('.sp-diagram[data-sp-diagram="sequence"]');
      assert.equal(await rp.locator('.sp-diagram[data-sp-diagram="sequence"]').getAttribute("data-step"), "8");
      rec.checks.push("prefers-reduced-motion static terminal states");
      await rctx.close();
      await ctx.close();
      assert.deepEqual(rec.consoleErrors, [], `${eng.id} console/page errors: ${rec.consoleErrors.join(" | ")}`);
      rec.status = "PASS";
    } finally {
      await new Promise((r) => server.close(r));
    }
  } catch (err) {
    rec.status = "FAIL";
    rec.error = String(err);
  } finally {
    await browser.close();
  }
  summary.results[eng.id] = rec;
  console.log(eng.id, rec.status, rec.version || "", "checks:", rec.checks.length, rec.error || "");
}

const outFile = path.join(outDir, "engine-test-results.json");
fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
console.log("wrote", outFile);
const failed = Object.values(summary.results).filter((r) => r.status !== "PASS");
if (failed.length) process.exit(2);
