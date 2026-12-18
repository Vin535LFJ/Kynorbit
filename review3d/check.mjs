#!/usr/bin/env node
// Headless browser evidence for the 3D interactive review page (review3d/index.html).
// Uses the locally installed Chrome/Edge through playwright-core (already a viewer devDependency).
//
// Usage (from the repository root, after building review3d/assets with prepare_review3d.py):
//   node review3d/check.mjs [--out-dir review3d/evidence] [--chrome <path>]
//
// Fails with a non-zero exit code on any console error, page error or failed request.
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "../viewer/node_modules/playwright-core/index.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..");

function parseArgs(argv) {
  const args = { outDir: path.join(here, "evidence") };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--out-dir") args.outDir = path.resolve(argv[++i]);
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
  for (const candidate of candidates) if (fs.existsSync(candidate)) return candidate;
  throw new Error("No Chrome/Edge executable found; pass --chrome <path>");
}

function startServer() {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [path.join(here, "serve.mjs"), "--port", "0"], { cwd: repoRoot });
    let buf = "";
    const timer = setTimeout(() => { child.kill(); reject(new Error("review3d server did not start")); }, 15000);
    child.stdout.on("data", (chunk) => {
      buf += String(chunk);
      const m = buf.match(/review3d server: (http:\/\/\S+)/);
      if (m) { clearTimeout(timer); resolve({ child, url: m[1] }); }
    });
    child.stderr.on("data", (chunk) => { buf += String(chunk); });
    child.on("exit", (code) => { clearTimeout(timer); reject(new Error(`review3d server exited (${code}): ${buf}`)); });
  });
}

const args = parseArgs(process.argv.slice(2));
fs.mkdirSync(args.outDir, { recursive: true });
const assetsDir = path.join(here, "assets");
for (const name of ["gt.ply", "fused1200.ply", "mesh1200.glb"]) {
  if (!fs.existsSync(path.join(assetsDir, name))) {
    console.error(`Missing review3d/assets/${name}. Run kynorbit-lab/scripts/prepare_review3d.py first (see review3d/README.md).`);
    process.exit(2);
  }
}

const { child, url } = await startServer();
const browser = await chromium.launch({
  executablePath: findChrome(args.chrome),
  headless: true,
  args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
});
const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const errors = [];
const pushErr = (s) => { if (errors.length < 40) errors.push(s); else if (errors.length === 40) errors.push("...more errors truncated"); };
page.on("console", (m) => { if (m.type() === "error") pushErr("console: " + m.text().slice(0, 300)); });
page.on("pageerror", (e) => pushErr("pageerror: " + String(e).slice(0, 300)));
page.on("requestfailed", (r) => pushErr("requestfailed: " + r.url().slice(0, 200) + " " + (r.failure()?.errorText || "")));

const status = () => page.locator("#status").innerText();
const waitStatus = (re, timeout = 120000) => page.waitForFunction(
  (src) => new RegExp(src).test(document.getElementById("status").textContent),
  re.source, { timeout, polling: 250 },
);
const shot = async (name) => { await page.waitForTimeout(500); await page.screenshot({ path: path.join(args.outDir, name) }); };
const steps = [];
try {
  const t0 = Date.now();
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await waitStatus(/R-001 · 已加载/);
  steps.push({ step: "r001_default", ms: Date.now() - t0, status: await status() });
  await shot("01-r001-gt-fused.png");

  await page.locator("#chkGT").uncheck();
  await page.locator("#chkFused").uncheck();
  await page.locator("#chkMesh").check();
  await waitStatus(/R-001 · 已加载 mesh/);
  steps.push({ step: "r001_mesh_only", status: await status() });
  await shot("02-r001-mesh-only.png");

  await page.locator("#chkMesh").uncheck();
  await page.locator("#chkGT").check();
  await waitStatus(/R-001 · 已加载 gt(?! \+)/);
  steps.push({ step: "r001_gt_only", status: await status() });
  await shot("03-r001-gt-only.png");

  await page.locator("#chkFused").check();
  await page.locator("#chkMesh").check();
  await waitStatus(/R-001 · 已加载 gt \+ fused \+ mesh/);
  await page.locator("#viewInside").click();
  steps.push({ step: "r001_inside", status: await status() });
  await shot("04-r001-inside.png");

  for (const task of ["T01", "T04", "T05"]) {
    await page.getByRole("button", { name: `C-001 ${task}` }).click();
    await waitStatus(new RegExp(`C-001 ${task} · 有效范围`), 60000);
    steps.push({ step: `c001_${task}`, status: await status() });
    await shot(`05-c001-${task}.png`);
  }
} catch (e) {
  steps.push({ step: "error", error: String(e), status: await status().catch(() => "n/a") });
  await shot("99-error.png").catch(() => {});
}

await browser.close();
child.kill();
const result = { checked_at: new Date().toISOString(), url, steps, errors };
fs.writeFileSync(path.join(args.outDir, "check-result.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify(result, null, 2));
if (errors.length || steps.some((s) => s.step === "error")) process.exit(1);
