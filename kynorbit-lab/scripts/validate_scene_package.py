#!/usr/bin/env python3
"""Validate a Kynorbit scene package against the v1 manifest contracts (DP0)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.contracts import validate_scene_package  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package_root", type=Path, help="Scene package directory containing scene.json")
    parser.add_argument("--scene-filename", default="scene.json")
    args = parser.parse_args()
    result = validate_scene_package(args.package_root, scene_filename=args.scene_filename)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
