# language: Python 3.12, file: tools/build_cache.py, target: Windows/macOS/Linux
# Compatibility entry point: prewarms and compacts the board cache.

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from prewarm_cache import main as prewarm
from prepare_bundle import main as compact


def main() -> int:
    result = prewarm()
    if result != 0:
        return result
    return compact()


if __name__ == "__main__":
    raise SystemExit(main())
