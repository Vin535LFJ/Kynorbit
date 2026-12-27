#!/usr/bin/env node
// Automated browser verification for the Kynorbit technical readiness viewer.
// Uses the locally installed Chrome/Edge via playwright-core; no browser download.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";
import { createViewerServer } from "../server/serve.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const viewerRoot = path.resolve(here, "..");
const repoRoot = path.resolve(viewerRoot, "..");

function parseArgs(argv) {
  const args = { outDir: path.join(viewerRoot, "evidence") };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--real-package") args.realPackage = argv[++i];
    else if (argv[i] === "--out-dir") args.outDir = argv[++i];
    else if (argv[i] === "--chrome") args.chrome = argv[++i];
    else if (argv[i] === "--label") args.label = argv[++i];
    else if (argv[i] === "--scale-status") args.scaleStatus = argv[++i];
    else if (argv[i] === "--dist-dir") args.distDir = path.resolve(argv[++i]);
    else if (argv[i] === "--allow-legacy-real") args.allowLegacyReal = true;
  }
  return args;
}

function directorySizeBytes(rootDir) {
  let total = 0;
  for (const entry of fs.readdirSync(rootDir, { withFileTypes: true })) {
    if (entry.isSymbolicLink()) continue;
    const full = path.join(rootDir, entry.name);
    if (entry.isDirectory()) total += directorySizeBytes(full);
    else if (entry.isFile()) total += fs.statSync(full).size;
  }
  return total;
}

