#!/usr/bin/env node
// Headless browser evidence for the C-001 editability lab (c001-edit/index.html).
// Verifies: per-object selection, editing only the selected object, state export, reload + identity check.
//
// Usage (from the repository root, after `cd viewer && npm ci`):
//   node c001-edit/check.mjs [--out-dir c001-edit/evidence] [--chrome <path>]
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
  const candidates = [explicit, process.env.CHROME_PATH, "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/usr/bin/google-chrome", "/usr/bin/chromium"].filter(Boolean);
  for (const c of candidates) if (fs.existsSync(c)) return c;
  throw new Error("No Chrome/Edge executable found; pass --chrome <path>");
}
function startServer() {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [path.join(repoRoot, "console", "server.mjs"), "--port", "0"], { cwd: repoRoot });
    let buf = "";
    const timer = setTimeout(() => { child.kill(); reject(new Error("console server did not start")); }, 15000);
    child.stdout.on("data", (chunk) => { buf += String(chunk); const m = buf.match(/kynorbit console: (http:\/\/\S+)/); if (m) { clearTimeout(timer); resolve({ child, base: new URL(m[1]).origin }); } });
    child.stderr.on("data", (chunk) => { buf += String(chunk); });
    child.on("exit", (code) => { clearTimeout(timer); reject(new Error(`console server exited (${code}): ${buf}`)); });
  });
}

const args = parseArgs(process.argv.slice(2));
fs.mkdirSync(args.outDir, { recursive: true });
const { child, base } = await startServer();
const url = base + "/c001-edit/index.html";
const browser = await chromium.launch({ executablePath: findChrome(args.chrome), headless: true, args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const errors = [];
const checks = [];
page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text().slice(0, 300)); });
page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));
page.on("requestfailed", (r) => errors.push("requestfailed: " + r.url().slice(0, 200) + " " + (r.failure()?.errorText || "")));
const assert = (name, cond, detail = "") => { checks.push({ name, ok: !!cond, detail }); if (!cond) errors.push(`assert failed: ${name} ${detail}`); };
const shot = async (name) => { await page.waitForTimeout(400); await page.screenshot({ path: path.join(args.outDir, name) }); };
const waitStatus = (re, timeout = 60000) => page.waitForFunction((src) => new RegExp(src).test(document.getElementById("status").textContent), re.source, { timeout, polling: 200 });
const setInput = async (id, value) => {
  await page.evaluate(([i, v]) => { const el = document.getElementById(i); el.value = String(v); el.dispatchEvent(new Event("input", { bubbles: true })); }, [id, value]);
};

try {
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await waitStatus(/C-001 T01 · 13 个独立对象/);
  assert("T01 has 13 objects", (await page.locator("#objList .obj").count()) === 13, String(await page.locator("#objList .obj").count()));
  await page.locator('#objList .obj[data-id="table"]').click();
  assert("table selected", (await page.locator("#selInfo").innerText()).includes("table"), "");
  await shot("01-t01-table-selected.png");

  // edit only table: move X, rotate, scale 1.5x, colour
  await setInput("pxn", 3.4);
  await setInput("ryn", 25);
  await setInput("scn", 1.5);
  await page.evaluate(() => { const el = document.getElementById("col"); el.value = "#ff3366"; el.dispatchEvent(new Event("input", { bubbles: true })); });
  await shot("02-t01-table-edited.png");
  await page.locator("#btnExport").click();
  const exported = JSON.parse(await page.locator("#stateBox").inputValue());
  assert("export edited_ids = [table]", JSON.stringify(exported.edited_ids) === '["table"]', JSON.stringify(exported.edited_ids));
  assert("export colour", exported.objects.table.color === "#ff3366", exported.objects.table.color);
  assert("export scale 1.5x", Math.abs(exported.objects.table.scale[0] - 2.1) < 0.01, JSON.stringify(exported.objects.table.scale));

  // reload + apply + identity check
  await page.locator("#btnApply").click();
  await page.waitForFunction(() => window.__C001_EDIT_LAST_CHECK__, null, { timeout: 30000 });
  const check1 = await page.evaluate(() => window.__C001_EDIT_LAST_CHECK__);
  assert("T01 reload check passed", check1.passed === true, JSON.stringify(check1.results));
  assert("T01 check text visible", (await page.locator("#checks").innerText()).includes("重载校验：全部通过"), "");
  await shot("03-t01-reload-verified.png");

  // T04: only table differs from T01
  await page.locator('#tasks button[data-task="T04"]').click();
  await waitStatus(/C-001 T04 · 13 个独立对象/);
  await page.locator('#objList .obj[data-id="table"]').click();
  await setInput("scn", 1.25);
  await page.locator("#btnExport").click();
  await page.locator("#btnApply").click();
  await page.waitForFunction(() => window.__C001_EDIT_LAST_CHECK__ && window.__C001_EDIT_LAST_CHECK__.task_id === "C001-T04", null, { timeout: 30000 });
  const check4 = await page.evaluate(() => window.__C001_EDIT_LAST_CHECK__);
  assert("T04 reload check passed", check4.passed === true, JSON.stringify(check4.results));
  assert("T04 only table changed", check4.results.some((r) => r.ok && r.text.startsWith("T04 只改 table")), "");
  await shot("04-t04-verify.png");

  // T05: 16 objects incl. props; edit prop_plant only
  await page.locator('#tasks button[data-task="T05"]').click();
  await waitStatus(/C-001 T05 · 16 个独立对象/);
  assert("T05 has 16 objects", (await page.locator("#objList .obj").count()) === 16, String(await page.locator("#objList .obj").count()));
  await page.locator('#objList .obj[data-id="prop_plant"]').click();
  await page.evaluate(() => { const el = document.getElementById("col"); el.value = "#33cc66"; el.dispatchEvent(new Event("input", { bubbles: true })); });
  await page.locator("#btnExport").click();
  const exp5 = JSON.parse(await page.locator("#stateBox").inputValue());
  assert("T05 export only prop_plant", JSON.stringify(exp5.edited_ids) === '["prop_plant"]', JSON.stringify(exp5.edited_ids));
  await page.locator("#btnApply").click();
  await page.waitForFunction(() => window.__C001_EDIT_LAST_CHECK__ && window.__C001_EDIT_LAST_CHECK__.task_id === "C001-T05", null, { timeout: 30000 });
  const check5 = await page.evaluate(() => window.__C001_EDIT_LAST_CHECK__);
  assert("T05 reload check passed", check5.passed === true, JSON.stringify(check5.results));
  await shot("05-t05-verify.png");
} catch (e) {
  errors.push("error: " + String(e).slice(0, 300));
  await shot("99-error.png").catch(() => {});
}
await browser.close();
child.kill();
const result = { checked_at: new Date().toISOString(), url, checks, errors };
fs.writeFileSync(path.join(args.outDir, "check-result.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify({ checks: checks.length, passed: checks.filter((c) => c.ok).length, errors }, null, 2));
if (errors.length) process.exit(1);
