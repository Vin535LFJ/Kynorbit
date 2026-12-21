#!/usr/bin/env node
// Kynorbit 统一本地控制台（Console）— 只读后端 + 静态资源服务。
//
// 第一阶段（当前）：只读显示台。
//   - GET /api/state   聚合仓库内的 JSON 状态（进度 / 人工验收 / 覆盖 / 实验 / 数据集 / GPU 作业）
//   - GET /api/health  健康检查
//   - GET/HEAD <repo path>  只读静态文件（拒绝点目录、路径穿越）
// 明确不提供任何写操作（POST/PUT/PATCH/DELETE 一律 405）；写操作（后台管理）属于第二阶段，
// 需要单独 ADR 与审计设计，见 console/README.md。
//
// Usage (from the repository root):
//   node console/server.mjs                 # http://127.0.0.1:8140/console/index.html
//   node console/server.mjs --port 9000
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".md": "text/markdown; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".gif": "image/gif",
  ".ico": "image/x-icon",
  ".glb": "model/gltf-binary",
  ".gltf": "model/gltf+json",
  ".ply": "application/octet-stream",
  ".wasm": "application/wasm",
  ".map": "application/json; charset=utf-8",
};

const STATE_SOURCES = {
  progress: "09-dashboard/EXECUTION-PROGRESS.json",
  acceptance: "09-dashboard/HUMAN-ACCEPTANCE.json",
  coverage: "05-datasets/BENCHMARK-COVERAGE.json",
  experiments: "04-experiments/EXPERIMENT-REGISTRY.json",
  datasets: "05-datasets/DATASET-REGISTRY.json",
  project_status: "03-projects/PROJECT-STATUS.json",
  gpu_jobs: "09-dashboard/GPU-JOB-STATUS.json",
  environment: "09-dashboard/ENVIRONMENT-SNAPSHOT-2026-12-17.json",
};

function parseArgs(argv) {
  const args = { port: 8140, host: "127.0.0.1" };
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
  const parts = decoded.split("/").filter(Boolean);
  if (parts.some((p) => p === ".." || p.startsWith("."))) return null;
  const candidate = path.resolve(repoRoot, parts.join("/"));
  const rel = path.relative(repoRoot, candidate);
  if (rel.startsWith("..") || path.isAbsolute(rel)) return null;
  return candidate;
}

function readJsonSource(rel) {
  const abs = path.join(repoRoot, rel);
  try {
    const stat = fs.statSync(abs);
    const data = JSON.parse(fs.readFileSync(abs, "utf8"));
    return { path: rel, ok: true, bytes: stat.size, mtime: stat.mtime.toISOString(), data };
  } catch (error) {
    return { path: rel, ok: false, bytes: null, mtime: null, error: String(error.message || error), data: null };
  }
}

function gitInfo() {
  const run = (args) => {
    try {
      return execFileSync("git", args, { cwd: repoRoot, timeout: 3000, encoding: "utf8" }).trim();
    } catch {
      return null;
    }
  };
  return {
    branch: run(["rev-parse", "--abbrev-ref", "HEAD"]),
    commit: run(["rev-parse", "--short", "HEAD"]),
    commit_full: run(["rev-parse", "HEAD"]),
    dirty: (run(["status", "--porcelain"]) || "").length > 0,
  };
}

function buildState() {
  const sources = {};
  const data = {};
  for (const [key, rel] of Object.entries(STATE_SOURCES)) {
    const src = readJsonSource(rel);
    data[key] = src.data;
    sources[key] = { path: src.path, ok: src.ok, bytes: src.bytes, mtime: src.mtime, error: src.error };
  }
  const assets = {
    review3d: ["gt.ply", "fused1200.ply", "mesh1200.glb"].every((n) => fs.existsSync(path.join(repoRoot, "review3d", "assets", n))),
    viewer_dist: fs.existsSync(path.join(repoRoot, "viewer", "dist", "index.html")),
    acceptance_packet: fs.existsSync(path.join(repoRoot, "HUMAN-ACCEPTANCE-PACKET.html")),
  };
  return {
    schema_version: 1,
    kind: "kynorbit_console_state",
    generated_at: new Date().toISOString(),
    mode: "READ_ONLY",
    repo: { root: repoRoot, ...gitInfo() },
    assets,
    sources,
    data,
  };
}

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(body),
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  res.end(body);
}

function serveStatic(req, res, urlPath) {
  let target = safeResolve(urlPath);
  if (!target) {
    res.writeHead(400, { "Content-Type": "text/plain; charset=utf-8" });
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
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Not Found");
  }
}

const { port, host } = parseArgs(process.argv.slice(2));
const server = http.createServer((req, res) => {
  const url = req.url || "/";
  const pathname = url.split("?")[0];

  if (req.method !== "GET" && req.method !== "HEAD") {
    sendJson(res, 405, { error: "METHOD_NOT_ALLOWED", mode: "READ_ONLY", detail: "Console phase 1 is read-only." });
    return;
  }
  if (pathname === "/api/health") {
    sendJson(res, 200, { ok: true, mode: "READ_ONLY", generated_at: new Date().toISOString() });
    return;
  }
  if (pathname === "/api/state") {
    try {
      sendJson(res, 200, buildState());
    } catch (error) {
      sendJson(res, 500, { error: "STATE_BUILD_FAILED", detail: String(error.message || error) });
    }
    return;
  }
  if (pathname === "/" || pathname === "/console") {
    res.writeHead(302, { Location: "/console/index.html" });
    res.end();
    return;
  }
  serveStatic(req, res, pathname);
});

server.listen(port, host, () => {
  const actual = server.address().port;
  console.log(`kynorbit console: http://${host}:${actual}/console/index.html`);
  console.log(`repo root: ${repoRoot}`);
});
