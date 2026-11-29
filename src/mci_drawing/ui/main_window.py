# language: Python 3.12, file: src/mci_drawing/ui/main_window.py, target: Windows 11
# Main application shell: device tree, board canvas, inspector, search, PDF, tools.
# No login, no account, no entitlement check, no updater.

from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Qt, QSettings, Slot
from PySide6.QtGui import QAction, QActionGroup, QIcon, QKeySequence, QFont
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDockWidget, QFileDialog, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMenu,
    QMessageBox, QPushButton, QSplitter, QTabWidget, QTableWidget,
    QTableWidgetItem, QTextEdit, QToolBar, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget,
)

from .. import app_config
from ..core.asset_loader import language_tables, search_strings
from ..core.board_model import Board
from ..core.catalog import board_files, flatten, guess_models, load_catalog
from ..core.pcb_parser import parse_board, board_to_dict
from .board_canvas import BoardCanvas

try:
    from PySide6.QtPdf import QPdfDocument
    from PySide6.QtPdfWidgets import QPdfView
except ImportError:
    QPdfDocument = None
    QPdfView = None

try:
    from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo
except ImportError:
    QSerialPort = None
    QSerialPortInfo = None

try:
    from PySide6.QtTextToSpeech import QTextToSpeech
except ImportError:
    QTextToSpeech = None


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{app_config.APP_NAME} {app_config.APP_VERSION}")
        self.setMinimumSize(1100, 720)
        self.resize(1440, 900)
        self.asset_root = app_config.assets_root()
        self.board_root = app_config.boards_root()
        self.tables = language_tables(self.asset_root)
        self.settings = QSettings("MCI", app_config.APP_NAME)
        self.recent_files: list[str] = list(self.settings.value("recent", []) or [])
        self.current_board: Board | None = None
        self.current_path: Path | None = None
        self.serial_port: QSerialPort | None = None
        self.speech = None
        self._build_actions()
        self._build_toolbar()
        self._build_docks()
        self._build_central()
        self._build_status()
        self._populate_tree()
        if QTextToSpeech is not None:
            try:
                self.speech = QTextToSpeech(self)
            except Exception:
                self.speech = None

    # ---------- construction ----------

    def _build_actions(self) -> None:
        def action(text: str, shortcut: str, callback, checkable: bool = False) -> QAction:
            item = QAction(text, self)
            item.setShortcut(QKeySequence(shortcut))
            item.setCheckable(checkable)
            item.triggered.connect(callback)
            return item

        self.act_open = action("Abrir board…", "Ctrl+O", self.open_board_dialog)
        self.act_folder = action("Abrir pasta de boards", "Ctrl+D", self.open_boards_folder)
        self.act_export = action("Exportar JSON…", "Ctrl+E", self.export_json)
        self.act_quit = action("Sair", "Ctrl+Q", self.close)
        self.act_fit = action("Ajustar à janela", "F", self.canvas_fit)
        self.act_zoom_in = action("Zoom +", "+", self.zoom_in)
        self.act_zoom_out = action("Zoom −", "-", self.zoom_out)
        self.act_grid = action("Grade", "G", self.toggle_grid, True)
        self.act_grid.setChecked(False)
        self.act_labels = action("Rótulos", "L", self.toggle_labels, True)
        self.act_labels.setChecked(False)
        self.act_layers = action("Camadas…", "Ctrl+L", self.open_layers_dialog)
        self.act_measure = action("Medir", "M", self.clear_measurement)
        self.act_pdf = action("Esquemático/PDF…", "Ctrl+P", self.open_pdf)
        self.act_tools = action("Ferramentas", "Ctrl+T", self.show_tools)
        self.act_voice = action("Comandos de voz", "Ctrl+V", self.show_voice)
        self.act_about = action("Sobre", "F1", self.show_about)

        self.act_select = action("Selecionar", "", lambda: self.set_tool("select"), True)
        self.act_pan = action("Mover", "", lambda: self.set_tool("pan"), True)
        self.act_target = action("Medir", "", lambda: self.set_tool("target"), True)
        self.act_pen = action("Anotar", "", lambda: self.set_tool("pen"), True)
        tool_group = QActionGroup(self)
        for item in (self.act_select, self.act_pan, self.act_target, self.act_pen):
            tool_group.addAction(item)
        self.act_select.setChecked(True)
        self.act_zoom_center = action("Zoom central", "Ctrl+0", self.canvas_fit)
        self.act_find = action("Buscar no esquemático", "Ctrl+F", self.focus_search)
        self.act_split = action("Tela dividida", "Ctrl+Shift+S", self.toggle_split, True)
        self.act_clear_pen = action("Limpar anotações", "Ctrl+Shift+A", self.clear_annotations)

        menu = self.menuBar()
        file_menu = menu.addMenu("Arquivo")
        file_menu.addAction(self.act_open)
        file_menu.addAction(self.act_folder)
        self.recent_menu = file_menu.addMenu("Recentes")
        self._refresh_recent_menu()
        file_menu.addSeparator()
        file_menu.addAction(self.act_export)
        file_menu.addSeparator()
        file_menu.addAction(self.act_quit)
        view_menu = menu.addMenu("Visualizar")
        for item in (self.act_fit, self.act_zoom_center, self.act_zoom_in, self.act_zoom_out,
                     self.act_grid, self.act_labels, self.act_layers, self.act_measure,
                     self.act_split, self.act_find, self.act_clear_pen):
            view_menu.addAction(item)
        view_menu.addSeparator()
        for item in (self.act_select, self.act_pan, self.act_target, self.act_pen):
            view_menu.addAction(item)
        tools_menu = menu.addMenu("Ferramentas")
        tools_menu.addAction(self.act_find)
        tools_menu.addAction(self.act_split)
        tools_menu.addAction(self.act_pdf)
        tools_menu.addAction(self.act_tools)
        tools_menu.addAction(self.act_voice)
        help_menu = menu.addMenu("Ajuda")
        help_menu.addAction(self.act_about)

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Principal", self)
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        icons = {
            self.act_open: "open_file_icon.png",
            self.act_folder: "folder_open_icon.png",
            self.act_export: "file_icon.png",
            self.act_fit: "fullview_icon_light.png",
            self.act_zoom_in: "zoomplus_icon_light.png",
            self.act_zoom_out: "zoomminus_icon_light.png",
            self.act_labels: "label_icon_light.png",
            self.act_layers: "contents_icon_light.png",
            self.act_measure: "diode_icon.png",
            self.act_select: "search_icon.png",
            self.act_pan: "mirror_icon_light.png",
            self.act_target: "dscreen_icon_light.png",
            self.act_pen: "paint_icon_light.png",
            self.act_find: "searchbox_search_icon_light.png",
            self.act_split: "dscreen_icon_checked.png",
            self.act_pdf: "notes_icon_normal.png",
            self.act_tools: "setup_icon_light.png",
            self.act_voice: "ai_icon_new.png",
            self.act_about: "app_logo_icon1.png",
        }
        for item, name in icons.items():
            icon = self._icon(name)
            if not icon.isNull():
                item.setIcon(icon)
        for item in (self.act_open, self.act_folder, self.act_select, self.act_pan,
                     self.act_target, self.act_pen, self.act_fit, self.act_zoom_in,
                     self.act_zoom_out, self.act_find, self.act_layers, self.act_measure,
                     self.act_split, self.act_pdf, self.act_tools, self.act_voice):
            toolbar.addAction(item)
        toolbar.addSeparator()
        toolbar.addAction(self.act_about)

    def _icon(self, name: str) -> QIcon:
        path = self.asset_root / "icons" / name
        return QIcon(str(path)) if path.exists() else QIcon()

    def _build_docks(self) -> None:
        left = QDockWidget("Dispositivos e arquivos", self)
        left.setObjectName("dockDevices")
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(6, 6, 6, 6)
        self.tree_filter = QLineEdit()
        self.tree_filter.setPlaceholderText("Filtrar modelo ou arquivo…")
        self.tree_filter.textChanged.connect(self._filter_tree)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemDoubleClicked.connect(self._on_tree_double_clicked)
        left_layout.addWidget(self.tree_filter)
        left_layout.addWidget(self.tree)
        left.setWidget(left_widget)
        self.addDockWidget(Qt.LeftDockWidgetArea, left)
        self.dock_left = left

        right = QDockWidget("Inspetor", self)
        right.setObjectName("dockInspector")
        self.inspector = QTabWidget()
        self.info_label = QLabel("Nenhum board carregado")
        self.info_label.setWordWrap(True)
        self.info_label.setAlignment(Qt.AlignTop)
        self.info_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.pad_table = QTableWidget(0, 5)
        self.pad_table.setHorizontalHeaderLabels(["Pino", "Componente", "Rede", "Camada", "X / Y"])
        self.pad_table.horizontalHeader().setStretchLastSection(True)
        self.net_list = QListWidget()
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Notas deste board (salvas automaticamente)")
        self.notes.textChanged.connect(self._save_notes)
        self.inspector.addTab(self.info_label, "Info")
        self.inspector.addTab(self.pad_table, "Pinos")
        self.inspector.addTab(self.net_list, "Redes")
        self.inspector.addTab(self.notes, "Notas")
        right.setWidget(self.inspector)
        self.addDockWidget(Qt.RightDockWidgetArea, right)
        self.dock_right = right

        bottom = QDockWidget("Busca", self)
        bottom.setObjectName("dockSearch")
        search_widget = QWidget()
        search_layout = QVBoxLayout(search_widget)
        row = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Buscar componente, pino ou rede (ex.: U1, PP_BATT_VCC)…")
        self.search_box.textChanged.connect(self._search_changed)
        self.search_count = QLabel("0 resultados")
        row.addWidget(self.search_box)
        row.addWidget(self.search_count)
        self.result_list = QListWidget()
        self.result_list.itemClicked.connect(self._on_result_clicked)
        search_layout.addLayout(row)
        search_layout.addWidget(self.result_list)
        bottom.setWidget(search_widget)
        self.addDockWidget(Qt.BottomDockWidgetArea, bottom)
        self.dock_bottom = bottom

    def _build_central(self) -> None:
        self.canvas = BoardCanvas(self)
        self.canvas2 = BoardCanvas(self)
        self.canvas2.hide()
        for canvas in (self.canvas, self.canvas2):
            canvas.padSelected.connect(self._on_pad_selected)
            canvas.viewChanged.connect(lambda text: self.statusBar().showMessage(text, 2000))
            canvas.measureChanged.connect(lambda text: self.statusBar().showMessage(text, 4000))

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.addWidget(self.canvas)
        self.splitter.addWidget(self.canvas2)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("central")
        self.tabs.addTab(self.splitter, "Board view")
        self.tools_widget = self._build_tools_widget()
        self.tabs.addTab(self.tools_widget, "Ferramentas e voz")
        if QPdfView is not None:
            pdf_widget = QWidget()
            pdf_layout = QHBoxLayout(pdf_widget)
            pdf_layout.setContentsMargins(0, 0, 0, 0)
            self.pdf_list = QListWidget()
            self.pdf_list.itemClicked.connect(self._on_pdf_selected)
            self.pdf_view = QPdfView()
            self.pdf_document = QPdfDocument(self)
            self.pdf_view.setDocument(self.pdf_document)
            pdf_splitter = QSplitter(Qt.Horizontal)
            pdf_splitter.addWidget(self.pdf_list)
            pdf_splitter.addWidget(self.pdf_view)
            pdf_splitter.setSizes([260, 780])
            pdf_layout.addWidget(pdf_splitter)
            self.tabs.addTab(pdf_widget, "Esquemático / PDF")
            self._populate_pdf_list()

        changelog_widget = QWidget()
        changelog_layout = QVBoxLayout(changelog_widget)
        self.changelog_combo = QComboBox()
        self.changelog_view = QTextEdit()
        self.changelog_view.setReadOnly(True)
        self.changelog_combo.addItems(sorted(self.tables))
        self.changelog_combo.currentTextChanged.connect(
            lambda name: self.changelog_view.setPlainText(self.tables.get(name, "")))
        if self.tables:
            self.changelog_view.setPlainText(self.tables[sorted(self.tables)[0]])
        changelog_layout.addWidget(self.changelog_combo)
        changelog_layout.addWidget(self.changelog_view)
        self.tabs.addTab(changelog_widget, "Changelogs")
        self.setCentralWidget(self.tabs)
        self.setAcceptDrops(True)

    def _build_tools_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(14, 14, 14, 14)

        serial_row = QHBoxLayout()
        serial_row.addWidget(QLabel("Porta serial:"))
        self.port_combo = QComboBox()
        self.refresh_ports()
        serial_row.addWidget(self.port_combo, 1)
        refresh = QPushButton("Atualizar")
        refresh.clicked.connect(self.refresh_ports)
        serial_row.addWidget(refresh)
        self.connect_button = QPushButton("Conectar")
        self.connect_button.clicked.connect(self.toggle_serial)
        serial_row.addWidget(self.connect_button)
        layout.addLayout(serial_row)

        self.serial_log = QTextEdit()
        self.serial_log.setReadOnly(True)
        self.serial_log.setPlaceholderText("Saída do programador / console serial")
        layout.addWidget(self.serial_log, 1)

        command_row = QHBoxLayout()
        self.command_box = QLineEdit()
        self.command_box.setPlaceholderText("Comando hexadecimal (ex.: 01 03 00 00)")
        self.command_box.returnPressed.connect(self.send_serial)
        command_row.addWidget(self.command_box, 1)
        send = QPushButton("Enviar")
        send.clicked.connect(self.send_serial)
        command_row.addWidget(send)
        layout.addLayout(command_row)

        voice_row = QHBoxLayout()
        voice_row.addWidget(QLabel("Comandos de voz:"))
        self.voice_combo = QComboBox()
        self._populate_voice_commands()
        voice_row.addWidget(self.voice_combo, 1)
        speak = QPushButton("Falar")
        speak.clicked.connect(self.speak_command)
        voice_row.addWidget(speak)
        layout.addLayout(voice_row)
        return widget

    def _build_status(self) -> None:
        self.statusBar().showMessage("Pronto")
        self.status_path = QLabel("")
        self.statusBar().addPermanentWidget(self.status_path)

    def _refresh_recent_menu(self) -> None:
        self.recent_menu.clear()
        if not self.recent_files:
            self.recent_menu.addAction("Nenhum arquivo recente").setEnabled(False)
            return
        for value in self.recent_files[:10]:
            item = self.recent_menu.addAction(Path(value).name)
            item.setData(value)
            item.triggered.connect(lambda checked=False, path=value: self.load_board(Path(path)))

    def _remember_board(self, path: Path) -> None:
        value = str(path)
        self.recent_files = [value] + [item for item in self.recent_files if item != value]
        self.recent_files = self.recent_files[:10]
        self.settings.setValue("recent", self.recent_files)
        self._refresh_recent_menu()

    def _populate_tree(self) -> None:
        self.tree.clear()
        catalog = load_catalog(self.asset_root)
        root_item = QTreeWidgetItem(["MCI Drawing"])
        root_item.setFont(0, QFont("Segoe UI", 10, QFont.Bold))
        if catalog is not None:
            for node in catalog.children:
                root_item.addChild(self._tree_item(node.identifier, node.name_en or node.name_cn))
        self.tree.addTopLevelItem(root_item)

        boards_item = QTreeWidgetItem(["Board files"])
        boards_item.setFont(0, QFont("Segoe UI", 10, QFont.Bold))
        paths = board_files(self.board_root)
        groups: dict[str, QTreeWidgetItem] = {}
        for path in paths:
            model = guess_models([path.name])[0].split(" (")[0]
            group = groups.setdefault(model, QTreeWidgetItem([model]))
            child = QTreeWidgetItem([path.stem])
            child.setData(0, Qt.UserRole, str(path))
            child.setToolTip(0, path.name)
            group.addChild(child)
        for group in groups.values():
            boards_item.addChild(group)
        self.tree.addTopLevelItem(boards_item)
        root_item.setExpanded(True)
        boards_item.setExpanded(True)
        self.tree.sortItems(0, Qt.AscendingOrder)

    def _tree_item(self, label: str, value: str) -> QTreeWidgetItem:
        item = QTreeWidgetItem([value or label])
        item.setToolTip(0, label)
        return item

    # ---------- board handling ----------

    @Slot()
    def open_board_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Abrir board", str(self.board_root),
                                              "Board files (*.pcb);;Todos (*.*)")
        if path:
            self.load_board(Path(path))

    @Slot()
    def open_boards_folder(self) -> None:
        import os
        import subprocess
        import sys

        path = str(self.board_root) if self.board_root.exists() else str(self.asset_root)
        if sys.platform == "win32":
            os.startfile(path)  # noqa: S606 - desktop integration on Windows
        elif sys.platform == "darwin":
            subprocess.run(["open", path], check=False)
        else:
            subprocess.run(["xdg-open", path], check=False)

    def load_board(self, path: Path) -> None:
        try:
            board = parse_board(path)
        except Exception as error:
            QMessageBox.warning(self, "Não foi possível abrir", f"{path.name}\n\n{error}")
            return
        self.current_board = board
        self.current_path = path
        self._remember_board(path)
        self.canvas.set_board(board)
        self.canvas2.set_board(board)
        self.tabs.setCurrentWidget(self.splitter)
        self._load_notes(path)
        self.setWindowTitle(f"{app_config.APP_NAME} — {path.name}")
        self.status_path.setText(f"{len(board.pads)} pads · {len(board.components)} componentes · {len(board.nets)} redes")
        info = [
            f"<b>{path.name}</b>",
            f"Caminho: {path}",
            f"Tamanho: {path.stat().st_size:,} bytes",
            f"Camadas: {', '.join(board.layers)}",
            f"Pads: {len(board.pads)}",
            f"Componentes: {len(board.components)}",
            f"Redes: {len(board.nets)}",
        ]
        info.extend(f"{key}: {value}" for key, value in board.metadata.items())
        self.info_label.setText("<br>".join(info))
        self._populate_inspector()
        self._populate_nets()
        self._search_changed(self.search_box.text())

    def _populate_inspector(self) -> None:
        self.pad_table.setRowCount(0)
        self.net_list.clear()

    def _populate_nets(self) -> None:
        if self.current_board is None:
            return
        for name in sorted(self.current_board.nets):
            self.net_list.addItem(name)

    @Slot(object)
    def _on_pad_selected(self, pad) -> None:
        if self.current_board is None:
            return
        if pad is None:
            self._populate_inspector()
            return
        related = [item for item in self.current_board.pads
                   if pad.component and item.component == pad.component]
        self.pad_table.setRowCount(len(related))
        for row, item in enumerate(related):
            values = [item.number, item.component, item.net, str(item.layer),
                      f"{item.x:.2f} / {item.y:.2f}"]
            for column, value in enumerate(values):
                self.pad_table.setItem(row, column, QTableWidgetItem(value))

    @Slot()
    def export_json(self) -> None:
        if self.current_board is None:
            QMessageBox.information(self, "Exportar", "Abra um board primeiro.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Exportar JSON",
                                              f"{self.current_path.stem}.json" if self.current_path else "board.json",
                                              "JSON (*.json)")
        if path:
            Path(path).write_text(json.dumps(board_to_dict(self.current_board), indent=2,
                                             ensure_ascii=False), encoding="utf-8")
            self.statusBar().showMessage(f"Exportado: {path}", 4000)

    @Slot()
    def canvas_fit(self) -> None:
        self.canvas.fit()

    @Slot()
    def zoom_in(self) -> None:
        self.canvas.zoom_at(1.25, self.canvas.rect().center())

    @Slot()
    def zoom_out(self) -> None:
        self.canvas.zoom_at(0.8, self.canvas.rect().center())

    @Slot(bool)
    def toggle_grid(self, checked: bool) -> None:
        self.canvas.show_grid = checked
        self.canvas.update()

    @Slot(bool)
    def toggle_labels(self, checked: bool) -> None:
        self.canvas.show_labels = checked
        self.canvas.update()

    @Slot()
    def clear_measurement(self) -> None:
        self.canvas.measure_points.clear()
        self.canvas._emit_measure()
        self.canvas.update()

    @Slot()
    def open_layers_dialog(self) -> None:
        if self.current_board is None:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Camadas visíveis")
        layout = QVBoxLayout(dialog)
        checks: list[tuple[int, QCheckBox]] = []
        for index, name in enumerate(self.current_board.layers):
            check = QCheckBox(name)
            check.setChecked(self.canvas.visible_layers is None or index in self.canvas.visible_layers)
            layout.addWidget(check)
            checks.append((index, check))
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.Accepted:
            self.canvas.set_visible_layers({index for index, check in checks if check.isChecked()})

    def _notes_key(self) -> str:
        return f"notes/{self.current_path.resolve()}" if self.current_path else "notes/none"

    def _load_notes(self, path: Path) -> None:
        self.notes.blockSignals(True)
        self.notes.setPlainText(str(self.settings.value(self._notes_key(), "") or ""))
        self.notes.blockSignals(False)

    def _save_notes(self) -> None:
        if self.current_path is not None:
            self.settings.setValue(self._notes_key(), self.notes.toPlainText())

    def set_tool(self, mode: str) -> None:
        self.canvas.tool_mode = mode
        self.canvas2.tool_mode = mode
        mapping = {"select": self.act_select, "pan": self.act_pan,
                   "target": self.act_target, "pen": self.act_pen}
        for key, item in mapping.items():
            item.setChecked(key == mode)

    @Slot()
    def focus_search(self) -> None:
        self.tabs.setCurrentWidget(self.splitter)
        self.dock_bottom.show()
        self.search_box.setFocus()
        self.search_box.selectAll()

    @Slot(bool)
    def toggle_split(self, checked: bool) -> None:
        self.canvas2.setVisible(checked)
        if checked:
            self.canvas2.set_board(self.current_board)
            self.canvas2.fit()

    @Slot()
    def clear_annotations(self) -> None:
        self.canvas.clear_annotations()
        self.canvas2.clear_annotations()

    def _search_changed(self, text: str) -> None:
        if self.current_board is None:
            return
        hits = self.current_board.search(text)
        self.canvas.set_search_hits(hits)
        self.search_count.setText(f"{len(hits)} resultados")
        self.result_list.clear()
        for index in hits[:300]:
            pad = self.current_board.pads[index]
            item = QListWidgetItem(f"{pad.component}.{pad.number} — {pad.net or '(sem rede)'} "
                                   f"@ {pad.x:.1f}, {pad.y:.1f}")
            item.setData(Qt.UserRole, index)
            self.result_list.addItem(item)

    def _on_result_clicked(self, item: QListWidgetItem) -> None:
        index = item.data(Qt.UserRole)
        pad = self.current_board.pad_by_index(index) if self.current_board else None
        if pad is not None:
            self.canvas.selected = {index}
            self.canvas.padSelected.emit(pad)
            self.canvas.update()

    def _on_tree_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        value = item.data(0, Qt.UserRole)
        if value:
            self.load_board(Path(value))

    def _filter_tree(self, text: str) -> None:
        needle = text.strip().lower()
        for top in range(self.tree.topLevelItemCount()):
            root = self.tree.topLevelItem(top)
            for index in range(root.childCount()):
                child = root.child(index)
                child.setHidden(bool(needle) and needle not in child.text(0).lower())

    # ---------- tools ----------

    @Slot()
    def refresh_ports(self) -> None:
        self.port_combo.clear()
        if QSerialPortInfo is None:
            return
        for info in QSerialPortInfo.availablePorts():
            self.port_combo.addItem(f"{info.portName()} — {info.description()}", info.portName())

    @Slot()
    def toggle_serial(self) -> None:
        if self.serial_port is not None and self.serial_port.isOpen():
            self.serial_port.close()
            self.serial_port = None
            self.connect_button.setText("Conectar")
            self.serial_log.append("desconectado")
            return
        if QSerialPort is None or self.port_combo.count() == 0:
            self.serial_log.append("nenhuma porta serial disponível")
            return
        name = self.port_combo.currentData()
        port = QSerialPort(name, self)
        port.setBaudRate(QSerialPort.Baud115200)
        port.setDataBits(QSerialPort.Data8)
        port.setParity(QSerialPort.NoParity)
        port.setStopBits(QSerialPort.OneStop)
        if not port.open(QSerialPort.ReadWrite):
            self.serial_log.append(f"falha ao abrir {name}: {port.errorString()}")
            return
        port.readyRead.connect(self._read_serial)
        self.serial_port = port
        self.connect_button.setText("Desconectar")
        self.serial_log.append(f"conectado em {name}")

    @Slot()
    def _read_serial(self) -> None:
        if self.serial_port is None:
            return
        data = bytes(self.serial_port.readAll())
        if data:
            self.serial_log.append(data.hex(" ").upper())

    @Slot()
    def send_serial(self) -> None:
        if self.serial_port is None or not self.serial_port.isOpen():
            self.serial_log.append("conecte uma porta antes de enviar")
            return
        raw = self.command_box.text()
        try:
            payload = bytes.fromhex(raw.replace(",", " ").replace(" ", ""))
        except ValueError:
            self.serial_log.append("comando hexadecimal inválido")
            return
        self.serial_port.write(payload)
        self.serial_log.append(f"TX: {payload.hex(' ').upper()}")

    def _populate_voice_commands(self) -> None:
        self.voice_commands: list[str] = []
        tsv_root = self.asset_root / "voice"
        if tsv_root.exists():
            for path in sorted(tsv_root.glob("*.tsv")):
                if "sort" in path.name:
                    continue
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                for line in lines[1:500]:
                    columns = line.split("\t")
                    if len(columns) < 3:
                        continue
                    command = columns[2].strip()
                    if command and command not in self.voice_commands:
                        self.voice_commands.append(command)
        if not self.voice_commands:
            root = self.asset_root / "downdata" / "voiceEntries"
            if not root.exists():
                return
            for path in sorted(root.glob("*.xlsx")):
                try:
                    commands = self._xlsx_first_column(path)
                except Exception:
                    continue
                for command in commands:
                    if command and command not in self.voice_commands:
                        self.voice_commands.append(command)
        for command in self.voice_commands:
            self.voice_combo.addItem(command)

    @staticmethod
    def _xlsx_first_column(path: Path) -> list[str]:
        import re
        import zipfile
        with zipfile.ZipFile(path) as archive:
            shared: list[str] = []
            if "xl/sharedStrings.xml" in archive.namelist():
                xml = archive.read("xl/sharedStrings.xml").decode("utf-8", errors="replace")
                for block in re.findall(r"<si>(.*?)</si>", xml, re.S):
                    shared.append("".join(re.findall(r"<t[^>]*>(.*?)</t>", block, re.S)))
            xml = archive.read("xl/worksheets/sheet1.xml").decode("utf-8", errors="replace")
            result: list[str] = []
            for cell in re.findall(r'<c[^>]*r="A\d+"[^>]*>(.*?)</c>', xml, re.S):
                value = re.search(r"<v>(.*?)</v>", cell, re.S)
                inline = re.search(r"<t[^>]*>(.*?)</t>", cell, re.S)
                if value and value.group(1).isdigit():
                    result.append(shared[int(value.group(1))] if int(value.group(1)) < len(shared) else "")
                elif inline:
                    result.append(inline.group(1))
            return result

    @Slot()
    def speak_command(self) -> None:
        text = self.voice_combo.currentText()
        if not text:
            return
        if self.speech is not None:
            self.speech.say(text)
        self.statusBar().showMessage(f"comando: {text}", 3000)

    @Slot()
    def show_tools(self) -> None:
        self.tabs.setCurrentWidget(self.tools_widget)

    @Slot()
    def show_voice(self) -> None:
        self.show_tools()
        self.voice_combo.setFocus()

    @Slot()
    def show_about(self) -> None:
        QMessageBox.about(self, "Sobre", f"<b>{app_config.APP_NAME} {app_config.APP_VERSION}</b><br><br>"
                          "Visualizador de board views e ferramentas de reparação.<br>"
                          "Sem login, sem conta, sem acesso VIP e sem atualizações automáticas.")

    def _populate_pdf_list(self) -> None:
        self.pdf_list.clear()
        root = self.asset_root / "schematics"
        if not root.exists():
            placeholder = QListWidgetItem("Nenhum PDF embutido")
            placeholder.setFlags(placeholder.flags() & ~Qt.ItemIsEnabled)
            self.pdf_list.addItem(placeholder)
            return
        for path in sorted(root.rglob("*.pdf"), key=lambda item: item.name.lower()):
            item = QListWidgetItem(path.stem)
            item.setData(Qt.UserRole, str(path))
            item.setToolTip(str(path))
            self.pdf_list.addItem(item)

    def _on_pdf_selected(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.UserRole)
        if path and QPdfDocument is not None:
            self.pdf_document.load(path)

    @Slot()
    def open_pdf(self) -> None:
        if QPdfDocument is None:
            QMessageBox.information(self, "PDF", "O visualizador de PDF não está disponível.")
            return
        for index in range(self.tabs.count()):
            if self.tabs.tabText(index).startswith("Esquemático"):
                self.tabs.setCurrentIndex(index)
                break
        first = self.pdf_list.item(0) if self.pdf_list.count() else None
        if first is not None and first.data(Qt.UserRole):
            self.pdf_list.setCurrentItem(first)
            self._on_pdf_selected(first)

    # ---------- drag and drop ----------

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if path.suffix.lower() == ".pcb":
                self.load_board(path)
