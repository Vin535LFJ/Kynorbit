#!/usr/bin/env node
// Browser smoke + visual regression checks for the generated multi-page portal.
// Requires docs/data/command-center.json (run `python scripts/generate_dashboard.py` first).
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
  const parts = match[1].split(",").map(value => parseFloat(value.trim()));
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

async function main() {
  const executablePath = process.env.CHROME_PATH;
  const server = serve();
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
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
    page.on("pageerror", error => errors.push(String(error)));
    page.on("console", message => { if (message.type() === "error") errors.push(message.text()); });

    fs.mkdirSync(screenshotDir, { recursive: true });
    const internalLinks = new Set();

    async function checkLayout(route, viewport) {
      const info = await page.evaluate(() => {
        const rootStyle = getComputedStyle(document.documentElement);
        const bodyStyle = getComputedStyle(document.body);
        const main = document.querySelector("#main");
        const firstHeading = main?.querySelector("h1, h2");
        const badges = [...document.querySelectorAll(".badge")];
        return {
          textColorVar: rootStyle.getPropertyValue("--text").trim(),
          bgColorVar: rootStyle.getPropertyValue("--bg").trim(),
          bodyColor: bodyStyle.color,
          bodyBackground: bodyStyle.backgroundColor,
          headingColor: firstHeading ? getComputedStyle(firstHeading).color : null,
          mainTextLength: main ? main.innerText.trim().length : 0,
          docWidth: document.documentElement.scrollWidth,
          winWidth: window.innerWidth,
          badgeCount: badges.length,
          badgeCodeCount: badges.filter(badge => badge.querySelector(".badge-code")).length,
          hasNav: Boolean(document.querySelector("#site-nav")),
          hasFooter: Boolean(document.querySelector("footer.site-footer")),
          footerText: document.querySelector("footer.site-footer")?.innerText || "",
          internalHrefs: [...document.querySelectorAll('a[href$=".html"]')].map(link => link.getAttribute("href")),
        };
      });
      assert.ok(info.textColorVar && info.bgColorVar, `${route} (${viewport}): CSS variables are not defined (stylesheet root rule broken)`);
      const rgb = parseRgb(info.bodyColor);
      assert.ok(rgb, `${route} (${viewport}): body color not computed: ${info.bodyColor}`);
      const luminance = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
      assert.ok(luminance > 0.6, `${route} (${viewport}): body text is not light on the dark theme (${info.bodyColor})`);
      assert.ok(info.mainTextLength > 200, `${route} (${viewport}): rendered main content too short (${info.mainTextLength})`);
      assert.ok(info.docWidth <= info.winWidth + 1, `${route} (${viewport}): horizontal overflow ${info.docWidth} > ${info.winWidth}`);
      assert.ok(info.hasNav && info.hasFooter, `${route} (${viewport}): navigation or footer missing`);
      assert.ok(/构建提交|部署提交|构建信息在部署时注入/.test(info.footerText), `${route} (${viewport}): footer build identity missing`);
      info.internalHrefs.forEach(href => internalLinks.add(href));
      layoutChecks.push({
        route, viewport, docWidth: info.docWidth, winWidth: info.winWidth,
        bodyColor: info.bodyColor, badgeCount: info.badgeCount, badgeCodeCount: info.badgeCodeCount,
      });
      return info;
    }

    // Desktop pass: every route, layout assertions and screenshots.
    for (const [route, label] of routes) {
      const response = await page.goto(base + route, { waitUntil: "networkidle" });
      assert.equal(response.status(), 200, route + " did not load");
      await page.waitForSelector("#main");
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 80);
      const info = await checkLayout(route, "desktop");
      if (["index.html", "roadmap.html", "experiments.html", "projects.html", "delivery.html"].includes(route)) {
        assert.ok(info.badgeCount > 0, `${route}: expected at least one status badge`);
        assert.ok(info.badgeCodeCount > 0, `${route}: status badges must show machine status codes as text`);
      }
      const file = path.join(screenshotDir, route.replace(".html", "-desktop.png"));
      await page.screenshot({ path: file, fullPage: true });
      screenshots.push(path.basename(file));
      assert.ok(label.length > 0);
    }

    // Content-specific structure checks.
    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".capability-card").count(), 5, "home must show A–E capability cards");
    assert.equal(await page.locator(".stage-card").count(), 5, "home must show Stage 0–4 timeline");
    assert.ok((await page.locator("#main").innerText()).includes("REAL EXAMPLE") || (await page.locator("#main").innerText()).includes("VS001"), "home must include the VS001 real example");

    await page.goto(base + "strategy.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".capability-card").count(), 5, "strategy must show A–E capability domains");

    await page.goto(base + "roadmap.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".stage-card").count(), 5, "roadmap must show Stage 0–4 cards");
    assert.equal(await page.locator('[id^="detail-Stage-"]').count(), 5, "roadmap must show five stage detail panels");
    const roadmapText = await page.locator("#main").innerText();
    for (const needle of ["为什么做", "前置依赖", "测试与验证", "许可与权利", "风险", "出口 Gate", "明确不做"]) {
      assert.ok(roadmapText.includes(needle), `roadmap detail missing section: ${needle}`);
    }

    await page.goto(base + "architecture.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".layer-row").count(), 6, "architecture must show six logical layers");

    await page.goto(base + "projects.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".project-card").count(), 6, "projects page must show six specialist project cards");
    assert.ok((await page.locator("#main").innerText()).includes("KYN-PROGRAM"), "projects page must show the program");

    await page.goto(base + "delivery.html", { waitUntil: "networkidle" });
    const deliveryText = await page.locator("#main").innerText();
    const evidenceFigure = page.locator(".evidence-figure img").first();
    assert.equal(await evidenceFigure.count(), 1, "delivery page must show the real VS001 viewer screenshot");
    await evidenceFigure.scrollIntoViewIfNeeded();
    await page.waitForFunction(() => {
      const img = document.querySelector(".evidence-figure img");
      return img && img.complete && img.naturalWidth > 0;
    }, null, { timeout: 15000 });
    for (const needle of ["VS2-01", "VS2-02", "VS2-03", "VS2-04", "VS2-05", "VS2-06", "五类状态必须分开理解", "Stage 2 Gate", "WAITING_USER", "HUMAN-ACCEPTANCE.json"]) {
      assert.ok(deliveryText.includes(needle), `delivery page missing: ${needle}`);
    }

    await page.goto(base + "glossary.html", { waitUntil: "networkidle" });
    assert.ok((await page.locator(".glossary-item").count()) >= 20, "glossary must contain at least 20 terms");
    assert.ok((await page.locator(".faq-list details").count()) >= 5, "glossary must contain at least five FAQs");

    // Experiments: filters (capability, priority, status) and search.
    await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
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

    await page.goto(base + "glossary.html", { waitUntil: "networkidle" });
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

    // Mobile pass: every route at 390x844 with no horizontal overflow + screenshots.
    await page.setViewportSize({ width: 390, height: 844 });
    for (const [route] of routes) {
      const response = await page.goto(base + route, { waitUntil: "networkidle" });
      assert.equal(response.status(), 200, route + " mobile did not load");
      await page.waitForSelector("#main");
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 80);
      await checkLayout(route, "mobile");
      const file = path.join(screenshotDir, route.replace(".html", "-mobile.png"));
      await page.screenshot({ path: file, fullPage: true });
      screenshots.push(path.basename(file));
    }

    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.locator("#nav-toggle").click();
    assert.equal(await page.locator("#site-nav").evaluate(el => el.classList.contains("open")), true);
    assert.equal(await page.locator("#nav-toggle").getAttribute("aria-expanded"), "true");
    await page.locator("#site-nav a").filter({ hasText: "实验地图" }).click();
    await page.waitForURL("**/experiments.html");
    assert.equal(await page.locator(".experiment-card").count(), 7);

    // Every internal .html link collected from rendered pages must resolve.
    for (const href of [...internalLinks].sort()) {
      const response = await page.request.get(base + href.replace(/^\.\//, ""));
      assert.equal(response.status(), 200, `internal link ${href} returned ${response.status()}`);
    }

    // Data-load failure must show a readable error box with repository fallback links.
    const errorPage = await context.newPage();
    await errorPage.route("**/data/command-center.json", route => route.abort());
    await errorPage.goto(base + "index.html", { waitUntil: "domcontentloaded" });
    await errorPage.waitForSelector(".error-box");
    const errorText = await errorPage.locator(".error-box").innerText();
    assert.ok(errorText.includes("项目资料暂时无法载入"), "error box title missing");
    assert.ok(errorText.includes("仓库状态摘要") && errorText.includes("START HERE"), "error box fallback link text missing");
    assert.ok(await errorPage.locator('.error-box a[href*="PROJECT-OVERVIEW.md"]').count() >= 1, "error fallback link not clickable");
    await errorPage.close();
    await context.close();

    assert.deepEqual(errors, [], "portal browser console/page errors");
    console.log(JSON.stringify({
      result: "PASS",
      routes: routes.length,
      desktopScreenshots: routes.length,
      mobileScreenshots: routes.length,
      layoutChecks: layoutChecks.length,
      experimentCards: 7,
      experimentSearch: "PASS",
      statusFilter: "PASS",
      priorityFilter: "PASS",
      capabilityFilter: "PASS",
      glossarySearch: "PASS",
      keyboardFocus: focusInfo,
      internalLinksChecked: internalLinks.size,
      errorFallback: "PASS",
      mobileNavigation: "PASS",
      consoleErrors: errors,
      browserVersion: browser.version(),
      screenshots: screenshots.sort(),
      outputDir: screenshotDir,
    }, null, 2));
  } finally {
    await browser.close();
    await new Promise(resolve => server.close(resolve));
  }
}

main().catch(error => {
  console.error(error);
  process.exit(1);
});
