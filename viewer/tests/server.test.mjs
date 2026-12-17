import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createViewerServer } from "../server/serve.mjs";

let tempRoot;
let server;
let baseUrl;

before(async () => {
  tempRoot = fs.mkdtempSync(path.join(os.tmpdir(), "kynorbit-viewer-server-"));
  const packageRoot = path.join(tempRoot, "package");
  const distDir = path.join(tempRoot, "dist");
  fs.mkdirSync(path.join(packageRoot, "assets"), { recursive: true });
  fs.mkdirSync(distDir, { recursive: true });
  fs.writeFileSync(path.join(packageRoot, "scene.json"), '{"ok":true}\n');
  fs.writeFileSync(path.join(packageRoot, "assets", "cloud.ply"), "ply-data");
  fs.writeFileSync(path.join(tempRoot, "secret.txt"), "TOP-SECRET");
  fs.writeFileSync(path.join(distDir, "index.html"), "<!doctype html><title>viewer</title>");
  server = createViewerServer({ packageRoot, distDir });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  baseUrl = `http://127.0.0.1:${address.port}`;
});

after(async () => {
  await new Promise((resolve) => server.close(resolve));
  fs.rmSync(tempRoot, { recursive: true, force: true });
});

test("serves viewer index and package files", async () => {
  const index = await fetch(`${baseUrl}/`);
  assert.equal(index.status, 200);
  assert.match(await index.text(), /viewer/);
  const scene = await fetch(`${baseUrl}/package/scene.json`);
  assert.equal(scene.status, 200);
  assert.deepEqual(await scene.json(), { ok: true });
  assert.equal(scene.headers.get("x-content-type-options"), "nosniff");
});

test("returns explicit error for missing package asset", async () => {
  const response = await fetch(`${baseUrl}/package/assets/missing.ply`);
  assert.equal(response.status, 404);
  const body = await response.json();
  assert.equal(body.error, "ASSET_FILE_MISSING");
});

test("rejects path traversal and encoded traversal", async () => {
  const attempts = [
    `${baseUrl}/package/%2e%2e/secret.txt`,
    `${baseUrl}/package/..%2fsecret.txt`,
    `${baseUrl}/package/assets/%2e%2e/%2e%2e/secret.txt`,
    `${baseUrl}/package/assets/..%5c..%5csecret.txt`,
  ];
  for (const url of attempts) {
    const response = await fetch(url);
    assert.ok([400, 403, 404].includes(response.status), `${url} -> ${response.status}`);
    const text = await response.text();
    assert.ok(!text.includes("TOP-SECRET"), `leaked secret for ${url}`);
  }
});

test("rejects non-GET methods and directory listing", async () => {
  const post = await fetch(`${baseUrl}/package/scene.json`, { method: "POST" });
  assert.equal(post.status, 405);
  const directory = await fetch(`${baseUrl}/package/assets/`);
  assert.ok([403, 404].includes(directory.status));
});
