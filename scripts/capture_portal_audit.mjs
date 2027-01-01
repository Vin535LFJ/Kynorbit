#!/usr/bin/env node
// Capture the eight-page portal audit at desktop, tablet and mobile viewports.
// Usage: CHROME_PATH=<chrome> node scripts/capture_portal_audit.mjs <output-dir>
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("../viewer/node_modules/playwright-core");
const repositoryRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const docsRoot = path.join(repositoryRoot, "docs");
const outputDir = path.resolve(process.argv[2] || path.join(repositoryRoot, ".scratch", "portal-audit"));
const routes = [
  ["index", "项目介绍"],
  ["strategy", "目标与战略"],
  ["roadmap", "总体路线"],
  ["architecture", "技术架构"],
  ["experiments", "实验地图"],
  ["projects", "项目状态"],
  ["delivery", "当前交付"],
  ["glossary", "术语与 FAQ"],
];
const viewports = [
  ["desktop", 1440, 1000],
  ["tablet", 1024, 900],
  ["mobile", 390, 844],
];
const mime = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".webp": "image/webp",
  ".woff2": "font/woff2",
};

function serve() {
  return http.createServer((req, res) => {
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
    const target = path.resolve(docsRoot, "." + relative);
    if (!target.startsWith(docsRoot + path.sep) && target !== path.join(docsRoot, "index.html")) {
      res.writeHead(403).end("Forbidden");
      return;
    }
    fs.readFile(target, (error, bytes) => {
      if (error) {
        res.writeHead(404).end("Not found");
        return;
      }
      res.writeHead(200, { "content-type": mime[path.extname(target)] || "application/octet-stream" });
      res.end(bytes);
    });
  });
}

fs.mkdirSync(outputDir, { recursive: true });
const server = serve();
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const base = `http://127.0.0.1:${server.address().port}/`;
const browser = await chromium.launch({
  headless: true,
  executablePath: process.env.CHROME_PATH || undefined,
});
const report = {
  schema_version: 1,
  captured_at: new Date().toISOString(),
  base_commit: process.env.GITHUB_SHA || null,
  viewports: viewports.map(([name, width, height]) => ({ name, width, height })),
  routes: [],
};
try {
  for (const [slug, label] of routes) {
    const routeReport = { route: `${slug}.html`, label, viewports: {}, errors: [] };
    for (const [viewportName, width, height] of viewports) {
      const context = await browser.newContext({
        viewport: { width, height },
        deviceScaleFactor: 1,
        reducedMotion: "no-preference",
      });
      const page = await context.newPage();
      page.on("console", (message) => {
        if (message.type() === "error") routeReport.errors.push(`${viewportName}: ${message.text()}`);
      });
      page.on("pageerror", (error) => routeReport.errors.push(`${viewportName}: ${error.message}`));
      await page.goto(base + `${slug}.html`, { waitUntil: "networkidle" });
      await page.waitForFunction(() => document.querySelector("#main")?.innerText.trim().length > 100);
      await page.screenshot({ path: path.join(outputDir, `${slug}-${viewportName}.png`), fullPage: true });
      routeReport.viewports[viewportName] = await page.evaluate(() => {
        const main = document.querySelector("#main");
        const interactive = [...document.querySelectorAll("a,button,input,select,summary,[tabindex]")];
        const headings = [...document.querySelectorAll("h1,h2,h3")].map((el) => ({
          level: Number(el.tagName.slice(1)),
          text: el.textContent.trim().replace(/\s+/g, " ").slice(0, 120),
        }));
        const links = [...document.querySelectorAll("a[href]")].map((a) => a.getAttribute("href"));
        return {
          title: document.title,
          h1: document.querySelector("h1")?.textContent.trim() || "",
          text_length: main.innerText.trim().length,
          scroll_height: document.documentElement.scrollHeight,
          scroll_width: document.documentElement.scrollWidth,
          viewport_width: innerWidth,
          overflow_x: document.documentElement.scrollWidth > innerWidth + 1,
          headings,
          sections: [...main.querySelectorAll(":scope > section, :scope > div > section")].length,
          cards: document.querySelectorAll(".panel,.card,.sp-note-card,.capability-card").length,
          diagrams: document.querySelectorAll(".sp-diagram, svg").length,
          badges: document.querySelectorAll(".badge").length,
          interactive_count: interactive.length,
          search_inputs: document.querySelectorAll('input[type="search"],input[placeholder*="搜索"],input[placeholder*="Search"]').length,
          evidence_links: links.filter((href) => /evidence|04-experiments|github\.com/.test(href || "")).length,
          external_links: links.filter((href) => /^https?:/.test(href || "")).length,
          reduced_motion_rule: matchMedia("(prefers-reduced-motion: reduce)").matches,
        };
      });
      await context.close();
    }
    report.routes.push(routeReport);
  }
} finally {
  await browser.close();
  await new Promise((resolve) => server.close(resolve));
}
fs.writeFileSync(path.join(outputDir, "audit.json"), JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify({
  result: report.routes.some((route) => route.errors.length) ? "ERRORS" : "PASS",
  routes: report.routes.length,
  screenshots: report.routes.length * viewports.length,
  outputDir,
}, null, 2));
