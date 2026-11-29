# language: Python 3.12, file: tools/bench_canvas.py, target: Windows 11
# Measures paint cost of a cached board view.

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from PySide6.QtWidgets import QApplication
from mci_drawing.ui.main_window import MainWindow

name = sys.argv[1] if len(sys.argv) > 1 else "iPhone11Pro&ProMAX-PCB"
files = sorted((ROOT / "MCI Drawing" / "boardfiles").glob("*.pcb"))
path = next(item for item in files if name in item.name)

app = QApplication([])
window = MainWindow()
window.resize(1440, 900)
started = time.time()
window.load_board(path)
load_time = time.time() - started
canvas = window.canvas
canvas.resize(1100, 520)
canvas.fit()

started = time.time()
for _ in range(20):
    canvas.grab()
paint_time = (time.time() - started) / 20
print(f"LOAD {load_time:.2f}s")
print(f"PAINT_AVG {paint_time * 1000:.1f}ms")
print(f"GEOM pads={len(canvas.board.pads)} lines={len(canvas.board.lines)} vias={len(canvas.board.vias)}")
