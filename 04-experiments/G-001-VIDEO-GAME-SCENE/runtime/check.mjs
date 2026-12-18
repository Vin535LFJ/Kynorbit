#!/usr/bin/env node
// Headless browser evidence for the G-001 M4-A code-native runtime.
// Verifies: scene load, per-object selection/editing, ADR-0014 NON_REAL override + restore,
// state export, reload + identity check, cat state triggers, save/load, 0 console errors.
//
// Usage (from the repository root, after `cd viewer && npm ci`):
//   node 04-experiments/G-001-VIDEO-GAME-SCENE/runtime/check.mjs [--out-dir <dir>] [--chrome <path>]
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "../../../viewer/node_modules/playwright-core/index.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "../../..");
const relativeUrl = path.relative(repoRoot, path.join(here, "index.html")).replaceAll("\\", "/");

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
const url = base + "/" + relativeUrl;
const browser = await chromium.launch({ executablePath: findChrome(args.chrome), headless: true, args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const context = await browser.newContext({ viewport: { width: 1480, height: 920 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const errors = [];
const checks = [];
page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text().slice(0, 300)); });
page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));
page.on("requestfailed", (r) => errors.push("requestfailed: " + r.url().slice(0, 200) + " " + (r.failure()?.errorText || "")));
const assert = (name, cond, detail = "") => { checks.push({ name, ok: !!cond, detail }); if (!cond) errors.push(`assert failed: ${name} ${detail}`); };
const shot = async (name) => { await page.waitForTimeout(450); await page.screenshot({ path: path.join(args.outDir, name) }); };
const waitStatus = (re, timeout = 30000) => page.waitForFunction((src) => new RegExp(src).test(document.getElementById("status").textContent), re.source, { timeout, polling: 200 });
const setInput = async (id, value) => {
  await page.evaluate(([i, v]) => { const el = document.getElementById(i); el.value = String(v); el.dispatchEvent(new Event("input", { bubbles: true })); }, [id, value]);
};

try {
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await waitStatus(/10 objects ready/);
  const objCount = await page.locator("#objList .obj").count();
  assert("11 selectable entries (10 objects + cat)", objCount === 11, String(objCount));
  assert("ADR badge default real", (await page.locator("#adrBadge").innerText()).includes("默认真实纹理"));
  await shot("01-runtime-loaded.png");

  // select cabinet and edit only it
  await page.locator('#objList .obj[data-id="cabinet_wood"]').click();
  assert("cabinet selected", (await page.locator("#selInfo").innerText()).includes("cabinet_wood"));
  await setInput("pxn", 3.4);
  await setInput("ryn", 25);
  await setInput("scn", 1.5);
  await page.evaluate(() => { const el = document.getElementById("col"); el.value = "#ff3366"; el.dispatchEvent(new Event("input", { bubbles: true })); });
  assert("NON_REAL badge after colour override", (await page.locator("#adrBadge").innerText()).includes("NON_REAL"));
  await shot("02-cabinet-edited-adr-override.png");

  await page.locator("#btnExport").click();
  const exported = JSON.parse(await page.locator("#stateBox").inputValue());
  assert("export edited_ids = [cabinet_wood]", JSON.stringify(exported.edited_ids) === '["cabinet_wood"]', JSON.stringify(exported.edited_ids));
  assert("export colour override", exported.objects.cabinet_wood.color === "#ff3366", exported.objects.cabinet_wood.color);
  assert("export scale 1.5", Math.abs(exported.objects.cabinet_wood.scale - 1.5) < 0.001, String(exported.objects.cabinet_wood.scale));
  assert("export keeps 11 object ids", exported.object_ids.length === 11, String(exported.object_ids.length));
  assert("ADR history records NON_REAL override", (await page.locator("#history").innerText()).includes("NON_REAL"));

  // restore real texture for cabinet only
  await page.locator("#btnRestoreReal").click();
  assert("ADR badge back to real after restore", (await page.locator("#adrBadge").innerText()).includes("默认真实纹理"));
  await shot("03-restored-real-texture.png");

  // reload page and apply exported state -> identity check
  await page.reload({ waitUntil: "domcontentloaded" });
  await waitStatus(/10 objects ready/);
  await page.locator("#stateBox").fill(JSON.stringify(exported));
  await page.locator("#btnImport").click();
  await waitStatus(/import identity OK: 11 object_ids match/);
  await page.locator('#objList .obj[data-id="cabinet_wood"]').click();
  assert("reload applied colour", (await page.locator("#col").inputValue()) === "#ff3366");
  await shot("04-reload-identity-ok.png");

  // cat state triggers change flipbook frames
  const frames = [];
  for (const state of ["idle", "walk", "pet", "roll"]) {
    await page.locator(`.stateBtn[data-state="${state}"]`).click();
    await page.waitForTimeout(250);
    frames.push(await page.locator("#view").getAttribute("data-cat-frame"));
    assert(`state trigger ${state}`, (await page.locator("#status").innerText()).includes(`state=${state}`));
  }
  assert("flipbook frames differ across states", new Set(frames).size >= 3, JSON.stringify(frames));
  await shot("05-cat-roll-state.png");

  // view preset + save/load
  await page.locator("#btnOverview").click();
  await shot("06-overview-preset.png");
  await page.locator("#btnSave").click();
  await waitStatus(/saved to localStorage/);
  await page.locator("#btnLoad").click();
  await waitStatus(/import identity OK/);
  assert("save/load round trip", (await page.locator("#status").innerText()).includes("identity OK"));

  assert("no console/page/request errors", errors.length === 0, errors.join(" | "));
} catch (err) {
  errors.push("fatal: " + String(err));
} finally {
  const summary = {
    kind: "g001_m4a_runtime_browser_check",
    url,
    checks,
    passed: checks.filter((c) => c.ok).length,
    total: checks.length,
    errors,
    status: errors.length === 0 ? "PASS" : "FAIL",
  };
  fs.writeFileSync(path.join(args.outDir, "check-result.json"), JSON.stringify(summary, null, 2) + "\n");
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  child.kill();
  process.exit(errors.length === 0 ? 0 : 1);
}
