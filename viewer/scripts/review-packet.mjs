#!/usr/bin/env node
// Capture a reproducible multi-view VS2-04 human review packet for a real scene package.
// Read-only against the package; uses local Chrome/Edge via playwright-core; no browser download.
import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";
import { createViewerServer } from "../server/serve.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const viewerRoot = path.resolve(here, "..");

const FUSED_ASSET_ID = "r001-delivery-area-independent-2400-fused";
const POISSON_ASSET_ID = "r001-delivery-area-independent-2400-poisson";
const PREVIEW_ASSET_ID = "r001-delivery-area-independent-2400-poisson-preview";
const POINT_REPORT_ID = "r001-delivery-area-independent-2400-fused-official-eval";
const MESH_REPORT_ID = "r001-delivery-area-independent-2400-poisson-diagnostics";

function parseArgs(argv) {
  const args = {
    candidate: false,
    outDir: path.join(viewerRoot, "evidence", "vs001-runtime-scene", "review-packet"),
  };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--package-root") args.packageRoot = argv[++i];
    else if (argv[i] === "--out-dir") args.outDir = argv[++i];
    else if (argv[i] === "--chrome") args.chrome = argv[++i];
    else if (argv[i] === "--dist-dir") args.distDir = path.resolve(argv[++i]);
    else if (argv[i] === "--candidate") args.candidate = true;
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

function sha256Buffer(buffer) {
  return crypto.createHash("sha256").update(buffer).digest("hex");
}

function sha256File(filePath) {
  return sha256Buffer(fs.readFileSync(filePath));
}

async function readState(page) {
  return page.evaluate(() => JSON.parse(JSON.stringify(window.__KYNORBIT_STATE__ ?? null)));
}

async function waitFrames(page, count = 3) {
  await page.evaluate(
    (frameCount) =>
      new Promise((resolve) => {
        let remaining = frameCount;
        const step = () => {
          remaining -= 1;
          if (remaining <= 0) resolve(null);
          else requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      }),
    count,
  );
}

async function waitForReady(page) {
  await page.waitForFunction(
    () => window.__KYNORBIT_STATE__ && window.__KYNORBIT_STATE__.status !== "loading",
    null,
    { timeout: 180000, polling: 200 },
  );
  await page.waitForFunction(() => window.__KYNORBIT_STATE__.performanceReady === true, null, {
    timeout: 60000,
    polling: 200,
  });
}

function attachConsoleCapture(page, errors) {
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  page.on("pageerror", (error) => errors.push(String(error)));
}

async function collectGlInfo(page) {
  return page.evaluate(() => {
    const canvas = document.createElement("canvas");
    const gl = canvas.getContext("webgl2");
    if (!gl) return null;
    const debug = gl.getExtension("WEBGL_debug_renderer_info");
    return {
      version: gl.getParameter(gl.VERSION),
      vendor: debug ? gl.getParameter(debug.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
      renderer: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
    };
  });
}

function summarizeQualityReport(report) {
  return {
    report_id: report.report_id,
    subject_asset_id: report.subject_asset_id,
    evaluated_representation: report.evaluated_representation,
    evaluation_method: report.evaluation_method,
    reference: report.reference,
    metrics: report.metrics.map((metric) => ({
      name: metric.name,
      value: metric.value,
      unit: metric.unit ?? null,
      tolerance: metric.tolerance ?? null,
      metric_family: metric.metric_family,
    })),
    known_limitations: report.known_limitations,
    automated_visual_review: report.automated_visual_review,
    human_acceptance: report.human_acceptance,
  };
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.packageRoot) throw new Error("--package-root is required");
  const packageRoot = path.resolve(args.packageRoot);
  const outDir = path.resolve(args.outDir);
  fs.mkdirSync(outDir, { recursive: true });

  const requiredFiles = [
    "scene.json",
    "runtime-scene.json",
    "reports/quality-pointcloud.json",
    "reports/quality-mesh.json",
    "assets/independent-2400-fused.ply",
    "assets/independent-2400-poisson.ply",
    "assets/independent-2400-poisson-preview.glb",
  ];
  for (const relativePath of requiredFiles) {
    assert.ok(fs.existsSync(path.join(packageRoot, relativePath)), `missing package file: ${relativePath}`);
  }

  const sceneBytes = fs.readFileSync(path.join(packageRoot, "scene.json"));
  const runtimeBytes = fs.readFileSync(path.join(packageRoot, "runtime-scene.json"));
  const sceneDoc = JSON.parse(sceneBytes.toString("utf8"));
  const runtimeDoc = JSON.parse(runtimeBytes.toString("utf8"));
  const pointReport = JSON.parse(fs.readFileSync(path.join(packageRoot, "reports", "quality-pointcloud.json"), "utf8"));
  const meshReport = JSON.parse(fs.readFileSync(path.join(packageRoot, "reports", "quality-mesh.json"), "utf8"));
  const sceneSha = sha256Buffer(sceneBytes);
  const runtimeSha = sha256Buffer(runtimeBytes);

  assert.equal(runtimeDoc.source.scene_manifest_uri, "scene.json");
  assert.equal(runtimeDoc.source.scene_manifest_sha256, sceneSha, "runtime-scene source hash mismatch");
  assert.equal(runtimeDoc.source.source_scene_id, sceneDoc.scene_id);
  assert.equal(runtimeDoc.coordinate_system.up_axis, "+Y");
  assert.equal(runtimeDoc.coordinate_system.unit, "m");
  assert.equal(runtimeDoc.scale_status, "METRIC_VERIFIED");
  assert.equal(pointReport.evaluated_representation, "point_cloud");
  assert.equal(pointReport.subject_asset_id, FUSED_ASSET_ID);
  assert.equal(meshReport.evaluated_representation, "mesh");
  assert.equal(meshReport.subject_asset_id, POISSON_ASSET_ID);
  assert.equal(pointReport.human_acceptance, "PENDING");
  assert.equal(meshReport.human_acceptance, "PENDING");

  const chromePath = findChrome(args.chrome);
  const distDir = args.distDir ?? path.join(viewerRoot, "dist");
  const server = createViewerServer({ packageRoot, distDir });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  const url = `http://127.0.0.1:${port}/?package=/package/`;

  const browser = await chromium.launch({
    executablePath: chromePath,
    headless: true,
    args: [
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--enable-precise-memory-info",
      ...(process.platform === "win32"
        ? ["--use-angle=d3d11"]
        : ["--no-sandbox", "--disable-dev-shm-usage", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]),
    ],
  });

  const browserVersion = await browser.version();
  const captures = [];
  const consoleErrors = [];
  let glInfo = null;
  let runtimeStateSummary = null;
  let gridReference = null;
  let qualityTableLayout = null;
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    const page = await context.newPage();
    attachConsoleCapture(page, consoleErrors);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    await waitForReady(page);

    const state = await readState(page);
    assert.equal(state.status, "ready", `viewer not ready: ${JSON.stringify(state.errors)}`);
    assert.equal(state.webgl2, true, "WebGL2 not initialized");
    assert.deepEqual(state.errors, []);
    assert.equal(state.runtimeScene?.status, "loaded", "Runtime Scene not loaded");
    assert.equal(state.runtimeScene?.sceneVersion, "v0001");
    assert.equal(state.runtimeScene?.objectCount, 3);
    assert.equal(state.runtimeScene?.scaleStatus, "METRIC_VERIFIED");
    assert.equal(state.runtimeScene?.upAxis, "+Y");
    assert.equal(state.qualityReportCount, 2);
    assert.equal(state.referenceGrid?.enabled, false, "reference grid must be off by default");
    assert.equal(state.referenceGrid?.isSceneAsset, false, "reference grid must not be a scene asset");
    const assetStatus = Object.fromEntries(state.assets.map((asset) => [asset.assetId, asset.status]));
    assert.equal(assetStatus[FUSED_ASSET_ID], "loaded");
    assert.equal(assetStatus[POISSON_ASSET_ID], "unsupported");
    assert.equal(assetStatus[PREVIEW_ASSET_ID], "loaded");
    glInfo = await collectGlInfo(page);

    async function setView(view) {
      await page.evaluate((name) => window.__KYNORBIT_VIEW__.setView(name), view);
    }

    async function setLayer(assetId, checked, expectedVisibleObjects) {
      const checkbox = page.locator(`#layers .layer[data-asset-id="${assetId}"] input[type=checkbox]`);
      assert.equal(await checkbox.count(), 1, `layer checkbox not found: ${assetId}`);
      await checkbox.setChecked(checked);
      await page.waitForFunction(
        (expected) => window.__KYNORBIT_STATE__.visibleObjectCount === expected,
        expectedVisibleObjects,
        { timeout: 15000, polling: 100 },
      );
      assert.equal(await checkbox.isChecked(), checked, `layer checkbox state mismatch: ${assetId}`);
      const expectedLabel = checked ? "visible" : "hidden";
      const rows = await page.locator(".runtime-object-list li .meta").allInnerTexts();
      const matching = rows.filter((text) => text.includes(`· asset ${assetId} ·`));
      assert.ok(matching.length >= 1, `Runtime Scene row not found for ${assetId}`);
      for (const text of matching) {
        assert.ok(text.endsWith(`· ${expectedLabel}`), `Runtime Scene visibility out of sync for ${assetId}: ${text}`);
      }
    }

    async function setGrid(enabled) {
      const checkbox = page.locator("#toggle-grid");
      assert.equal(await checkbox.count(), 1, "reference grid toggle missing");
      await checkbox.setChecked(enabled);
      await page.waitForFunction(
        (expected) => window.__KYNORBIT_STATE__.referenceGrid?.enabled === expected,
        enabled,
        { timeout: 10000, polling: 100 },
      );
    }

    async function capture3d(fileName, description, extra) {
      await page.evaluate(() => {
        const sidebar = document.querySelector("#sidebar");
        if (sidebar) sidebar.scrollTop = 0;
      });
      await waitFrames(page, 4);
      await page.waitForTimeout(120);
      const filePath = path.join(outDir, fileName);
      await page.screenshot({ path: filePath });
      const shotState = await readState(page);
      const axisDepthClasses = await page.evaluate(() =>
        Object.fromEntries(
          [...document.querySelectorAll("#axis-gizmo [data-axis]")].map((axis) => [
            axis.getAttribute("data-axis"),
            axis.querySelector(".axis-depth-marker")?.className?.baseVal ?? "",
          ]),
        ),
      );
      assert.equal(shotState.status, "ready", `${fileName}: viewer not ready`);
      assert.deepEqual(shotState.errors, [], `${fileName}: viewer state errors`);
      assert.deepEqual(consoleErrors, [], `${fileName}: console errors`);
      if (extra.view === "back") {
        assert.ok(axisDepthClasses.z.includes("away"), `${fileName}: back +Z axis must use away marker`);
      }
      captures.push({
        file: fileName,
        description,
        context: "view3d",
        view: extra.view,
        layers: extra.layers,
        grid: extra.grid ?? shotState.referenceGrid?.enabled ?? null,
        visibleObjectCount: shotState.visibleObjectCount,
        camera: shotState.camera,
        runtimeScene: shotState.runtimeScene,
        referenceGrid: shotState.referenceGrid ?? null,
        axisDepthClasses,
        screenshotBytes: fs.statSync(filePath).size,
        screenshotSha256: sha256File(filePath),
      });
    }

    // 1) Overview: point cloud + GLB preview both visible (default fit iso view).
    await setView("iso");
    await capture3d("01-overview-both-iso.png", "总览：点云 + 派生 GLB 预览同时显示（等轴视角，含侧栏 Scene/Runtime Scene/Layers）", {
      view: "iso",
      layers: { fused_point_cloud: true, glb_preview: true },
    });

    // 2) Point cloud only: hide GLB preview.
    await setLayer(PREVIEW_ASSET_ID, false, 2);
    for (const view of ["front", "right", "top", "iso"]) {
      await setView(view);
      await capture3d(
        `02-pointcloud-${view}.png`,
        `仅点云（隐藏 GLB 预览）· ${view} 视角：观察孔洞、漂浮点、边界缺失与噪声`,
        { view, layers: { fused_point_cloud: true, glb_preview: false } },
      );
    }

    // 3) GLB preview only: hide point cloud, show GLB preview.
    await setLayer(PREVIEW_ASSET_ID, true, 3);
    await setLayer(FUSED_ASSET_ID, false, 2);
    for (const view of ["front", "right", "top", "iso"]) {
      await setView(view);
      await capture3d(
        `03-glb-${view}.png`,
        `仅派生 GLB 预览（隐藏点云）· ${view} 视角：观察表面连续性、孔洞、膨胀、异常网格与裁剪边界`,
        { view, layers: { fused_point_cloud: false, glb_preview: true } },
      );
    }

    // 4) Both layers again for alignment comparison (same framing as single-layer views).
    await setLayer(FUSED_ASSET_ID, true, 3);
    const bothViews = args.candidate ? ["front", "right", "top", "iso", "back"] : ["front", "right", "top", "iso"];
    for (const view of bothViews) {
      await setView(view);
      if (view === "back") {
        const backAxes = (await readState(page)).referenceAxes;
        assert.ok(backAxes?.screenDirections?.z?.depth < -0.9, "back view must make +Z point away");
      }
      await capture3d(
        `04-both-${view}.png`,
        `双层对照（点云 + GLB 预览同时显示）· ${view} 视角：观察平移/旋转/尺度是否对齐`,
        { view, layers: { fused_point_cloud: true, glb_preview: true } },
      );
    }

    // 7) Reference grid on/off comparison at identical camera (both layers visible).
    gridReference = {
      defaultEnabled: false,
      toggleSelector: "#toggle-grid",
      layerCardCountBefore: await page.locator("#layers .layer").count(),
      layerCardCountWithGrid: null,
      visibleObjectCountBefore: null,
      visibleObjectCountWithGrid: null,
      runtimeSceneObjectCountWithGrid: null,
      qualityReportCountWithGrid: null,
      gridState: null,
      captures: [],
    };
    for (const view of ["iso", "top"]) {
      await setView(view);
      await setGrid(false);
      const beforeState = await readState(page);
      gridReference.visibleObjectCountBefore = beforeState.visibleObjectCount;
      await capture3d(
        `07-grid-off-both-${view}.png`,
        `参考网格关闭（默认）· 双层 · ${view} 视角：网格默认关闭，不遮挡重建资产`,
        { view, layers: { fused_point_cloud: true, glb_preview: true }, grid: false },
      );
      await setGrid(true);
      const gridState = await readState(page);
      assert.equal(gridState.referenceGrid?.enabled, true, "reference grid did not turn on");
      assert.equal(gridState.visibleObjectCount, beforeState.visibleObjectCount, "reference grid changed visibleObjectCount");
      assert.equal(gridState.runtimeScene?.objectCount, 3, "reference grid changed Runtime Scene object count");
      assert.equal(gridState.qualityReportCount, 2, "reference grid changed quality report count");
      assert.equal(
        await page.locator("#layers .layer").count(),
        gridReference.layerCardCountBefore,
        "reference grid created a layer card",
      );
      gridReference.visibleObjectCountWithGrid = gridState.visibleObjectCount;
      gridReference.runtimeSceneObjectCountWithGrid = gridState.runtimeScene?.objectCount ?? null;
      gridReference.qualityReportCountWithGrid = gridState.qualityReportCount;
      gridReference.layerCardCountWithGrid = await page.locator("#layers .layer").count();
      gridReference.gridState = gridState.referenceGrid;
      await capture3d(
        `07-grid-on-both-${view}.png`,
        `参考网格开启（1 m 单元格，位于场景最低包围面）· 双层 · ${view} 视角：仅作空间参考，不是 Scene Asset，不参与对象数量/质量统计`,
        { view, layers: { fused_point_cloud: true, glb_preview: true }, grid: true },
      );
      const offCapture = captures[captures.length - 2];
      const onCapture = captures[captures.length - 1];
      assert.notEqual(
        onCapture.screenshotSha256,
        offCapture.screenshotSha256,
        `reference grid on/off screenshots must differ (${view})`,
      );
      gridReference.captures.push({
        view,
        off: offCapture.file,
        on: onCapture.file,
        offSha256: offCapture.screenshotSha256,
        onSha256: onCapture.screenshotSha256,
      });
    }
    await setGrid(false);
    const gridStateAfterReset = await readState(page);
    assert.equal(gridStateAfterReset.referenceGrid?.enabled, false, "reference grid did not reset to off");

    runtimeStateSummary = await readState(page);
    await context.close();

    if (args.candidate) {
      const axisContext = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        deviceScaleFactor: 2,
      });
      const axisPage = await axisContext.newPage();
      const axisConsoleErrors = [];
      attachConsoleCapture(axisPage, axisConsoleErrors);
      await axisPage.goto(url, { waitUntil: "domcontentloaded" });
      await waitForReady(axisPage);
      await axisPage.evaluate(() => window.__KYNORBIT_VIEW__.setView("back"));
      await waitFrames(axisPage, 4);
      await axisPage.waitForTimeout(120);
      const axisState = await readState(axisPage);
      assert.ok(axisState.referenceAxes?.screenDirections?.z?.depth < -0.9, "candidate axis detail: +Z must point away");
      const axisDepthClasses = await axisPage.evaluate(() =>
        Object.fromEntries(
          [...document.querySelectorAll("#axis-gizmo [data-axis]")].map((axis) => [
            axis.getAttribute("data-axis"),
            axis.querySelector(".axis-depth-marker")?.className?.baseVal ?? "",
          ]),
        ),
      );
      assert.ok(axisDepthClasses.z.includes("away"), "candidate axis detail: Z marker must use away class");
      const axisPath = path.join(outDir, "08-candidate-back-axis.png");
      await axisPage.locator("#axis-gizmo").screenshot({ path: axisPath });
      assert.deepEqual(axisConsoleErrors, [], "candidate axis detail: console errors");
      captures.push({
        file: "08-candidate-back-axis.png",
        description: "back 视角轴细节（2×）：+X 与 +Y 为 in-plane，+Z 为虚线空心 away 圆环",
        context: "axis-detail",
        view: "back",
        layers: { fused_point_cloud: true, glb_preview: true },
        grid: axisState.referenceGrid?.enabled ?? null,
        viewport: { width: 1440, height: 900, deviceScaleFactor: 2 },
        axisDepthClasses,
        screenshotBytes: fs.statSync(axisPath).size,
        screenshotSha256: sha256File(axisPath),
      });
      await axisContext.close();
    }

    // 5/6) Metadata and quality panels on a tall viewport so the whole sidebar is visible at 2x scale.
    const panelContext = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
    const panelPage = await panelContext.newPage();
    const panelConsoleErrors = [];
    attachConsoleCapture(panelPage, panelConsoleErrors);
    await panelPage.goto(url, { waitUntil: "domcontentloaded" });
    await waitForReady(panelPage);
    const panelState = await readState(panelPage);
    assert.equal(panelState.status, "ready");
    assert.deepEqual(panelState.errors, []);
    assert.equal(panelState.runtimeScene?.status, "loaded");

    let tallHeight = 1200;
    for (let attempt = 0; attempt < 3; attempt += 1) {
      const metrics = await panelPage.evaluate(() => {
        const sidebar = document.querySelector("#sidebar");
        const topbar = document.querySelector("#topbar");
        return {
          topbarHeight: topbar.getBoundingClientRect().height,
          sidebarScrollHeight: sidebar.scrollHeight,
          sidebarClientHeight: sidebar.clientHeight,
        };
      });
      if (metrics.sidebarScrollHeight <= metrics.sidebarClientHeight + 2) break;
      tallHeight = Math.min(4200, Math.ceil(metrics.topbarHeight + metrics.sidebarScrollHeight + 24));
      await panelPage.setViewportSize({ width: 1280, height: tallHeight });
      await waitFrames(panelPage, 2);
      await panelPage.waitForTimeout(150);
    }
    await panelPage.evaluate(() => {
      const sidebar = document.querySelector("#sidebar");
      if (sidebar) sidebar.scrollTop = 0;
    });
    await waitFrames(panelPage, 2);

    // Quality report tables must fit inside their card (no clipped Family column).
    qualityTableLayout = await panelPage.evaluate(() => {
      const cards = [...document.querySelectorAll(".quality-report")];
      return cards.map((card) => {
        const rect = card.getBoundingClientRect();
        const style = getComputedStyle(card);
        const contentRight = rect.right - parseFloat(style.paddingRight) - parseFloat(style.borderRightWidth);
        const cells = [...card.querySelectorAll("th, td")];
        const maxCellRight = Math.max(...cells.map((cell) => cell.getBoundingClientRect().right));
        const rows = [...card.querySelectorAll("tbody tr")];
        return {
          report_id: card.dataset.reportId,
          clientWidth: card.clientWidth,
          scrollWidth: card.scrollWidth,
          contentRight: Math.round(contentRight * 100) / 100,
          maxCellRight: Math.round(maxCellRight * 100) / 100,
          overflowPx: Math.round((maxCellRight - contentRight) * 100) / 100,
          familyColumn: rows.map((row) => {
            const cell = row.querySelector("td:nth-child(5)");
            return { text: cell.textContent, clientWidth: cell.clientWidth, scrollWidth: cell.scrollWidth };
          }),
        };
      });
    });
    assert.equal(qualityTableLayout.length, 2, "expected two quality report cards");
    for (const layout of qualityTableLayout) {
      assert.ok(
        layout.scrollWidth <= layout.clientWidth + 1,
        `${layout.report_id}: quality report card overflows horizontally`,
      );
      assert.ok(layout.overflowPx <= 1, `${layout.report_id}: quality table content clipped by ${layout.overflowPx}px`);
      for (const cell of layout.familyColumn) {
        assert.ok(
          cell.scrollWidth <= cell.clientWidth + 1,
          `${layout.report_id}: Family cell overflows: ${cell.text}`,
        );
      }
    }

    async function capturePanel(fileName, description, options) {
      await waitFrames(panelPage, 2);
      const filePath = path.join(outDir, fileName);
      if (options.locator) await options.locator.screenshot({ path: filePath });
      else if (options.clip) await panelPage.screenshot({ path: filePath, clip: options.clip });
      else await panelPage.screenshot({ path: filePath });
      const shotState = await readState(panelPage);
      assert.equal(shotState.status, "ready");
      assert.deepEqual(panelConsoleErrors, [], `${fileName}: console errors`);
      captures.push({
        file: fileName,
        description,
        context: "panels",
        view: null,
        layers: { fused_point_cloud: true, glb_preview: true },
        grid: shotState.referenceGrid?.enabled ?? null,
        viewport: { width: 1280, height: tallHeight, deviceScaleFactor: 2 },
        screenshotBytes: fs.statSync(filePath).size,
        screenshotSha256: sha256File(filePath),
      });
    }

    const coordClip = await panelPage.evaluate(() => {
      const sidebar = document.querySelector("#sidebar");
      const sections = sidebar.querySelectorAll(":scope > section");
      const sidebarBox = sidebar.getBoundingClientRect();
      const firstBox = sections[0].getBoundingClientRect();
      const secondBox = sections[1].getBoundingClientRect();
      const pad = 4;
      return {
        x: Math.max(0, Math.floor(sidebarBox.x)),
        y: Math.max(0, Math.floor(firstBox.top - pad)),
        width: Math.ceil(sidebarBox.width),
        height: Math.ceil(secondBox.bottom - firstBox.top + pad * 2),
      };
    });
    await capturePanel(
      "05-coordinate-scale-panels.png",
      "坐标与尺度面板：Scene 源 +Z-up / m；Runtime Scene v0001 · METRIC_VERIFIED · +Y-up / m · Scale source（含 scan_alignment.mlp 依据）",
      { clip: coordClip },
    );

    const pointCard = panelPage.locator(`.quality-report[data-report-id="${POINT_REPORT_ID}"]`);
    const meshCard = panelPage.locator(`.quality-report[data-report-id="${MESH_REPORT_ID}"]`);
    assert.equal(await pointCard.count(), 1, "point-cloud quality report card missing");
    assert.equal(await meshCard.count(), 1, "mesh quality report card missing");
    await capturePanel(
      "06-quality-pointcloud.png",
      "质量证据（一）：fused point cloud 的 ETH3D 官方点云评价报告（F1/Accuracy/Completeness 仅属于 fused point cloud；Human acceptance PENDING）",
      { locator: pointCard },
    );
    await capturePanel(
      "06-quality-mesh.png",
      "质量证据（二）：Poisson mesh 诊断报告（仅网格拓扑/几何诊断，不是 ETH3D F1，不得标给 Mesh；Human acceptance PENDING）",
      { locator: meshCard },
    );
    if (args.candidate) {
      const layersPanel = panelPage.locator("#layers");
      assert.equal(
        await layersPanel.locator(".layer-display-controls").count(),
        2,
        "candidate layer panel must contain both renderable layer-control cards",
      );
      await capturePanel(
        "08-candidate-layers.png",
        "候选图层控件面板：fused 点云与派生 GLB 同时显示透明度、颜色覆盖和 Reset display；Reset 仅恢复 Viewer 初次加载后的外观",
        { locator: layersPanel },
      );
    }
    assert.deepEqual(panelConsoleErrors, [], "panel capture console errors");
    await panelContext.close();
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }

  assert.deepEqual(consoleErrors, [], "console errors during review packet capture");
  const validationPath = path.join(outDir, "package-validation.json");
  const captureSummary = {
    schema_version: 1,
    kind: "vs001_review_packet_capture",
    generated_at: new Date().toISOString(),
    package_root: packageRoot,
    viewer_dist: distDir,
    chrome: {
      executable_path: chromePath,
      browser_version: browserVersion,
      headless: true,
      platform: process.platform,
      node: process.version,
    },
    gl_info: glInfo,
    view_definitions: {
      note: "Camera position offset directions from the scene target in Runtime Scene coordinates (+Y-up, unit m). Framing uses the bounds of all loaded objects so layer visibility toggles keep the same camera.",
      directions: {
        iso: [1, 0.75, 1],
        front: [0, 0, 1],
        right: [1, 0, 0],
        top: [0, 1, 0.05],
        ...(args.candidate ? { back: [0, 0, -1] } : {}),
      },
    },
    layers: {
      fused_point_cloud_asset_id: FUSED_ASSET_ID,
      glb_preview_asset_id: PREVIEW_ASSET_ID,
      native_poisson_ply_asset_id: POISSON_ASSET_ID,
      native_poisson_ply_note: "unsupported by Viewer v1 (not rendered); listed in Layers panel and Runtime Scene object list",
    },
    coordinate_scale: {
      source_scene: {
        scene_id: sceneDoc.scene_id,
        scene_json_sha256: sceneSha,
        coordinate_system: sceneDoc.coordinate_system,
        rights: sceneDoc.source?.rights ?? null,
      },
      runtime_scene: {
        scene_version: runtimeDoc.version?.scene_version,
        runtime_scene_json_sha256: runtimeSha,
        coordinate_system: runtimeDoc.coordinate_system,
        scale_status: runtimeDoc.scale_status,
        scale_source: runtimeDoc.scale_source,
        object_count: runtimeDoc.objects.length,
        object_translations: [...new Set(runtimeDoc.objects.map((item) => JSON.stringify(item.local_transform.translation)))],
        object_rotations_wxyz: [...new Set(runtimeDoc.objects.map((item) => JSON.stringify(item.local_transform.rotation)))],
        object_scales: [...new Set(runtimeDoc.objects.map((item) => JSON.stringify(item.local_transform.scale)))],
      },
      hash_binding: {
        runtime_source_scene_manifest_sha256: runtimeDoc.source.scene_manifest_sha256,
        matches_scene_json_sha256: runtimeDoc.source.scene_manifest_sha256 === sceneSha,
      },
    },
    quality_reports: {
      point_cloud: summarizeQualityReport(pointReport),
      mesh: summarizeQualityReport(meshReport),
    },
    reference_grid: {
      default_enabled: false,
      is_scene_asset: false,
      counted_in_object_count: false,
      toggle_selector: "#toggle-grid",
      api: "window.__KYNORBIT_VIEW__.setGrid(enabled)",
      description:
        "Display-only reference grid placed at the lowest scene bound (floor reference) with 1 m cells (cell size doubles when the footprint exceeds 100 divisions). Hidden by default; not a Scene Asset; not listed in Layers; excluded from visibleObjectCount, Runtime Scene object count and quality statistics.",
      comparison: gridReference,
    },
    quality_table_layout: qualityTableLayout,
    viewer_state_after_capture: {
      status: runtimeStateSummary.status,
      webgl2: runtimeStateSummary.webgl2,
      runtimeScene: runtimeStateSummary.runtimeScene,
      visibleObjectCount: runtimeStateSummary.visibleObjectCount,
      referenceGrid: runtimeStateSummary.referenceGrid,
      qualityReportCount: runtimeStateSummary.qualityReportCount,
      coldLoadMs: runtimeStateSummary.coldLoadMs,
      fps: runtimeStateSummary.fps,
      frameTimeMs: runtimeStateSummary.frameTimeMs,
      errors: runtimeStateSummary.errors,
      warnings: runtimeStateSummary.warnings,
      assets: runtimeStateSummary.assets.map((asset) => ({
        assetId: asset.assetId,
        status: asset.status,
        bytes: asset.bytes,
        sha256: asset.sha256,
        pointCount: asset.pointCount ?? null,
        vertexCount: asset.vertexCount ?? null,
        triangleCount: asset.triangleCount ?? null,
      })),
    },
    package_validation_file: fs.existsSync(validationPath)
      ? { file: "package-validation.json", sha256: sha256File(validationPath) }
      : null,
    geometry_audit_file: fs.existsSync(path.join(outDir, "ply-glb-consistency-audit.json"))
      ? { file: "ply-glb-consistency-audit.json", sha256: sha256File(path.join(outDir, "ply-glb-consistency-audit.json")) }
      : null,
    captures,
    console_errors: consoleErrors,
  };
  fs.writeFileSync(path.join(outDir, "review-captures.json"), `${JSON.stringify(captureSummary, null, 2)}\n`, "utf8");
  console.log(
    JSON.stringify(
      {
        outDir,
        captures: captures.map((item) => item.file),
        browserVersion,
        glInfo,
        visibleObjectCount: runtimeStateSummary.visibleObjectCount,
      },
      null,
      2,
    ),
  );
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
