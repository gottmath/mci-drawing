# language: Python 3.12, file: src/mci_drawing/core/catalog.py, target: Windows 11
# Device catalog built from the JCI hierarchical JSON and the downloaded board files.

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CatalogNode:
    identifier: str
    name_en: str
    name_cn: str = ""
    file: str = ""
    children: list["CatalogNode"] = field(default_factory=list)


def load_catalog(asset_root: Path) -> CatalogNode | None:
    candidates = list((asset_root / "downdata").glob("*.json"))
    if not candidates:
        return None
    payload = json.loads(candidates[0].read_text(encoding="utf-8", errors="replace"))
    return _node_from(payload)


def _node_from(payload: dict) -> CatalogNode:
    return CatalogNode(
        identifier=str(payload.get("id", "")),
        name_en=str(payload.get("name_en", "")),
        name_cn=str(payload.get("name_cn", "")),
        file=str(payload.get("file", "")),
        children=[_node_from(child) for child in payload.get("child", [])],
    )


def flatten(node: CatalogNode) -> list[CatalogNode]:
    result = [node]
    for child in node.children:
        result.extend(flatten(child))
    return result


def board_files(board_root: Path) -> list[Path]:
    if not board_root.exists():
        return []
    return sorted(board_root.glob("*.pcb"), key=lambda path: path.name.lower())


def guess_models(names: list[str]) -> list[str]:
    """Group file names by the iPhone generation token they contain."""
    groups: dict[str, int] = {}
    for name in names:
        lowered = name.lower()
        model = "outros"
        for token in ("iphone16", "iphone15", "iphone14", "iphone13", "iphone12",
                      "iphone11", "iphonex", "iphone se", "iphone8"):
            if token.replace(" ", "") in lowered.replace(" ", "").replace("_", ""):
                model = token
                break
        groups[model] = groups.get(model, 0) + 1
    return [f"{key} ({value})" for key, value in sorted(groups.items())]
