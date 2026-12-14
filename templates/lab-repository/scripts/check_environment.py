#!/usr/bin/env python3
"""Report reconstruction prerequisites without modifying the machine."""
from __future__ import annotations
import json
import platform
import shutil
import subprocess
import sys

COMMANDS = ("colmap", "7z", "nvidia-smi", "ffmpeg")

def probe(command: str) -> dict:
    path = shutil.which(command)
    if not path:
        return {"available": False, "path": None, "version": None}
    try:
        proc = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=10)
        output = (proc.stdout or proc.stderr).strip().splitlines()
        version = output[0] if output else f"exit={proc.returncode}"
    except Exception as exc:
        version = f"probe_failed: {exc}"
    return {"available": True, "path": path, "version": version}

report = {"python": sys.version, "platform": platform.platform(), "commands": {name: probe(name) for name in COMMANDS}}
print(json.dumps(report, ensure_ascii=False, indent=2))
