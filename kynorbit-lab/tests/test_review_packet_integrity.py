"""Tests for VS2-04 review packet hash manifest and HTML/Markdown parity (stdlib only)."""
from __future__ import annotations

from pathlib import Path
import shutil
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "scripts"))

import verify_review_packet as vrp  # noqa: E402


class ReviewPacketRepositoryTests(unittest.TestCase):
    def test_committed_review_packet_passes_all_integrity_checks(self) -> None:
        self.assertEqual([], vrp.verify_review_packet(vrp.DEFAULT_PACKET_DIR, PROJECT_ROOT))

    def test_gitattributes_disables_eol_conversion_for_packet(self) -> None:
        attrs = (PROJECT_ROOT / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("viewer/evidence/vs001-runtime-scene/review-packet/** -text", attrs)

    def test_parse_markdown_items_strips_inline_code_backticks(self) -> None:
        md = "## 判定项\n\n| 编号 | 验收项 | 判定 |\n|---|---|---|\n| 2 | 源 `+Z-up` → `+Y-up` | x |\n"
        self.assertEqual({2: "源 +Z-up → +Y-up"}, vrp.parse_markdown_items(md))


class ReviewPacketNegativeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work_repo = Path(self.tmp.name) / "repo"
        self.work_repo.mkdir()
        self.packet = self.work_repo / "viewer" / "evidence" / "vs001-runtime-scene" / "review-packet"
        # Copy only small text/json files plus one tiny stand-in for each listed png into a temp tree.
        self.packet.mkdir(parents=True)
        for src in vrp.DEFAULT_PACKET_DIR.iterdir():
            if not src.is_file():
                continue
            if src.suffix.lower() == ".png":
                (self.packet / src.name).write_bytes(b"\x89PNG\r\n\x1a\nstand-in")
            else:
                shutil.copy2(src, self.packet / src.name)

        # Fix review-captures.json hashes to match the tiny stand-in PNG bytes for isolated negative tests.
        import json
        captures_path = self.packet / "review-captures.json"
        captures = json.loads(captures_path.read_text(encoding="utf-8"))
        for shot in captures["captures"]:
            p = self.packet / shot["file"]
            shot["screenshotSha256"] = vrp.sha256_file(p)
            shot["screenshotBytes"] = p.stat().st_size
        captures_path.write_text(json.dumps(captures, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        (self.packet / vrp.SUMS_NAME).write_text(vrp.build_sums_text(self.packet), encoding="utf-8", newline="\n")
        # Make external relative links resolvable under work_repo.

    def _link_external_repo_files(self) -> None:
        # Mirror the real repository files that HTML links outside packet_dir.
        html = (self.packet / "REVIEW-ENTRY.html").read_text(encoding="utf-8")
        import re
        for target in re.findall(r'(?:href|src)="(\.\./[^"]+)"', html):
            rel = (self.packet / target).resolve()
            real = (vrp.DEFAULT_PACKET_DIR / target).resolve()
            if real.exists():
                rel.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(real, rel)

    def _errors(self) -> list[str]:
        self._link_external_repo_files()
        return vrp.verify_review_packet(self.packet, self.work_repo)

    def test_stand_in_fixture_baseline_passes(self) -> None:
        self.assertEqual([], self._errors())

    def test_detects_tampered_file(self) -> None:
        target = self.packet / "README.md"
        target.write_bytes(target.read_bytes() + b"\ntampered\n")
        errors = self._errors()
        self.assertTrue(any("SHA-256 mismatch for README.md" in e for e in errors), errors)

    def test_detects_missing_entry_in_sums(self) -> None:
        (self.packet / "EXTRA.txt").write_text("extra\n", encoding="utf-8")
        errors = self._errors()
        self.assertTrue(any("missing entry for file: EXTRA.txt" in e for e in errors), errors)

    def test_detects_crlf_in_sums(self) -> None:
        sums = self.packet / vrp.SUMS_NAME
        sums.write_bytes(sums.read_bytes().replace(b"\n", b"\r\n"))
        errors = self._errors()
        self.assertTrue(any("must use LF line endings" in e for e in errors), errors)

    def test_detects_crlf_in_json_when_sums_updated(self) -> None:
        pv = self.packet / "package-validation.json"
        pv.write_bytes(pv.read_bytes().replace(b"\n", b"\r\n"))
        (self.packet / vrp.SUMS_NAME).write_text(vrp.build_sums_text(self.packet), encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("package-validation.json contains CR line-ending bytes" in e for e in errors), errors)
        self.assertTrue(any("package_validation_file.sha256 does not match" in e for e in errors), errors)

    def test_detects_html_markdown_title_divergence(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace(
            "6. 点云与 GLB 是否正确对齐（平移、旋转、尺度）",
            "6. 点云与 GLB 是否对齐",
        )
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("item 6 title differs" in e for e in errors), errors)

    def test_detects_preselected_radio(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace('name="q1" value="PASS"', 'name="q1" value="PASS" checked')
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("must default to unchecked" in e for e in errors), errors)

    def test_detects_self_closing_preselected_radio(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace(
            'name="r001-kp" value="PASS">',
            'name="r001-kp" value="PASS" checked/>',
        )
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("must default to unchecked" in e for e in errors), errors)

    def test_detects_missing_screenshot_in_html(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8")
        html = html.replace(
            '<figure><a href="./04-both-right.png" target="_blank"><img src="./04-both-right.png" alt="同框右侧"></a><figcaption>同框右侧 · 点云与 GLB 对齐</figcaption></figure>',
            "",
        )
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("missing as <img>" in e and "04-both-right.png" in e for e in errors), errors)

    def test_detects_missing_r001_structured_group(self) -> None:
        import re
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8")
        html = re.sub(r'name="r001-baseline"', 'name="r001-baseline-renamed"', html)
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("r001-baseline radios must be" in e for e in errors), errors)

    def test_detects_removed_r001_radio_required_guard(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace(
            'if (!radioVal("r001-baseline")) missing.push("R-001 是否可作为研究基线视觉验收");',
            "",
        )
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("missing required radio check for r001-baseline" in e for e in errors), errors)

    def test_detects_removed_r001_note_required_guard(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace(
            'if (!val("r001-note")) missing.push("R-001 新决定理由说明");',
            "",
        )
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("required non-empty r001-note check" in e for e in errors), errors)

    def test_detects_tampered_external_preview_image(self) -> None:
        rel = "04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_mesh_top.png"
        self._link_external_repo_files()
        target = self.work_repo / rel
        self.assertTrue(target.is_file(), target)
        target.write_bytes(target.read_bytes() + b"tampered")
        errors = vrp.verify_review_packet(self.packet, self.work_repo)
        self.assertTrue(
            any("external image does not match upstream SHA256SUMS.txt" in e and "hi_mesh_top.png" in e for e in errors),
            errors,
        )

    def test_detects_broken_local_link(self) -> None:
        html_path = self.packet / "REVIEW-ENTRY.html"
        html = html_path.read_text(encoding="utf-8").replace('href="README.md"', 'href="DOES-NOT-EXIST.md"')
        html_path.write_text(html, encoding="utf-8", newline="\n")
        errors = self._errors()
        self.assertTrue(any("HTML broken local link" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
