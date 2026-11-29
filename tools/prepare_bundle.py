# language: Python 3.12, file: tools/prepare_bundle.py, target: Windows/macOS/Linux
# Compresses parsed board caches to gzip and stages a lean cache folder for builds.

from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "MCI Drawing" / "cache"
STAGE = ROOT / "_bundle" / "cache"


def main() -> int:
    STAGE.mkdir(parents=True, exist_ok=True)
    converted = 0
    staged = 0
    for source in sorted(SOURCE.glob("*.json")):
        packed = source.with_name(source.name + ".gz")
        if not packed.exists() or packed.stat().st_mtime < source.stat().st_mtime:
            with source.open("r", encoding="utf-8") as reader:
                payload = json.load(reader)
            with gzip.open(packed, "wt", encoding="utf-8", compresslevel=6) as writer:
                json.dump(payload, writer, ensure_ascii=False)
            converted += 1
        target = STAGE / packed.name
        shutil.copy2(packed, target)
        staged += 1
    print(f"converted={converted} staged={staged} dir={STAGE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
