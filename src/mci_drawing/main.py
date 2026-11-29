# language: Python 3.12, file: src/mci_drawing/main.py, target: Windows 11
# Entry point for MCI Drawing.

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mci_drawing import app_config
from mci_drawing.ui.main_window import MainWindow
from mci_drawing.ui.theme import apply_theme


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(app_config.APP_NAME)
    app.setApplicationVersion(app_config.APP_VERSION)
    app.setOrganizationName("MCI")
    apply_theme(app)
    window = MainWindow()
    window.show()

    def open_initial_board() -> None:
        for argument in sys.argv[1:]:
            path = Path(argument)
            if path.suffix.lower() == ".pcb" and path.exists():
                window.load_board(path)
                break

    QTimer.singleShot(120, open_initial_board)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
