#!/usr/bin/env node
// Open a Kynorbit scene package in the built viewer and capture a screenshot + state.
// Uses local Chrome/Edge via playwright-core; no browser download.
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";
import { createViewerServer } from "../server/serve.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const viewerRoot = path.resolve(here, "..");

function parseArgs(argv) {
  const args = { outDir: path.join(viewerRoot, "evidence") };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--package-root") args.packageRoot = argv[++i];
    else if (argv[i] === "--label") args.label = argv[++i];
    else if (argv[i] === "--out-dir") args.outDir = argv[++i];
    else if (argv[i] === "--chrome") args.chrome = argv[++i];
  }
  return args;
}

function findChrome(explicit) {
  const candidates = [
    explicit,
    process.env.CHROME_PATH,
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error("No Chrome/Edge executable found; pass --chrome <path>");
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.packageRoot) throw new Error("--package-root is required");
  const label = args.label ?? path.basename(args.packageRoot);
  const chromePath = findChrome(args.chrome);
  const distDir = path.join(viewerRoot, "dist");
  const server = createViewerServer({ packageRoot: args.packageRoot, distDir });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  const browser = await chromium.launch({
    executablePath: chromePath,
    headless: true,
    args: ["--enable-webgl", "--ignore-gpu-blocklist", ...(process.platform === "win32" ? ["--use-angle=d3d11"] : [])],
  });
  try {
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    const page = await context.newPage();
    const consoleErrors = [];
    page.on("console", (message) => {
      if (message.type() === "error") consoleErrors.push(message.text());
    });
    page.on("pageerror", (error) => consoleErrors.push(String(error)));
    const started = Date.now();
    await page.goto(`http://127.0.0.1:${port}/?package=/package/`, { waitUntil: "domcontentloaded" });
    await page.waitForFunction(
      () => window.__KYNORBIT_STATE__ && window.__KYNORBIT_STATE__.status !== "loading",
      null,
      { timeout: 60000, polling: 200 },
    );
    await page.waitForFunction(() => window.__KYNORBIT_STATE__.performanceReady === true, null, {
      timeout: 30000,
      polling: 200,
    }).catch(() => {});
    const state = await page.evaluate(() => JSON.parse(JSON.stringify(window.__KYNORBIT_STATE__ ?? null)));
    fs.mkdirSync(args.outDir, { recursive: true });
    const screenshotPath = path.join(args.outDir, `${label}.png`);
    await page.screenshot({ path: screenshotPath, fullPage: false });
    const result = {
      label,
      packageRoot: args.packageRoot,
      screenshot: screenshotPath,
      wallTimeMs: Date.now() - started,
      state,
      consoleErrors,
    };
    fs.writeFileSync(path.join(args.outDir, `${label}-state.json`), `${JSON.stringify(result, null, 2)}\n`);
    console.log(JSON.stringify({ label, status: state.status, assets: state.assets.map((a) => [a.assetId, a.status]), qualityReports: state.qualityReportCount, consoleErrors, screenshot: screenshotPath }, null, 2));
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
