# language: Python 3.12, file: src/mci_drawing/ui/theme.py, target: Windows 11
# Clean dark theme: one accent, restrained chrome, readable canvas.

from __future__ import annotations

from PySide6.QtGui import QPalette, QColor
from PySide6.QtWidgets import QApplication

ACCENT = "#4ea1ff"
ACCENT_DARK = "#2f6fb5"
BG = "#11151c"
PANEL = "#171d26"
PANEL_ALT = "#1e2530"
LINE = "#2b3543"
TEXT = "#dbe4ef"
MUTED = "#8b9aab"

STYLESHEET = f"""
* {{ font-family: 'Segoe UI', 'Inter', sans-serif; font-size: 12px; }}
QMainWindow, QWidget#central {{ background: {BG}; }}
QToolBar {{ background: {PANEL}; border: 0; border-bottom: 1px solid {LINE}; padding: 4px; spacing: 3px; }}
QToolBar QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 5px; padding: 5px 7px; }}
QToolBar QToolButton:hover {{ background: {PANEL_ALT}; border-color: {LINE}; }}
QToolBar QToolButton:checked {{ background: {ACCENT_DARK}; border-color: {ACCENT}; }}
QMenuBar {{ background: {PANEL}; border-bottom: 1px solid {LINE}; }}
QMenuBar::item {{ padding: 5px 9px; }}
QMenuBar::item:selected {{ background: {PANEL_ALT}; }}
QMenu {{ background: {PANEL}; border: 1px solid {LINE}; }}
QMenu::item {{ padding: 6px 22px; }}
QMenu::item:selected {{ background: {ACCENT_DARK}; }}
QDockWidget {{ background: {PANEL}; border: 0; titlebar-close-icon: none; }}
QDockWidget::title {{ background: {PANEL}; color: {MUTED}; padding: 7px 9px; border-bottom: 1px solid {LINE}; text-transform: uppercase; }}
QTreeWidget, QListWidget, QTableWidget {{ background: {PANEL}; color: {TEXT}; border: 0; alternate-background-color: {PANEL_ALT}; }}
QTreeWidget::item, QListWidget::item {{ padding: 4px 6px; }}
QTreeWidget::item:selected, QListWidget::item:selected, QTableWidget::item:selected {{ background: {ACCENT_DARK}; color: #ffffff; }}
QHeaderView::section {{ background: {PANEL_ALT}; color: {MUTED}; border: 0; border-bottom: 1px solid {LINE}; padding: 6px; }}
QLineEdit, QComboBox, QSpinBox {{ background: {PANEL_ALT}; color: {TEXT}; border: 1px solid {LINE}; border-radius: 5px; padding: 6px 8px; selection-background-color: {ACCENT_DARK}; }}
QLineEdit:focus, QComboBox:focus {{ border-color: {ACCENT}; }}
QPushButton {{ background: {PANEL_ALT}; color: {TEXT}; border: 1px solid {LINE}; border-radius: 5px; padding: 6px 12px; }}
QPushButton:hover {{ background: {ACCENT_DARK}; border-color: {ACCENT}; }}
QStatusBar {{ background: {PANEL}; color: {MUTED}; border-top: 1px solid {LINE}; }}
QTabWidget::pane {{ border: 0; background: {BG}; }}
QTabBar::tab {{ background: {PANEL}; color: {MUTED}; padding: 8px 14px; border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {TEXT}; border-bottom-color: {ACCENT}; }}
QLabel {{ color: {TEXT}; }}
QScrollBar::handle {{ background: {LINE}; border-radius: 4px; }}
"""


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(BG))
    palette.setColor(QPalette.WindowText, QColor(TEXT))
    palette.setColor(QPalette.Base, QColor(PANEL))
    palette.setColor(QPalette.AlternateBase, QColor(PANEL_ALT))
    palette.setColor(QPalette.Text, QColor(TEXT))
    palette.setColor(QPalette.Button, QColor(PANEL_ALT))
    palette.setColor(QPalette.ButtonText, QColor(TEXT))
    palette.setColor(QPalette.Highlight, QColor(ACCENT_DARK))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)
    app.setStyleSheet(STYLESHEET)
