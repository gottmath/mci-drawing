# language: Python 3.12, file: src/mci_drawing/ui/board_canvas.py, target: Windows 11
# Fast board canvas: cached geometry pixmap + lightweight selection/measurement overlays.

from __future__ import annotations

import math
from PySide6.QtCore import Qt, QPointF, QRectF, QTimer, Signal
from PySide6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QPixmap, QPolygonF, QMouseEvent, QWheelEvent
from PySide6.QtWidgets import QWidget, QToolTip

from ..core.board_model import Board

CANVAS_BG = "#0d3b52"
BOARD_FILL = "#145470"
GRID = "#124c66"
EDGE = "#08293a"
TRACE_TOP = "#6fc6e0"
TRACE_BOTTOM = "#3f9dc4"
TRACE_OTHER = "#59b6d8"
SILK = "#1f6f8f"
PAD_GOLD = "#f2c84b"
PAD_BOTTOM = "#9fd8e8"
PAD_OTHER = "#b8d9e6"
NET_HIGHLIGHT = "#b388ff"   # alto contraste sobre pads amarelos e rastos ciano
NET_HALO = "#6d28d9"
RATSNEST = "#f1eaff"        # conexões tracejadas quase brancas
ANNOTATION = "#ffd166"

CACHE_WIDTH = 2600
CACHE_HEIGHT = 1700
CACHE_PADDING = 48


