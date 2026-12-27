#!/usr/bin/env python3
"""Local read-only HTTP server for the VS2-04 / R-001 human review entry page.

Why this server exists
----------------------
``REVIEW-ENTRY.html`` lives inside the hashed review-packet directory, but it also
references repository-tracked R-001 preview renders under
``04-experiments/R-001-ETH3D/artifacts/`` through ``../../../../`` relative paths.
Serving only the review-packet directory (for example with
``python -m http.server --directory .../review-packet``) or opening the file inside a
sandboxed preview panel makes those parent-directory links fail with 404.

This script exposes one stable URL (``http://127.0.0.1:4174/``) and mounts only the
files the review page needs, using an explicit allowlist. It never writes repository
files and never exposes ``.git`` or the rest of the working tree.

Routes
------
``/``, ``/index.html``, ``/REVIEW-ENTRY.html``
    The review entry page (``review-packet/REVIEW-ENTRY.html``).
``/healthz``
    JSON health probe.
``/<packet-file>`` and ``/packet/<packet-file>``
    Flat files inside ``review-packet/`` (screenshots, README, form, JSON, hashes).
``/00-program/ACTIVE-BACKLOG.md``, ``/00-program/VERTICAL-SLICE-001.md``,
``/04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt``,
``/04-experiments/R-001-ETH3D/artifacts/previews-2400/<file>``,
``/04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/<file>``,
``/09-dashboard/HUMAN-ACCEPTANCE.json``, ``/HUMAN-ACCEPTANCE-PACKET.md``
    Read-only repository evidence referenced by the review page.

Usage
-----
    python scripts/serve_review.py            # serve http://127.0.0.1:4174/
    python scripts/serve_review.py --open     # also open the default browser
    python scripts/serve_review.py --check    # verify every local link resolves over HTTP
"""
from __future__ import annotations

import argparse
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
PACKET_REL = Path("viewer") / "evidence" / "vs001-runtime-scene" / "review-packet"
ENTRY_NAME = "REVIEW-ENTRY.html"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 4174
SERVICE_NAME = "kynorbit-review-site"

ENTRY_PATHS = {"/", "/index.html", "/" + ENTRY_NAME}

# Exact repository files that REVIEW-ENTRY.html links to via ../../../../ paths.
ALLOWED_REPO_FILES = {
    "/00-program/ACTIVE-BACKLOG.md": "00-program/ACTIVE-BACKLOG.md",
    "/00-program/VERTICAL-SLICE-001.md": "00-program/VERTICAL-SLICE-001.md",
    "/04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt": "04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt",
    "/09-dashboard/HUMAN-ACCEPTANCE.json": "09-dashboard/HUMAN-ACCEPTANCE.json",
    "/HUMAN-ACCEPTANCE-PACKET.md": "HUMAN-ACCEPTANCE-PACKET.md",
}

# Repository directories whose flat files may be read (R-001 preview renders).
ALLOWED_REPO_DIRS = {
    "/04-experiments/R-001-ETH3D/artifacts/previews-2400/": "04-experiments/R-001-ETH3D/artifacts/previews-2400",
    "/04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/": "04-experiments/R-001-ETH3D/artifacts/previews-indep-2400",
}

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".md": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}

LOCAL_REF_RE = re.compile(r'(?:src|href)="([^"]+)"')


def packet_dir(repo_root: Path = ROOT) -> Path:
    return Path(repo_root) / PACKET_REL


def _flat_name(name: str) -> bool:
    """Allow a single path segment only (no separators, no dot names, no NUL)."""
    return bool(name) and "/" not in name and "\\" not in name and "\x00" not in name and not name.startswith(".")


def resolve_request_path(raw_path: str, repo_root: Path = ROOT) -> Path | None:
    """Map a request path to an allowlisted file, or return None for 404."""
    parsed = urllib.parse.urlsplit(raw_path)
    path = urllib.parse.unquote(parsed.path)
    if "\x00" in path or "\\" in path:
        return None
    if any(segment == ".." for segment in path.split("/")):
        return None
    packet = packet_dir(repo_root)

    if path in ENTRY_PATHS:
        candidate = packet / ENTRY_NAME
        return candidate if candidate.is_file() else None

    if path.startswith("/packet/"):
        name = path[len("/packet/"):]
        if not _flat_name(name):
            return None
        candidate = packet / name
        return candidate if candidate.is_file() else None

    if path in ALLOWED_REPO_FILES:
        candidate = Path(repo_root) / ALLOWED_REPO_FILES[path]
        return candidate if candidate.is_file() else None

    for prefix, rel_dir in ALLOWED_REPO_DIRS.items():
        if path.startswith(prefix):
            name = path[len(prefix):]
            if not _flat_name(name):
                return None
            candidate = Path(repo_root) / rel_dir / name
            return candidate if candidate.is_file() else None

    # Flat files at the root: screenshots, README.md, HUMAN-ACCEPTANCE-FORM.md, JSON, hashes.
    if "/" not in path.lstrip("/"):
        name = path.lstrip("/")
        if _flat_name(name):
            candidate = packet / name
            if candidate.is_file():
                return candidate
    return None


def _health_payload() -> dict[str, object]:
    return {
        "ok": True,
        "service": SERVICE_NAME,
        "read_only": True,
        "entry": "/",
        "alias": "/" + ENTRY_NAME,
    }


