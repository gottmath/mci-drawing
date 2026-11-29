# language: Python 3.12, file: src/mci_drawing/core/pcb_parser.py, target: Windows 11
# XZZPCB V1.0 reader. Uses the validated reversing parser when present and keeps a
# functional fixed-record reader for raw board files in the meantime.

from __future__ import annotations

import gzip
import json
import struct
from pathlib import Path
from typing import Any

from .board_model import Arc, Board, Component, Net, Pad, PointItem, Polygon, Segment
from .xzz_parser import parse_pcb as parse_xzz

MAGIC = b"XZZPCB V1.0"
RECORD_SIZE = 36
COORD_SCALE = 100000.0


def _normalise(result: dict[str, Any], path: Path) -> Board:
    pads_payload = result.get("pads") or []
    components_payload = result.get("components") or []
    nets_payload = result.get("nets") or {}
    raw_layers = result.get("layers") or []
    if isinstance(raw_layers, dict):
        raw_layers = list(raw_layers.values())
    ordered = sorted(raw_layers, key=lambda item: item.get("index", 0)
                     if isinstance(item, dict) else 0)
    layer_map: dict[int, int] = {}
    layer_names: list[str] = []
    for ordinal, item in enumerate(ordered):
        if isinstance(item, dict):
            original = int(item.get("index", ordinal))
            name = str(item.get("name") or item.get("index") or ordinal)
        else:
            original = ordinal
            name = str(item)
        layer_map[original] = ordinal
        layer_names.append(name)
    if not layer_names:
        layer_names = ["TOP", "BOTTOM"]
    raw_metadata = result.get("metadata") or {}
    header = raw_metadata.get("header") or {}
    counts = raw_metadata.get("counts") or {}
    translation = raw_metadata.get("translation") or {}
    warnings = raw_metadata.get("warnings") or []
    metadata = {
        "magic": str(header.get("magic", "XZZPCB V1.0")),
        "xor_key": str(header.get("xor_key", 0)),
        "escala": str(raw_metadata.get("coordinate_scale", 10000)),
        "traducao": f"x={translation.get('x', 0)}, y={translation.get('y', 0)}",
        "blocos": str(counts.get("blocks", {})),
        "pads": str(counts.get("pads", len(pads_payload))),
        "componentes": str(counts.get("components", len(components_payload))),
        "redes": str(counts.get("nets", len(nets_payload) if isinstance(nets_payload, dict) else 0)),
        "avisos": str(len(warnings)),
    }
    board = Board(path=path, name=path.name, layers=layer_names,
                  metadata=metadata, raw_size=path.stat().st_size)
    for index, item in enumerate(pads_payload):
        board.pads.append(Pad(
            index=int(item.get("index", index)),
            x=float(item.get("x", 0.0)), y=float(item.get("y", 0.0)),
            layer=layer_map.get(int(item.get("layer", 0)), int(item.get("layer", 0))), net=str(item.get("net", "")),
            component=str(item.get("component", "")), number=str(item.get("number", "")),
            shape=str(item.get("shape", "circle")),
            radius=float(item.get("radius", 0)) or float(item.get("inner_diameter", 0)) / 20000.0,
            drill=float(item.get("drill", 0.0)), net_index=int(item.get("net_index", 0)),
            kind=str(item.get("kind", "")),
        ))
    for item in components_payload:
        board.components.append(Component(
            ref=str(item.get("ref", "")), x=float(item.get("x", 0.0)),
            y=float(item.get("y", 0.0)),
            layer=layer_map.get(int(item.get("layer", 0)), int(item.get("layer", 0))),
            value=str(item.get("value", "")),
        ))
    if isinstance(nets_payload, dict):
        for name, members in nets_payload.items():
            net = Net(str(name))
            if isinstance(members, (list, tuple, set)):
                net.pads = [int(value) for value in members]
            board.nets[net.name] = net
    else:
        for item in nets_payload:
            net = Net(str(item.get("name", "")))
            net.pads = [int(value) for value in item.get("pads", [])]
            board.nets[net.name] = net

    def mapped_layer(value: Any) -> int:
        original = int(value or 0)
        return layer_map.get(original, original)

    geometry = result.get("geometry") or {}
    pad_xs = [pad.x for pad in board.pads] or [0.0]
    pad_ys = [pad.y for pad in board.pads] or [0.0]
    lo_x, hi_x = min(pad_xs) - 250.0, max(pad_xs) + 250.0
    lo_y, hi_y = min(pad_ys) - 250.0, max(pad_ys) + 250.0

    def inside(x: float, y: float) -> bool:
        return lo_x <= x <= hi_x and lo_y <= y <= hi_y

    for item in geometry.get("lines") or []:
        points = item.get("points") or []
        if len(points) < 2:
            continue
        if not inside(float(points[0][0]), float(points[0][1])) \
                or not inside(float(points[1][0]), float(points[1][1])):
            continue
        board.lines.append(Segment(
            x1=float(points[0][0]), y1=float(points[0][1]),
            x2=float(points[1][0]), y2=float(points[1][1]),
            layer=mapped_layer(item.get("layer_index")),
            width=float(item.get("stroke_width", 0)),
            net=str(item.get("net") or ""), net_index=int(item.get("net_index", 0)),
        ))
    for item in geometry.get("arcs") or []:
        center = item.get("center") or [0, 0]
        radius = float(item.get("radius", 0))
        cx, cy = float(center[0]), float(center[1])
        if not inside(cx - radius, cy - radius) or not inside(cx + radius, cy + radius):
            continue
        board.arcs.append(Arc(
            cx=cx, cy=cy, radius=radius,
            start_angle=float(item.get("start_angle", 0)),
            end_angle=float(item.get("end_angle", 0)),
            layer=mapped_layer(item.get("layer_index")),
            width=float(item.get("stroke_width", 0)),
        ))
    for item in geometry.get("vias") or []:
        position = item.get("position") or [0, 0]
        if not inside(float(position[0]), float(position[1])):
            continue
        board.vias.append(PointItem(
            x=float(position[0]), y=float(position[1]),
            layer=mapped_layer(item.get("first_layer")),
            net=str(item.get("net") or ""), net_index=int(item.get("net_index", 0)),
            diameter=float(item.get("outer_diameter", 0)) / 10000.0,
            drill=float(item.get("inner_diameter", 0)) / 10000.0,
        ))
    for item in geometry.get("texts") or []:
        position = item.get("position") or [0, 0]
        if not inside(float(position[0]), float(position[1])):
            continue
        board.texts.append(PointItem(
            x=float(position[0]), y=float(position[1]),
            layer=mapped_layer(item.get("layer_index")),
            text=str(item.get("string") or ""),
            width=float(item.get("width", 0)) / 10000.0,
            height=float(item.get("height", 0)) / 10000.0,
        ))
    for item in geometry.get("polygons") or []:
        points = [(float(point[0]), float(point[1])) for point in item.get("points") or []]
        if not points or not all(inside(x, y) for x, y in points):
            continue
        board.polygons.append(Polygon(points=points, layer=mapped_layer(item.get("layer_index"))))
    for segment in result.get("outline_segments") or []:
        if len(segment) < 2:
            continue
        x1, y1 = float(segment[0][0]), float(segment[0][1])
        x2, y2 = float(segment[1][0]), float(segment[1][1])
        if not inside(x1, y1) or not inside(x2, y2):
            continue
        board.outline_segments.append((x1, y1, x2, y2))
        board.outline.append((x1, y1))
        board.outline.append((x2, y2))
    return board


