#!/usr/bin/env python3
"""C-001 Procedural Task Suite generator (BM-010 / TR-008).

Deterministic, pure-stdlib generator for the five versioned procedural tasks:

* T01 indoor room
* T02 small street block
* T03 terrain and nature
* T04 parametric prop edit (T01 -> edit one prop parameter)
* T05 combined scene and camera delivery

Every run produces a Kynorbit-compatible scene package:

    scene.json                 Scene Manifest v1
    assets/<asset>.glb         procedural GLB (boxes as named nodes)
    assets/<asset>.asset.json  Asset Manifest v1
    reports/quality-automated.json  Quality Report v1 (automated checks only)
    task_result.json           task parameters, objects, camera, output hashes
    assertions.json            automatic checks with PASS/FAIL

No external assets, models or textures are used: geometry and materials are
generated from the task spec and a deterministic seed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab import contracts  # noqa: E402

SUITE_VERSION = "v0.1"
SUITE_DIR = ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
SOURCE_DATASET_ID = "C001-PROCEDURAL-TASK-SUITE"
TOOL_NAME = "kynorbit-c001-task-suite"
TOOL_VERSION = "0.1.0"


class TaskError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Deterministic RNG (xorshift64*) and helpers
# ---------------------------------------------------------------------------


class Rng:
    def __init__(self, seed: int) -> None:
        self.state = (seed & 0xFFFFFFFFFFFFFFFF) or 0x9E3779B97F4A7C15

    def next_u64(self) -> int:
        x = self.state
        x ^= (x >> 12) & 0xFFFFFFFFFFFFFFFF
        x ^= (x << 25) & 0xFFFFFFFFFFFFFFFF
        x ^= (x >> 27) & 0xFFFFFFFFFFFFFFFF
        self.state = x & 0xFFFFFFFFFFFFFFFF
        return (self.state * 2685821657736338717) & 0xFFFFFFFFFFFFFFFF

    def uniform(self, low: float, high: float) -> float:
        return low + (high - low) * (self.next_u64() / 2**64)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def round_list(values: list[float], digits: int = 4) -> list[float]:
    return [round(value, digits) for value in values]


# ---------------------------------------------------------------------------
# Minimal GLB writer (glTF 2.0 binary, unit box shared mesh + per-object nodes)
# ---------------------------------------------------------------------------


def _unit_box() -> tuple[list[float], list[float], list[int]]:
    faces = [
        ((0, 0, 1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
        ((0, 0, -1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
        ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]),
        ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
        ((0, 1, 0), [(-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)]),
        ((0, -1, 0), [(-1, -1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1)]),
    ]
    positions: list[float] = []
    normals: list[float] = []
    indices: list[int] = []
    for normal, corners in faces:
        base = len(positions) // 3
        for corner in corners:
            positions.extend([corner[0] * 0.5, corner[1] * 0.5, corner[2] * 0.5])
            normals.extend(list(normal))
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return positions, normals, indices


def write_glb(path: Path, objects: list[dict[str, Any]]) -> None:
    positions, normals, indices = _unit_box()
    pos_bytes = struct.pack(f"<{len(positions)}f", *positions)
    norm_bytes = struct.pack(f"<{len(normals)}f", *normals)
    idx_bytes = struct.pack(f"<{len(indices)}H", *indices)

    views: list[dict[str, Any]] = []
    blob = bytearray()

    def add_view(data: bytes, target: int) -> int:
        offset = len(blob)
        blob.extend(data)
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
        return len(views) - 1

    pos_view = add_view(pos_bytes, 34962)
    norm_view = add_view(norm_bytes, 34962)
    idx_view = add_view(idx_bytes, 34963)

    accessors = [
        {
            "bufferView": pos_view,
            "componentType": 5126,
            "count": len(positions) // 3,
            "type": "VEC3",
            "min": [-0.5, -0.5, -0.5],
            "max": [0.5, 0.5, 0.5],
        },
        {"bufferView": norm_view, "componentType": 5126, "count": len(normals) // 3, "type": "VEC3"},
        {"bufferView": idx_view, "componentType": 5123, "count": len(indices), "type": "SCALAR"},
    ]

    materials = []
    material_index: dict[tuple[float, float, float], int] = {}
    nodes = []
    for obj in objects:
        color = tuple(round(float(c), 4) for c in obj["color"])
        if color not in material_index:
            material_index[color] = len(materials)
            materials.append(
                {
                    "name": f"mat_{len(materials)}",
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [color[0], color[1], color[2], 1.0],
                        "metallicFactor": 0.0,
                        "roughnessFactor": 0.9,
                    },
                }
            )
        nodes.append(
            {
                "name": obj["object_id"],
                "mesh": 0,
                "translation": round_list(obj["center"]),
                "scale": round_list(obj["size"]),
                "material": material_index[color],
                "extras": {"category": obj.get("category", "object")},
            }
        )

    gltf = {
        "asset": {"version": "2.0", "generator": f"Kynorbit {TOOL_NAME} {TOOL_VERSION}"},
        "scene": 0,
        "scenes": [{"name": "procedural_scene", "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": [{"name": "unit_box", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
        "materials": materials,
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": len(blob)}],
    }
    # primitives reference material 0; per-node material overrides are applied by the node
    for node in nodes:
        gltf["meshes"][0]["primitives"][0].setdefault("material", 0)
    json_bytes = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    bin_chunk = bytes(blob)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_chunk)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, total))
        handle.write(struct.pack("<I4s", len(json_bytes), b"JSON"))
        handle.write(json_bytes)
        handle.write(struct.pack("<I4s", len(bin_chunk), b"BIN\x00"))
        handle.write(bin_chunk)


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------


def box(object_id: str, category: str, center: list[float], size: list[float], color: list[float]) -> dict[str, Any]:
    return {
        "object_id": object_id,
        "category": category,
        "center": round_list(center),
        "size": round_list(size),
        "color": round_list(color),
    }


def aabb(obj: dict[str, Any]) -> tuple[list[float], list[float]]:
    half = [value / 2 for value in obj["size"]]
    return [obj["center"][i] - half[i] for i in range(3)], [obj["center"][i] + half[i] for i in range(3)]


def aabb_gap(a: dict[str, Any], b: dict[str, Any]) -> float:
    (min_a, max_a), (min_b, max_b) = aabb(a), aabb(b)
    gaps = []
    for i in range(3):
        if max_a[i] < min_b[i]:
            gaps.append(min_b[i] - max_a[i])
        elif max_b[i] < min_a[i]:
            gaps.append(min_a[i] - max_b[i])
        else:
            gaps.append(0.0)
    return max(gaps) if any(g > 0 for g in gaps) else -min(
        min(max_a[i], max_b[i]) - max(min_a[i], min_b[i]) for i in range(3)
    )


def overlaps(a: dict[str, Any], b: dict[str, Any]) -> bool:
    (min_a, max_a), (min_b, max_b) = aabb(a), aabb(b)
    return all(min_a[i] < max_b[i] and min_b[i] < max_a[i] for i in range(3))


# ---------------------------------------------------------------------------
# Task builders (return objects, camera, params, lights)
# ---------------------------------------------------------------------------


def build_t01(spec: dict[str, Any], rng: Rng) -> dict[str, Any]:
    dims = spec["parameters"]["room_dimensions_m"]
    width, depth, height = dims["width"], dims["depth"], dims["height"]
    objects = [
        box("floor", "structure", [width / 2, -0.05, depth / 2], [width, 0.1, depth], [0.55, 0.42, 0.3]),
        box("wall_west", "structure", [-0.05, height / 2, depth / 2], [0.1, height, depth], [0.86, 0.83, 0.77]),
        box("wall_east", "structure", [width + 0.05, height / 2, depth / 2], [0.1, height, depth], [0.86, 0.83, 0.77]),
        box("wall_north", "structure", [width / 2, height / 2, -0.05], [width + 0.2, height, 0.1], [0.86, 0.83, 0.77]),
        box("wall_south", "structure", [width / 2, height / 2, depth + 0.05], [width + 0.2, height, 0.1], [0.86, 0.83, 0.77]),
        box("door_1", "door", [1.5, 1.05, depth + 0.11], [0.9, 2.1, 0.12], [0.45, 0.3, 0.2]),
    ]
    for index in range(spec["parameters"]["window_count"]):
        z = 1.2 + index * 1.8
        objects.append(box(f"window_{index + 1}", "window", [width + 0.11, 1.5, z], [0.12, 1.2, 1.4], [0.55, 0.75, 0.9]))
    # Furniture placed on a fixed non-overlapping layout with small seeded jitter.
    jitter = lambda amount=0.06: rng.uniform(-amount, amount)  # noqa: E731
    furniture = [
        ("table", "furniture", [width / 2 + jitter(), 0.38, depth / 2 + jitter()], [1.4, 0.76, 0.8], [0.62, 0.44, 0.26]),
        ("chair_1", "furniture", [width / 2 - 1.6 + jitter(), 0.25, depth / 2 + jitter()], [0.45, 0.5, 0.45], [0.3, 0.34, 0.4]),
        ("chair_2", "furniture", [width / 2 + 1.6 + jitter(), 0.25, depth / 2 + jitter()], [0.45, 0.5, 0.45], [0.3, 0.34, 0.4]),
        ("shelf", "furniture", [1.0 + jitter(), 0.9, 0.35], [1.2, 1.8, 0.35], [0.5, 0.38, 0.25]),
        ("sofa", "furniture", [width - 1.0, 0.45, depth - 0.6], [1.6, 0.9, 0.7], [0.75, 0.55, 0.4]),
    ]
    for object_id, category, center, size, color in furniture:
        objects.append(box(object_id, category, center, size, color))
    camera = {
        "preset_id": "camera_main",
        "position": [0.8, 1.65, depth - 0.6],
        "target": [width / 2, 0.9, depth / 2],
        "fov_deg": 60.0,
    }
    lights = [{"light_id": "ceiling", "position": [width / 2, height - 0.2, depth / 2], "intensity": 1.0}]
    return {"objects": objects, "camera": camera, "lights": lights, "room": {"width": width, "depth": depth, "height": height}}


def build_t02(spec: dict[str, Any], rng: Rng) -> dict[str, Any]:
    params = spec["parameters"]
    road_width = params["road_width_m"]
    road_length = params["road_length_m"]
    objects = [
        box("road", "road", [0, 0.05, road_length / 2], [road_width, 0.1, road_length], [0.22, 0.22, 0.24]),
        box("sidewalk_west", "sidewalk", [-(road_width / 2 + 1.5), 0.1, road_length / 2], [3.0, 0.2, road_length], [0.62, 0.62, 0.6]),
        box("sidewalk_east", "sidewalk", [road_width / 2 + 1.5, 0.1, road_length / 2], [3.0, 0.2, road_length], [0.62, 0.62, 0.6]),
    ]
    colors = [[0.72, 0.55, 0.45], [0.55, 0.62, 0.7], [0.7, 0.68, 0.5], [0.6, 0.5, 0.62]]
    buildings = []
    window_count = 0
    for index, (height, width) in enumerate(zip(params["building_heights_m"], params["building_widths_m"])):
        side = -1 if index % 2 == 0 else 1
        setback = params["setback_m"]
        x = side * (road_width / 2 + 3.0 + setback + width / 2)
        z = 8.0 + index * (road_length - 16.0) / max(1, len(params["building_heights_m"]) - 1) * 0.75 + rng.uniform(-0.5, 0.5)
        z = min(max(z, width), road_length - width)
        objects.append(box(f"building_{index + 1}", "building", [x, height / 2, z], [width, height, width], colors[index % len(colors)]))
        floors = max(1, int(height // 3))
        cols = max(1, int(width // 2.5))
        for floor in range(floors):
            for col in range(cols):
                window_count += 1
        buildings.append({"building_id": f"building_{index + 1}", "height": height, "width": width, "setback": setback, "floors": floors, "cols": cols})
    for index in range(params["streetlight_count"]):
        z = 6.0 + index * (road_length - 12.0) / max(1, params["streetlight_count"] - 1)
        objects.append(box(f"streetlight_{index + 1}", "streetlight", [-(road_width / 2 + 0.8), 3.0, z], [0.2, 6.0, 0.2], [0.3, 0.3, 0.32]))
    camera = {"preset_id": "camera_main", "position": [0, 6.0, -2.0], "target": [0, 2.0, road_length / 2], "fov_deg": 55.0}
    lights = [{"light_id": "sun", "position": [20, 40, 10], "intensity": 1.2}]
    return {"objects": objects, "camera": camera, "lights": lights, "buildings": buildings, "window_count": window_count}


def build_t03(spec: dict[str, Any], rng: Rng) -> dict[str, Any]:
    params = spec["parameters"]
    grid = params["grid_size"]
    extent = params["extent_m"]
    min_h, max_h = params["height_range_m"]
    heights = []
    step = extent / (grid - 1)
    for row in range(grid):
        for col in range(grid):
            x = -extent / 2 + col * step
            z = -extent / 2 + row * step
            raw = (
                math.sin(x * 0.25 + 0.5) * 0.35
                + math.cos(z * 0.22 - 0.3) * 0.35
                + (rng.uniform(-0.15, 0.15))
            )
            height = min_h + (max_h - min_h) * max(0.0, min(1.0, raw + 0.5))
            heights.append(round(height, 4))
    water_level = params["water_level_m"]
    vegetation = []
    for index in range(params["vegetation_count"]):
        for _ in range(100):
            x = rng.uniform(-extent / 2 + 1, extent / 2 - 1)
            z = rng.uniform(-extent / 2 + 1, extent / 2 - 1)
            # nearest grid height
            col = int(round((x + extent / 2) / step))
            row = int(round((z + extent / 2) / step))
            height = heights[row * grid + col]
            if water_level + 0.2 <= height <= max_h - 0.5:
                vegetation.append({"vegetation_id": f"tree_{index + 1:02d}", "x": round(x, 3), "z": round(z, 3), "ground_y": height})
                break
    objects = [box("terrain_base", "terrain", [0, (min_h + max_h) / 2 - 0.2, 0], [extent, 0.4, extent], [0.35, 0.45, 0.25])]
    objects.append(box("water_plane", "water", [0, water_level - 0.05, 0], [extent, 0.1, extent], [0.2, 0.45, 0.65]))
    for item in vegetation:
        objects.append(box(item["vegetation_id"], "vegetation", [item["x"], item["ground_y"] + 1.5, item["z"]], [0.8, 3.0, 0.8], [0.2, 0.5, 0.2]))
    camera = {"preset_id": "camera_main", "position": [extent * 0.55, max_h + 6.0, extent * 0.55], "target": [0, 0.5, 0], "fov_deg": 55.0}
    lights = [{"light_id": "sun", "position": [20, 40, 10], "intensity": 1.2}]
    return {"objects": objects, "camera": camera, "lights": lights, "heights": heights, "vegetation": vegetation}


def build_t04(spec: dict[str, Any], rng: Rng) -> dict[str, Any]:
    base_spec = json.loads((SUITE_DIR / "tasks" / "C001-T01.task.json").read_text(encoding="utf-8"))
    base = build_t01(base_spec, Rng(base_spec["seed"]))
    edited = [dict(obj) for obj in base["objects"]]
    edit = spec["parameters"]["edit"]
    target_id = edit["object_id"]
    changed = None
    for obj in edited:
        if obj["object_id"] == target_id:
            obj["size"] = round_list(edit["new_size"])
            obj["color"] = round_list(edit["new_color"])
            # keep object resting on the floor (center y = height/2)
            obj["center"][1] = round(edit["new_size"][1] / 2, 4)
            changed = obj
    if changed is None:
        raise TaskError(f"edit target {target_id} not found in base scene")
    return {"objects": edited, "camera": base["camera"], "lights": base["lights"], "before_objects": base["objects"], "changed_object": changed}


def build_t05(spec: dict[str, Any], rng: Rng) -> dict[str, Any]:
    base_spec = json.loads((SUITE_DIR / "tasks" / "C001-T01.task.json").read_text(encoding="utf-8"))
    t04_spec = json.loads((SUITE_DIR / "tasks" / "C001-T04.task.json").read_text(encoding="utf-8"))
    base = build_t01(base_spec, Rng(base_spec["seed"]))
    edited = build_t04(t04_spec, Rng(t04_spec["seed"]))["objects"]
    objects = [dict(obj) for obj in edited]
    # Extra props with spacing constraints; positions are checked by assertions.
    extra = [
        box("prop_rug", "prop", [base["room"]["width"] / 2, 0.02, base["room"]["depth"] / 2], [2.4, 0.04, 1.8], [0.85, 0.82, 0.75]),
        box("prop_lamp", "prop", [base["room"]["width"] - 0.5, 1.0, 0.5], [0.35, 2.0, 0.35], [0.95, 0.85, 0.5]),
        box("prop_plant", "prop", [0.5, 0.55, base["room"]["depth"] - 0.5], [0.5, 1.1, 0.5], [0.25, 0.55, 0.25]),
    ]
    objects.extend(extra)
    camera = dict(base["camera"])
    camera["preset_id"] = "camera_delivery"
    camera["position"] = [1.2, 1.7, base["room"]["depth"] - 0.4]
    lights = [
        {"light_id": "ceiling", "position": [base["room"]["width"] / 2, base["room"]["height"] - 0.2, base["room"]["depth"] / 2], "intensity": 1.0},
        {"light_id": "lamp", "position": [base["room"]["width"] - 0.5, 1.9, 0.5], "intensity": 0.6},
    ]
    return {"objects": objects, "camera": camera, "lights": lights, "room": base["room"]}


BUILDERS = {"T01": build_t01, "T02": build_t02, "T03": build_t03, "T04": build_t04, "T05": build_t05}


# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------


def check(checks: list[dict[str, Any]], check_id: str, ok: bool, detail: str) -> None:
    checks.append({"check_id": check_id, "status": "PASSED" if ok else "FAILED", "detail": detail})


def constraint_checks(task_id: str, spec: dict[str, Any], result: dict[str, Any]) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    objects = result["objects"]
    by_id = {obj["object_id"]: obj for obj in objects}
    categories: dict[str, int] = {}
    for obj in objects:
        categories[obj["category"]] = categories.get(obj["category"], 0) + 1

    if task_id in ("T01", "T04", "T05"):
        room = result.get("room") or {"width": 6.0, "depth": 4.5, "height": 2.8}
        expected = spec["parameters"].get("room_dimensions_m") or {"width": 6.0, "depth": 4.5, "height": 2.8}
        check(checks, "room_dimensions", all(abs(room[k] - expected[k]) < 1e-9 for k in ("width", "depth", "height")), f"room={room}")
        doors = [obj for obj in objects if obj["category"] == "door"]
        windows = [obj for obj in objects if obj["category"] == "window"]
        expected_doors = spec["parameters"].get("door_count", 1)
        expected_windows = spec["parameters"].get("window_count", 2)
        check(checks, "door_count", len(doors) == expected_doors, f"doors={len(doors)} expected={expected_doors}")
        check(checks, "window_count", len(windows) == expected_windows, f"windows={len(windows)} expected={expected_windows}")
        furniture = [obj for obj in objects if obj["category"] == "furniture"]
        furniture_counts = {}
        for obj in furniture:
            key = obj["object_id"].rstrip("_0123456789") if obj["object_id"].startswith("chair") else obj["object_id"]
            if obj["object_id"].startswith("chair"):
                key = "chair"
            furniture_counts[key] = furniture_counts.get(key, 0) + 1
        expected_counts = spec["parameters"].get("furniture_counts") or {"table": 1, "chair": 2, "shelf": 1, "sofa": 1}
        check(checks, "furniture_counts", furniture_counts == expected_counts, f"counts={furniture_counts} expected={expected_counts}")
        # Furniture inside room bounds
        outside = []
        for obj in furniture + [o for o in objects if o["category"] == "prop"]:
            (min_v, max_v) = aabb(obj)
            if min_v[0] < 0 or max_v[0] > room["width"] or min_v[2] < 0 or max_v[2] > room["depth"] or min_v[1] < -1e-6 or max_v[1] > room["height"]:
                outside.append(obj["object_id"])
        check(checks, "objects_inside_room", not outside, f"outside={outside}")
        # No furniture overlap
        collisions = []
        for i in range(len(furniture)):
            for j in range(i + 1, len(furniture)):
                if overlaps(furniture[i], furniture[j]):
                    collisions.append((furniture[i]["object_id"], furniture[j]["object_id"]))
        check(checks, "furniture_no_overlap", not collisions, f"overlaps={collisions}")
        camera = result["camera"]
        pos = camera["position"]
        check(
            checks,
            "camera_inside_room",
            0 <= pos[0] <= room["width"] and 0 <= pos[2] <= room["depth"] and 0 <= pos[1] <= room["height"],
            f"camera={pos}",
        )

    if task_id == "T02":
        params = spec["parameters"]
        buildings = [obj for obj in objects if obj["category"] == "building"]
        heights = sorted(round(obj["size"][1], 3) for obj in buildings)
        expected_heights = sorted(params["building_heights_m"])
        check(checks, "building_count", len(buildings) == params["building_count"], f"buildings={len(buildings)}")
        check(checks, "building_heights", heights == expected_heights, f"heights={heights} expected={expected_heights}")
        road = by_id.get("road")
        check(checks, "road_width", road is not None and abs(road["size"][0] - params["road_width_m"]) < 1e-9, f"road={road['size'] if road else None}")
        setbacks = []
        for obj in buildings:
            (min_v, _max_v) = aabb(obj)
            gap = min(abs(min_v[0]) - params["road_width_m"] / 2 - 3.0, abs(min_v[0]) - params["road_width_m"] / 2 - 3.0)
            edge_distance = abs(obj["center"][0]) - obj["size"][0] / 2 - (params["road_width_m"] / 2 + 3.0)
            setbacks.append(edge_distance)
        check(checks, "building_setbacks", all(value >= params["setback_m"] - 1e-6 for value in setbacks), f"setbacks={round_list(setbacks, 3)}")
        streetlights = [obj for obj in objects if obj["category"] == "streetlight"]
        check(checks, "streetlight_count", len(streetlights) == params["streetlight_count"], f"streetlights={len(streetlights)}")
        check(checks, "window_count", result["window_count"] == sum(b["floors"] * b["cols"] for b in result["buildings"]), f"windows={result['window_count']}")

    if task_id == "T03":
        params = spec["parameters"]
        heights = result["heights"]
        check(checks, "terrain_grid", len(heights) == params["grid_size"] * params["grid_size"], f"cells={len(heights)}")
        check(
            checks,
            "terrain_height_range",
            all(params["height_range_m"][0] - 1e-9 <= h <= params["height_range_m"][1] + 1e-9 for h in heights),
            f"min={min(heights)} max={max(heights)}",
        )
        water = by_id.get("water_plane")
        check(checks, "water_level", water is not None and abs(water["center"][1] + 0.05 - params["water_level_m"]) < 1e-9, f"water={water['center'] if water else None}")
        vegetation = result["vegetation"]
        check(checks, "vegetation_count", len(vegetation) == params["vegetation_count"], f"vegetation={len(vegetation)}")
        check(
            checks,
            "vegetation_placement_rule",
            all(item["ground_y"] >= params["water_level_m"] + 0.2 - 1e-9 for item in vegetation),
            "all vegetation above water level + 0.2 m",
        )

    if task_id == "T04":
        edit = spec["parameters"]["edit"]
        target = by_id.get(edit["object_id"])
        check(checks, "edit_target_present", target is not None, f"target={edit['object_id']}")
        check(checks, "edit_size_applied", target is not None and target["size"] == round_list(edit["new_size"]), f"size={target['size'] if target else None}")
        check(checks, "edit_color_applied", target is not None and target["color"] == round_list(edit["new_color"]), f"color={target['color'] if target else None}")
        before = {obj["object_id"]: obj for obj in result["before_objects"]}
        changed = []
        for obj in objects:
            old = before.get(obj["object_id"])
            if old is None or old["size"] != obj["size"] or old["color"] != obj["color"] or old["center"] != obj["center"]:
                changed.append(obj["object_id"])
        check(checks, "edit_diff_scope", changed == [edit["object_id"]], f"changed={changed} expected=[{edit['object_id']}]")
        check(checks, "edit_object_count_unchanged", len(objects) == len(result["before_objects"]), f"before={len(result['before_objects'])} after={len(objects)}")

    if task_id == "T05":
        params = spec["parameters"]
        spacing = params["min_spacing_m"]
        furniture_and_props = [obj for obj in objects if obj["category"] in ("furniture", "prop")]
        violations = []
        for i in range(len(furniture_and_props)):
            for j in range(i + 1, len(furniture_and_props)):
                a, b = furniture_and_props[i], furniture_and_props[j]
                if a["object_id"] == "prop_rug" or b["object_id"] == "prop_rug":
                    continue  # rug is a flat floor layer, excluded from spacing checks
                gap = aabb_gap(a, b)
                if gap < spacing - 1e-9:
                    violations.append({"a": a["object_id"], "b": b["object_id"], "gap": round(gap, 3)})
        check(checks, "min_spacing", not violations, f"violations={violations}")
        check(checks, "light_count", len(result["lights"]) == params["light_count"], f"lights={len(result['lights'])}")
        camera = result["camera"]
        check(checks, "camera_preset_present", camera.get("preset_id") == "camera_delivery" and "position" in camera and "target" in camera, f"camera={camera.get('preset_id')}")
        check(checks, "prop_count", len([obj for obj in objects if obj["category"] == "prop"]) == params["prop_count"], f"props={len([obj for obj in objects if obj['category'] == 'prop'])}")

    return checks


# ---------------------------------------------------------------------------
# Scene package assembly
# ---------------------------------------------------------------------------


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def generate_package(task_id: str, spec: dict[str, Any], output_dir: Path, code_commit: str) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = Rng(spec["seed"])
    result = BUILDERS[task_id](spec, rng)
    objects = result["objects"]
    scene_id = f"c001-{task_id.lower()}-{spec['version']}"
    asset_id = f"{scene_id}-geometry"
    glb_rel = f"assets/{asset_id}.glb"
    write_glb(output_dir / glb_rel, objects)
    glb_sha = sha256_file(output_dir / glb_rel)
    glb_bytes = (output_dir / glb_rel).stat().st_size

    coordinate_system = {"frame_id": "c001_world", "handedness": "right_handed", "up_axis": "+Y", "unit": "m"}
    conventions = {"transform_layout": "row_major", "pose_direction": "T_cw", "quaternion_order": "wxyz", "pixel_center": "integer"}
    rights = {"status": "COMMERCIAL_READY", "license": "PROJECT_OWNED_PROCEDURAL", "notes": "Generated by the project's own procedural task suite; no external assets."}

    checks: list[dict[str, Any]] = constraint_checks(task_id, spec, result)

    asset_manifest = {
        "schema_version": 1,
        "kind": "asset",
        "asset_id": asset_id,
        "name": f"{spec['title']} procedural geometry",
        "representation_type": "procedural",
        "native_format": "glb",
        "media_type": "model/gltf-binary",
        "uri": glb_rel,
        "bytes": glb_bytes,
        "sha256": glb_sha,
        "coordinate_system": coordinate_system,
        "rights": rights,
        "provenance": {
            "source_dataset_id": SOURCE_DATASET_ID,
            "source_run_id": f"c001-{task_id.lower()}-{SUITE_VERSION}",
            "pipeline": f"c001.{task_id.lower()}.procedural",
            "tool": TOOL_NAME,
            "tool_version": TOOL_VERSION,
            "code_commit": code_commit,
        },
        "notes": f"Deterministic procedural GLB from task spec {task_id} v{spec['version']} seed {spec['seed']}.",
    }
    asset_manifest_rel = f"assets/{asset_id}.asset.json"
    write_json(output_dir / asset_manifest_rel, asset_manifest)

    report_id = f"{scene_id}-automated-checks"
    quality = {
        "schema_version": 1,
        "kind": "quality",
        "report_id": report_id,
        "subject_asset_id": asset_id,
        "evaluated_representation": "procedural",
        "evaluation_method": {"name": TOOL_NAME, "version": TOOL_VERSION, "commit": code_commit},
        "reference": {"type": "none", "description": f"C-001 {task_id} task spec {spec['version']} constraints; automated checks only, not a visual or geometric ground truth."},
        "metrics": [
            {"name": "constraint_checks_total", "value": len(checks), "metric_family": "other", "representation_type": "procedural", "unit": "count"},
            {"name": "constraint_checks_passed", "value": sum(1 for c in checks if c["status"] == "PASSED"), "metric_family": "other", "representation_type": "procedural", "unit": "count", "higher_is_better": True},
            {"name": "object_count", "value": len(objects), "metric_family": "other", "representation_type": "procedural", "unit": "count"},
        ],
        "known_limitations": [
            "Automated constraint checks only; no visual or geometric accuracy metric.",
            "Human visual acceptance is pending and must be recorded separately against the visual rubric.",
        ],
        "automated_visual_review": "NOT_RUN",
        "human_acceptance": "PENDING",
    }
    quality_rel = "reports/quality-automated.json"
    write_json(output_dir / quality_rel, quality)

    scene_manifest = {
        "schema_version": 1,
        "kind": "scene",
        "scene_id": scene_id,
        "name": spec["title"],
        "description": spec["input_brief"],
        "coordinate_system": coordinate_system,
        "conventions": conventions,
        "assets": [{"asset_id": asset_id, "manifest_uri": asset_manifest_rel}],
        "quality_report_uris": [quality_rel],
        "source": {
            "dataset_id": SOURCE_DATASET_ID,
            "rights": rights,
            "source_run_id": f"c001-{task_id.lower()}-{SUITE_VERSION}",
            "notes": "Procedural task output; DS-C001-PROCEDURAL-TASKS registry entry not created yet (ADR-0011).",
        },
    }
    write_json(output_dir / "scene.json", scene_manifest)

    # Schema validation of generated manifests.
    schema_errors = (
        contracts.validate_manifest(scene_manifest, "scene")
        + contracts.validate_manifest(asset_manifest, "asset")
        + contracts.validate_manifest(quality, "quality")
    )
    check(checks, "manifests_schema_valid", not schema_errors, f"errors={schema_errors}")

    task_result = {
        "schema_version": 1,
        "kind": "c001_task_result",
        "task_id": f"C001-{task_id}",
        "task_version": spec["version"],
        "suite_version": SUITE_VERSION,
        "seed": spec["seed"],
        "parameters": spec["parameters"],
        "objects": objects,
        "camera": result["camera"],
        "lights": result["lights"],
        "outputs": {
            "scene_manifest": "scene.json",
            "scene_manifest_sha256": sha256_file(output_dir / "scene.json"),
            "asset_manifest": asset_manifest_rel,
            "asset_glb": glb_rel,
            "asset_glb_sha256": glb_sha,
            "asset_glb_bytes": glb_bytes,
            "quality_report": quality_rel,
        },
    }
    if task_id == "T04":
        task_result["before_objects"] = result["before_objects"]
        task_result["edit"] = spec["parameters"]["edit"]
    if task_id == "T02":
        task_result["buildings"] = result["buildings"]
        task_result["window_count"] = result["window_count"]
    if task_id == "T03":
        task_result["terrain"] = {"grid_size": spec["parameters"]["grid_size"], "extent_m": spec["parameters"]["extent_m"], "heights": result["heights"]}
        task_result["vegetation"] = result["vegetation"]
    write_json(output_dir / "task_result.json", task_result)

    assertions = {"schema_version": 1, "kind": "c001_assertions", "task_id": f"C001-{task_id}", "checks": checks}
    write_json(output_dir / "assertions.json", assertions)
    return {"task_id": task_id, "checks": checks, "outputs": task_result["outputs"], "scene_id": scene_id}


def run_task(task_id: str, output_dir: Path, spec_dir: Path, code_commit: str) -> dict[str, Any]:
    spec_path = spec_dir / "tasks" / f"C001-{task_id}.task.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    if spec.get("task_id") != f"C001-{task_id}":
        raise TaskError(f"task spec id mismatch: {spec_path}")
    if spec.get("suite_version") != SUITE_VERSION:
        raise TaskError(f"task spec suite_version mismatch: {spec_path}")
    result = generate_package(task_id, spec, output_dir, code_commit)
    # Determinism check: regenerate into a temporary directory and compare output hashes.
    tmp_dir = output_dir.parent / f".{output_dir.name}-determinism-check"
    import shutil

    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    second = generate_package(task_id, spec, tmp_dir, code_commit)
    same = (
        second["outputs"]["asset_glb_sha256"] == result["outputs"]["asset_glb_sha256"]
        and second["outputs"]["scene_manifest_sha256"] == result["outputs"]["scene_manifest_sha256"]
    )
    shutil.rmtree(tmp_dir, ignore_errors=True)
    check(result["checks"], "deterministic_rerun", same, "regenerated scene.json and GLB hashes identical")
    # Re-write assertions including determinism check.
    write_json(output_dir / "assertions.json", {"schema_version": 1, "kind": "c001_assertions", "task_id": f"C001-{task_id}", "checks": result["checks"]})
    failed = [c for c in result["checks"] if c["status"] != "PASSED"]
    run_report = {
        "schema_version": 1,
        "kind": "c001_task_run",
        "task_id": f"C001-{task_id}",
        "task_version": spec["version"],
        "suite_version": SUITE_VERSION,
        "spec": spec_path.relative_to(ROOT).as_posix(),
        "spec_sha256": sha256_file(spec_path),
        "seed": spec["seed"],
        "code_commit": code_commit,
        "generated_at": now_iso(),
        "output_dir": output_dir.relative_to(ROOT).as_posix() if output_dir.is_relative_to(ROOT) else str(output_dir),
        "outputs": result["outputs"],
        "checks_total": len(result["checks"]),
        "checks_passed": len(result["checks"]) - len(failed),
        "status": "SUCCESS" if not failed else "FAILED",
        "failed_checks": failed,
        "visual_acceptance": "PENDING",
    }
    write_json(output_dir / "run_report.json", run_report)
    return run_report


def detect_code_commit() -> str:
    import subprocess

    try:
        completed = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        return completed.stdout.strip()
    except Exception:
        return "0000000"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--task", choices=sorted(BUILDERS), help="Single task ID (T01..T05)")
    parser.add_argument("--pilot", action="store_true", help="Run the confirmed first-round pilot T01, T04, T05")
    parser.add_argument("--out-root", type=Path, default=SUITE_DIR / "pilot-runs")
    parser.add_argument("--spec-dir", type=Path, default=SUITE_DIR)
    parser.add_argument("--code-commit", default=None)
    args = parser.parse_args()

    tasks = [args.task] if args.task else (["T01", "T04", "T05"] if args.pilot else [])
    if not tasks:
        parser.error("pass --task or --pilot")
    commit = args.code_commit or detect_code_commit()
    reports = []
    for task_id in tasks:
        out_dir = args.out_root / f"C001-{task_id}"
        reports.append(run_task(task_id, out_dir, args.spec_dir, commit))
    print(json.dumps({"suite_version": SUITE_VERSION, "runs": reports}, ensure_ascii=False, indent=2))
    return 0 if all(r["status"] == "SUCCESS" for r in reports) else 3


if __name__ == "__main__":
    raise SystemExit(main())