function sha256Buffer(buffer) {
  return createHash("sha256").update(buffer).digest("hex");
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

async function startServer(packageRoot, distDir = path.join(viewerRoot, "dist")) {
  const server = createViewerServer({ packageRoot, distDir });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  return { server, url: `http://127.0.0.1:${port}/?package=/package/` };
}

async function waitForState(page, predicate, timeout = 180000) {
  await page.waitForFunction(predicate, null, { timeout, polling: 200 });
}

async function readState(page) {
  return page.evaluate(() => JSON.parse(JSON.stringify(window.__KYNORBIT_STATE__ ?? null)));
}

async function testValidPackage(browser, packageRoot, label, options = {}) {
  const distDir = options.distDir ?? path.join(viewerRoot, "dist");
  const { server, url } = await startServer(packageRoot, distDir);
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const consoleErrors = [];
  const expectedLegacyConsoleErrors = [];
  page.on("console", (message) => {
    if (message.type() !== "error") return;
    const sourceUrl = message.location().url;
    if (!options.requireRuntimeScene && sourceUrl.endsWith("/package/runtime-scene.json")) {
      expectedLegacyConsoleErrors.push({ text: message.text(), sourceUrl });
      return;
    }
    consoleErrors.push(message.text());
  });
  page.on("pageerror", (error) => consoleErrors.push(String(error)));
  try {
    const started = Date.now();
    await page.goto(url, { waitUntil: "domcontentloaded" });
    await waitForState(page, () => window.__KYNORBIT_STATE__ && window.__KYNORBIT_STATE__.status !== "loading");
    let state = await readState(page);
    assert.equal(state.status, "ready", `${label}: unexpected errors ${JSON.stringify(state.errors)}`);
    assert.equal(state.webgl2, true, `${label}: WebGL2 is not initialized`);
    assert.equal(state.errors.length, 0, `${label}: ${JSON.stringify(state.errors)}`);
    await waitForState(page, () => window.__KYNORBIT_STATE__.performanceReady === true, 60000);
    state = await readState(page);

    const loaded = state.assets.filter((asset) => asset.status === "loaded");
    assert.ok(loaded.length >= 2, `${label}: expected at least 2 loaded assets, got ${JSON.stringify(state.assets)}`);
    assert.equal(state.hasPointCloud, true, `${label}: point cloud not loaded`);
    assert.equal(state.hasMesh, true, `${label}: mesh not loaded`);
    assert.equal(state.qualityReportCount, 2, `${label}: quality reports not loaded`);
    if (options.requireRuntimeScene) {
      assert.equal(state.runtimeScene?.status, "loaded", `${label}: Runtime Scene was not loaded`);
      assert.ok(state.runtimeScene.objectCount >= 2, `${label}: Runtime Scene object graph is empty`);
      assert.ok(state.runtimeScene.objectCount >= state.assets.length, `${label}: Runtime Scene object count smaller than scene assets`);
      assert.equal(state.runtimeScene.upAxis, "+Y", `${label}: Runtime Scene is not +Y-up`);
      assert.ok(state.runtimeScene.scaleStatus, `${label}: Runtime Scene scale status missing`);
      if (options.expectedScaleStatus) {
        assert.equal(
          state.runtimeScene.scaleStatus,
          options.expectedScaleStatus,
          `${label}: unexpected Runtime Scene scale status`,
        );
      }
      const runtimeText = await page.locator("#runtime-scene").innerText();
      assert.ok(runtimeText.includes("Scene version"), `${label}: Runtime Scene metadata panel missing`);
      assert.ok(runtimeText.includes(state.runtimeScene.sceneVersion), `${label}: Runtime Scene version missing from panel`);
      assert.ok(runtimeText.includes(state.runtimeScene.scaleStatus), `${label}: Runtime Scene scale status missing from panel`);
      const listedObjects = await page.locator(".runtime-object-list li").count();
      assert.equal(listedObjects, state.runtimeScene.objectCount, `${label}: Runtime Scene object list mismatch`);
      const runtimePanelText = await page.locator("#runtime-scene").innerText();
      assert.ok(runtimePanelText.includes("Visible rendered nodes"), `${label}: Runtime Scene visible rendered node count missing`);
    }

    // Display-only reference axes: clear XYZ labels, camera-coupled, never counted as scene content.
    const axisGizmo = page.locator("#axis-gizmo");
    assert.equal(await axisGizmo.count(), 1, `${label}: reference axis gizmo missing`);
    assert.equal(await axisGizmo.isVisible(), true, `${label}: reference axis gizmo must be visible`);
    assert.equal(state.referenceAxes?.isSceneAsset, false, `${label}: reference axes must not be a scene asset`);
    assert.equal(state.referenceAxes?.countedInObjectCount, false, `${label}: reference axes must not count as objects`);
    assert.deepEqual(state.referenceAxes?.labels, ["X", "Y", "Z"], `${label}: axis labels mismatch`);
    assert.deepEqual(await axisGizmo.locator("text").allTextContents(), ["X", "Y", "Z"], `${label}: rendered axis labels mismatch`);
    const runtimeLoaded = state.runtimeScene?.status === "loaded";
    const expectedAxisContext = runtimeLoaded ? "Runtime" : "Scene";
    assert.equal(
      state.referenceAxes?.context,
      expectedAxisContext,
      `${label}: axis context should follow the active coordinate frame`,
    );
    if (runtimeLoaded) {
      assert.equal(state.runtimeScene?.upAxis, "+Y", `${label}: Runtime Scene must remain +Y-up`);
      assert.equal(state.referenceAxes?.upAxis, state.runtimeScene.upAxis, `${label}: axis up-axis differs from Runtime Scene`);
    } else {
      assert.match(state.referenceAxes?.upAxis ?? "", /^[+-][XYZ]$/, `${label}: Scene axis up-axis missing`);
    }
    const axisCaption = await page.locator("#axis-caption").innerText();
    assert.equal(
      axisCaption,
      `${expectedAxisContext} axes · ${state.referenceAxes?.upAxis} up`,
      `${label}: axis caption mismatch`,
    );
    assert.ok(state.referenceAxes?.screenDirections, `${label}: axis projection state missing`);
    await page.evaluate(() => window.__KYNORBIT_VIEW__.setView("front"));
    await page.waitForTimeout(150);
    const frontAxes = (await readState(page)).referenceAxes;
    assert.ok(Math.abs(frontAxes.screenDirections.x.x - 1) < 0.08, `${label}: front view should place +X right`);
    assert.ok(Math.abs(frontAxes.screenDirections.y.y - 1) < 0.08, `${label}: front view should place +Y up`);
    assert.ok(Math.abs(frontAxes.screenDirections.z.depth - 1) < 0.08, `${label}: front view should place +Z toward viewer`);
    const frontXLine = await axisGizmo.locator('[data-axis="x"] line').evaluate((element) => ({
      x1: Number(element.getAttribute("x1")),
      y1: Number(element.getAttribute("y1")),
      x2: Number(element.getAttribute("x2")),
      y2: Number(element.getAttribute("y2")),
    }));
    const frontYLine = await axisGizmo.locator('[data-axis="y"] line').evaluate((element) => ({
      x1: Number(element.getAttribute("x1")),
      y1: Number(element.getAttribute("y1")),
      x2: Number(element.getAttribute("x2")),
      y2: Number(element.getAttribute("y2")),
    }));
    assert.ok(frontXLine.x2 - frontXLine.x1 > 20, `${label}: front view did not draw +X rightward`);
    assert.ok(Math.abs(frontXLine.y2 - frontXLine.y1) < 2, `${label}: front +X should stay horizontal`);
    assert.ok(frontYLine.y1 - frontYLine.y2 > 20, `${label}: front view did not draw +Y upward`);
    assert.ok(Math.abs(frontYLine.x2 - frontYLine.x1) < 2, `${label}: front +Y should stay vertical`);
    for (const axis of ["x", "y"]) {
      const markerClass = await axisGizmo.locator(`[data-axis="${axis}"] .axis-depth-marker`).getAttribute("class");
      assert.ok(markerClass?.includes("in-plane"), `${label}: front ${axis.toUpperCase()} should be marked in-plane`);
    }
    const frontZMarkerClass = await axisGizmo.locator('[data-axis="z"] .axis-depth-marker').getAttribute("class");
    assert.ok(frontZMarkerClass?.includes("toward"), `${label}: front +Z should be marked toward`);
    await page.evaluate(() => window.__KYNORBIT_VIEW__.setView("top"));
    await page.waitForTimeout(150);
    const topAxes = (await readState(page)).referenceAxes;
    assert.ok(Math.abs(topAxes.screenDirections.y.depth) > 0.9, `${label}: top view should make +Y depth-dominant`);
    assert.notDeepEqual(topAxes.screenDirections, frontAxes.screenDirections, `${label}: axis gizmo did not rotate with camera`);
    const topYMarkerClass = await axisGizmo.locator('[data-axis="y"] .axis-depth-marker').getAttribute("class");
    const expectedDepthClass = topAxes.screenDirections.y.depth >= 0 ? "toward" : "away";
    assert.ok(
      topYMarkerClass?.includes(expectedDepthClass),
      `${label}: depth-dominant +Y marker did not use ${expectedDepthClass}`,
    );
    await page.evaluate(() => window.__KYNORBIT_VIEW__.setView("back"));
    await page.waitForTimeout(150);
    const backAxes = (await readState(page)).referenceAxes;
    assert.ok(backAxes.screenDirections.z.depth < -0.9, `${label}: back view should make +Z point away`);
    const backZMarkerClass = await axisGizmo.locator('[data-axis="z"] .axis-depth-marker').getAttribute("class");
    assert.ok(backZMarkerClass?.includes("away"), `${label}: back +Z should be marked away`);
    await page.evaluate(() => window.__KYNORBIT_VIEW__.setView("iso"));
    await page.waitForTimeout(150);
    const referenceAxes = {
      visible: await axisGizmo.isVisible(),
      isSceneAsset: state.referenceAxes.isSceneAsset,
      countedInObjectCount: state.referenceAxes.countedInObjectCount,
      context: state.referenceAxes.context,
      frameId: state.referenceAxes.frameId,
      upAxis: state.referenceAxes.upAxis,
      labels: state.referenceAxes.labels,
      front: frontAxes.screenDirections,
      top: topAxes.screenDirections,
      back: backAxes.screenDirections,
      restoredIso: (await readState(page)).referenceAxes.screenDirections,
    };

    // Reference grid: display-only helper, hidden by default, never a Scene Asset or counted object.
    assert.equal(state.referenceGrid?.enabled, false, `${label}: reference grid must be off by default`);
    assert.equal(state.referenceGrid?.isSceneAsset, false, `${label}: reference grid must not be a scene asset`);
    assert.equal(state.referenceGrid?.countedInObjectCount, false, `${label}: reference grid must not count as an object`);
    const gridToggle = page.locator("#toggle-grid");
    assert.equal(await gridToggle.count(), 1, `${label}: reference grid toggle missing`);
    assert.equal(await gridToggle.isChecked(), false, `${label}: reference grid toggle must start unchecked`);
    const layersBeforeGrid = await page.locator("#layers .layer").count();
    const gridBefore = {
      visibleObjectCount: state.visibleObjectCount,
      runtimeObjectCount: state.runtimeScene?.objectCount ?? null,
      qualityReportCount: state.qualityReportCount,
      layerCards: layersBeforeGrid,
    };
    await gridToggle.check();
    await page.waitForTimeout(100);
    const stateGridOn = await readState(page);
    assert.equal(stateGridOn.referenceGrid?.enabled, true, `${label}: reference grid did not turn on`);
    assert.ok(stateGridOn.referenceGrid?.sizeMeters >= 2, `${label}: reference grid size missing`);
    assert.equal(
      stateGridOn.visibleObjectCount,
      gridBefore.visibleObjectCount,
      `${label}: reference grid changed visibleObjectCount`,
    );
    assert.equal(
      stateGridOn.runtimeScene?.objectCount ?? null,
      gridBefore.runtimeObjectCount,
      `${label}: reference grid changed Runtime Scene object count`,
    );
    assert.equal(
      stateGridOn.qualityReportCount,
      gridBefore.qualityReportCount,
      `${label}: reference grid changed quality report count`,
    );
    assert.equal(
      await page.locator("#layers .layer").count(),
      layersBeforeGrid,
      `${label}: reference grid created a layer card`,
    );
    await gridToggle.uncheck();
    await page.waitForTimeout(100);
    const stateGridOff = await readState(page);
    assert.equal(stateGridOff.referenceGrid?.enabled, false, `${label}: reference grid did not turn off`);
    const referenceGrid = {
      defaultEnabled: state.referenceGrid.enabled,
      enabledWithGrid: stateGridOn.referenceGrid.enabled,
      enabledAfterToggleOff: stateGridOff.referenceGrid.enabled,
      isSceneAsset: stateGridOn.referenceGrid.isSceneAsset,
      countedInObjectCount: stateGridOn.referenceGrid.countedInObjectCount,
      sizeMeters: stateGridOn.referenceGrid.sizeMeters,
      divisions: stateGridOn.referenceGrid.divisions,
      cellSizeMeters: stateGridOn.referenceGrid.cellSizeMeters,
      position: stateGridOn.referenceGrid.position,
      visibleObjectCountBefore: gridBefore.visibleObjectCount,
      visibleObjectCountWithGrid: stateGridOn.visibleObjectCount,
      visibleObjectCountAfter: stateGridOff.visibleObjectCount,
      runtimeObjectCount: stateGridOn.runtimeScene?.objectCount ?? null,
      qualityReportCount: stateGridOn.qualityReportCount,
      layerCards: layersBeforeGrid,
    };

    // Layer visibility toggle check on a renderable layer (uses runtime-object mappings when present).
    const enabledToggles = page.locator('#layers .layer input[type="checkbox"]:not([disabled])');
    assert.ok((await enabledToggles.count()) >= 1, `${label}: no renderable layer toggle found`);
    const firstToggle = enabledToggles.first();
    const toggleCardAsset = await firstToggle.evaluate((el) => el.closest(".layer")?.dataset.assetId ?? "unknown");
    const visibilityBefore = (await readState(page)).visibleObjectCount;
    assert.ok(Number.isInteger(visibilityBefore) && visibilityBefore >= 1, `${label}: visibleObjectCount not initialized`);
    assert.equal(await firstToggle.isChecked(), true, `${label}: initially visible layer checkbox must be checked`);
    const runtimeItemsForAsset = (assetId) =>
      page.locator(".runtime-object-list li").filter({ hasText: `· asset ${assetId} ·` });
    const runtimeStatusesForAsset = async (assetId) =>
      runtimeItemsForAsset(assetId).locator(".meta").allInnerTexts();

    await firstToggle.uncheck();
    await page.waitForFunction(
      (before) => window.__KYNORBIT_STATE__.visibleObjectCount < before,
      visibilityBefore,
      { timeout: 10000, polling: 50 },
    );
    const visibilityHidden = (await readState(page)).visibleObjectCount;
    assert.ok(visibilityHidden < visibilityBefore, `${label}: layer hide did not reduce visible objects`);
    assert.equal(await firstToggle.isChecked(), false, `${label}: hidden layer checkbox must be unchecked`);
    let hiddenRuntimeStatuses = [];
    if (options.requireRuntimeScene) {
      hiddenRuntimeStatuses = await runtimeStatusesForAsset(toggleCardAsset);
      assert.ok(hiddenRuntimeStatuses.length >= 1, `${label}: no Runtime Scene rows for toggled asset ${toggleCardAsset}`);
      for (const text of hiddenRuntimeStatuses) {
        assert.ok(text.endsWith("· hidden"), `${label}: Runtime Scene row not synced to hidden after layer toggle: ${text}`);
      }
    }
    await firstToggle.check();
    await page.waitForFunction(
      (expected) => window.__KYNORBIT_STATE__.visibleObjectCount === expected,
      visibilityBefore,
      { timeout: 10000, polling: 50 },
    );
    const visibilityRestored = (await readState(page)).visibleObjectCount;
    assert.equal(visibilityRestored, visibilityBefore, `${label}: layer restore did not restore visible objects`);
    assert.equal(await firstToggle.isChecked(), true, `${label}: restored layer checkbox must be checked`);
    let restoredRuntimeStatuses = [];
    if (options.requireRuntimeScene) {
      restoredRuntimeStatuses = await runtimeStatusesForAsset(toggleCardAsset);
      for (const text of restoredRuntimeStatuses) {
        assert.ok(text.endsWith("· visible"), `${label}: Runtime Scene row not restored to visible: ${text}`);
      }
    }

    // Non-rendered assets (unsupported/error) must not claim to be visible renderable objects.
    const unsupportedChecks = [];
    for (const asset of state.assets.filter((entry) => entry.status !== "loaded")) {
      const cardCheckbox = page.locator(`#layers .layer[data-asset-id="${asset.assetId}"] input[type="checkbox"]`);
      if ((await cardCheckbox.count()) > 0) {
        assert.equal(await cardCheckbox.isDisabled(), true, `${label}: non-rendered asset checkbox must be disabled`);
        assert.equal(await cardCheckbox.isChecked(), false, `${label}: non-rendered asset checkbox must be unchecked`);
      }
      const statuses = options.requireRuntimeScene ? await runtimeStatusesForAsset(asset.assetId) : [];
      for (const text of statuses) {
        assert.ok(text.endsWith("· not rendered"), `${label}: non-rendered asset must read 'not rendered': ${text}`);
      }
      unsupportedChecks.push({ assetId: asset.assetId, status: asset.status, runtimeStatuses: statuses });
    }

    const layerVisibility = {
      assetId: toggleCardAsset,
      visibleBefore: visibilityBefore,
      visibleWhenHidden: visibilityHidden,
      visibleAfterRestore: visibilityRestored,
      hiddenRuntimeStatuses,
      restoredRuntimeStatuses,
      nonRenderedAssets: unsupportedChecks,
    };

    // Display-only layer controls: opacity/color changes affect rendering but never scene identity or counts.
    const loadedAssets = state.assets.filter((asset) => asset.status === "loaded");
    for (const asset of loadedAssets) {
      const card = page.locator(`#layers .layer[data-asset-id="${asset.assetId}"]`);
      assert.equal(await card.locator("[data-display-controls]").count(), 1, `${label}: display controls missing for ${asset.assetId}`);
      assert.equal(await card.locator("input[data-display-opacity]").count(), 1, `${label}: opacity control missing for ${asset.assetId}`);
      assert.equal(await card.locator("input[data-display-color]").count(), 1, `${label}: color control missing for ${asset.assetId}`);
      assert.equal(await card.locator("button[data-reset-display]").count(), 1, `${label}: reset control missing for ${asset.assetId}`);
    }
    const pointCloudAsset = loadedAssets.find((asset) => asset.representationType === "point_cloud");
    assert.ok(pointCloudAsset, `${label}: renderable point-cloud asset missing`);
    const displayCard = page.locator(`#layers .layer[data-asset-id="${pointCloudAsset.assetId}"]`);
    const opacityInput = displayCard.locator("input[data-display-opacity]");
    const colorInput = displayCard.locator("input[data-display-color]");
    const resetDisplayButton = displayCard.locator("button[data-reset-display]");
    const opacityOutput = displayCard.locator("output[data-display-opacity-output]");
    const displayBefore = (await readState(page)).layerDisplay?.[pointCloudAsset.assetId];
    assert.ok(displayBefore, `${label}: initial layer display state missing`);
    assert.equal(displayBefore.opacity, 1, `${label}: initial opacity must be 100%`);
    assert.equal(displayBefore.useSourceColors, true, `${label}: source colors must be preserved by default`);
    assert.equal(displayBefore.useSourceOpacity, true, `${label}: source opacity must be preserved by default`);
    await page.waitForTimeout(200);
    const canvasBeforeStyle = await page.locator("#viewport").screenshot();
    const beforeStyleHash = sha256Buffer(canvasBeforeStyle);
    await opacityInput.evaluate((element) => {
      element.value = "55";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await colorInput.evaluate((element) => {
      element.value = "#ff8a4c";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await page.waitForFunction(
      (assetId) => {
        const display = window.__KYNORBIT_STATE__.layerDisplay?.[assetId];
        return display?.opacity === 0.55 && display?.color === "#ff8a4c" && display?.useSourceColors === false;
      },
      pointCloudAsset.assetId,
      { timeout: 10000, polling: 50 },
    );
    const displayStyled = await readState(page);
    assert.equal(displayStyled.visibleObjectCount, visibilityBefore, `${label}: display controls changed visibleObjectCount`);
    assert.equal(displayStyled.runtimeScene?.objectCount ?? null, gridBefore.runtimeObjectCount, `${label}: display controls changed Runtime Scene object count`);
    assert.equal(displayStyled.qualityReportCount, gridBefore.qualityReportCount, `${label}: display controls changed quality report count`);
    assert.equal(await opacityOutput.innerText(), "55%", `${label}: opacity output did not update`);
    await page.waitForTimeout(200);
    const canvasStyled = await page.locator("#viewport").screenshot();
    const styledHash = sha256Buffer(canvasStyled);
    assert.notEqual(styledHash, beforeStyleHash, `${label}: display controls did not change rendered pixels`);
    await resetDisplayButton.click();
    await page.waitForFunction(
      (assetId) => {
        const display = window.__KYNORBIT_STATE__.layerDisplay?.[assetId];
        return display?.opacity === 1 && display?.useSourceColors === true;
      },
      pointCloudAsset.assetId,
      { timeout: 10000, polling: 50 },
    );
    const displayReset = (await readState(page)).layerDisplay?.[pointCloudAsset.assetId];
    assert.equal(displayReset.opacity, 1, `${label}: reset did not restore opacity`);
    assert.equal(displayReset.color, displayBefore.color, `${label}: reset did not restore display color state`);
    assert.equal(displayReset.useSourceColors, true, `${label}: reset did not restore source colors`);
    assert.equal(displayReset.useSourceOpacity, true, `${label}: reset did not restore source opacity`);
    assert.equal(await colorInput.inputValue(), displayBefore.color, `${label}: reset did not restore color input`);
    assert.equal(await opacityOutput.innerText(), "100%", `${label}: reset did not restore opacity output`);
    await page.waitForTimeout(200);
    const canvasReset = await page.locator("#viewport").screenshot();
    const resetHash = sha256Buffer(canvasReset);
    assert.equal(resetHash, beforeStyleHash, `${label}: reset did not restore rendered pixels`);
    const layerDisplay = {
      assetId: pointCloudAsset.assetId,
      initial: displayBefore,
      styled: displayStyled.layerDisplay?.[pointCloudAsset.assetId] ?? null,
      reset: displayReset,
      countsBefore: {
        visibleObjectCount: visibilityBefore,
        runtimeObjectCount: gridBefore.runtimeObjectCount,
        qualityReportCount: gridBefore.qualityReportCount,
      },
      countsStyled: {
        visibleObjectCount: displayStyled.visibleObjectCount,
        runtimeObjectCount: displayStyled.runtimeScene?.objectCount ?? null,
        qualityReportCount: displayStyled.qualityReportCount,
      },
      canvasHashes: { before: beforeStyleHash, styled: styledHash, reset: resetHash },
      renderedPixelsChanged: styledHash !== beforeStyleHash,
    };

    // Exercise the same browser controls on the GLB mesh layer, not only the first point-cloud layer.
    const meshAsset = loadedAssets.find((asset) => asset.nativeFormat === "glb");
    assert.ok(meshAsset, `${label}: renderable GLB mesh asset missing`);
    assert.notEqual(meshAsset.assetId, pointCloudAsset.assetId, `${label}: GLB layer should be distinct from the point-cloud layer`);
    const meshCard = page.locator(`#layers .layer[data-asset-id="${meshAsset.assetId}"]`);
    const meshOpacityInput = meshCard.locator("input[data-display-opacity]");
    const meshColorInput = meshCard.locator("input[data-display-color]");
    const meshResetButton = meshCard.locator("button[data-reset-display]");
    const meshBeforeState = await readState(page);
    const meshBeforeDisplay = meshBeforeState.layerDisplay?.[meshAsset.assetId];
    assert.ok(meshBeforeDisplay, `${label}: initial GLB display state missing`);
    assert.equal(meshBeforeDisplay.useSourceColors, true, `${label}: GLB source colors must be preserved by default`);
    assert.equal(meshBeforeDisplay.useSourceOpacity, true, `${label}: GLB source opacity must be preserved by default`);
    await page.waitForTimeout(200);
    const meshBeforeHash = sha256Buffer(await page.locator("#viewport").screenshot());
    await meshOpacityInput.evaluate((element) => {
      element.value = "45";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await meshColorInput.evaluate((element) => {
      element.value = "#38d6ff";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await page.waitForFunction(
      (assetId) => {
        const display = window.__KYNORBIT_STATE__.layerDisplay?.[assetId];
        return display?.opacity === 0.45 && display?.color === "#38d6ff" && display?.useSourceColors === false;
      },
      meshAsset.assetId,
      { timeout: 10000, polling: 50 },
    );
    const meshStyledState = await readState(page);
    assert.equal(meshStyledState.visibleObjectCount, meshBeforeState.visibleObjectCount, `${label}: GLB styling changed visibleObjectCount`);
    assert.equal(
      meshStyledState.runtimeScene?.objectCount ?? null,
      meshBeforeState.runtimeScene?.objectCount ?? null,
      `${label}: GLB styling changed Runtime Scene object count`,
    );
    assert.equal(meshStyledState.qualityReportCount, meshBeforeState.qualityReportCount, `${label}: GLB styling changed quality report count`);
    await page.waitForTimeout(200);
    const canvasMeshStyled = await page.locator("#viewport").screenshot();
    const meshStyledHash = sha256Buffer(canvasMeshStyled);
    assert.notEqual(meshStyledHash, meshBeforeHash, `${label}: GLB display controls did not change rendered pixels`);
    await meshResetButton.click();
    await page.waitForFunction(
      (assetId) => {
        const display = window.__KYNORBIT_STATE__.layerDisplay?.[assetId];
        return display?.useSourceColors === true && display?.useSourceOpacity === true;
      },
      meshAsset.assetId,
      { timeout: 10000, polling: 50 },
    );
    const meshResetState = await readState(page);
    const meshResetDisplay = meshResetState.layerDisplay?.[meshAsset.assetId];
    assert.equal(meshResetDisplay.color, meshBeforeDisplay.color, `${label}: GLB reset did not restore color state`);
    assert.equal(await meshColorInput.inputValue(), meshBeforeDisplay.color, `${label}: GLB reset did not restore color input`);
    await page.waitForTimeout(200);
    const meshResetHash = sha256Buffer(await page.locator("#viewport").screenshot());
    assert.equal(meshResetHash, meshBeforeHash, `${label}: GLB reset did not restore rendered pixels`);
    const meshLayerDisplay = {
      assetId: meshAsset.assetId,
      initial: meshBeforeDisplay,
      styled: meshStyledState.layerDisplay?.[meshAsset.assetId] ?? null,
      reset: meshResetDisplay,
      countsBefore: {
        visibleObjectCount: meshBeforeState.visibleObjectCount,
        runtimeObjectCount: meshBeforeState.runtimeScene?.objectCount ?? null,
        qualityReportCount: meshBeforeState.qualityReportCount,
      },
      countsStyled: {
        visibleObjectCount: meshStyledState.visibleObjectCount,
        runtimeObjectCount: meshStyledState.runtimeScene?.objectCount ?? null,
        qualityReportCount: meshStyledState.qualityReportCount,
      },
      canvasHashes: { before: meshBeforeHash, styled: meshStyledHash, reset: meshResetHash },
      renderedPixelsChanged: meshStyledHash !== meshBeforeHash,
    };

    // Exercise both renderable layers together, matching the owner's alignment review:
    // style both, reset only the point cloud, then reset the GLB and recover the initial frame.
    const combinedBaselineHash = meshResetHash;
    await opacityInput.evaluate((element) => {
      element.value = "55";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await colorInput.evaluate((element) => {
      element.value = "#ff8a4c";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await meshOpacityInput.evaluate((element) => {
      element.value = "45";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await meshColorInput.evaluate((element) => {
      element.value = "#38d6ff";
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await page.waitForFunction(
      ({ pointAssetId, meshAssetId }) => {
        const point = window.__KYNORBIT_STATE__.layerDisplay?.[pointAssetId];
        const mesh = window.__KYNORBIT_STATE__.layerDisplay?.[meshAssetId];
        return (
          point?.opacity === 0.55 &&
          point?.color === "#ff8a4c" &&
          mesh?.opacity === 0.45 &&
          mesh?.color === "#38d6ff"
        );
      },
      { pointAssetId: pointCloudAsset.assetId, meshAssetId: meshAsset.assetId },
      { timeout: 10000, polling: 50 },
    );
    const combinedStyledState = await readState(page);
    assert.equal(combinedStyledState.visibleObjectCount, meshBeforeState.visibleObjectCount, `${label}: combined styling changed visibleObjectCount`);
    assert.equal(
      combinedStyledState.runtimeScene?.objectCount ?? null,
      meshBeforeState.runtimeScene?.objectCount ?? null,
      `${label}: combined styling changed Runtime Scene object count`,
    );
    assert.equal(combinedStyledState.qualityReportCount, meshBeforeState.qualityReportCount, `${label}: combined styling changed quality report count`);
    await page.waitForTimeout(200);
    const combinedStyledHash = sha256Buffer(await page.locator("#viewport").screenshot());
    assert.notEqual(combinedStyledHash, combinedBaselineHash, `${label}: combined layer styling did not change rendered pixels`);

    await resetDisplayButton.click();
    await page.waitForFunction(
      ({ pointAssetId, meshAssetId }) => {
        const point = window.__KYNORBIT_STATE__.layerDisplay?.[pointAssetId];
        const mesh = window.__KYNORBIT_STATE__.layerDisplay?.[meshAssetId];
        return (
          point?.useSourceColors === true &&
          point?.useSourceOpacity === true &&
          mesh?.opacity === 0.45 &&
          mesh?.color === "#38d6ff"
        );
      },
      { pointAssetId: pointCloudAsset.assetId, meshAssetId: meshAsset.assetId },
      { timeout: 10000, polling: 50 },
    );
    const pointResetCombinedState = await readState(page);
    assert.equal(pointResetCombinedState.layerDisplay?.[meshAsset.assetId]?.opacity, 0.45, `${label}: point-cloud reset changed GLB styling`);
    await page.waitForTimeout(200);
    const pointResetCombinedHash = sha256Buffer(await page.locator("#viewport").screenshot());
    assert.notEqual(pointResetCombinedHash, combinedStyledHash, `${label}: point-cloud-only reset did not change rendered pixels`);
    assert.notEqual(pointResetCombinedHash, combinedBaselineHash, `${label}: point-cloud-only reset unexpectedly cleared GLB styling`);

    await meshResetButton.click();
    await page.waitForFunction(
      ({ pointAssetId, meshAssetId }) => {
        const point = window.__KYNORBIT_STATE__.layerDisplay?.[pointAssetId];
        const mesh = window.__KYNORBIT_STATE__.layerDisplay?.[meshAssetId];
        return (
          point?.useSourceColors === true &&
          point?.useSourceOpacity === true &&
          mesh?.useSourceColors === true &&
          mesh?.useSourceOpacity === true
        );
      },
      { pointAssetId: pointCloudAsset.assetId, meshAssetId: meshAsset.assetId },
      { timeout: 10000, polling: 50 },
    );
    const combinedResetState = await readState(page);
    await page.waitForTimeout(200);
    const combinedResetHash = sha256Buffer(await page.locator("#viewport").screenshot());
    assert.equal(combinedResetHash, combinedBaselineHash, `${label}: combined layer reset did not restore rendered pixels`);
    const combinedLayerDisplay = {
      pointCloudAssetId: pointCloudAsset.assetId,
      meshAssetId: meshAsset.assetId,
      styled: {
        pointCloud: combinedStyledState.layerDisplay?.[pointCloudAsset.assetId] ?? null,
        mesh: combinedStyledState.layerDisplay?.[meshAsset.assetId] ?? null,
      },
      pointCloudResetOnly: {
        pointCloud: pointResetCombinedState.layerDisplay?.[pointCloudAsset.assetId] ?? null,
        mesh: pointResetCombinedState.layerDisplay?.[meshAsset.assetId] ?? null,
      },
      resetBoth: {
        pointCloud: combinedResetState.layerDisplay?.[pointCloudAsset.assetId] ?? null,
        mesh: combinedResetState.layerDisplay?.[meshAsset.assetId] ?? null,
      },
      countsStyled: {
        visibleObjectCount: combinedStyledState.visibleObjectCount,
        runtimeObjectCount: combinedStyledState.runtimeScene?.objectCount ?? null,
        qualityReportCount: combinedStyledState.qualityReportCount,
      },
      canvasHashes: {
        baseline: combinedBaselineHash,
        styledBoth: combinedStyledHash,
        pointCloudResetOnly: pointResetCombinedHash,
        resetBoth: combinedResetHash,
      },
      independentResetVerified:
        pointResetCombinedHash !== combinedStyledHash &&
        pointResetCombinedHash !== combinedBaselineHash &&
        combinedResetHash === combinedBaselineHash,
    };

    const layersText = await page.locator("#layers").innerText();
    const qualityText = await page.locator("#quality").innerText();
    const sceneMetaText = await page.locator("#scene-meta").innerText();
    const axisLegendText = await page.locator(".axis-legend").innerText();
    const displayNoteText = await displayCard.locator(".layer-display-note").innerText();
    assert.ok(sceneMetaText.includes("Coordinate frame"), `${label}: scene metadata missing`);
    assert.ok(layersText.includes("SHA-256") || layersText.includes("Metadata"), `${label}: asset metadata missing`);
    assert.ok(axisLegendText.includes("in-plane"), `${label}: axis legend missing in-plane label`);
    assert.ok(
      displayNoteText.includes("Viewer's initial loaded appearance"),
      `${label}: display note must describe Viewer-loaded Reset semantics`,
    );
    assert.ok(qualityText.includes("Human acceptance"), `${label}: quality metadata missing`);
    assert.ok(qualityText.includes("PENDING"), `${label}: human acceptance must stay PENDING`);

    // Orbit / zoom / pan interaction checks against the real canvas.
    const box = await page.locator("#viewport").boundingBox();
    assert.ok(box, `${label}: canvas bounding box missing`);
    const cx = box.x + box.width * 0.5;
    const cy = box.y + box.height * 0.5;
    const before = await readState(page);
    await page.mouse.move(cx, cy);
    await page.mouse.down();
    await page.mouse.move(cx + 120, cy + 40, { steps: 8 });
    await page.mouse.up();
    await page.waitForTimeout(350);
    const afterOrbit = await readState(page);
    const orbitDelta = Math.hypot(
      afterOrbit.camera.position[0] - before.camera.position[0],
      afterOrbit.camera.position[1] - before.camera.position[1],
      afterOrbit.camera.position[2] - before.camera.position[2],
    );
    assert.ok(orbitDelta > 1e-3, `${label}: orbit did not change camera (delta=${orbitDelta})`);

    await page.mouse.wheel(0, -600);
    await page.waitForTimeout(350);
    const afterZoom = await readState(page);
    const zoomDelta = Math.hypot(
      afterZoom.camera.position[0] - afterOrbit.camera.position[0],
      afterZoom.camera.position[1] - afterOrbit.camera.position[1],
      afterZoom.camera.position[2] - afterOrbit.camera.position[2],
    );
    assert.ok(zoomDelta > 1e-3, `${label}: zoom did not change camera (delta=${zoomDelta})`);

    await page.mouse.move(cx, cy);
    await page.mouse.down({ button: "right" });
    await page.mouse.move(cx + 80, cy + 30, { steps: 8 });
    await page.mouse.up({ button: "right" });
    await page.waitForTimeout(350);
    const afterPan = await readState(page);
    const panDelta = Math.hypot(
      afterPan.camera.target[0] - afterZoom.camera.target[0],
      afterPan.camera.target[1] - afterZoom.camera.target[1],
      afterPan.camera.target[2] - afterZoom.camera.target[2],
    );
    assert.ok(panDelta > 1e-4, `${label}: pan did not change controls target (delta=${panDelta})`);

    const glInfo = await page.evaluate(() => {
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

    fs.mkdirSync(options.outDir, { recursive: true });
    const screenshotPath = path.join(options.outDir, `${label}.png`);
    await page.screenshot({ path: screenshotPath, fullPage: false });
    const styledScreenshotPath = path.join(options.outDir, `${label}-styled.png`);
    fs.writeFileSync(styledScreenshotPath, canvasStyled);
    const meshStyledScreenshotPath = path.join(options.outDir, `${label}-mesh-styled.png`);
    fs.writeFileSync(meshStyledScreenshotPath, canvasMeshStyled);
    const screenshotArtifacts = {
      overview: {
        file: `${label}.png`,
        sha256: sha256Buffer(fs.readFileSync(screenshotPath)),
      },
      pointCloudStyled: {
        file: `${label}-styled.png`,
        sha256: sha256Buffer(fs.readFileSync(styledScreenshotPath)),
      },
      meshStyled: {
        file: `${label}-mesh-styled.png`,
        sha256: sha256Buffer(fs.readFileSync(meshStyledScreenshotPath)),
      },
    };
    assert.deepEqual(consoleErrors, [], `${label}: browser console errors`);
    const result = {
      label,
      packageRoot,
      screenshot: screenshotPath,
      styledScreenshot: styledScreenshotPath,
      meshStyledScreenshot: meshStyledScreenshotPath,
      screenshotArtifacts,
      wallTimeMs: Date.now() - started,
      state,
      glInfo,
      interactions: {
        orbitDelta,
        zoomDelta,
        panDelta,
        layerVisibility,
        referenceGrid,
        referenceAxes,
        layerDisplay,
        meshLayerDisplay,
        combinedLayerDisplay,
      },
      memory: await page.evaluate(() => {
        const m = globalThis.performance?.memory;
        return m
          ? { jsHeapUsedBytes: m.usedJSHeapSize, jsHeapTotalBytes: m.totalJSHeapSize, jsHeapLimitBytes: m.jsHeapSizeLimit }
          : null;
      }),
      packageBytes: directorySizeBytes(packageRoot),
      assetSizes: state.assets.map((asset) => ({
        assetId: asset.assetId,
        status: asset.status,
        bytes: asset.bytes,
        sha256: asset.sha256,
        pointCount: asset.pointCount,
        vertexCount: asset.vertexCount,
        triangleCount: asset.triangleCount,
        loadMs: asset.loadMs,
      })),
      consoleErrors,
      expectedLegacyConsoleErrors,
    };
    fs.writeFileSync(path.join(options.outDir, `${label}-state.json`), `${JSON.stringify(result, null, 2)}\n`);
    return result;
  } finally {
    await context.close();
    await new Promise((resolve) => server.close(resolve));
  }
}

async function testErrorPackage(browser, packageRoot, label, expectedCode, distDir) {
  const { server, url } = await startServer(packageRoot, distDir);
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  try {
    await page.goto(url, { waitUntil: "domcontentloaded" });
    await waitForState(page, () => window.__KYNORBIT_STATE__ && window.__KYNORBIT_STATE__.status !== "loading", 30000);
    const state = await readState(page);
    assert.equal(state.status, "error", `${label}: expected error state`);
    assert.ok(
      state.errors.some((message) => message.includes(expectedCode)),
      `${label}: expected ${expectedCode}, got ${JSON.stringify(state.errors)}`,
    );
    const panel = page.locator("#error-panel");
    assert.equal(await panel.isVisible(), true, `${label}: error panel is not visible`);
    const text = await panel.innerText();
    assert.ok(text.includes(expectedCode), `${label}: error panel text missing ${expectedCode}`);
    return { label, state, errorText: text };
  } finally {
    await context.close();
    await new Promise((resolve) => server.close(resolve));
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const chromePath = findChrome(args.chrome);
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
  try {
    const summary = { chromePath, distDir: args.distDir ?? path.join(viewerRoot, "dist"), synthetic: null, errors: [], real: null };
    const syntheticPackage = path.join(viewerRoot, "fixtures", "synthetic-package");
    summary.synthetic = await testValidPackage(browser, syntheticPackage, "synthetic-viewer", {
      outDir: args.outDir,
      distDir: summary.distDir,
      requireRuntimeScene: true,
      expectedScaleStatus: "UNKNOWN",
    });

    const errorCases = [
      ["missing-asset", "ASSET_FILE_MISSING"],
      ["hash-mismatch", "ASSET_HASH_MISMATCH"],
      ["invalid-manifest", "SCHEMA_VERSION_UNSUPPORTED"],
      ["runtime-source-mismatch", "RUNTIME_SCENE_SOURCE_MISMATCH"],
      ["runtime-invalid-schema", "RUNTIME_SCENE_INVALID"],
    ];
    for (const [name, code] of errorCases) {
      const packageRoot = path.join(viewerRoot, "fixtures", "error-packages", name);
      summary.errors.push(await testErrorPackage(browser, packageRoot, name, code, summary.distDir));
    }

    if (args.realPackage) {
      summary.real = await testValidPackage(browser, args.realPackage, args.label ?? "r001-2400-viewer", {
        outDir: args.outDir,
        distDir: summary.distDir,
        requireRuntimeScene: !args.allowLegacyReal,
        expectedScaleStatus: args.scaleStatus,
      });
    }
    fs.mkdirSync(args.outDir, { recursive: true });
    fs.writeFileSync(path.join(args.outDir, "summary.json"), `${JSON.stringify(summary, null, 2)}\n`);
    console.log(JSON.stringify(summary, null, 2));
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
