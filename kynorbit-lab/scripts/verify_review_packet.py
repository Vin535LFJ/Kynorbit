#!/usr/bin/env python3
"""Verify VS2-04 review packet byte hashes, cross-file references and HTML/Markdown form parity.

Read-only by default; pass --write-sums to regenerate SHA256SUMS.txt deterministically (UTF-8, LF,
standard `sha256sum -c` format, covering every file in the packet directory except itself).
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PACKET_DIR = ROOT / "viewer" / "evidence" / "vs001-runtime-scene" / "review-packet"
SUMS_NAME = "SHA256SUMS.txt"
SUM_LINE_RE = re.compile(r"^([0-9a-f]{64}) \*(.+)$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_sums_text(packet_dir: Path) -> str:
    lines = []
    for path in sorted(packet_dir.iterdir(), key=lambda p: p.name):
        if not path.is_file() or path.name == SUMS_NAME:
            continue
        lines.append(f"{sha256_file(path)} *{path.name}")
    return "\n".join(lines) + "\n"


class FormHTMLParser(HTMLParser):
    """Extract decision items, radio states and links from REVIEW-ENTRY.html."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.item_stack: list[int | None] = []
        self.item_order: list[int] = []
        self.titles: dict[int, str] = {}
        self.radios: list[dict[str, str | bool | None]] = []
        self.textareas: list[tuple[str | None, str]] = []
        self.text_inputs: list[tuple[str | None, str]] = []
        self.links: list[tuple[str, str]] = []
        self.images: list[str] = []
        self._title_item: int | None = None
        self._title_chunks: list[str] = []
        self._ta_id: str | None = None
        self._ta_chunks: list[str] | None = None
        self._link_href: str | None = None
        self._link_chunks: list[str] = []

    @staticmethod
    def _attrs(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {k: (v if v is not None else "") for k, v in attrs}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = self._attrs(attrs)
        classes = set(a.get("class", "").split())
        parent_item: int | None = next((x for x in reversed(self.item_stack) if x is not None), None) if tag == "div" else None
        current_item: int | None = None
        if tag == "div":
            if "data-item" in a and a["data-item"].isdigit():
                current_item = int(a["data-item"])
                self.item_order.append(current_item)
            self.item_stack.append(current_item)

        if tag == "div" and "item-title" in classes and parent_item is not None:
            self._title_item = parent_item
            self._title_chunks = []

        if tag == "input":
            if a.get("type") == "radio":
                self.radios.append({
                    "name": a.get("name"),
                    "value": a.get("value"),
                    "checked": "checked" in a,
                })
            elif a.get("type") in ("text", "date"):
                self.text_inputs.append((a.get("id"), a.get("value", "")))
        elif tag == "textarea":
            self._ta_id = a.get("id")
            self._ta_chunks = []
        elif tag == "a":
            self._link_href = a.get("href", "")
            self._link_chunks = []
        elif tag == "img":
            self.images.append(a.get("src", ""))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        # Self-closing inputs like `<input ... checked/>` must not bypass radio/default checks.
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self._title_item is not None:
            self.titles[self._title_item] = "".join(self._title_chunks).strip()
            self._title_item = None
            self._title_chunks = []
        if tag == "textarea" and self._ta_chunks is not None:
            self.textareas.append((self._ta_id, "".join(self._ta_chunks)))
            self._ta_id = None
            self._ta_chunks = None
        if tag == "a" and self._link_href is not None:
            self.links.append((self._link_href, "".join(self._link_chunks).strip()))
            self._link_href = None
            self._link_chunks = []
        if self.item_stack:
            closed = self.item_stack.pop()

    def handle_data(self, data: str) -> None:
        if self._title_item is not None:
            self._title_chunks.append(data)
        if self._ta_chunks is not None:
            self._ta_chunks.append(data)
        if self._link_href is not None:
            self._link_chunks.append(data)


def parse_markdown_items(text: str) -> dict[int, str]:
    items: dict[int, str] = {}
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = line.startswith("## 判定项")
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0].isdigit():
            continue
        number = int(cells[0])
        items[number] = cells[1].replace("`", "").strip()
    return items


