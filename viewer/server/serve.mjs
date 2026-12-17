#!/usr/bin/env node
// Minimal local static + scene-package server for the Kynorbit technical readiness viewer.
// Security boundary: only GET/HEAD, viewer dist and one configured package root; no directory listing.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".glb": "model/gltf-binary",
  ".gltf": "model/gltf+json",
  ".ply": "application/octet-stream",
  ".bin": "application/octet-stream",
};

function sendJson(res, status, body) {
  const payload = JSON.stringify(body);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(payload),
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
  });
  res.end(payload);
}

export function resolveUnderRoot(rootDir, urlPath) {
  let decoded;
  try {
    decoded = decodeURIComponent(urlPath);
  } catch {
    const error = new Error("invalid percent encoding");
    error.status = 400;
    error.code = "URI_INVALID";
    throw error;
  }
  if (decoded.includes("\0") || decoded.includes("\\")) {
    const error = new Error("invalid path characters");
    error.status = 400;
    error.code = "URI_INVALID";
    throw error;
  }
  const parts = decoded.split("/").filter((part) => part.length > 0);
  if (parts.some((part) => part === "." || part === "..")) {
    const error = new Error("path traversal rejected");
    error.status = 403;
    error.code = "URI_TRAVERSAL";
    throw error;
  }
  const root = fs.realpathSync(rootDir);
  const candidate = path.resolve(root, ...parts);
  if (candidate !== root && !candidate.startsWith(root + path.sep)) {
    const error = new Error("path outside configured root");
    error.status = 403;
    error.code = "URI_OUTSIDE_ROOT";
    throw error;
  }
  if (!fs.existsSync(candidate)) {
    const error = new Error("file not found");
    error.status = 404;
    error.code = "ASSET_FILE_MISSING";
    throw error;
  }
  const real = fs.realpathSync(candidate);
  if (real !== root && !real.startsWith(root + path.sep)) {
    const error = new Error("symlink escape rejected");
    error.status = 403;
    error.code = "URI_OUTSIDE_ROOT";
    throw error;
  }
  if (!fs.statSync(real).isFile()) {
    const error = new Error("path is not a file");
    error.status = 404;
    error.code = "ASSET_NOT_FILE";
    throw error;
  }
  return real;
}

export function createViewerServer({ packageRoot, distDir }) {
  const resolvedPackageRoot = path.resolve(packageRoot);
  const resolvedDistDir = path.resolve(distDir);
  if (!fs.existsSync(resolvedPackageRoot) || !fs.statSync(resolvedPackageRoot).isDirectory()) {
    throw new Error(`package root is not a directory: ${resolvedPackageRoot}`);
  }
  if (!fs.existsSync(resolvedDistDir) || !fs.statSync(resolvedDistDir).isDirectory()) {
    throw new Error(`viewer dist directory is not a directory: ${resolvedDistDir}`);
  }

  return http.createServer((req, res) => {
    if (req.method !== "GET" && req.method !== "HEAD") {
      res.setHeader("Allow", "GET, HEAD");
      sendJson(res, 405, { error: "METHOD_NOT_ALLOWED" });
      return;
    }
    let pathname;
    try {
      pathname = new URL(req.url ?? "/", "http://localhost").pathname;
    } catch {
      sendJson(res, 400, { error: "URI_INVALID" });
      return;
    }

    let rootDir;
    let relativePath;
    if (pathname === "/package") {
      res.writeHead(302, { Location: "/package/" });
      res.end();
      return;
    }
    if (pathname.startsWith("/package/")) {
      rootDir = resolvedPackageRoot;
      relativePath = pathname.slice("/package/".length);
      if (relativePath.length === 0) {
        sendJson(res, 404, { error: "ASSET_FILE_MISSING", path: "/package/" });
        return;
      }
    } else {
      rootDir = resolvedDistDir;
      relativePath = pathname === "/" ? "index.html" : pathname.slice(1);
    }

    let filePath;
    try {
      filePath = resolveUnderRoot(rootDir, relativePath);
    } catch (error) {
      sendJson(res, error.status ?? 400, { error: error.code ?? "URI_INVALID", message: error.message });
      return;
    }

    const extension = path.extname(filePath).toLowerCase();
    const contentType = MIME_TYPES[extension] ?? "application/octet-stream";
    const stats = fs.statSync(filePath);
    res.writeHead(200, {
      "Content-Type": contentType,
      "Content-Length": stats.size,
      "X-Content-Type-Options": "nosniff",
      "Cache-Control": "no-store",
    });
    if (req.method === "HEAD") {
      res.end();
      return;
    }
    fs.createReadStream(filePath).pipe(res);
  });
}

function parseArgs(argv) {
  const args = { port: 4173, host: "127.0.0.1" };
  for (let index = 0; index < argv.length; index += 1) {
    const key = argv[index];
    if (key === "--package-root") args.packageRoot = argv[++index];
    else if (key === "--dist-dir") args.distDir = argv[++index];
    else if (key === "--port") args.port = Number(argv[++index]);
    else if (key === "--host") args.host = argv[++index];
  }
  return args;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const args = parseArgs(process.argv.slice(2));
  const packageRoot = args.packageRoot ?? path.resolve(here, "..", "fixtures", "synthetic-package");
  const distDir = args.distDir ?? path.resolve(here, "..", "dist");
  const server = createViewerServer({ packageRoot, distDir });
  server.listen(args.port, args.host, () => {
    console.log(`Kynorbit viewer server: http://${args.host}:${args.port}/?package=/package/`);
    console.log(`package root: ${path.resolve(packageRoot)}`);
    console.log(`viewer dist: ${path.resolve(distDir)}`);
  });
}
