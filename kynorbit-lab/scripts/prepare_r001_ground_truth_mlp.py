#!/usr/bin/env python3
"""Prepare an ETH3D MeshLab project for the official evaluator container."""
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

IDENTITY = "1 0 0 0\n0 1 0 0\n0 0 1 0\n0 0 0 1"


def find_scan_eval_files(data_root: Path) -> list[Path]:
    return sorted(
        path.resolve()
        for path in data_root.rglob("*.ply")
        if path.is_file() and "scan_eval" in path.as_posix().casefold()
    )


def find_alignment_file(data_root: Path, explicit: Path | None) -> Path | None:
    if explicit is not None:
        candidate = explicit.expanduser().resolve()
        if not candidate.is_file():
            raise FileNotFoundError(f"Alignment file not found: {candidate}")
        return candidate
    candidates = sorted(path.resolve() for path in data_root.rglob("scan_alignment.mlp"))
    if len(candidates) > 1:
        raise ValueError("Multiple scan_alignment.mlp files found; use --alignment-file")
    return candidates[0] if candidates else None


def container_path(mesh_path: Path, data_root: Path, mount_point: str) -> str:
    try:
        relative = mesh_path.resolve().relative_to(data_root.resolve())
    except ValueError as exc:
        raise ValueError(f"Scan file is outside the data root: {mesh_path}") from exc
    return str(PurePosixPath(mount_point) / PurePosixPath(relative.as_posix()))


def resolve_mesh_reference(filename: str, alignment_file: Path, scans: list[Path]) -> Path | None:
    raw = Path(filename.replace("\\", "/"))
    candidates = []
    if raw.is_absolute():
        candidates.append(raw.resolve())
    else:
        candidates.append((alignment_file.parent / raw).resolve())
        candidates.append((alignment_file.parent / raw.name).resolve())
    scan_lookup = {path.resolve(): path for path in scans}
    for candidate in candidates:
        if candidate in scan_lookup:
            return scan_lookup[candidate]
    matches = [scan for scan in scans if scan.name.casefold() == raw.name.casefold()]
    if len(matches) > 1:
        raise ValueError(f"Ambiguous scan filename in alignment file: {filename}")
    return matches[0] if matches else None


def prepare_mlp(
    data_root: Path,
    output_file: Path,
    alignment_file: Path | None = None,
    mount_point: str = "/data",
) -> dict:
    data_root = data_root.expanduser().resolve()
    output_file = output_file.expanduser().resolve()
    if not data_root.is_dir():
        raise ValueError(f"Data root does not exist: {data_root}")
    if not mount_point.startswith("/") or mount_point == "/":
        raise ValueError("Container mount point must be absolute and non-root, e.g. /data")

    scans = find_scan_eval_files(data_root)
    if not scans:
        raise ValueError("No scan_eval PLY files found")
    alignment = find_alignment_file(data_root, alignment_file)
    mesh_records: list[tuple[Path, str, str]] = []

    if alignment is None:
        if len(scans) != 1:
            raise ValueError(
                "Multiple scan_eval PLY files exist but scan_alignment.mlp is missing; "
                "refusing to guess coordinate transforms"
            )
        mesh_records.append((scans[0], scans[0].stem, IDENTITY))
        alignment_mode = "single_scan_identity_no_alignment_file"
    else:
        try:
            document = ET.parse(alignment)
        except ET.ParseError as exc:
            raise ValueError(f"Invalid MeshLab alignment XML: {alignment}: {exc}") from exc
        root = document.getroot()
        if root.tag != "MeshLabProject":
            raise ValueError(f"Not a MeshLab project: {alignment}")
        mesh_group = root.find("MeshGroup")
        if mesh_group is None:
            raise ValueError(f"MeshLab project has no MeshGroup: {alignment}")

        matched: dict[Path, tuple[str, str]] = {}
        for element in mesh_group.findall("MLMesh"):
            filename = element.get("filename")
            label = element.get("label") or (Path(filename).stem if filename else "scan")
            if not filename:
                raise ValueError("An MLMesh entry is missing its filename")
            scan = resolve_mesh_reference(filename, alignment, scans)
            if scan is None:
                continue
            matrix = element.findtext("MLMatrix44")
            if matrix is None or len(matrix.split()) != 16:
                raise ValueError(f"Missing or invalid MLMatrix44 for {filename}")
            matched[scan] = (label, " ".join(matrix.split()))

        missing = [scan for scan in scans if scan not in matched]
        if missing:
            raise ValueError(
                "scan_alignment.mlp lacks transforms for scan_eval file(s): "
                + ", ".join(scan.name for scan in missing)
            )
        for scan in scans:
            label, matrix = matched[scan]
            mesh_records.append((scan, label, matrix))
        alignment_mode = "official_scan_alignment_mlp_preserved"

    root = ET.Element("MeshLabProject")
    group = ET.SubElement(root, "MeshGroup")
    for scan, label, matrix in mesh_records:
        element = ET.SubElement(
            group,
            "MLMesh",
            {"label": label, "filename": container_path(scan, data_root, mount_point)},
        )
        ET.SubElement(element, "MLMatrix44").text = matrix
    ET.SubElement(root, "RasterGroup")
    ET.SubElement(root, "MeshLabSettings")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(output_file, encoding="utf-8", xml_declaration=True)

    return {
        "status": "PREPARED",
        "alignment_mode": alignment_mode,
        "source_alignment_file": str(alignment) if alignment else None,
        "output_file": str(output_file),
        "mesh_count": len(mesh_records),
        "meshes": [
            {
                "label": label,
                "source": str(scan),
                "container_path": container_path(scan, data_root, mount_point),
                "matrix44": matrix,
            }
            for scan, label, matrix in mesh_records
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--alignment-file", type=Path)
    parser.add_argument("--mount-point", default="/data")
    args = parser.parse_args()
    try:
        report = prepare_mlp(args.data_root, args.output, args.alignment_file, args.mount_point)
    except Exception as exc:
        print(json.dumps({"status": "PREPARE_FAILED", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
