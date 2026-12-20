#!/usr/bin/env python3
"""C-001 fixed-camera/lighting visual render evidence check (TR-008-C).

Stdlib-only validation of the committed headless-Chrome WebGL renders:

* ``pilot-runs/renders/render-meta.json`` identity/determinism fields;
* all 6 PNGs exist (3 tasks x camera_main + overview), are 1280x720 PNGs with
  non-trivial size and matching sha256/bytes;
* input SHA-256 values match the committed pilot packages (GLB raw bytes,
  ``task_result.json`` UTF-8 with CRLF normalized to LF);
* ``camera_main`` camera equals ``task_result.camera`` (for C001-T05 the spec
  preset id is ``camera_delivery``; the view id stays ``camera_main``);
* lights equal ``task_result.lights`` plus the fixed ambient/hemisphere rig;
* ``overview`` camera equals the documented AABB-derived isometric formula;
* render state counts (13/13/16 objects, 12 triangles per unit box) and
  renderer info;
* 0 console / page / request errors.

Read-only; exit code 0 only if every check passes. CI-safe (no Chrome/three).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path
from typing import Any, Iterable, Sequence

ROOT = Path(__file__).resolve().parents[2]
SUITE_DIR = ROOT / "04-experiments" / "C-001-PROCEDURAL-ENVIRONMENT" / "TASK-SUITE"
PILOT_DIR = SUITE_DIR / "pilot-runs"
DEFAULT_META = PILOT_DIR / "renders" / "render-meta.json"

TASK_IDS = ["C001-T01", "C001-T04", "C001-T05"]
VIEW_IDS = ["camera_main", "overview"]
EXPECTED_OBJECT_COUNTS = {"C001-T01": 13, "C001-T04": 13, "C001-T05": 16}
EXPECTED_PRESETS = {"C001-T01": "camera_main", "C001-T04": "camera_main", "C001-T05": "camera_delivery"}
EXPECTED_VIEWPORT = {"width": 1280, "height": 720}
FIXED_NEAR = 0.05
FIXED_FAR = 200.0
FIXED_OVERVIEW = {"fov_deg": 50.0, "direction": [1.0, 1.0, 1.0], "distance_factor": 1.35}
TRIANGLES_PER_BOX = 12
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
TOLERANCE = 1e-6
MIN_PNG_BYTES = 4096


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file_raw(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def sha256_text_lf(path: Path) -> str:
    """SHA-256 of a text file with CRLF normalized to LF (Windows checkouts may convert EOL)."""
    return sha256_bytes(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def png_dimensions(path: Path) -> tuple[int, int]:
    """Return (width, height) from a PNG IHDR chunk; raise ValueError if invalid."""
    data = Path(path).read_bytes()
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise ValueError(f"not a PNG file: {path}")
    chunk_length, chunk_type = struct.unpack_from(">I4s", data, 8)
    if chunk_length != 13 or chunk_type != b"IHDR":
        raise ValueError(f"PNG does not start with a 13-byte IHDR chunk: {path}")
    width, height = struct.unpack_from(">II", data, 16)
    if width <= 0 or height <= 0:
        raise ValueError(f"PNG has invalid dimensions {width}x{height}: {path}")
    return width, height


def _vec3(values: Iterable[Any]) -> list[float]:
    return [float(value) for value in values]


def aabb_from_objects(objects: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Axis-aligned bounds of task_result.objects (each has center + size)."""
    if not objects:
        raise ValueError("objects must not be empty")
    centers = [_vec3(obj["center"]) for obj in objects]
    sizes = [_vec3(obj["size"]) for obj in objects]
    for obj, center, size in zip(objects, centers, sizes):
        if len(center) != 3 or len(size) != 3:
            raise ValueError(f"object {obj.get('object_id')} center/size must be 3-vectors")
    mins = [min(center[i] - size[i] / 2.0 for center, size in zip(centers, sizes)) for i in range(3)]
    maxs = [max(center[i] + size[i] / 2.0 for center, size in zip(centers, sizes)) for i in range(3)]
    center = [(lo + hi) / 2.0 for lo, hi in zip(mins, maxs)]
    size = [hi - lo for lo, hi in zip(mins, maxs)]
    return {
        "min": mins,
        "max": maxs,
        "center": center,
        "size": size,
        "max_dim": max(size),
    }


