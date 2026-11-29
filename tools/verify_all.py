# language: Python 3.12, file: tools/verify_all.py, target: Windows/macOS/Linux
# Full validation pass: compile, imports, cache, boards, build scripts and executable.

from __future__ import annotations

import os
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(ROOT / "src"))

failures: list[str] = []

for source in (ROOT / "src" / "mci_drawing").rglob("*.py"):
    try:
        py_compile.compile(str(source), doraise=True)
    except py_compile.PyCompileError as error:
        failures.append(f"compile: {source.name}: {error}")

try:
    from PySide6.QtWidgets import QApplication
    from mci_drawing import app_config
    from mci_drawing.core.pcb_parser import cache_file, parse_board
    from mci_drawing.ui.main_window import MainWindow

    app = QApplication([])
    window = MainWindow()
    print("IMPORT_OK", app_config.APP_NAME, "tabs", window.tabs.count())
except Exception as error:
    failures.append(f"import: {error!r}")
    raise SystemExit(1)

boards = sorted((ROOT / "MCI Drawing" / "boardfiles").glob("*.pcb"))
caches = list((ROOT / "MCI Drawing" / "cache").glob("*.json.gz"))
pdfs = list((ROOT / "MCI Drawing" / "schematics").glob("*.pdf"))
print(f"BOARDS {len(boards)} CACHES_GZ {len(caches)} SCHEMATICS {len(pdfs)}")
if len(boards) != 99:
    failures.append(f"boards={len(boards)}")
if len(pdfs) < 43:
    failures.append(f"schematics={len(pdfs)}")

parsed = 0
for path in boards:
    try:
        board = parse_board(path)
        if board.pads:
            parsed += 1
    except Exception as error:
        failures.append(f"parse {path.name}: {error!r}")
print(f"PARSED {parsed}/{len(boards)}")
if parsed != len(boards):
    failures.append("parse coverage")

for script in ("build_exe.py", "build_macos.sh", "build_linux.sh", "prepare_bundle.py"):
    if not (ROOT / "tools" / script).exists():
        failures.append(f"missing build script {script}")

for script, flag in (("build_exe.py", "--onefile"), ("build_linux.sh", "--onefile"),
                     ("build_macos.sh", "--onedir")):
    text = (ROOT / "tools" / script).read_text(encoding="utf-8", errors="replace")
    if flag not in text:
        failures.append(f"{script} missing {flag}")

exe = ROOT / "MCI Drawing.exe"
if exe.exists():
    print(f"WINDOWS_EXE_MB {exe.stat().st_size / (1024 * 1024):.1f}")
else:
    failures.append("windows exe missing")

print("FAILURES", len(failures))
for item in failures:
    print(" ", item)
raise SystemExit(1 if failures else 0)
