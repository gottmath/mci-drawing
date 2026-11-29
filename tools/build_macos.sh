#!/usr/bin/env bash
# language: bash, file: tools/build_macos.sh, target: macOS 12+
# Builds a self-contained MCI Drawing.app from the same source tree.
# Run this on a Mac: PyInstaller cannot cross-compile a Mach-O binary from Windows.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/MCI Drawing"
DIST="$ROOT/dist_macos"

python3 -m pip install --user --disable-pip-version-check PySide6 pyinstaller
python3 "$ROOT/tools/prepare_bundle.py"

ARGS=(
  "$ROOT/src/mci_drawing/main.py"
  --name "MCI Drawing"
  --windowed
  --onedir
  --noconfirm
  --clean
  --distpath "$DIST"
  --workpath "$ROOT/build_macos"
  --hidden-import=PySide6.QtPdf
  --hidden-import=PySide6.QtPdfWidgets
  --hidden-import=PySide6.QtSerialPort
  --hidden-import=PySide6.QtTextToSpeech
)

for folder in boardfiles cache icons voice reference schematics downdata jcf lan temporary; do
  if [ "$folder" = "cache" ]; then
    ARGS+=(--add-data "$ROOT/_bundle/cache:cache")
  elif [ -d "$APP/$folder" ]; then
    ARGS+=(--add-data "$APP/$folder:$folder")
  fi
done

python3 -m PyInstaller "${ARGS[@]}"
echo "macOS bundle: $DIST/MCI Drawing.app"
