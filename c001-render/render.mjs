#!/usr/bin/env node
// Fixed-camera/lighting WebGL render evidence for C-001 pilot tasks (TR-008-C).
// Renders T01/T04/T05 x {camera_main, overview} in real headless Chrome via
// playwright-core and writes PNGs + deterministic renders/render-meta.json.
//
// Usage (from the repository root, after `cd viewer && npm ci`):
//   node c001-render/render.mjs [--out-dir <dir>] [--meta <file>] [--chrome <path>]
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "../viewer/node_modules/playwright-core/index.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..");
const suiteDir = path.join(repoRoot, "04-experiments", "C-001-PROCEDURAL-ENVIRONMENT", "TASK-SUITE");
const pilotDir = path.join(suiteDir, "pilot-runs");

const TASKS = ["T01", "T04", "T05"];
const VIEWS = ["camera_main", "overview"];
const VIEWPORT = { width: 1280, height: 720 };

const FIXED_SETTINGS = {
  viewport: VIEWPORT,
  pixel_ratio: 1,
  antialias: true,
  preserve_drawing_buffer: true,
  output_color_space: "srgb",
  tone_mapping: "none",
  background: "#0f1218",
  material_side: "double",
  camera_near: 0.05,
  camera_far: 200.0,
  ambient: { type: "AmbientLight", color: "#ffffff", intensity: 0.35 },
  hemisphere: { type: "HemisphereLight", sky_color: "#ffffff", ground_color: "#404652", intensity: 0.35 },
  point_lights: {
    type: "PointLight",
    color: "#ffffff",
    decay: 0,
    distance: 0,
    note: "One PointLight per task_result.lights entry; position and intensity copied directly from the task spec (no distance attenuation).",
  },
  views: {
    camera_main: "task_result.camera preset: position, target and fov_deg copied directly. View id is camera_main for all tasks; C001-T05's spec preset_id is camera_delivery.",
    overview: {
      description: "Fixed isometric view derived from the axis-aligned bounding box of all task_result.objects.",
      fov_deg: 50.0,
      direction: [1.0, 1.0, 1.0],
      distance_factor: 1.35,
      formula:
        "bounds = union(center - size/2, center + size/2); target = bounds center; " +
        "distance = (max_dim / 2) / tan(fov/2) * distance_factor; position = target + normalize(direction) * distance",
    },
  },
  render_once: true,
};

function parseArgs(argv) {
  const args = {
    outDir: path.join(pilotDir, "renders"),
  };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--out-dir") args.outDir = path.resolve(argv[++i]);
    else if (argv[i] === "--meta") args.meta = path.resolve(argv[++i]);
    else if (argv[i] === "--chrome") args.chrome = argv[++i];
  }
  if (!args.meta) args.meta = path.join(args.outDir, "render-meta.json");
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
  ].filter(Boolean);
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error("No Chrome/Edge executable found; pass --chrome <path>");
}

function startServer() {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [path.join(repoRoot, "console", "server.mjs"), "--port", "0"], { cwd: repoRoot });
    let buf = "";
    const timer = setTimeout(() => { child.kill(); reject(new Error("console server did not start")); }, 15000);
    child.stdout.on("data", (chunk) => {
      buf += String(chunk);
      const match = buf.match(/kynorbit console: (http:\/\/\S+)/);
      if (match) {
        clearTimeout(timer);
        resolve({ child, base: new URL(match[1]).origin });
      }
    });
    child.stderr.on("data", (chunk) => { buf += String(chunk); });
    child.on("exit", (code) => { clearTimeout(timer); reject(new Error(`console server exited (${code}): ${buf}`)); });
  });
}

function sha256Raw(filePath) {
  return crypto.createHash("sha256").update(fs.readFileSync(filePath)).digest("hex");
}

function sha256TextLf(filePath) {
  const normalized = fs.readFileSync(filePath, "utf8").replace(/\r\n/g, "\n");
  return crypto.createHash("sha256").update(normalized, "utf8").digest("hex");
}

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

function toolVersion(packageJsonPath) {
  try {
    return readJson(packageJsonPath).version || null;
  } catch {
    return null;
  }
}

const args = parseArgs(process.argv.slice(2));
fs.mkdirSync(args.outDir, { recursive: true });
const chromePath = findChrome(args.chrome);
const { child, base } = await startServer();

let browser;
const renders = [];
const errors = [];
let chromeVersion = null;

