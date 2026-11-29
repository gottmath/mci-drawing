# language: Python 3.12, file: tools/debug_layers.py, target: Windows 11
# Quick RE aid: layer/geometry profile of board files.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mci_drawing.core.pcb_parser import parse_board

root = Path(r"C:\Users\mateos\Desktop\mic drawing\MCI Drawing\boardfiles")
needles = ("trace", "layer", "boardview(diode", "surface", "yidian")
files = sorted(root.glob("*.pcb"))
print("TOTAL", len(files))
shown = 0
for path in files:
    name = path.name.lower()
    if not any(needle in name for needle in needles):
        continue
    try:
        board = parse_board(path)
    except Exception as error:
        print("ERR", path.name[:60], repr(error))
        continue
    kinds = sorted({pad.kind for pad in board.pads})
    print(
        path.name[:66],
        "| layers", board.layers,
        "| pads", len(board.pads),
        "lines", len(board.lines),
        "arcs", len(board.arcs),
        "vias", len(board.vias),
        "polys", len(board.polygons),
        "texts", len(board.texts),
        "| kinds", kinds,
    )
    shown += 1
    if shown >= 8:
        break
