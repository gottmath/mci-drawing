# language: Python 3.12, file: src/mci_drawing/core/asset_loader.py, target: Windows 11
# Reads the compressed JCI language tables and device configuration from the cloned assets.
# The tables are raw zlib streams (0x78 0x9C) with no container header.

from __future__ import annotations

import zlib
from pathlib import Path


def decompress_stream(path: Path) -> str:
    data = path.read_bytes()
    for offset in range(min(64, len(data))):
        if data[offset] != 0x78:
            continue
        try:
            decoded = zlib.decompress(data[offset:])
        except zlib.error:
            continue
        return decoded.decode("utf-8", errors="replace")
    return data.decode("utf-8", errors="replace")


def language_tables(asset_root: Path) -> dict[str, str]:
    tables: dict[str, str] = {}
    for folder in ("lan", "jcf"):
        root = asset_root / folder
        if not root.exists():
            continue
        for path in sorted(root.glob("*.log")):
            tables[path.stem] = decompress_stream(path)
    return tables


def device_config(asset_root: Path) -> str:
    path = asset_root / "temporary" / "device_temporary_config.xml"
    return decompress_stream(path) if path.exists() else ""


def search_strings(tables: dict[str, str], term: str, limit: int = 200) -> list[tuple[str, str]]:
    needle = term.lower()
    results: list[tuple[str, str]] = []
    for table, text in tables.items():
        for line in text.splitlines():
            if needle in line.lower():
                results.append((table, line.strip()))
                if len(results) >= limit:
                    return results
    return results
