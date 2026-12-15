#!/usr/bin/env python3
"""Report reconstruction prerequisites without modifying the machine."""
from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys

PROBES = {
    "colmap": ["-h"],
    "7z": ["i"],
    "nvidia-smi": ["--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
    "ffmpeg": ["-version"],
}


def probe(command: str, arguments: list[str]) -> dict:
    path = shutil.which(command)
    if not path:
        return {"available": False, "path": None, "exit_code": None, "summary": None}
    try:
        proc = subprocess.run([path, *arguments], capture_output=True, text=True, timeout=15)
        output = (proc.stdout or proc.stderr).strip().splitlines()
        return {
            "available": True,
            "path": path,
            "exit_code": proc.returncode,
            "summary": output[:3],
        }
    except Exception as exc:
        return {"available": True, "path": path, "exit_code": None, "summary": [f"probe_failed: {exc}"]}


def main() -> int:
    report = {
        "python": sys.version,
        "platform": platform.platform(),
        "commands": {name: probe(name, args) for name, args in PROBES.items()},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