def verify_review_packet(packet_dir: Path, repo_root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    packet_dir = Path(packet_dir)
    sums_path = packet_dir / SUMS_NAME
    if not sums_path.is_file():
        return [f"missing {SUMS_NAME} in {packet_dir}"]

    raw_sums = sums_path.read_bytes()
    if raw_sums.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{SUMS_NAME} must not have a UTF-8 BOM")
    if b"\r" in raw_sums:
        errors.append(f"{SUMS_NAME} must use LF line endings, found CR bytes")
    try:
        sums_text = raw_sums.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [f"{SUMS_NAME} is not valid UTF-8: {exc}"]

    listed: dict[str, str] = {}
    for lineno, line in enumerate(sums_text.splitlines(), start=1):
        if not line:
            continue
        match = SUM_LINE_RE.match(line)
        if not match:
            errors.append(f"{SUMS_NAME}:{lineno} invalid line format: {line!r}")
            continue
        sha, name = match.group(1), match.group(2)
        if name == SUMS_NAME:
            errors.append(f"{SUMS_NAME} must not list itself")
        if "/" in name or "\\" in name or name in (".", ".."):
            errors.append(f"{SUMS_NAME}:{lineno} only flat filenames are allowed: {name}")
            continue
        if name in listed:
            errors.append(f"{SUMS_NAME}:{lineno} duplicate entry: {name}")
        listed[name] = sha

    actual_files = {p.name for p in packet_dir.iterdir() if p.is_file() and p.name != SUMS_NAME}
    missing_entries = sorted(actual_files - set(listed))
    extra_entries = sorted(set(listed) - actual_files)
    for name in missing_entries:
        errors.append(f"{SUMS_NAME} missing entry for file: {name}")
    for name in extra_entries:
        errors.append(f"{SUMS_NAME} lists non-existent file: {name}")

    for name, expected in sorted(listed.items()):
        target = packet_dir / name
        if target.is_file():
            data = target.read_bytes()
            actual = sha256_bytes(data)
            if actual != expected:
                errors.append(f"SHA-256 mismatch for {name}: listed {expected}, actual {actual}")
            if target.suffix.lower() in {".md", ".json", ".html", ".txt"} and b"\r" in data:
                errors.append(
                    f"{name} contains CR line-ending bytes; normalize text files to LF so hashes stay identical across platforms"
                )

    capture_files: set[str] = set()
    captures_path = packet_dir / "review-captures.json"
    if captures_path.is_file():
        try:
            captures = json.loads(captures_path.read_text(encoding="utf-8"))
            for ref_key, default_file in (
                ("package_validation_file", "package-validation.json"),
                ("geometry_audit_file", "ply-glb-consistency-audit.json"),
            ):
                ref = captures.get(ref_key)
                if not isinstance(ref, dict) or ref.get("sha256") is None:
                    errors.append(f"review-captures.json {ref_key} missing")
                    continue
                ref_file = packet_dir / str(ref.get("file") or default_file)
                if not ref_file.is_file():
                    errors.append(f"review-captures.json {ref_key} target missing: {ref_file.name}")
                elif sha256_file(ref_file) != ref["sha256"]:
                    errors.append(f"review-captures.json {ref_key}.sha256 does not match file bytes")
            shots = captures.get("captures", [])
            if len(shots) != 20:
                errors.append(f"expected 20 review screenshots in review-captures.json, got {len(shots)}")
            for shot in shots:
                shot_path = packet_dir / str(shot.get("file", ""))
                if shot.get("file"):
                    capture_files.add(str(shot["file"]))
                if not shot_path.is_file():
                    errors.append(f"capture file missing: {shot.get('file')}")
                    continue
                if sha256_file(shot_path) != shot.get("screenshotSha256"):
                    errors.append(f"screenshotSha256 mismatch in review-captures.json for {shot_path.name}")
                if shot_path.stat().st_size != shot.get("screenshotBytes"):
                    errors.append(f"screenshotBytes mismatch in review-captures.json for {shot_path.name}")
        except Exception as exc:
            errors.append(f"review-captures.json invalid: {exc}")
    else:
        errors.append("missing review-captures.json")

    form_md_path = packet_dir / "HUMAN-ACCEPTANCE-FORM.md"
    entry_html_path = packet_dir / "REVIEW-ENTRY.html"
    if form_md_path.is_file() and entry_html_path.is_file():
        md_items = parse_markdown_items(form_md_path.read_text(encoding="utf-8"))
        parser = FormHTMLParser()
        parser.feed(entry_html_path.read_text(encoding="utf-8"))
        parser.close()

        if sorted(md_items) != [1, 2, 3, 4, 5, 6, 7]:
            errors.append(f"Markdown decision items must be 1..7, got {sorted(md_items)}")
        if parser.item_order != [1, 2, 3, 4, 5, 6, 7]:
            errors.append(f"HTML decision items must appear in order 1..7, got {parser.item_order}")
        for n in range(1, 8):
            html_title = parser.titles.get(n, "")
            html_title = re.sub(rf"^{n}\.\s*", "", html_title).strip()
            md_title = md_items.get(n, "")
            if html_title != md_title:
                errors.append(f"item {n} title differs between HTML and Markdown:\n  HTML: {html_title}\n  MD:   {md_title}")
            values = [r["value"] for r in parser.radios if r["name"] == f"q{n}"]
            if sorted(str(v) for v in values) != ["FAIL", "PARTIAL", "PASS"]:
                errors.append(f"HTML q{n} radios must be PASS/PARTIAL/FAIL, got {values}")

        expected_r001_radios = {
            "r001-mode": ["keep", "new"],
            "r001-kp": ["FAIL", "PARTIAL", "PASS"],
            "r001-ind": ["FAIL", "PARTIAL", "PASS"],
            "r001-mesh": ["FAIL", "PARTIAL", "PASS"],
            "r001-baseline": ["NO", "YES"],
        }
        for group, expected_values in expected_r001_radios.items():
            values = [str(r["value"]) for r in parser.radios if r["name"] == group]
            if sorted(values) != expected_values:
                errors.append(f"HTML {group} radios must be {expected_values}, got {values}")

        for radio in parser.radios:
            if radio["checked"]:
                errors.append(f"HTML radio must default to unchecked: {radio}")
        for field_id, value in parser.textareas:
            if value.strip():
                errors.append(f"HTML textarea #{field_id} must default to empty, got {value!r}")
        for field_id, value in parser.text_inputs:
            if value.strip():
                errors.append(f"HTML input #{field_id} must default to empty, got {value!r}")

        # Local relative href/src links in HTML must resolve inside the repository.
        targets = [href for href, _ in parser.links] + list(parser.images)
        for target in targets:
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            clean = target.split("#", 1)[0].split("?", 1)[0]
            candidate = (entry_html_path.parent / clean).resolve()
            try:
                candidate.relative_to(repo_root.resolve())
            except ValueError:
                errors.append(f"HTML local link escapes repository: {target}")
                continue
            if not candidate.exists():
                errors.append(f"HTML broken local link: {target} -> {candidate}")

        # Every screenshot listed in review-captures.json must be visible as an <img> in REVIEW-ENTRY.html.
        packet_dir_resolved = packet_dir.resolve()
        embedded_packet_pngs = set()
        for src in parser.images:
            clean_src = src.split("#", 1)[0].split("?", 1)[0]
            src_path = (entry_html_path.parent / clean_src).resolve()
            if src_path.parent == packet_dir_resolved and src_path.suffix.lower() == ".png":
                embedded_packet_pngs.add(src_path.name)
        missing_pngs = sorted(capture_files - embedded_packet_pngs)
        if missing_pngs:
            errors.append(
                f"review-captures.json screenshots missing as <img> in REVIEW-ENTRY.html: {', '.join(missing_pngs)}"
            )

        # R-001 "new decision" must collect structured values and cannot generate an empty-decision summary.
        html_text = entry_html_path.read_text(encoding="utf-8")
        for group in ("r001-kp", "r001-ind", "r001-mesh", "r001-baseline"):
            if not re.search(rf'!radioVal\("{group}"\)\)\s*missing\.push\(', html_text):
                errors.append(f"HTML generate-summary validation missing required radio check for {group}")
        if not re.search(r'!val\("r001-note"\)\)\s*missing\.push\(', html_text):
            errors.append("HTML generate-summary validation missing required non-empty r001-note check")

        # External R-001 preview images must exist and match the upstream artifacts/SHA256SUMS.txt.
        artifacts_root = (repo_root / "04-experiments" / "R-001-ETH3D" / "artifacts").resolve()
        upstream_sums_path = artifacts_root / "SHA256SUMS.txt"
        upstream_sums: dict[str, str] = {}
        if upstream_sums_path.is_file():
            for line in upstream_sums_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    sha, rel = line.split(None, 1)
                    upstream_sums[rel.strip().lstrip("*").replace("\\", "/")] = sha
        for src in parser.images:
            clean_src = src.split("#", 1)[0].split("?", 1)[0]
            if src.startswith(("http://", "https://", "data:")):
                continue
            candidate = (entry_html_path.parent / clean_src).resolve()
            try:
                rel_to_artifacts = candidate.relative_to(artifacts_root).as_posix()
            except ValueError:
                continue
            if not candidate.is_file():
                continue  # already reported as broken local link above
            if not upstream_sums_path.is_file():
                errors.append(f"missing upstream SHA256SUMS.txt for external image: {src}")
            elif upstream_sums.get(rel_to_artifacts) != sha256_file(candidate):
                errors.append(
                    f"external image does not match upstream SHA256SUMS.txt ({rel_to_artifacts}): {src}"
                )

        # Related-documents section must use clickable <a href> links, not bare <code> filenames.
        marker = "<h2>关联文档"
        if marker in html_text:
            tail = html_text.split(marker, 1)[1].split("</section>", 1)[0]
            for doc_name in ("HUMAN-ACCEPTANCE-FORM.md", "README.md", "GEOMETRY-AUDIT.md", "review-captures.json", "package-validation.json"):
                if f'href="{doc_name}"' not in tail:
                    errors.append(f"Related documents section missing clickable link for {doc_name}")
    else:
        errors.append("missing HUMAN-ACCEPTANCE-FORM.md or REVIEW-ENTRY.html")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet-dir", type=Path, default=DEFAULT_PACKET_DIR)
    parser.add_argument("--write-sums", action="store_true", help="Regenerate SHA256SUMS.txt before verifying")
    args = parser.parse_args()
    packet_dir = args.packet_dir.resolve()
    if args.write_sums:
        (packet_dir / SUMS_NAME).write_text(build_sums_text(packet_dir), encoding="utf-8", newline="\n")
        print(f"Wrote {packet_dir / SUMS_NAME}")
    errors = verify_review_packet(packet_dir)
    print("REVIEW PACKET VERIFICATION")
    print("=" * 26)
    if errors:
        for err in errors:
            print(f"FAIL  {err}")
        print(f"RESULT: FAIL ({len(errors)} errors)")
        return 1
    print(f"PASS  SHA256SUMS.txt complete and byte-accurate ({packet_dir})")
    print("PASS  review-captures.json embedded hashes match file bytes (20 screenshots + validation + audit)")
    print("PASS  REVIEW-ENTRY.html matches HUMAN-ACCEPTANCE-FORM.md items 1..7 verbatim and defaults blank")
    print("PASS  all local relative links/images in REVIEW-ENTRY.html resolve inside the repository")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
