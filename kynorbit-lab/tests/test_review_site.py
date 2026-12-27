"""Tests for the read-only VS2-04 / R-001 review site server (stdlib only)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import threading
import unittest
import urllib.error
import urllib.request

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import serve_review  # noqa: E402


class ReviewSiteServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = serve_review.create_server("127.0.0.1", 0, PROJECT_ROOT)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._stop)
        self.base = f"http://127.0.0.1:{self.port}"

    def _stop(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def _get(self, path: str) -> tuple[int, dict[str, str], bytes]:
        try:
            with urllib.request.urlopen(self.base + path, timeout=10) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, dict(exc.headers), exc.read()

    def test_root_and_alias_serve_the_review_entry_page(self) -> None:
        status_root, headers_root, body_root = self._get("/")
        self.assertEqual(200, status_root)
        self.assertIn("text/html", headers_root.get("Content-Type", ""))
        self.assertEqual("no-store", headers_root.get("Cache-Control"))
        self.assertIn("人工视觉审查入口".encode("utf-8"), body_root)
        for alias in ("/index.html", "/REVIEW-ENTRY.html"):
            status, _, body = self._get(alias)
            self.assertEqual(200, status, alias)
            self.assertEqual(body_root, body, alias)

    def test_healthz_identifies_review_service(self) -> None:
        status, headers, body = self._get("/healthz")
        self.assertEqual(200, status)
        self.assertIn("application/json", headers.get("Content-Type", ""))
        payload = json.loads(body.decode("utf-8"))
        self.assertEqual("kynorbit-review-site", payload["service"])
        self.assertIs(True, payload["ok"])
        self.assertIs(True, payload["read_only"])

    def test_every_local_reference_in_entry_page_loads_over_http(self) -> None:
        self.assertEqual([], serve_review.check_routes(PROJECT_ROOT))

    def test_packet_assets_and_allowlisted_evidence_are_served(self) -> None:
        status, headers, body = self._get("/02-pointcloud-front.png")
        self.assertEqual(200, status)
        self.assertEqual("image/png", headers.get("Content-Type"))
        self.assertGreater(len(body), 1000)
        status_packet, _, body_packet = self._get("/packet/02-pointcloud-front.png")
        self.assertEqual(200, status_packet)
        self.assertEqual(body, body_packet)
        status_preview, _, preview = self._get(
            "/04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_fused_raw_perspective_overview.png"
        )
        self.assertEqual(200, status_preview)
        self.assertGreater(len(preview), 1000)
        status_compare, _, compare = self._get(
            "/04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/compare_indep_2400_top.jpg"
        )
        self.assertEqual(200, status_compare)
        self.assertGreater(len(compare), 1000)
        for path in (
            "/09-dashboard/HUMAN-ACCEPTANCE.json",
            "/00-program/ACTIVE-BACKLOG.md",
            "/00-program/VERTICAL-SLICE-001.md",
            "/04-experiments/R-001-ETH3D/artifacts/SHA256SUMS.txt",
            "/HUMAN-ACCEPTANCE-PACKET.md",
        ):
            status, _, _ = self._get(path)
            self.assertEqual(200, status, path)

    def test_readme_at_root_is_packet_readme_not_repo_readme(self) -> None:
        status, _, body = self._get("/README.md")
        self.assertEqual(200, status)
        self.assertEqual((serve_review.packet_dir(PROJECT_ROOT) / "README.md").read_bytes(), body)

    def test_non_allowlisted_paths_and_traversal_are_rejected(self) -> None:
        blocked = (
            "/.git/config",
            "/scripts/serve_review.py",
            "/README.md/../../.git/config",
            "/packet/../REVIEW-ENTRY.html",
            "/04-experiments/R-001-ETH3D/artifacts/README.md",
            "/04-experiments/R-001-ETH3D/artifacts/previews-2400/../README.md",
            "/HUMAN-ACCEPTANCE-PACKET.html",
            "/AGENTS.md",
        )
        for path in blocked:
            status, _, _ = self._get(path)
            self.assertEqual(404, status, path)

    def test_write_methods_are_not_allowed(self) -> None:
        request = urllib.request.Request(self.base + "/", data=b"x", method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(request, timeout=10)
        self.assertEqual(405, ctx.exception.code)


if __name__ == "__main__":
    unittest.main()