class BoardCanvas(QWidget):
    padSelected = Signal(object)
    viewChanged = Signal(str)
    measureChanged = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.board: Board | None = None
        self.scale = 1.0
        self.offset = QPointF(0.0, 0.0)
        self.min_scale = 0.01
        self.max_scale = 400.0
        self.show_grid = False
        self.show_labels = False
        self.visible_layers: set[int] | None = None
        self.selected: set[int] = set()
        self.search_hits: set[int] = set()
        self.hover_index: int | None = None
        self.highlight_net: str | int | None = None
        self.measure_points: list[QPointF] = []
        self.annotations: list[list[QPointF]] = []
        self.current_annotation: list[QPointF] | None = None
        self.tool_mode = "select"
        self._panning = False
        self._pan_origin = QPointF(0.0, 0.0)
        self._press_position: QPointF | None = None
        self._dragged = False
        self._render_pixmap: QPixmap | None = None
        self._render_world: tuple[float, float, float, float] | None = None
        self._render_scale = 0.0
        self.setToolTip("Roda: zoom | arraste: pan | clique: realçar rede | botão direito: medir | F: ajustar")

    # ---------- state ----------

    def set_board(self, board: Board | None) -> None:
        self.board = board
        self.selected.clear()
        self.search_hits.clear()
        self.measure_points.clear()
        self.annotations.clear()
        self.current_annotation = None
        self.hover_index = None
        self.highlight_net = None
        self._render_pixmap = None
        self._render_world = None
        if board is not None:
            self._build_render_cache()
            self.fit()
            QTimer.singleShot(100, self.fit)
            QTimer.singleShot(350, self.fit)
        self.update()

    def fit(self) -> None:
        if self.board is None:
            return
        x0, y0, x1, y1 = self.board.bounds()
        width = max(x1 - x0, 1.0)
        height = max(y1 - y0, 1.0)
        margin = 60.0
        self.scale = min(
            max(20.0, self.width() - margin * 2) / width,
            max(20.0, self.height() - margin * 2) / height,
        )
        self.scale = max(self.min_scale, min(self.max_scale, self.scale))
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        self.offset = QPointF(self.width() / 2.0 - cx * self.scale,
                              self.height() / 2.0 - cy * self.scale)
        self._emit_view()
        self.update()

    def zoom_at(self, factor: float, position: QPointF) -> None:
        old = self.scale
        new = max(self.min_scale, min(self.max_scale, old * factor))
        if math.isclose(old, new):
            return
        world = self.to_world(position)
        self.scale = new
        self.offset = QPointF(position.x() - world.x() * new,
                              position.y() - world.y() * new)
        if self._render_scale and (new > self._render_scale * 2.2 or new < self._render_scale * 0.35):
            self._build_render_cache()
        self._emit_view()
        self.update()

    def to_world(self, screen: QPointF) -> QPointF:
        return QPointF((screen.x() - self.offset.x()) / self.scale,
                       (screen.y() - self.offset.y()) / self.scale)

    def to_screen(self, world: QPointF) -> QPointF:
        return QPointF(world.x() * self.scale + self.offset.x(),
                       world.y() * self.scale + self.offset.y())

    def nearest_pad(self, screen: QPointF, tolerance: float = 12.0) -> int | None:
        if self.board is None:
            return None
        best: int | None = None
        best_distance = tolerance * tolerance
        for pad in self.board.pads:
            if self.visible_layers is not None and pad.layer not in self.visible_layers:
                continue
            point = self.to_screen(QPointF(pad.x, pad.y))
            distance = (point.x() - screen.x()) ** 2 + (point.y() - screen.y()) ** 2
            if distance < best_distance:
                best_distance = distance
                best = pad.index
        return best

    def set_search_hits(self, indices: list[int]) -> None:
        self.search_hits = set(indices)
        self.update()

    def set_visible_layers(self, layers: set[int] | None) -> None:
        self.visible_layers = layers
        self._build_render_cache()
        self.update()

    def clear_annotations(self) -> None:
        self.annotations.clear()
        self.current_annotation = None
        self.update()

    def _emit_view(self) -> None:
        self.viewChanged.emit(f"zoom {self.scale * 100:.0f}%")

    # ---------- input ----------

    def resizeEvent(self, event) -> None:
        if self.board is not None and self.offset.x() == 0.0 and self.offset.y() == 0.0:
            self.fit()
        super().resizeEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:
        self.zoom_at(1.18 ** (event.angleDelta().y() / 120.0), QPointF(event.position()))

    def mousePressEvent(self, event: QMouseEvent) -> None:
        position = QPointF(event.position())
        if event.button() in (Qt.MiddleButton, Qt.RightButton):
            self._panning = True
            self._pan_origin = position
            if event.button() == Qt.RightButton:
                self.measure_points.append(self.to_world(position))
                if len(self.measure_points) > 2:
                    self.measure_points.pop(0)
                self._emit_measure()
        elif event.button() == Qt.LeftButton:
            if self.tool_mode == "pan":
                self._panning = True
                self._pan_origin = position
            elif self.tool_mode == "pen":
                self.current_annotation = [self.to_world(position)]
                self.annotations.append(self.current_annotation)
            elif self.tool_mode == "target":
                self.measure_points.append(self.to_world(position))
                if len(self.measure_points) > 2:
                    self.measure_points.pop(0)
                self._emit_measure()
            else:
                self._press_position = position
                self._dragged = False
        self.setFocus()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        position = QPointF(event.position())
        if self._panning:
            delta = position - self._pan_origin
            self.offset += delta
            self._pan_origin = position
            self.update()
            return
        if self.tool_mode == "pen" and event.buttons() & Qt.LeftButton and self.current_annotation is not None:
            self.current_annotation.append(self.to_world(position))
            self.update()
            return
        if self._press_position is not None and event.buttons() & Qt.LeftButton:
            delta = position - self._press_position
            if delta.manhattanLength() > 2.0:
                self.offset += delta
                self._press_position = position
                self._dragged = True
                self.update()
            return
        index = self.nearest_pad(position)
        if index != self.hover_index:
            self.hover_index = index
            self.update()
        if self.board is not None and index is not None:
            pad = self.board.pads[index]
            QToolTip.showText(event.globalPosition().toPoint(),
                              f"{pad.component}.{pad.number}\nRede: {pad.net or 'sem rede'}\n"
                              f"Camada: {self._layer_name(pad.layer)}", self)

    def leaveEvent(self, event) -> None:
        self._panning = False
        self._press_position = None
        self._dragged = False
        self.current_annotation = None
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() in (Qt.MiddleButton, Qt.RightButton):
            self._panning = False
            self._press_position = None
            self._dragged = False
            self.update()
            return
        if event.button() == Qt.LeftButton and self.tool_mode in ("pan", "pen"):
            self._panning = False
            self.current_annotation = None
            self._press_position = None
            self.update()
            return
        if event.button() == Qt.LeftButton and self._press_position is not None:
            moved = (QPointF(event.position()) - self._press_position).manhattanLength()
            if self._dragged or moved >= 5:
                self._press_position = None
                self._dragged = False
                self.update()
                return
            if moved < 5:
                index = self.nearest_pad(QPointF(event.position()))
                if index is not None:
                    if event.modifiers() & Qt.ControlModifier:
                        if index in self.selected:
                            self.selected.remove(index)
                        else:
                            self.selected.add(index)
                    else:
                        self.selected = {index}
                    pad = self.board.pad_by_index(index)
                    self.highlight_net = pad.net_index if pad and pad.net_index else (pad.net if pad else None)
                    self.padSelected.emit(pad)
                else:
                    self.selected.clear()
                    self.highlight_net = None
                    self.padSelected.emit(None)
            self._press_position = None
            self.update()

    def mouseDoubleClickEvent(self, event) -> None:
        self.fit()

    def keyPressEvent(self, event) -> None:
        key = event.key()
        center = QPointF(self.width() / 2.0, self.height() / 2.0)
        if key in (Qt.Key_Plus, Qt.Key_Equal):
            self.zoom_at(1.2, center)
        elif key == Qt.Key_Minus:
            self.zoom_at(1.0 / 1.2, center)
        elif key in (Qt.Key_F, Qt.Key_Home):
            self.fit()
        elif key == Qt.Key_G:
            self.show_grid = not self.show_grid
            self.update()
        elif key == Qt.Key_L:
            self.show_labels = not self.show_labels
            self.update()
        elif key == Qt.Key_Escape:
            self.measure_points.clear()
            self.selected.clear()
            self.highlight_net = None
            self._emit_measure()
            self.update()
        else:
            super().keyPressEvent(event)

    def _emit_measure(self) -> None:
        if len(self.measure_points) == 2:
            a, b = self.measure_points
            text = f"distância: {math.hypot(b.x() - a.x(), b.y() - a.y()):.2f} unidades"
        else:
            text = "medida: botão direito em dois pontos"
        self.measureChanged.emit(text)

    # ---------- helpers ----------

    def _layer_name(self, layer: int) -> str:
        if self.board and 0 <= layer < len(self.board.layers):
            return self.board.layers[layer]
        return str(layer)

    def _visible(self, layer: int) -> bool:
        return self.visible_layers is None or layer in self.visible_layers

    def _layer_color(self, layer: int) -> str:
        name = self._layer_name(layer).lower()
        if "trace" in name:
            return TRACE_TOP if layer % 2 == 0 else TRACE_BOTTOM
        if "silk" in name:
            return SILK
        if "edge" in name:
            return EDGE
        return TRACE_OTHER if layer % 2 else TRACE_TOP

    def _pad_radius(self, pad) -> float:
        # JCID draws test points as generous gold circles; the raw diameters are
        # only a few units in files where the field is absent.
        base = pad.radius if pad.radius > 0 else 4.5
        return max(3.0, min(36.0, base))

    def _pad_color(self, pad) -> str:
        if pad.kind == "test_pad":
            return PAD_GOLD
        name = self._layer_name(pad.layer).lower()
        if "trace" in name:
            return PAD_GOLD if pad.layer % 2 == 0 else PAD_BOTTOM
        return PAD_GOLD

    def _highlighted(self, net: str, net_index: int) -> bool:
        if self.highlight_net is None:
            return False
        if isinstance(self.highlight_net, int):
            return net_index == self.highlight_net
        return bool(net) and net == self.highlight_net

    def _arc_points(self, arc, scale: float, offset: QPointF) -> list[QPointF]:
        start = math.radians(arc.start_angle)
        end = math.radians(arc.end_angle)
        if end < start:
            end += 2 * math.pi
        count = max(8, min(48, int((end - start) * 8)))
        result = []
        for step in range(count + 1):
            angle = start + (end - start) * step / count
            x = arc.cx + arc.radius * math.cos(angle)
            y = arc.cy + arc.radius * math.sin(angle)
            result.append(QPointF(x * scale + offset.x(), y * scale + offset.y()))
        return result

    # ---------- cached geometry ----------

    def _build_render_cache(self) -> None:
        board = self.board
        if board is None:
            return
        x0, y0, x1, y1 = board.bounds()
        width = max(x1 - x0, 1.0)
        height = max(y1 - y0, 1.0)
        scale = max(self.min_scale, min(4.0, min(CACHE_WIDTH / width, CACHE_HEIGHT / height)))
        padding = CACHE_PADDING
        pix_width = max(64, int(width * scale + padding * 2))
        pix_height = max(64, int(height * scale + padding * 2))
        pixmap = QPixmap(pix_width, pix_height)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)
        old_scale, old_offset = self.scale, self.offset
        self.scale = scale
        self.offset = QPointF(padding - x0 * scale, padding - y0 * scale)
        self._paint_board_fill(painter)
        self._paint_geometry(painter, cache=True)
        painter.end()
        self.scale, self.offset = old_scale, old_offset

        self._render_pixmap = pixmap
        self._render_world = (x0 - padding / scale, y0 - padding / scale,
                              x1 + padding / scale, y1 + padding / scale)
        self._render_scale = scale

    def _paint_board_fill(self, painter: QPainter) -> None:
        """Scanline fill of the board outline, adapted from OpenBoardView."""
        board = self.board
        if board is None or not board.outline_segments:
            return
        x0, y0, x1, y1 = board.bounds()
        world_step = max(0.4, 3.0 / max(self.scale, 0.01))
        painter.setPen(QPen(QColor(BOARD_FILL), 4.0))
        y = y0
        while y <= y1:
            hits: list[float] = []
            for sx1, sy1, sx2, sy2 in board.outline_segments:
                if (sy1 <= y < sy2) or (sy2 <= y < sy1):
                    hits.append(sx1 + (y - sy1) * (sx2 - sx1) / (sy2 - sy1))
            hits.sort()
            unique: list[float] = []
            for hit in hits:
                if not unique or hit - unique[-1] > 0.4:
                    unique.append(hit)
            for index in range(0, len(unique) - 1, 2):
                painter.drawLine(self.to_screen(QPointF(unique[index], y)),
                                 self.to_screen(QPointF(unique[index + 1], y)))
            y += world_step

    def _paint_geometry(self, painter: QPainter, cache: bool = False) -> None:
        board = self.board
        if board is None:
            return
        to_screen = self.to_screen

        for polygon in board.polygons:
            if not polygon.points or not self._visible(polygon.layer):
                continue
            color = QColor(self._layer_color(polygon.layer))
            color.setAlpha(28)
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawPolygon(QPolygonF([to_screen(QPointF(x, y)) for x, y in polygon.points]))

        if board.outline_segments:
            painter.setPen(QPen(QColor(EDGE), 1.4))
            for x1, y1, x2, y2 in board.outline_segments:
                painter.drawLine(to_screen(QPointF(x1, y1)), to_screen(QPointF(x2, y2)))

        for segment in board.lines:
            if not self._visible(segment.layer):
                continue
            width = max(1.0, min(8.0, (segment.width / 10000.0) * self.scale))
            painter.setPen(QPen(QColor(self._layer_color(segment.layer)), width,
                                Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(to_screen(QPointF(segment.x1, segment.y1)),
                             to_screen(QPointF(segment.x2, segment.y2)))

        for arc in board.arcs:
            if not self._visible(arc.layer):
                continue
            width = max(1.0, min(8.0, (arc.width / 10000.0) * self.scale))
            painter.setPen(QPen(QColor(self._layer_color(arc.layer)), width))
            painter.drawPolyline(QPolygonF(self._arc_points(arc, self.scale, self.offset)))

        for via in board.vias:
            if not self._visible(via.layer):
                continue
            point = to_screen(QPointF(via.x, via.y))
            diameter = max(2.5, min(16.0, via.diameter * self.scale))
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(self._layer_color(via.layer))))
            painter.drawEllipse(point, diameter / 2, diameter / 2)

        for pad in board.pads:
            if not self._visible(pad.layer):
                continue
            point = to_screen(QPointF(pad.x, pad.y))
            if cache:
                device = painter.device()
                rect = QRectF(0, 0, device.width(), device.height())
            else:
                rect = QRectF(self.rect().adjusted(-20, -20, 20, 20))
            if not rect.contains(point):
                continue
            radius = max(1.4, min(10.0, self._pad_radius(pad) * self.scale))
            side = radius * 1.15
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(self._pad_color(pad))))
            painter.drawRect(QRectF(point.x() - side, point.y() - side,
                                    side * 2, side * 2))

    # ---------- painting ----------

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.fillRect(self.rect(), QColor(CANVAS_BG))
        if self.board is None:
            painter.setPen(QColor("#94a3b8"))
            painter.setFont(QFont("Segoe UI", 14))
            painter.drawText(self.rect(), Qt.AlignCenter, "Abra um arquivo .pcb para começar")
            return

        if self.show_grid:
            self._draw_grid(painter)

        if self._render_pixmap is not None and self._render_world is not None:
            rx0, ry0, rx1, ry1 = self._render_world
            top_left = self.to_screen(QPointF(rx0, ry0))
            target = QRectF(top_left.x(), top_left.y(),
                            (rx1 - rx0) * self.scale, (ry1 - ry0) * self.scale)
            painter.drawPixmap(target, self._render_pixmap,
                               QRectF(self._render_pixmap.rect()))

        self._paint_overlays(painter)

    def _paint_overlays(self, painter: QPainter) -> None:
        board = self.board
        if board is None:
            return
        if (not self.selected and not self.search_hits and self.hover_index is None
                and self.highlight_net is None and not self.show_labels
                and not self.annotations and len(self.measure_points) < 2):
            return
        for pad in board.pads:
            if pad.index not in self.selected and pad.index not in self.search_hits \
                    and pad.index != self.hover_index:
                continue
            if not self._visible(pad.layer):
                continue
            point = self.to_screen(QPointF(pad.x, pad.y))
            radius = max(3.0, min(16.0, self._pad_radius(pad) * self.scale + 2.0))
            color = NET_HIGHLIGHT if pad.index in self.selected or pad.index in self.search_hits else "#ffffff"
            painter.setPen(QPen(QColor(color), 1.8))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(point, radius, radius)

        if self.highlight_net is not None:
            selected_segments = [
                segment for segment in board.lines
                if self._visible(segment.layer)
                and self._highlighted(segment.net, segment.net_index)
            ][:4000]

            # Halo first, bright core second: the net must be impossible to miss.
            painter.setOpacity(0.42)
            painter.setPen(QPen(QColor(NET_HALO), 7.0, Qt.SolidLine, Qt.RoundCap))
            for segment in selected_segments:
                painter.drawLine(self.to_screen(QPointF(segment.x1, segment.y1)),
                                 self.to_screen(QPointF(segment.x2, segment.y2)))
            painter.setOpacity(1.0)
            painter.setPen(QPen(QColor(NET_HIGHLIGHT), 3.2, Qt.SolidLine, Qt.RoundCap))
            for segment in selected_segments:
                painter.drawLine(self.to_screen(QPointF(segment.x1, segment.y1)),
                                 self.to_screen(QPointF(segment.x2, segment.y2)))

            members = [pad for pad in board.pads
                       if self._visible(pad.layer) and self._highlighted(pad.net, pad.net_index)]
            for pad in members[:1500]:
                point = self.to_screen(QPointF(pad.x, pad.y))
                radius = max(2.5, min(11.0, self._pad_radius(pad) * self.scale + 1.5))
                painter.setPen(Qt.NoPen)
                painter.setBrush(QBrush(QColor(NET_HIGHLIGHT)))
                painter.drawRect(QRectF(point.x() - radius, point.y() - radius,
                                        radius * 2, radius * 2))
                painter.setPen(QPen(QColor("#ffffff"), 1.2))
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(QRectF(point.x() - radius, point.y() - radius,
                                        radius * 2, radius * 2))

            for via in board.vias:
                if self._visible(via.layer) and self._highlighted(via.net, via.net_index):
                    point = self.to_screen(QPointF(via.x, via.y))
                    painter.setPen(QPen(QColor("#ffffff"), 1.2))
                    painter.setBrush(QBrush(QColor(NET_HIGHLIGHT)))
                    painter.drawEllipse(point, 4.2, 4.2)

            origin = board.pad_by_index(next(iter(self.selected))) if self.selected else None
            if 1 < len(members) <= 500 and origin is not None:
                painter.setPen(QPen(QColor(RATSNEST), 1.8, Qt.DashLine))
                painter.setOpacity(0.9)
                for pad in members[:300]:
                    if pad.index == origin.index:
                        continue
                    painter.drawLine(self.to_screen(QPointF(origin.x, origin.y)),
                                     self.to_screen(QPointF(pad.x, pad.y)))
                painter.setOpacity(1.0)

            if origin is not None:
                label = origin.net or f"NET {origin.net_index}"
                painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
                rect = painter.fontMetrics().boundingRect(label).adjusted(-7, -4, 7, 4)
                point = self.to_screen(QPointF(origin.x, origin.y))
                rect.translate(int(point.x() + 12), int(point.y() - rect.height() - 12))
                painter.setPen(Qt.NoPen)
                painter.setBrush(QBrush(QColor("#0b1722")))
                painter.drawRect(rect)
                painter.setPen(QColor(RATSNEST))
                painter.drawText(rect, Qt.AlignCenter, label)

        if self.show_labels:
            painter.setFont(QFont("Segoe UI", 8))
            painter.setPen(QColor(SILK))
            for component in board.components:
                if not self._visible(component.layer):
                    continue
                point = self.to_screen(QPointF(component.x, component.y))
                if QRectF(self.rect().adjusted(-40, -40, 40, 40)).contains(point):
                    painter.drawText(point + QPointF(5, -5), component.ref)

        if self.annotations:
            painter.setPen(QPen(QColor(ANNOTATION), 1.6))
            for stroke in self.annotations:
                if len(stroke) > 1:
                    painter.drawPolyline(QPolygonF([self.to_screen(p) for p in stroke]))

        if len(self.measure_points) == 2:
            a = self.to_screen(self.measure_points[0])
            b = self.to_screen(self.measure_points[1])
            painter.setPen(QPen(QColor(NET_HIGHLIGHT), 1.5, Qt.DashLine))
            painter.drawLine(a, b)
            painter.setBrush(QBrush(QColor(NET_HIGHLIGHT)))
            for point in (a, b):
                painter.drawEllipse(point, 3, 3)

    def _draw_grid(self, painter: QPainter) -> None:
        step = 40.0
        while step * self.scale < 16.0:
            step *= 2.0
        while step * self.scale > 160.0:
            step /= 2.0
        spacing = step * self.scale
        painter.setPen(QPen(QColor(GRID), 1.0))
        x = self.offset.x() % spacing
        while x < self.width():
            painter.drawLine(int(x), 0, int(x), self.height())
            x += spacing
        y = self.offset.y() % spacing
        while y < self.height():
            painter.drawLine(0, int(y), self.width(), int(y))
            y += spacing