try {
  browser = await chromium.launch({
    executablePath: chromePath,
    headless: true,
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
  });
  chromeVersion = browser.version();
  const context = await browser.newContext({ viewport: VIEWPORT, deviceScaleFactor: 1 });

  for (const taskShort of TASKS) {
    const taskId = `C001-${taskShort}`;
    const packageDir = path.join(pilotDir, taskId);
    const taskResultPath = path.join(packageDir, "task_result.json");
    const taskResult = readJson(taskResultPath);
    const glbPath = path.join(packageDir, taskResult.outputs.asset_glb);
    const inputs = {
      glb: {
        path: path.posix.join("pilot-runs", taskId, taskResult.outputs.asset_glb),
        sha256: sha256Raw(glbPath),
        hash: "sha256-raw",
      },
      task_result: {
        path: path.posix.join("pilot-runs", taskId, "task_result.json"),
        sha256: sha256TextLf(taskResultPath),
        hash: "sha256-utf8-lf",
      },
    };

    for (const viewId of VIEWS) {
      const fileName = `${taskShort}_${viewId}.png`;
      const pngPath = path.join(args.outDir, fileName);
      const consoleErrors = [];
      const pageErrors = [];
      const requestFailures = [];
      const page = await context.newPage();
      page.on("console", (message) => {
        if (message.type() === "error") consoleErrors.push(`console: ${message.text().slice(0, 300)}`);
      });
      page.on("pageerror", (error) => pageErrors.push(`pageerror: ${String(error).slice(0, 300)}`));
      page.on("requestfailed", (request) => {
        requestFailures.push(`requestfailed: ${request.url().slice(0, 200)} ${request.failure()?.errorText || ""}`.trim());
      });

      let state = null;
      try {
        const url = `${base}/c001-render/index.html?task=${taskShort}&view=${viewId}`;
        await page.goto(url, { waitUntil: "domcontentloaded" });
        await page.waitForFunction(
          () => {
            const current = window.__C001_RENDER_STATE__;
            return current && (current.status === "ready" || current.status === "error");
          },
          null,
          { timeout: 60000, polling: 100 },
        );
        state = await page.evaluate(() => JSON.parse(JSON.stringify(window.__C001_RENDER_STATE__)));
        if (state.status !== "ready") {
          errors.push(`${taskId}/${viewId}: render state ${state.status}: ${state.error || "unknown error"}`);
        } else {
          await page.screenshot({ path: pngPath, type: "png", fullPage: false });
        }
      } catch (error) {
        errors.push(`${taskId}/${viewId}: ${String(error).slice(0, 300)}`);
      } finally {
        await page.close();
      }

      let pngBytes = null;
      let pngSha256 = null;
      if (fs.existsSync(pngPath)) {
        const data = fs.readFileSync(pngPath);
        pngBytes = data.length;
        pngSha256 = crypto.createHash("sha256").update(data).digest("hex");
      }

      const renderErrors = [...consoleErrors, ...pageErrors, ...requestFailures];
      if (state?.status === "ready" && renderErrors.length) {
        errors.push(`${taskId}/${viewId}: ${renderErrors.join("; ")}`);
      }
      if (!state || state.status !== "ready" || !pngBytes) {
        errors.push(`${taskId}/${viewId}: missing ready render state or PNG`);
      }

      renders.push({
        task_id: taskId,
        task_short: taskShort,
        view_id: viewId,
        file: `renders/${fileName}`,
        png_bytes: pngBytes,
        png_sha256: pngSha256,
        inputs,
        camera: state ? state.camera : null,
        lights: state ? state.lights : null,
        viewport: VIEWPORT,
        render_state: state,
        console_errors: consoleErrors,
        page_errors: pageErrors,
        request_failures: requestFailures,
      });
      console.log(`rendered ${taskId}/${viewId} -> renders/${fileName} (${pngBytes ?? 0} bytes, ${renderErrors.length} errors)`);
    }
  }
} catch (error) {
  errors.push(`fatal: ${String(error).slice(0, 500)}`);
} finally {
  if (browser) await browser.close();
  child.kill();
}

const rendersOk = renders.filter((render) => render.render_state?.status === "ready" && render.png_bytes && !render.console_errors.length && !render.page_errors.length && !render.request_failures.length).length;
function sha256File(filePath) {
  return crypto.createHash("sha256").update(fs.readFileSync(filePath)).digest("hex");
}
const generatorCommits = new Set(
  TASKS.map((taskShort) => JSON.parse(fs.readFileSync(path.join(pilotDir, `C001-${taskShort}`, "run_report.json"), "utf8")).code_commit),
);
if (generatorCommits.size !== 1) {
  errors.push(`generator code_commit mismatch across pilot run reports: ${[...generatorCommits].join(", ")}`);
}
const generatorCodeCommit = generatorCommits.size === 1 ? [...generatorCommits][0] : null;
const meta = {
  schema_version: 1,
  kind: "c001_visual_render_meta",
  project_id: "KYN-LAB",
  experiment_id: "C-001",
  task_ids: ["TR-008", "BM-010"],
  source: {
    suite_version: "v0.1",
    generator_code_commit: generatorCodeCommit,
    generator_code_commit_source: "pilot-runs/C001-T0{1,4,5}/run_report.json#code_commit",
    suite_manifest: "TASK-SUITE-MANIFEST.json",
    pilot_packages: TASKS.map((taskShort) => `pilot-runs/C001-${taskShort}`),
    harness: {
      render_script: "c001-render/render.mjs",
      render_script_sha256: sha256File(fileURLToPath(import.meta.url)),
      index_html: "c001-render/index.html",
      index_html_sha256: sha256File(path.join(here, "index.html")),
    },
  },
  fixed_settings: FIXED_SETTINGS,
  tool_versions: {
    node: process.version,
    chrome: chromeVersion,
    three: toolVersion(path.join(repoRoot, "viewer", "node_modules", "three", "package.json")),
    playwright_core: toolVersion(path.join(repoRoot, "viewer", "node_modules", "playwright-core", "package.json")),
    platform: process.platform,
    arch: process.arch,
  },
  renders,
  errors,
  summary: {
    tasks: TASKS.length,
    views_per_task: VIEWS.length,
    renders: renders.length,
    renders_ok: rendersOk,
    console_errors: renders.reduce((total, render) => total + render.console_errors.length, 0),
    page_errors: renders.reduce((total, render) => total + render.page_errors.length, 0),
    request_failures: renders.reduce((total, render) => total + render.request_failures.length, 0),
  },
};
fs.mkdirSync(path.dirname(args.meta), { recursive: true });
fs.writeFileSync(args.meta, `${JSON.stringify(meta, null, 2)}\n`, "utf8");
console.log(JSON.stringify({ meta: path.relative(repoRoot, args.meta).split(path.sep).join("/"), summary: meta.summary, errors }, null, 2));
if (errors.length) process.exit(1);
