# language: Python 3.12, file: tools/clone_assets.py, target: Windows 11
# Copies every JCI data asset and all 99 board files into the MCI Drawing tree.
# Every destination is verified byte-for-byte by SHA-256 against its source.

from __future__ import annotations

import csv
import hashlib
import shutil
from pathlib import Path

INSTALL = Path(r"C:\Program Files (x86)\JCI Drawing")
BOARDS = Path(r"C:\Users\mateos\Desktop\cu\boardfiles")
DEST = Path(r"C:\Users\mateos\Desktop\mic drawing\MCI Drawing")

# Product-level names are translated; hardware identifiers (JCID_CD01 etc.)
# stay intact because they are device IDs, not part of the product name.
DATA_DIRS = [
    "downdata", "jcf", "lan", "resources", "temporary", "translations",
    "qml", "styles", "iconengines", "imageformats", "networkinformation",
    "platforms", "position", "generic", "multimedia", "qmltooling",
    "texttospeech", "tls",
]
PRODUCT_RENAMES = {
    "JCI Drawing.ico": "MCI Drawing.ico",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def copy_verified(source: Path, destination: Path, rows: list[list[str]]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    source_hash = sha256(source)
    destination_hash = sha256(destination)
    if source_hash != destination_hash:
        raise RuntimeError(f"hash mismatch: {source} -> {destination}")
    rows.append([str(destination.relative_to(DEST)).replace("\\", "/"), source_hash, str(source)])


def main() -> None:
    rows: list[list[str]] = []
    DEST.mkdir(parents=True, exist_ok=True)

    for folder in DATA_DIRS:
        source_dir = INSTALL / folder
        if not source_dir.exists():
            continue
        for source in sorted(source_dir.rglob("*")):
            if source.is_file():
                copy_verified(source, DEST / folder / source.relative_to(source_dir), rows)

    for original, renamed in PRODUCT_RENAMES.items():
        source = INSTALL / original
        if source.exists():
            copy_verified(source, DEST / renamed, rows)

    board_count = 0
    for source in sorted(BOARDS.glob("*.pcb")):
        copy_verified(source, DEST / "boardfiles" / source.name, rows)
        board_count += 1

    index = BOARDS / "INDICE.txt"
    if index.exists():
        copy_verified(index, DEST / "boardfiles" / "INDICE.txt", rows)

    manifest = DEST / "MANIFEST_SHA256.csv"
    with manifest.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["destino", "sha256", "origem"])
        writer.writerows(rows)

    print(f"arquivos copiados e verificados: {len(rows)}")
    print(f"board files .pcb: {board_count}")
    print(f"manifest: {manifest}")


if __name__ == "__main__":
    main()
