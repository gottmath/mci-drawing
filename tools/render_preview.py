# language: Python 3.12, file: tools/render_preview.py, target: Windows 11
# Renders a board to PNG offscreen for visual calibration of the canvas.

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtWidgets import QApplication
from mci_drawing.ui.main_window import MainWindow

needle = sys.argv[1] if len(sys.argv) > 1 else "iPhone11Pro&ProMAX-PCB"
output = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "_re" / "ui" / "preview_pcb_layer.png"
files = sorted((ROOT / "MCI Drawing" / "boardfiles").glob("*.pcb"))
path = next((item for item in files if needle in item.name), None)
if path is None:
    raise SystemExit(f"board not found: {needle}")

app = QApplication([])
window = MainWindow()
window.load_board(path)
canvas = window.canvas
canvas.resize(1200, 600)
canvas.fit()
pad = next((item for item in canvas.board.pads if item.net), None)
if pad is not None:
    canvas.selected = {pad.index}
    canvas.highlight_net = pad.net_index or pad.net
canvas.update()
canvas.grab().save(str(output))
print("SAVED", output)
print("BOARD", path.name)
print("GEOM", len(canvas.board.pads), len(canvas.board.lines), len(canvas.board.vias),
      len(canvas.board.arcs), len(canvas.board.texts))
print("SCALE", canvas.scale)
