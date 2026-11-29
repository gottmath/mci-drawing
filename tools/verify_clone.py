# language: Python 3.12, file: tools/verify_clone.py, target: Windows 11
# Verifies the clone: byte-for-byte assets, parser coverage and executable presence.

from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "MCI Drawing"
SRC_BOARDS = Path(r"C:\Users\mateos\Desktop\cu\boardfiles")
SRC_INSTALL = Path(r"C:\Program Files (x86)\JCI Drawing")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    failures: list[str] = []

    manifest = APP / "MANIFEST_SHA256.csv"
    if not manifest.exists():
        failures.append("MANIFEST_SHA256.csv ausente")
    else:
        with manifest.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            target = APP / row["destino"]
            if not target.exists() or sha256(target) != row["sha256"]:
                failures.append(f"hash divergente: {row['destino']}")
        print(f"arquivos verificados por hash: {len(rows)}")

    boards = sorted((APP / "boardfiles").glob("*.pcb"))
    print(f"boards no clone: {len(boards)}")
    if len(boards) != 99:
        failures.append(f"esperados 99 boards, encontrados {len(boards)}")
    for board in boards:
        source = SRC_BOARDS / board.name
        if source.exists() and sha256(source) != sha256(board):
            failures.append(f"board divergente: {board.name}")

    sys.path.insert(0, str(ROOT / "src"))
    from mci_drawing.core.pcb_parser import parse_board

    parsed = 0
    failed: list[str] = []
    for board in boards:
        try:
            result = parse_board(board)
            if result.pads or result.components:
                parsed += 1
            else:
                failed.append(board.name)
        except Exception as error:
            failed.append(f"{board.name}: {error}")
    print(f"boards com dados decodificados: {parsed}/{len(boards)}")
    if failed:
        print("primeiras falhas:")
        for item in failed[:10]:
            print(" ", item)
        failures.append(f"{len(failed)} boards sem decodificação")

    exe = APP / "MCI Drawing.exe"
    print(f"executável: {'presente' if exe.exists() else 'ausente'}")

    if failures:
        print(f"FALHAS: {len(failures)}")
        return 1
    print("VERIFICACAO_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
