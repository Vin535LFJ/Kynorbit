#!/usr/bin/env node
// Minimal local static server for the 3D interactive review page (review3d/).
// Serves the repository root read-only (GET/HEAD) with correct JavaScript MIME types,
// because Windows' Python http.server often maps .js to text/plain and breaks ES modules.
//
// Usage (from the repository root):
//   node review3d/serve.mjs            # http://127.0.0.1:8137/review3d/index.html
//   node review3d/serve.mjs --port 9000
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".glb": "model/gltf-binary",
  ".gltf": "model/gltf+json",
  ".ply": "application/octet-stream",
  ".wasm": "application/wasm",
  ".ico": "image/x-icon",
};

function parseArgs(argv) {
  const args = { port: 8137, host: "127.0.0.1" };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--port") args.port = Number(argv[++i]);
    else if (argv[i] === "--host") args.host = argv[++i];
  }
  return args;
}

function safeResolve(urlPath) {
  let decoded;
  try {
    decoded = decodeURIComponent(urlPath.split("?")[0]);
  } catch {
    return null;
  }
  if (decoded.includes("\0") || decoded.includes("\\")) return null;
  const normalized = path.posix.normalize(decoded);
  if (!normalized.startsWith("/") || normalized.split("/").includes("..")) return null;
  const candidate = path.resolve(repoRoot, "." + normalized);
  const rel = path.relative(repoRoot, candidate);
  if (rel.startsWith("..") || path.isAbsolute(rel)) return null;
  return candidate;
}

const { port, host } = parseArgs(process.argv.slice(2));
const server = http.createServer((req, res) => {
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.writeHead(405, { "Content-Type": "text/plain" });
    res.end("Method Not Allowed");
    return;
  }
  let target = safeResolve(req.url || "/");
  if (!target) {
    res.writeHead(400, { "Content-Type": "text/plain" });
    res.end("Bad Request");
    return;
  }
  try {
    let stat = fs.statSync(target);
    if (stat.isDirectory()) {
      target = path.join(target, "index.html");
      stat = fs.statSync(target);
    }
    const type = MIME[path.extname(target).toLowerCase()] || "application/octet-stream";
    res.writeHead(200, {
      "Content-Type": type,
      "Content-Length": stat.size,
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    });
    if (req.method === "HEAD") { res.end(); return; }
    fs.createReadStream(target).pipe(res);
  } catch {
    res.writeHead(404, { "Content-Type": "text/plain" });
    res.end("Not Found");
  }
});

server.listen(port, host, () => {
  const actual = server.address().port;
  console.log(`review3d server: http://${host}:${actual}/review3d/index.html`);
  console.log(`repo root: ${repoRoot}`);
});
