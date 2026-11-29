# language: Python 3.12, file: tools/prewarm_cache.py, target: Windows 11
# Parses every board once so the app opens from disk cache afterwards.

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mci_drawing.core.pcb_parser import parse_board

files = sorted((ROOT / "MCI Drawing" / "boardfiles").glob("*.pcb"))
started = time.time()
ok = 0
for index, path in enumerate(files, 1):
    try:
        board = parse_board(path)
        if board.pads:
            ok += 1
            print(f"{index:03d} OK {path.name[:60]} pads={len(board.pads)} lines={len(board.lines)}", flush=True)
        else:
            print(f"{index:03d} EMPTY {path.name[:60]}", flush=True)
    except Exception as error:
        print(f"{index:03d} ERR {path.name[:60]} {error!r}", flush=True)
print(f"DONE ok={ok}/{len(files)} elapsed={time.time() - started:.1f}s", flush=True)