class ReviewRequestHandler(BaseHTTPRequestHandler):
    """Read-only static handler bound to an explicit allowlist."""

    server_version = "KynorbitReviewSite/1.0"

    def __init__(self, *args, repo_root: Path = ROOT, **kwargs) -> None:
        self.repo_root = Path(repo_root)
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args) -> None:  # noqa: A002 - stdlib signature
        sys.stderr.write("[review-site] %s %s\n" % (self.address_string(), format % args))

    def _send(self, status: int, body: bytes, content_type: str, *, head_only: bool = False) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _handle(self, *, head_only: bool) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path == "/healthz":
            body = (json.dumps(_health_payload(), ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8", head_only=head_only)
            return
        if path == "/favicon.ico":
            self._send(204, b"", "image/x-icon", head_only=True)
            return
        target = resolve_request_path(self.path, self.repo_root)
        if target is None:
            message = (
                "404 Not Found\n\n"
                f"Path not served by the read-only review site: {path}\n"
                "Open the review entry at / (or /REVIEW-ENTRY.html).\n"
            ).encode("utf-8")
            self._send(404, message, "text/plain; charset=utf-8", head_only=head_only)
            return
        content_type = CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self._send(200, target.read_bytes(), content_type, head_only=head_only)

    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        self._handle(head_only=False)

    def do_HEAD(self) -> None:  # noqa: N802 - stdlib naming
        self._handle(head_only=True)

    def do_POST(self) -> None:  # noqa: N802 - stdlib naming
        self._send(405, b"Method Not Allowed\n", "text/plain; charset=utf-8")

    do_PUT = do_POST
    do_DELETE = do_POST
    do_PATCH = do_POST


def create_server(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, repo_root: Path = ROOT) -> ThreadingHTTPServer:
    """Create (but do not start) the read-only review-site server."""
    handler = partial(ReviewRequestHandler, repo_root=Path(repo_root))
    server = ThreadingHTTPServer((host, port), handler)
    server.daemon_threads = True
    return server


def _http_get(url: str) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except Exception as exc:  # pragma: no cover - network failure path
        return 0, str(exc).encode("utf-8")


def check_routes(repo_root: Path = ROOT) -> list[str]:
    """Serve on an ephemeral port and verify the entry page plus every local link it references."""
    errors: list[str] = []
    server = create_server(DEFAULT_HOST, 0, repo_root)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://{DEFAULT_HOST}:{port}"
    try:
        status, body = _http_get(base + "/")
        if status != 200:
            return [f"GET / returned {status}"]
        html = body.decode("utf-8", errors="replace")
        status_alias, alias_body = _http_get(base + "/" + ENTRY_NAME)
        if status_alias != 200 or alias_body != body:
            errors.append(f"GET /{ENTRY_NAME} must return the same page as / (status {status_alias})")
        status_health, health_body = _http_get(base + "/healthz")
        try:
            health = json.loads(health_body.decode("utf-8"))
        except Exception:
            health = {}
        if status_health != 200 or health.get("service") != SERVICE_NAME or health.get("ok") is not True:
            errors.append(f"GET /healthz invalid: status={status_health} body={health_body[:120]!r}")
        # Only the explicit allowlist is exposed: no .git, repo root README, scripts, or arbitrary dirs.
        blocked_paths = (
            "/.git/config",
            "/README.md/../../.git/config",
            "/../README.md",
            "/scripts/serve_review.py",
            "/04-experiments/R-001-ETH3D/artifacts/README.md",
        )
        for blocked in blocked_paths:
            blocked_status, _ = _http_get(base + blocked)
            if blocked_status != 404:
                errors.append(f"GET {blocked} must be 404, got {blocked_status}")

        refs = sorted(set(LOCAL_REF_RE.findall(html)))
        checked = 0
        for ref in refs:
            if ref.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            target = urllib.parse.urljoin(base + "/", ref)
            status, data = _http_get(target)
            checked += 1
            if status != 200:
                errors.append(f"local reference failed ({status}): {ref}")
            elif ref.lower().split("#", 1)[0].endswith((".png", ".jpg", ".jpeg")) and len(data) < 1000:
                errors.append(f"image reference too small ({len(data)} bytes): {ref}")
        if checked == 0:
            errors.append("no local references found in REVIEW-ENTRY.html")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    return errors


def _already_running(host: str, port: int) -> bool:
    status, body = _http_get(f"http://{host}:{port}/healthz")
    if status != 200:
        return False
    try:
        return json.loads(body.decode("utf-8")).get("service") == SERVICE_NAME
    except Exception:
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"bind address (default: {DEFAULT_HOST})")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port (default: {DEFAULT_PORT})")
    parser.add_argument("--open", action="store_true", help="open the review page in the default browser")
    parser.add_argument("--check", action="store_true", help="verify all local links over HTTP, then exit")
    args = parser.parse_args(argv)

    if args.check:
        errors = check_routes(ROOT)
        if errors:
            for err in errors:
                print(f"FAIL  {err}")
            print(f"RESULT: FAIL ({len(errors)} errors)")
            return 1
        print("PASS  review site serves /, /REVIEW-ENTRY.html and every local image/link reference over HTTP")
        return 0

    url = f"http://{args.host}:{args.port}/"
    try:
        server = create_server(args.host, args.port, ROOT)
    except OSError as exc:
        if _already_running(args.host, args.port):
            print(f"Review site is already running: {url}")
            if args.open:
                webbrowser.open(url)
            return 0
        print(f"Cannot listen on {args.host}:{args.port}: {exc}", file=sys.stderr)
        print(f"If another program uses port {args.port}, run: python scripts/serve_review.py --port {args.port + 1}", file=sys.stderr)
        return 1

    print("Kynorbit review site (read-only, VS2-04 / R-001 human acceptance)")
    print(f"  Open in browser : {url}")
    print(f"  Alias           : {url}{ENTRY_NAME}")
    print("  Interactive 3D Viewer (separate process, port 4173):")
    print("    http://127.0.0.1:4173/?package=/package/")
    print("  Stop with Ctrl+C. No repository files are written.")
    sys.stdout.flush()
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping review site.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