def overview_camera_from_objects(
    objects: Sequence[dict[str, Any]],
    fov_deg: float = FIXED_OVERVIEW["fov_deg"],
    direction: Sequence[float] = FIXED_OVERVIEW["direction"],
    distance_factor: float = FIXED_OVERVIEW["distance_factor"],
) -> dict[str, Any]:
    """Fixed isometric view derived from the objects AABB (documented in render-meta)."""
    bounds = aabb_from_objects(objects)
    center = _vec3(bounds["center"])
    max_dim = float(bounds["max_dim"])
    direction_vec = _vec3(direction)
    norm = math.sqrt(sum(component * component for component in direction_vec))
    if norm <= 0:
        raise ValueError("direction must be non-zero")
    unit = [component / norm for component in direction_vec]
    distance = (max_dim / 2.0) / math.tan(math.radians(fov_deg) / 2.0) * distance_factor
    position = [center[i] + unit[i] * distance for i in range(3)]
    return {
        "view_id": "overview",
        "preset_id": None,
        "position": position,
        "target": center,
        "fov_deg": float(fov_deg),
    }


def close_numbers(a: Any, b: Any, tolerance: float = TOLERANCE) -> bool:
    if not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)) or len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            return False
        if abs(float(x) - float(y)) > tolerance:
            return False
    return True


def _close_scalar(a: Any, b: Any, tolerance: float = TOLERANCE) -> bool:
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(float(a) - float(b)) <= tolerance


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _check(checks: list[dict[str, Any]], check_id: str, passed: bool, detail: str) -> None:
    checks.append({"check_id": check_id, "passed": bool(passed), "detail": detail})


