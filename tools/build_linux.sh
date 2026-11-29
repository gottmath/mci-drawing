#!/usr/bin/env bash
# language: bash, file: tools/build_linux.sh, target: Linux x86_64 (glibc)
# Builds a single-file native MCI Drawing executable with all assets embedded.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/MCI Drawing"
DIST="$ROOT/dist_linux"

python3 -m pip install --user --disable-pip-version-check PySide6 pyinstaller
python3 "$ROOT/tools/prepare_bundle.py"

ARGS=(
  "$ROOT/src/mci_drawing/main.py"
  --name "MCI Drawing"
  --windowed
  --onefile
  --noconfirm
  --clean
  --distpath "$DIST"
  --workpath "$ROOT/build_linux"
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
cp "$DIST/MCI Drawing" "$ROOT/MCI Drawing"
chmod +x "$ROOT/MCI Drawing"
echo "Linux executable: $ROOT/MCI Drawing"
