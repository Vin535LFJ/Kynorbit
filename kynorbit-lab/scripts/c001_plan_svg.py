#!/usr/bin/env python3
"""Render top-down floor-plan SVG previews for C-001 pilot task_result.json files.

Pure standard library. The plan shows the room interior (x right, z down, 1 m = 100 px),
structure objects, furniture/props with their material baseColorFactor, camera preset
(position -> target arrow) and lights, so reviewers can visually compare T01/T04/T05
without depending on a fixed 3D camera angle.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SCALE = 100.0  # px per metre
PAD_X = 70.0
PAD_TOP = 96.0
ROOM_W = 6.0
ROOM_D = 4.5


def esc(value: Any) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def rgb(color: list[float]) -> str:
    r, g, b = (max(0.0, min(1.0, float(c))) for c in color[:3])
    return f"rgb({round(r * 255)},{round(g * 255)},{round(b * 255)})"


def px(x: float) -> float:
    return PAD_X + x * SCALE


def py(z: float) -> float:
    return PAD_TOP + z * SCALE


def rect_for(obj: dict[str, Any]) -> tuple[float, float, float, float]:
    cx, _, cz = obj["center"]
    sx, _, sz = obj["size"]
    return (px(cx - sx / 2.0), py(cz - sz / 2.0), max(sx * SCALE, 3.0), max(sz * SCALE, 3.0))


def render(task_id: str, data: dict[str, Any]) -> str:
    width = int(PAD_X * 2 + ROOM_W * SCALE)
    height = int(PAD_TOP + ROOM_D * SCALE + 146)
    objects = data["objects"]
    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="Segoe UI, Microsoft YaHei, sans-serif">'
    )
    parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f7f8fb"/>')
    parts.append(
        f'<text x="{PAD_X}" y="30" font-size="18" font-weight="700" fill="#1c2330">{esc(task_id)} · 正上方平面示意（1 格 = 1 m，x 向右，z 向下）</text>'
    )
    parts.append(
        f'<text x="{PAD_X}" y="52" font-size="12" fill="#5b6576">由 task_result.json 的对象中心/尺寸/颜色直接绘制；房间 {ROOM_W:.1f} × {ROOM_D:.1f} m，仅示意布局与参数，不是渲染图。</text>'
    )
    # floor + grid
    parts.append(f'<rect x="{px(0)}" y="{py(0)}" width="{ROOM_W * SCALE}" height="{ROOM_D * SCALE}" fill="#efe6d8" stroke="#b9c0cc" stroke-width="1"/>')
    for i in range(1, int(ROOM_W)):
        parts.append(f'<line x1="{px(i)}" y1="{py(0)}" x2="{px(i)}" y2="{py(ROOM_D)}" stroke="#d8cfc0" stroke-width="1"/>')
    for j in range(1, int(ROOM_D)):
        parts.append(f'<line x1="{px(0)}" y1="{py(j)}" x2="{px(ROOM_W)}" y2="{py(j)}" stroke="#d8cfc0" stroke-width="1"/>')

    # structure first, then furniture, then props
    order = {"structure": 0, "door": 1, "window": 1, "furniture": 2, "prop": 3}
    sorted_objs = sorted(objects, key=lambda o: order.get(o.get("category", ""), 4))
    for obj in sorted_objs:
        category = obj.get("category", "")
        if obj.get("object_id") == "floor":
            continue
        x, y, w, h = rect_for(obj)
        fill = rgb(obj["color"])
        stroke = "#3b4557"
        dash = ""
        opacity = "1"
        if category == "window":
            opacity = "0.85"
        if category == "prop" and obj.get("object_id") == "prop_rug":
            opacity = "0.55"
            stroke = "#8a6f4d"
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="1.2" {dash}/>'
        )

    # T04 edit highlight: old table boundary
    if data.get("edit"):
        edit = data["edit"]
        table = next(o for o in objects if o["object_id"] == edit["object_id"])
        old_size = data.get("before_objects") and next(
            (o["size"] for o in data["before_objects"] if o["object_id"] == edit["object_id"]), None
        )
        if old_size:
            cx, _, cz = table["center"]
            ox = px(cx - old_size[0] / 2.0)
            oy = py(cz - old_size[2] / 2.0)
            parts.append(
                f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{old_size[0] * SCALE:.1f}" height="{old_size[2] * SCALE:.1f}" fill="none" stroke="#b3261e" stroke-width="1.6" stroke-dasharray="6 4"/>'
            )
            parts.append(
                f'<text x="{ox:.1f}" y="{oy - 6:.1f}" font-size="11" font-weight="700" fill="#b3261e">红色虚线 = T01 旧桌边界（{old_size[0]:.1f}×{old_size[2]:.1f} m）</text>'
            )

    # object labels
    for obj in sorted_objs:
        if obj.get("object_id") == "floor":
            continue
        x, y, w, h = rect_for(obj)
        label = obj["object_id"]
        if obj.get("object_id") == "table":
            label = f"table {obj['size'][0]:.1f}×{obj['size'][2]:.1f}"
        font = 11 if w >= 70 else 9
        if obj.get("category") == "structure":
            continue
        if obj.get("category") in ("door", "window"):
            continue
        oid = obj.get("object_id")
        if oid == "prop_rug":
            parts.append(
                f'<text x="{x + 8:.1f}" y="{y + h - 7:.1f}" font-size="{font}" font-weight="600" text-anchor="start" fill="#6b5437">{esc(label)}</text>'
            )
        elif oid == "table":
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="{y + h - 8:.1f}" font-size="{font}" font-weight="600" text-anchor="middle" fill="#f7f3ec">{esc(label)}</text>'
            )
        elif w < 60:
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="{y - 4:.1f}" font-size="{font}" font-weight="600" text-anchor="middle" fill="#1c2330">{esc(label)}</text>'
            )
        else:
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + font * 0.35:.1f}" font-size="{font}" font-weight="600" text-anchor="middle" fill="#1c2330">{esc(label)}</text>'
            )
    # door / window tags outside walls
    for obj in objects:
        if obj.get("category") in ("door", "window"):
            x, y, w, h = rect_for(obj)
            anchor = "middle"
            tx = x + w / 2
            ty = y - 5 if obj["center"][2] < ROOM_D / 2 else y + h + 13
            if obj["center"][0] > ROOM_W:
                tx = x + w + 6
                ty = y + h / 2 + 4
                anchor = "start"
            parts.append(
                f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="10" font-weight="600" text-anchor="{anchor}" fill="#44506a">{esc(obj["object_id"])}</text>'
            )

    # lights
    for light in data.get("lights", []):
        lx, ly, lz = light["position"]
        cx, cy = px(lx), py(lz)
        label_dy = -9 if lz > 1.5 else 20
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="#ffd45c" stroke="#a8730a" stroke-width="1.2"/>')
        parts.append(f'<text x="{cx + 10:.1f}" y="{cy + label_dy:.1f}" font-size="10" font-weight="700" fill="#a8730a">灯 {esc(light["light_id"])}</text>')

    # camera marker (position -> target)
    cam = data.get("camera") or {}
    if cam:
        cx0, _, cz0 = cam["position"]
        tx0, _, tz0 = cam["target"]
        cxp, cyp = px(cx0), py(cz0)
        txp, typ = px(tx0), py(tz0)
        parts.append(f'<line x1="{cxp:.1f}" y1="{cyp:.1f}" x2="{txp:.1f}" y2="{typ:.1f}" stroke="#2f5bea" stroke-width="2" stroke-dasharray="5 4"/>')
        parts.append(f'<circle cx="{cxp:.1f}" cy="{cyp:.1f}" r="7" fill="#2f5bea"/>')
        parts.append(f'<circle cx="{txp:.1f}" cy="{typ:.1f}" r="4" fill="#2f5bea"/>')
        parts.append(f'<text x="{cxp + 10:.1f}" y="{cyp + 16:.1f}" font-size="11" font-weight="700" fill="#2f5bea">相机 {esc(cam.get("preset_id", "camera"))}</text>')

    # footer notes
    notes: list[str] = []
    if data.get("edit"):
        edit = data["edit"]
        notes.append(
            f"T04 编辑：仅 {edit['object_id']} 变为 {edit['new_size'][0]}×{edit['new_size'][1]}×{edit['new_size'][2]} m，颜色 {edit['new_color']}（深胡桃色）。"
        )
    params = data.get("parameters", {})
    if "min_spacing_m" in params:
        notes.append(
            f"T05：新增 prop_rug / prop_lamp / prop_plant；家具与道具 AABB 间距 ≥ {params['min_spacing_m']} m（地毯为地面层不计）；灯 {params.get('light_count')} 盏；相机预设 {params.get('camera_preset_id')}。"
        )
    notes.append("图例：灰黄圆 = 灯；蓝色圆点+虚线箭头 = 相机位置与朝向；蓝/深色小方块 = 窗/门（在墙外侧）。")
    import textwrap

    line_index = 0
    for note in notes:
        for line in textwrap.wrap(note, width=58) or [""]:
            parts.append(
                f'<text x="{PAD_X}" y="{PAD_TOP + ROOM_D * SCALE + 50 + line_index * 17:.1f}" font-size="11" fill="#44506a">{esc(line)}</text>'
            )
            line_index += 1
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-runs", type=Path, required=True, help="directory containing C001-T0X/task_result.json")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--tasks", nargs="+", default=["T01", "T04", "T05"])
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for task in args.tasks:
        result = json.loads((args.pilot_runs / f"C001-{task}" / "task_result.json").read_text(encoding="utf-8"))
        svg = render(f"C001-{task}", result)
        out = args.out_dir / f"c001-{task.lower()}-plan.svg"
        out.write_text(svg + "\n", encoding="utf-8")
        print(f"wrote {out} ({len(svg)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
