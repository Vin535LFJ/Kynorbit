#!/usr/bin/env node
// Headless browser + API check for the unified Kynorbit console (console/index.html).
// Uses the locally installed Chrome/Edge via playwright-core (viewer devDependency).
//
// Usage (from the repository root):
//   node console/check.mjs [--out-dir console/evidence] [--chrome <path>]
//
// Exits non-zero on any console error, page error, failed request or failed assertion.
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
    const child = spawn(process.execPath, [path.join(here, "server.mjs"), "--port", "0"], { cwd: repoRoot });
    let buf = "";
    const timer = setTimeout(() => { child.kill(); reject(new Error("console server did not start")); }, 15000);
    child.stdout.on("data", (chunk) => {
      buf += String(chunk);
      const m = buf.match(/kynorbit console: (http:\/\/\S+)/);
      if (m) { clearTimeout(timer); resolve({ child, url: m[1] }); }
    });
    child.stderr.on("data", (chunk) => { buf += String(chunk); });
    child.on("exit", (code) => { clearTimeout(timer); reject(new Error(`console server exited (${code}): ${buf}`)); });
  });
}

const args = parseArgs(process.argv.slice(2));
fs.mkdirSync(args.outDir, { recursive: true });
const { child, url } = await startServer();
const base = new URL(url).origin;
const browser = await chromium.launch({
  executablePath: findChrome(args.chrome),
  headless: true,
  args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
});
const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const errors = [];
const pushErr = (s) => { if (errors.length < 40) errors.push(s); };
page.on("console", (m) => { if (m.type() === "error") pushErr("console: " + m.text().slice(0, 300)); });
page.on("pageerror", (e) => pushErr("pageerror: " + String(e).slice(0, 300)));
page.on("requestfailed", (r) => pushErr("requestfailed: " + r.url().slice(0, 200) + " " + (r.failure()?.errorText || "")));

const checks = [];
const assert = (name, cond, detail = "") => { checks.push({ name, ok: !!cond, detail }); if (!cond) errors.push(`assert failed: ${name} ${detail}`); };
const shot = async (name) => { await page.waitForTimeout(400); await page.screenshot({ path: path.join(args.outDir, name) }); };

try {
  // API checks
  const api = await (await fetch(base + "/api/state")).json();
  assert("api/state ok", api.kind === "kynorbit_console_state" && api.mode === "READ_ONLY", api.kind);
  assert("api/state has 37 tasks", api.data?.progress?.tasks?.length === 37, String(api.data?.progress?.tasks?.length));
  const postRes = await fetch(base + "/api/state", { method: "POST" });
  assert("POST rejected 405", postRes.status === 405, String(postRes.status));

  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.waitForSelector(".stat .num");

  // overview
  const statNums = await page.locator(".stat .num").allInnerTexts();
  assert("overview shows 22/37", statNums.includes("22/37"), statNums.join(","));
  assert("overview badges", (await page.locator("#badgeTasks").innerText()) === "22/37", await page.locator("#badgeTasks").innerText());
  assert("no WAITING_USER acceptance items", (await page.locator("#badgeAcceptance").innerText()).trim() === "", await page.locator("#badgeAcceptance").innerText());
  await shot("01-overview.png");

  // tasks + filter
  await page.goto(url + "#/tasks", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("#taskBody tr");
  const allRows = await page.locator("#taskBody tr").count();
  assert("tasks rows = 37", allRows === 37, String(allRows));
  await page.fill("#taskSearch", "KF-001");
  await page.waitForTimeout(150);
  const filtered = await page.locator("#taskBody tr").count();
  assert("tasks search KF-001 -> 1 row", filtered === 1, String(filtered));
  await page.fill("#taskSearch", "BM-003");
  await page.waitForTimeout(150);
  const bmRows = await page.locator("#taskBody tr").count();
  assert("tasks search BM-003 -> >=1 row (task + references)", bmRows >= 1, String(bmRows));
  await page.fill("#taskSearch", "");
  await shot("02-tasks.png");

  // benchmark
  await page.goto(url + "#/benchmark", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("table tbody tr");
  assert("benchmark rows", (await page.locator("table tbody tr").count()) >= 7, "");
  await shot("03-benchmark.png");

  // experiments
  await page.goto(url + "#/experiments", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("table tbody tr");
  assert("experiments rows = 7", (await page.locator("table tbody tr").count()) === 7, "");
  await shot("04-experiments.png");

  // datasets
  await page.goto(url + "#/datasets", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("table tbody tr");
  assert("datasets rows = 4", (await page.locator("table tbody tr").count()) === 4, "");
  await shot("05-datasets.png");

  // admin
  await page.goto(url + "#/admin", { waitUntil: "domcontentloaded" });
  await page.waitForSelector(".kv");
  assert("admin read-only note", (await page.locator("#view").innerText()).includes("READ_ONLY"), "");
  await shot("06-admin.png");

  // acceptance iframe
  await page.goto(url + "#/acceptance", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("#view iframe");
  await page.waitForTimeout(1200);
  const accFrame = page.frameLocator("#view iframe");
  const accTitle = await accFrame.locator("h1").first().innerText().catch(() => "");
  assert("acceptance iframe loaded", /人工验收|Kynorbit/i.test(accTitle), accTitle);
  await shot("07-acceptance.png");

  // review3d iframe
  await page.goto(url + "#/review3d", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("#view iframe");
  const r3 = page.frameLocator("#view iframe");
  await r3.locator("#status").waitFor({ timeout: 60000 });
  await page.waitForFunction(() => {
    const f = document.querySelector("#view iframe");
    const t = f?.contentDocument?.getElementById("status")?.textContent || "";
    return /R-001 · 已加载/.test(t);
  }, null, { timeout: 120000, polling: 300 });
  await shot("08-review3d.png");
  assert("review3d iframe loaded", true, "");

  // c001-edit iframe (editability lab)
  await page.goto(url + "#/c001edit", { waitUntil: "domcontentloaded" });
  await page.waitForSelector("#view iframe");
  await page.waitForFunction(() => {
    const f = document.querySelector("#view iframe");
    const t = f?.contentDocument?.getElementById("status")?.textContent || "";
    return /C-001 T01 · 13 个独立对象/.test(t);
  }, null, { timeout: 60000, polling: 300 });
  await shot("09-c001-edit.png");
  assert("c001-edit iframe loaded", true, "");
} catch (e) {
  errors.push("error: " + String(e).slice(0, 300));
  await shot("99-error.png").catch(() => {});
}

await browser.close();
child.kill();
const result = { checked_at: new Date().toISOString(), url, checks, errors };
fs.writeFileSync(path.join(args.outDir, "check-result.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify(result, null, 2));
if (errors.length) process.exit(1);
