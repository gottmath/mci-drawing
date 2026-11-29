# language: Python 3.12, file: src/mci_drawing/core/board_model.py, target: Windows 11
# Data model shared by the XZZPCB parser, the canvas and the inspector.

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class Pad:
    index: int
    x: float
    y: float
    layer: int
    net: str = ""
    component: str = ""
    number: str = ""
    shape: str = "circle"
    radius: float = 0.0
    drill: float = 0.0
    net_index: int = 0
    kind: str = ""


@dataclass(slots=True)
class Component:
    ref: str
    x: float
    y: float
    layer: int
    value: str = ""


@dataclass(slots=True)
class Net:
    name: str
    pads: list[int] = field(default_factory=list)


@dataclass(slots=True)
class Segment:
    x1: float
    y1: float
    x2: float
    y2: float
    layer: int
    width: float = 0.0
    net: str = ""
    net_index: int = 0


@dataclass(slots=True)
class Arc:
    cx: float
    cy: float
    radius: float
    start_angle: float
    end_angle: float
    layer: int
    width: float = 0.0


@dataclass(slots=True)
class PointItem:
    x: float
    y: float
    layer: int
    net: str = ""
    net_index: int = 0
    diameter: float = 0.0
    drill: float = 0.0
    text: str = ""
    width: float = 0.0
    height: float = 0.0


@dataclass(slots=True)
class Polygon:
    points: list[tuple[float, float]] = field(default_factory=list)
    layer: int = 0


@dataclass
class Board:
    path: Path
    name: str
    pads: list[Pad] = field(default_factory=list)
    components: list[Component] = field(default_factory=list)
    nets: dict[str, Net] = field(default_factory=dict)
    layers: list[str] = field(default_factory=lambda: ["TOP", "BOTTOM"])
    metadata: dict[str, str] = field(default_factory=dict)
    width: float = 0.0
    height: float = 0.0
    raw_size: int = 0
    lines: list[Segment] = field(default_factory=list)
    arcs: list[Arc] = field(default_factory=list)
    vias: list[PointItem] = field(default_factory=list)
    polygons: list[Polygon] = field(default_factory=list)
    texts: list[PointItem] = field(default_factory=list)
    outline: list[tuple[float, float]] = field(default_factory=list)
    outline_segments: list[tuple[float, float, float, float]] = field(default_factory=list)

    def bounds(self) -> tuple[float, float, float, float]:
        xs: list[float] = []
        ys: list[float] = []
        for pad in self.pads:
            xs.append(pad.x)
            ys.append(pad.y)
        for component in self.components:
            xs.append(component.x)
            ys.append(component.y)
        for segment in self.lines:
            xs.extend((segment.x1, segment.x2))
            ys.extend((segment.y1, segment.y2))
        for arc in self.arcs:
            xs.extend((arc.cx - arc.radius, arc.cx + arc.radius))
            ys.extend((arc.cy - arc.radius, arc.cy + arc.radius))
        for item in self.vias + self.texts:
            xs.append(item.x)
            ys.append(item.y)
        for polygon in self.polygons:
            for x, y in polygon.points:
                xs.append(x)
                ys.append(y)
        for x, y in self.outline:
            xs.append(x)
            ys.append(y)
        for x1, y1, x2, y2 in self.outline_segments:
            xs.extend((x1, x2))
            ys.extend((y1, y2))
        if not xs:
            return (0.0, 0.0, 100.0, 100.0)
        return (min(xs), min(ys), max(xs), max(ys))

    def pad_by_index(self, index: int) -> Pad | None:
        return self.pads[index] if 0 <= index < len(self.pads) else None

    def search(self, term: str) -> list[int]:
        needle = term.strip().lower()
        if not needle:
            return []
        found: list[int] = []
        for pad in self.pads:
            if needle in f"{pad.net} {pad.component} {pad.number}".lower():
                found.append(pad.index)
        return found
