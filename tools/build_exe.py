# language: Python 3.12, file: tools/build_exe.py, target: Windows 11
# Builds the native MCI Drawing executable and merges it into the cloned asset tree.

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "MCI Drawing"
BUILD = ROOT / "build"

# Embedded inside the executable bundle: the boards are part of the app,
# not an optional folder beside it.
EMBEDDED_DIRS = [
    "boardfiles", "cache", "icons", "voice", "reference", "schematics",
    "downdata", "jcf", "lan", "temporary",
]


def main() -> int:
    import PyInstaller.__main__

    from prepare_bundle import main as prepare_bundle
    prepare_bundle()

    arguments = [
        str(ROOT / "src" / "mci_drawing" / "main.py"),
        "--name=MCI Drawing",
        "--windowed",
        "--onefile",
        "--noconfirm",
        "--clean",
        "--distpath", str(BUILD),
        "--workpath", str(ROOT / "build_work"),
        "--icon", str(APP / "MCI Drawing.ico"),
        "--hidden-import=PySide6.QtPdf",
        "--hidden-import=PySide6.QtPdfWidgets",
        "--hidden-import=PySide6.QtSerialPort",
        "--hidden-import=PySide6.QtTextToSpeech",
    ]
    for folder in EMBEDDED_DIRS:
        source = ROOT / "_bundle" / "cache" if folder == "cache" else APP / folder
        if source.exists():
            arguments.extend(["--add-data", f"{source};{folder}"])
    PyInstaller.__main__.run(arguments)
    built = BUILD / "MCI Drawing.exe"
    if not built.exists():
        raise RuntimeError(f"PyInstaller output not found: {built}")
    single_file = ROOT / "MCI Drawing.exe"
    shutil.copy2(built, single_file)
    print(f"single-file executable: {single_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
