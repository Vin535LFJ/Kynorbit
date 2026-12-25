#!/usr/bin/env node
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
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    page.on("pageerror", error => errors.push(String(error)));
    page.on("console", message => { if (message.type() === "error") errors.push(message.text()); });

    fs.mkdirSync(screenshotDir, { recursive: true });
    const routes = [
      ["index.html", "项目介绍"],
      ["strategy.html", "目标与战略"],
      ["roadmap.html", "总体路线"],
      ["architecture.html", "技术架构"],
      ["experiments.html", "实验地图"],
      ["projects.html", "项目组合"],
      ["delivery.html", "当前交付"],
      ["glossary.html", "术语与 FAQ"],
    ];
    for (const [route, label] of routes) {
      const response = await page.goto(base + route, { waitUntil: "networkidle" });
      assert.equal(response.status(), 200, route + " did not load");
      await page.waitForSelector("#main");
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 80);
      assert.ok((await page.locator("#main").innerText()).length > 80, label + " page is too empty");
      if (route === "index.html" || route === "roadmap.html" || route === "experiments.html" || route === "delivery.html") {
        await page.screenshot({ path: path.join(screenshotDir, route.replace(".html", "-desktop.png")), fullPage: true });
      }
    }

    await page.goto(base + "experiments.html", { waitUntil: "networkidle" });
    assert.equal(await page.locator(".experiment-card").count(), 7, "expected seven experiment cards");
    await page.locator("#experiment-status").selectOption("REJECTED");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "REJECTED filter should return one pilot");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /C-001/);
    await page.locator("#experiment-status").selectOption("");
    await page.locator("#experiment-search").fill("VGGT-Omega");
    assert.equal(await page.locator(".experiment-card:visible").count(), 1, "experiment search should narrow to R-002");
    assert.match(await page.locator(".experiment-card:visible").first().innerText(), /R-002/);

    await page.goto(base + "glossary.html", { waitUntil: "networkidle" });
    await page.locator("#glossary-search").fill("Runtime Scene");
    assert.ok(await page.locator(".glossary-item:visible").count() >= 1, "glossary search returned no result");

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(base + "index.html", { waitUntil: "networkidle" });
    await page.screenshot({ path: path.join(screenshotDir, "home-mobile.png"), fullPage: true });
    await page.locator("#nav-toggle").click();
    assert.equal(await page.locator("#site-nav").evaluate(el => el.classList.contains("open")), true);
    await page.locator("#site-nav a").filter({ hasText: "实验地图" }).click();
    await page.waitForURL("**/experiments.html");
    assert.equal(await page.locator(".experiment-card").count(), 7);

    assert.deepEqual(errors, [], "portal browser console/page errors");
    console.log(JSON.stringify({
      result: "PASS",
      routes: routes.length,
      experimentCards: 7,
      experimentSearch: "PASS",
      statusFilter: "PASS",
      glossarySearch: "PASS",
      mobileNavigation: "PASS",
      consoleErrors: errors,
      browserVersion: browser.version(),
      screenshots: fs.readdirSync(screenshotDir),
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
