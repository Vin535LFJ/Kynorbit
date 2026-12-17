#!/usr/bin/env python3
"""Build a v1 scene package from a Scene Package Spec (PD-002).

Example:

    python kynorbit-lab/scripts/build_scene_package.py \\
        --spec 04-experiments/R-001-ETH3D/scene-packages/independent-2400.spec.json \\
        --package-root D:/KynorbitScenes/r001-delivery-area-independent-2400-v2 \\
        --source-root R001_RUN=D:/KynorbitRuns/R001/independent-sfm-dense-2400/R-001_20261216T121257Z \\
        --code-commit $(git rev-parse HEAD)

Source roots can also be supplied through ``KYNORBIT_SOURCE_ROOT_<NAME>``.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import scene_package  # noqa: E402
from kynorbit_lab.datasets import DatasetResolver  # noqa: E402


def parse_source_root(value: str) -> tuple[str, str]:
    if "=" not in value:
        raise argparse.ArgumentTypeError(f"expected NAME=PATH, got {value!r}")
    name, path = value.split("=", 1)
    if not name or not path:
        raise argparse.ArgumentTypeError(f"expected NAME=PATH, got {value!r}")
    return name, path


def detect_code_commit() -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "0000000"
    return result.stdout.strip() or "0000000"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument(
        "--source-root",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help="Directory for a source root referenced by the spec (repeatable).",
    )
    parser.add_argument("--code-commit", default=None, help="Defaults to the current git HEAD.")
    parser.add_argument("--link-mode", choices=("copy", "hardlink"), default="copy")
    parser.add_argument(
        "--data-root",
        type=Path,
        help="Dataset Resolver data root; enables the reserved DATASET source root.",
    )
    parser.add_argument(
        "--extra-root",
        action="append",
        default=[],
        type=Path,
        help="Additional Dataset Resolver root (repeatable).",
    )
    parser.add_argument(
        "--license-purpose",
        choices=("experiment", "commercial"),
        default="experiment",
        help="License gate checked when the DATASET source root is resolved.",
    )
    parser.add_argument("--report", type=Path, help="Write the JSON build result to this path.")
    args = parser.parse_args()

    roots = dict(parse_source_root(item) for item in args.source_root)
    resolver = None
    if args.data_root or args.extra_root:
        resolver = DatasetResolver(project_root=ROOT, data_root=args.data_root, extra_roots=args.extra_root)
    try:
        result = scene_package.build_scene_package(
            args.spec,
            args.package_root,
            source_roots=roots,
            code_commit=args.code_commit or detect_code_commit(),
            link_mode=args.link_mode,
            resolver=resolver,
            license_purpose=args.license_purpose,
        )
    except scene_package.ScenePackageError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    print(payload)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload + "\n", encoding="utf-8", newline="\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