def _fallback(path: Path) -> Board:
    data = path.read_bytes()
    if not data.startswith(MAGIC):
        raise ValueError(f"formato desconhecido: {path.name} (magic={data[:16]!r})")
    board = Board(path=path, name=path.name, raw_size=len(data),
                  metadata={"formato": "XZZPCB V1.0", "modo": "varredura de registros"})
    offset = 0x34
    pads: list[Pad] = []
    components: dict[tuple[int, int], int] = {}
    while offset + RECORD_SIZE <= len(data):
        fields = struct.unpack_from("<9I", data, offset)
        layer, group, x_raw, y_raw, span = fields[0], fields[1], fields[2], fields[3], fields[4]
        if layer >> 16 != 0x20:
            break
        x = x_raw / COORD_SCALE
        y = y_raw / COORD_SCALE
        net = f"N{span:08X}" if span else ""
        component = f"C{group}"
        key = (group, layer)
        if key not in components:
            components[key] = len(components) + 1
            board.components.append(Component(
                ref=f"U{components[key]}", x=x, y=y, layer=layer & 0xFF,
                value=f"grupo {group}",
            ))
        index = len(pads)
        radius = (fields[8] & 0xFFFF) / 10000.0
        pads.append(Pad(index=index, x=x, y=y, layer=layer & 0xFF,
                        net=net, component=f"U{components[key]}",
                        number=str(index + 1), radius=radius))
        if net:
            board.nets.setdefault(net, Net(net)).pads.append(index)
        offset += RECORD_SIZE
    board.pads = pads
    return board


CACHE_VERSION = 3


def cache_file(source: Path) -> Path:
    return source.parent.parent / "cache" / f"{source.stem}.json.gz"


def _cache_valid(payload: dict[str, Any], source: Path) -> bool:
    try:
        stat = source.stat()
    except OSError:
        return False
    return (payload.get("__cache_version__") == CACHE_VERSION
            and payload.get("__size__") == stat.st_size
            and payload.get("__mtime__") == stat.st_mtime)


def parse_board(path: Path | str) -> Board:
    source = Path(path)
    cached = cache_file(source)
    if cached.exists():
        try:
            with gzip.open(cached, "rt", encoding="utf-8") as handle:
                payload = json.load(handle)
            if "pads" in payload and "geometry" in payload and _cache_valid(payload, source):
                return _normalise(payload, source)
        except (OSError, ValueError, TypeError):
            pass
    result = parse_xzz(str(source))
    if isinstance(result, dict):
        stat = source.stat()
        result["__cache_version__"] = CACHE_VERSION
        result["__size__"] = stat.st_size
        result["__mtime__"] = stat.st_mtime
        try:
            cached.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(cached, "wt", encoding="utf-8", compresslevel=6) as handle:
                json.dump(result, handle, ensure_ascii=False)
        except OSError:
            pass
        return _normalise(result, source)
    return _fallback(source)


def board_to_dict(board: Board) -> dict[str, Any]:
    return {
        "arquivo": board.name,
        "formato": "XZZPCB V1.0",
        "bytes": board.raw_size,
        "camadas": board.layers,
        "pads": [pad.__dict__ for pad in board.pads],
        "componentes": [component.__dict__ for component in board.components],
        "redes": {name: net.pads for name, net in board.nets.items()},
        "metadados": board.metadata,
    }
