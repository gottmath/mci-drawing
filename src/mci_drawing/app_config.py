# language: Python 3.12, file: src/mci_drawing/app_config.py, target: Windows 11
# Runtime paths: source tree during development, executable folder when frozen.

from __future__ import annotations

import sys
from pathlib import Path

APP_NAME = "MCI Drawing"
APP_VERSION = "1.0.0"


def data_root() -> Path:
    if getattr(sys, "frozen", False):
        # PyInstaller onefile extracts payloads into _MEIPASS; onedir keeps
        # them in _internal. Both are resolved without any external folder.
        candidates = [
            Path(getattr(sys, "_MEIPASS", "")),
            Path(sys.executable).resolve().parent / "_internal",
            Path(sys.executable).resolve().parent,
        ]
        for base in candidates:
            if base and (base / "boardfiles").exists():
                return base
        return candidates[-1]
    return Path(__file__).resolve().parents[2]


def assets_root() -> Path:
    root = data_root()
    candidate = root / APP_NAME
    if (candidate / "boardfiles").exists():
        return candidate
    return root


def boards_root() -> Path:
    return assets_root() / "boardfiles"