def verify_render_evidence(suite_dir: Path = SUITE_DIR, meta_path: Path | None = None) -> dict[str, Any]:
    """Validate the committed render-meta.json and PNGs against the pilot packages."""
    suite_dir = Path(suite_dir)
    pilot_dir = suite_dir / "pilot-runs"
    renders_dir = pilot_dir / "renders"
    meta_path = Path(meta_path) if meta_path is not None else renders_dir / "render-meta.json"
    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    def record(check_id: str, passed: bool, detail: str) -> bool:
        _check(checks, check_id, passed, detail)
        if not passed:
            errors.append(f"{check_id}: {detail}")
        return passed

    if not record("meta_exists", meta_path.is_file(), str(meta_path)):
        return {"passed": False, "errors": errors, "checks": checks, "summary": {"renders_checked": 0, "renders_passed": 0}}
    meta = _load_json(meta_path)
    text = meta_path.read_text(encoding="utf-8")

    record("schema_version", meta.get("schema_version") == 1, f"schema_version={meta.get('schema_version')}")
    record("kind", meta.get("kind") == "c001_visual_render_meta", f"kind={meta.get('kind')}")
    record("project_id", meta.get("project_id") == "KYN-LAB", f"project_id={meta.get('project_id')}")
    record("experiment_id", meta.get("experiment_id") == "C-001", f"experiment_id={meta.get('experiment_id')}")
    record("task_ids", meta.get("task_ids") == ["TR-008", "BM-010"], f"task_ids={meta.get('task_ids')}")
    source = meta.get("source", {})
    record("source_suite_version", source.get("suite_version") == "v0.1", f"suite_version={source.get('suite_version')}")
    record(
        "source_generator_code_commit",
        source.get("generator_code_commit") == json.loads((PILOT_DIR / "C001-T01" / "run_report.json").read_text(encoding="utf-8"))["code_commit"],
        f"generator_code_commit={source.get('generator_code_commit')}",
    )
    record(
        "meta_has_no_timestamps",
        not any(token in text for token in ("generated_at", "rendered_at", "timestamp", "checked_at")),
        "deterministic meta (no timestamp keys)",
    )

    fixed = meta.get("fixed_settings", {})
    record("fixed_viewport", fixed.get("viewport") == EXPECTED_VIEWPORT, f"viewport={fixed.get('viewport')}")
    record("fixed_pixel_ratio", fixed.get("pixel_ratio") == 1, f"pixel_ratio={fixed.get('pixel_ratio')}")
    record("fixed_antialias", fixed.get("antialias") is True, f"antialias={fixed.get('antialias')}")
    record(
        "fixed_render_once",
        fixed.get("render_once") is True,
        f"render_once={fixed.get('render_once')}",
    )
    record(
        "fixed_output_color_space",
        fixed.get("output_color_space") == "srgb",
        f"output_color_space={fixed.get('output_color_space')}",
    )
    record("fixed_tone_mapping", fixed.get("tone_mapping") == "none", f"tone_mapping={fixed.get('tone_mapping')}")
    record("fixed_background", fixed.get("background") == "#0f1218", f"background={fixed.get('background')}")
    record("fixed_material_side", fixed.get("material_side") == "double", f"material_side={fixed.get('material_side')}")
    record(
        "fixed_ambient",
        fixed.get("ambient") == {"type": "AmbientLight", "color": "#ffffff", "intensity": 0.35},
        f"ambient={fixed.get('ambient')}",
    )
    record(
        "fixed_hemisphere",
        fixed.get("hemisphere")
        == {"type": "HemisphereLight", "sky_color": "#ffffff", "ground_color": "#404652", "intensity": 0.35},
        f"hemisphere={fixed.get('hemisphere')}",
    )
    point = fixed.get("point_lights", {})
    record(
        "fixed_point_light_mapping",
        point.get("type") == "PointLight" and point.get("color") == "#ffffff" and point.get("decay") == 0 and point.get("distance") == 0,
        f"point_lights={point}",
    )
    views = fixed.get("views", {})
    overview_settings = views.get("overview", {})
    record(
        "fixed_overview_settings",
        _close_scalar(overview_settings.get("fov_deg"), FIXED_OVERVIEW["fov_deg"])
        and close_numbers(overview_settings.get("direction"), FIXED_OVERVIEW["direction"])
        and _close_scalar(overview_settings.get("distance_factor"), FIXED_OVERVIEW["distance_factor"]),
        f"overview={overview_settings}",
    )

    renders = meta.get("renders", [])
    record("render_count", len(renders) == len(TASK_IDS) * len(VIEW_IDS), f"renders={len(renders)}")
    by_key = {(item.get("task_id"), item.get("view_id")): item for item in renders}
    expected_keys = {(task_id, view_id) for task_id in TASK_IDS for view_id in VIEW_IDS}
    record("render_keys", set(by_key.keys()) == expected_keys, f"keys={sorted(by_key.keys())}")

    renders_passed = 0
    for task_id in TASK_IDS:
        task_result_path = pilot_dir / task_id / "task_result.json"
        task_result = _load_json(task_result_path)
        objects = task_result.get("objects", [])
        glb_path = pilot_dir / task_id / task_result["outputs"]["asset_glb"]
        spec_camera = task_result["camera"]
        spec_lights = task_result["lights"]
        expected_overview = overview_camera_from_objects(
            objects,
            fov_deg=overview_settings.get("fov_deg", FIXED_OVERVIEW["fov_deg"]),
            direction=overview_settings.get("direction", FIXED_OVERVIEW["direction"]),
            distance_factor=overview_settings.get("distance_factor", FIXED_OVERVIEW["distance_factor"]),
        )
        bounds = aabb_from_objects(objects)
        for view_id in VIEW_IDS:
            key = (task_id, view_id)
            render = by_key.get(key)
            if render is None:
                record(f"{task_id}/{view_id}/present", False, "missing render entry")
                continue
            prefix = f"{task_id}/{view_id}"
            before = len(errors)
            short = task_id.split("-", 1)[1]
            expected_file = f"renders/{short}_{view_id}.png"
            record(f"{prefix}/file_field", render.get("file") == expected_file, f"file={render.get('file')}")
            png_path = pilot_dir / expected_file
            if record(f"{prefix}/png_exists", png_path.is_file(), str(png_path)):
                data = png_path.read_bytes()
                try:
                    dims = png_dimensions(png_path)
                except ValueError as exc:
                    dims = None
                    record(f"{prefix}/png_valid", False, str(exc))
                else:
                    record(f"{prefix}/png_dimensions", dims == (1280, 720), f"dimensions={dims}")
                record(f"{prefix}/png_size", len(data) > MIN_PNG_BYTES, f"bytes={len(data)}")
                record(f"{prefix}/png_bytes_match", render.get("png_bytes") == len(data), f"meta={render.get('png_bytes')} actual={len(data)}")
                actual_sha = sha256_bytes(data)
                record(f"{prefix}/png_sha256_match", render.get("png_sha256") == actual_sha, f"meta={render.get('png_sha256')} actual={actual_sha}")

            inputs = render.get("inputs", {})
            glb_input = inputs.get("glb", {})
            tr_input = inputs.get("task_result", {})
            expected_glb_rel = f"pilot-runs/{task_id}/{task_result['outputs']['asset_glb']}"
            expected_tr_rel = f"pilot-runs/{task_id}/task_result.json"
            record(f"{prefix}/glb_path", glb_input.get("path") == expected_glb_rel, f"path={glb_input.get('path')}")
            record(f"{prefix}/glb_hash_mode", glb_input.get("hash") == "sha256-raw", f"hash={glb_input.get('hash')}")
            actual_glb_sha = sha256_file_raw(glb_path)
            record(f"{prefix}/glb_sha256", glb_input.get("sha256") == actual_glb_sha, f"meta={glb_input.get('sha256')} actual={actual_glb_sha}")
            record(
                f"{prefix}/glb_sha256_matches_task_result",
                task_result["outputs"]["asset_glb_sha256"] == actual_glb_sha,
                f"task_result={task_result['outputs']['asset_glb_sha256']} actual={actual_glb_sha}",
            )
            record(f"{prefix}/task_result_path", tr_input.get("path") == expected_tr_rel, f"path={tr_input.get('path')}")
            record(
                f"{prefix}/task_result_hash_mode",
                tr_input.get("hash") == "sha256-utf8-lf",
                f"hash={tr_input.get('hash')}",
            )
            actual_tr_sha = sha256_text_lf(task_result_path)
            record(
                f"{prefix}/task_result_sha256",
                tr_input.get("sha256") == actual_tr_sha,
                f"meta={tr_input.get('sha256')} actual={actual_tr_sha}",
            )

            camera = render.get("camera", {})
            state = render.get("render_state", {})
            if view_id == "camera_main":
                record(f"{prefix}/camera_view_id", camera.get("view_id") == "camera_main", f"view_id={camera.get('view_id')}")
                record(
                    f"{prefix}/camera_preset_id",
                    camera.get("preset_id") == spec_camera["preset_id"] == EXPECTED_PRESETS[task_id],
                    f"preset_id={camera.get('preset_id')} spec={spec_camera['preset_id']}",
                )
                record(
                    f"{prefix}/camera_position",
                    close_numbers(camera.get("position"), spec_camera["position"]),
                    f"position={camera.get('position')} spec={spec_camera['position']}",
                )
                record(
                    f"{prefix}/camera_target",
                    close_numbers(camera.get("target"), spec_camera["target"]),
                    f"target={camera.get('target')} spec={spec_camera['target']}",
                )
                record(
                    f"{prefix}/camera_fov",
                    _close_scalar(camera.get("fov_deg"), spec_camera["fov_deg"]),
                    f"fov_deg={camera.get('fov_deg')} spec={spec_camera['fov_deg']}",
                )
            else:
                record(f"{prefix}/camera_view_id", camera.get("view_id") == "overview", f"view_id={camera.get('view_id')}")
                record(f"{prefix}/camera_preset_id", camera.get("preset_id") is None, f"preset_id={camera.get('preset_id')}")
                record(
                    f"{prefix}/camera_fov",
                    _close_scalar(camera.get("fov_deg"), expected_overview["fov_deg"]),
                    f"fov_deg={camera.get('fov_deg')} expected={expected_overview['fov_deg']}",
                )
                record(
                    f"{prefix}/camera_position",
                    close_numbers(camera.get("position"), expected_overview["position"], 1e-4),
                    f"position={camera.get('position')} expected={expected_overview['position']}",
                )
                record(
                    f"{prefix}/camera_target",
                    close_numbers(camera.get("target"), expected_overview["target"]),
                    f"target={camera.get('target')} expected={expected_overview['target']}",
                )
                state_bounds = state.get("bounds", {})
                record(
                    f"{prefix}/bounds_min",
                    close_numbers(state_bounds.get("min"), bounds["min"], 1e-4),
                    f"min={state_bounds.get('min')} expected={bounds['min']}",
                )
                record(
                    f"{prefix}/bounds_max",
                    close_numbers(state_bounds.get("max"), bounds["max"], 1e-4),
                    f"max={state_bounds.get('max')} expected={bounds['max']}",
                )
            record(f"{prefix}/camera_near", _close_scalar(camera.get("near"), FIXED_NEAR), f"near={camera.get('near')}")
            record(f"{prefix}/camera_far", _close_scalar(camera.get("far"), FIXED_FAR), f"far={camera.get('far')}")
            record(
                f"{prefix}/camera_aspect",
                _close_scalar(camera.get("aspect"), 1280 / 720),
                f"aspect={camera.get('aspect')}",
            )
            record(f"{prefix}/state_camera_matches_meta", state.get("camera") == camera, "render_state.camera == camera")

            lights = render.get("lights", {})
            used_spec = lights.get("spec", [])
            record(f"{prefix}/light_count", len(used_spec) == len(spec_lights), f"used={len(used_spec)} spec={len(spec_lights)}")
            lights_ok = len(used_spec) == len(spec_lights)
            for spec_light, used in zip(spec_lights, used_spec):
                lights_ok = lights_ok and (
                    used.get("light_id") == spec_light["light_id"]
                    and close_numbers(used.get("position"), spec_light["position"])
                    and _close_scalar(used.get("intensity"), spec_light["intensity"])
                    and used.get("type") == "PointLight"
                    and used.get("color") == "#ffffff"
                    and used.get("decay") == 0
                    and used.get("distance") == 0
                )
            record(f"{prefix}/lights_match_task_result", lights_ok, f"used={used_spec} spec={spec_lights}")
            record(f"{prefix}/lights_ambient", lights.get("ambient") == fixed.get("ambient"), f"ambient={lights.get('ambient')}")
            record(
                f"{prefix}/lights_hemisphere",
                lights.get("hemisphere") == fixed.get("hemisphere"),
                f"hemisphere={lights.get('hemisphere')}",
            )
            record(f"{prefix}/state_lights_match_meta", state.get("lights") == lights, "render_state.lights == lights")

            expected_objects = EXPECTED_OBJECT_COUNTS[task_id]
            record(f"{prefix}/state_status", state.get("status") == "ready", f"status={state.get('status')}")
            record(f"{prefix}/state_task_id", state.get("task_id") == task_id, f"task_id={state.get('task_id')}")
            record(f"{prefix}/object_count", state.get("object_count") == expected_objects, f"object_count={state.get('object_count')}")
            record(f"{prefix}/mesh_count", state.get("mesh_count") == expected_objects, f"mesh_count={state.get('mesh_count')}")
            record(
                f"{prefix}/triangle_count",
                state.get("triangle_count") == expected_objects * TRIANGLES_PER_BOX,
                f"triangle_count={state.get('triangle_count')}",
            )
            renderer = state.get("renderer", {})
            renderer_ok = (
                bool(renderer.get("webgl_version"))
                and bool(renderer.get("vendor"))
                and bool(renderer.get("renderer"))
                and renderer.get("antialias") is True
                and renderer.get("pixel_ratio") == 1
                and renderer.get("output_color_space") == "srgb"
                and renderer.get("tone_mapping") == "none"
                and renderer.get("background") == "#0f1218"
                and renderer.get("preserve_drawing_buffer") is True
            )
            record(f"{prefix}/renderer_info", renderer_ok, f"renderer={renderer}")
            record(f"{prefix}/viewport", render.get("viewport") == EXPECTED_VIEWPORT, f"viewport={render.get('viewport')}")
            record(f"{prefix}/console_errors", render.get("console_errors") == [], f"console_errors={render.get('console_errors')}")
            record(f"{prefix}/page_errors", render.get("page_errors") == [], f"page_errors={render.get('page_errors')}")
            record(f"{prefix}/request_failures", render.get("request_failures") == [], f"request_failures={render.get('request_failures')}")
            if len(errors) == before:
                renders_passed += 1

    record("top_level_errors", meta.get("errors") == [], f"errors={meta.get('errors')}")
    summary = meta.get("summary", {})
    record(
        "summary_counts",
        summary
        == {
            "tasks": 3,
            "views_per_task": 2,
            "renders": 6,
            "renders_ok": 6,
            "console_errors": 0,
            "page_errors": 0,
            "request_failures": 0,
        },
        f"summary={summary}",
    )
    tool_versions = meta.get("tool_versions", {})
    record(
        "tool_versions",
        all(bool(tool_versions.get(key)) for key in ("node", "chrome", "three", "playwright_core")),
        f"tool_versions={tool_versions}",
    )

    return {
        "passed": not errors,
        "errors": errors,
        "checks": checks,
        "summary": {
            "tasks_checked": len(TASK_IDS),
            "renders_checked": len(TASK_IDS) * len(VIEW_IDS),
            "renders_passed": renders_passed,
            "checks_total": len(checks),
            "checks_passed": sum(1 for item in checks if item["passed"]),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--suite-dir", type=Path, default=SUITE_DIR)
    parser.add_argument("--meta", type=Path, default=None, help="Override path to render-meta.json")
    args = parser.parse_args(argv)
    report = verify_render_evidence(args.suite_dir.expanduser().resolve(), args.meta)
    print(json.dumps({"passed": report["passed"], "summary": report["summary"], "errors": report["errors"]}, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
