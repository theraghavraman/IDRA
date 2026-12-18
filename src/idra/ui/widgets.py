from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QBoxLayout,
    QDoubleSpinBox,
    QFrame,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

STATE_COLORS = {
    "COMPLETED": ("#10B981", "#07261E"),
    "RECORDING": ("#F87171", "#2D1215"),
    "STARTING": ("#FBBF24", "#2B1F0A"),
    "PAUSED": ("#FBBF24", "#2B1F0A"),
    "STOPPING": ("#60A5FA", "#0D213B"),
    "FAILED": ("#FB7185", "#2D0F18"),
    "INTERRUPTED": ("#F59E0B", "#2B1A08"),
    "IDLE": ("#94A3B8", "#131C2B"),
}


def title(text: str, subtitle: str | None = None) -> QLabel:
    label = QLabel(text)
    label.setObjectName("pageTitle")
    if subtitle:
        label.setToolTip(subtitle)
    return label


def page_header(heading: str, subtitle_text: str) -> QWidget:
    container = QWidget()
    container.setObjectName("pageHeader")
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 6)
    layout.setSpacing(3)
    h = title(heading)
    sub = QLabel(subtitle_text)
    sub.setObjectName("pageSubtitle")
    sub.setWordWrap(True)
    layout.addWidget(h)
    layout.addWidget(sub)
    return container


def section_title(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("sectionTitle")
    return label


def card(object_name: str = "sectionCard") -> QFrame:
    frame = QFrame()
    frame.setObjectName(object_name)
    return frame


def button(text: str, callback, danger: bool = False, primary: bool = False) -> QPushButton:
    b = QPushButton(text)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if danger:
        b.setObjectName("danger")
    elif primary:
        b.setObjectName("primary")
    b.clicked.connect(callback)
    return b


def spin(value, minimum, maximum, floating: bool = False):
    w = QDoubleSpinBox() if floating else QSpinBox()
    w.setRange(minimum, maximum)
    w.setValue(value)
    w.setMinimumWidth(96)
    return w


def mono_editor(text: str = "", *, read_only: bool = False, min_height: int | None = None, max_height: int | None = None) -> QPlainTextEdit:
    ed = QPlainTextEdit(text)
    ed.setObjectName("monoEditor")
    ed.setReadOnly(read_only)
    if min_height is not None:
        ed.setMinimumHeight(min_height)
    if max_height is not None:
        ed.setMaximumHeight(max_height)
    return ed


def table(headers: list[str]) -> QTableWidget:
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setShowGrid(False)
    vertical, horizontal = t.verticalHeader(), t.horizontalHeader()
    if vertical is not None:
        vertical.hide()
        vertical.setDefaultSectionSize(38)
    if horizontal is not None:
        horizontal.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        horizontal.setHighlightSections(False)
    t.setAlternatingRowColors(True)
    return t


NUMERIC_KEYS = {"frame_count", "event_count", "duration", "time"}


def local_timestamp(value) -> str:
    """Show stored UTC ISO timestamps as readable local time; anything else is left as is."""
    if not isinstance(value, str) or "T" not in value:
        return str(value)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    if parsed.tzinfo is None:
        return value
    return parsed.astimezone().strftime("%Y-%m-%d  %H:%M:%S")


def fill_table(t: QTableWidget, rows: list[dict], keys: list[str], *, ids: list | None = None):
    t.setRowCount(len(rows))
    bold_font = QFont()
    bold_font.setBold(True)
    for row_no, row in enumerate(rows):
        for col, key in enumerate(keys):
            raw_val = row.get(key, "")
            text = local_timestamp(raw_val) if key == "created_at" else str(raw_val)
            item = QTableWidgetItem(text)
            if key == "created_at" and text != str(raw_val):
                item.setToolTip(str(raw_val))
            if col == 0 and ids:
                item.setData(Qt.ItemDataRole.UserRole, ids[row_no])
            if key == "state" and text in STATE_COLORS:
                fg, bg = STATE_COLORS[text]
                item.setForeground(QColor(fg))
                item.setBackground(QColor(bg))
                item.setFont(bold_font)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            elif key in NUMERIC_KEYS:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            t.setItem(row_no, col, item)


def pretty(value) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, default=str)


def format_time(ns: int) -> str:
    seconds = max(0, int(ns // 1_000_000_000))
    return f"{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}"


def image_pixmap(image, width: int = 640, height: int = 360) -> QPixmap:
    import cv2

    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    q = QImage(
        rgb.data, rgb.shape[1], rgb.shape[0], rgb.strides[0], QImage.Format.Format_RGB888
    ).copy()
    return QPixmap.fromImage(q).scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


def responsive_row(spacing: int = 14) -> QBoxLayout:
    """A side-by-side row that PageScroll stacks vertically when the window is too narrow."""
    row = QBoxLayout(QBoxLayout.Direction.LeftToRight)
    row.setObjectName("responsiveRow")
    row.setSpacing(spacing)
    return row


def adapt_rows(page: QWidget, available: int) -> None:
    for row in page.findChildren(QBoxLayout, "responsiveRow"):
        items = [item for i in range(row.count())
                 if (item := row.itemAt(i)) is not None and not item.isEmpty()]
        needed = sum(i.minimumSize().width() for i in items) + row.spacing() * max(0, len(items) - 1)
        wanted = (QBoxLayout.Direction.TopToBottom if needed > available
                  else QBoxLayout.Direction.LeftToRight)
        if row.direction() != wanted:
            row.setDirection(wanted)


class PageScroll(QScrollArea):
    """Scrollable page host that keeps wide layouts inside the window instead of clipping them."""
    def __init__(self, page: QWidget):
        super().__init__()
        self.setWidgetResizable(True)
        self.setWidget(page)
    def resizeEvent(self, event):
        page, viewport = self.widget(), self.viewport()
        if page is not None and viewport is not None:
            layout = page.layout()
            margins = layout.contentsMargins() if layout is not None else None
            inset = (margins.left() + margins.right()) if margins else 0
            adapt_rows(page, viewport.width() - inset)
        super().resizeEvent(event)


def _draw_icon(path: Path, size: int, points: list[tuple[float, float]], color: str, width: float):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), width * size / 16)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    scaled = [QPointF(x * size / 16, y * size / 16) for x, y in points]
    for a, b in zip(scaled, scaled[1:]):
        painter.drawLine(a, b)
    painter.end()
    pixmap.save(str(path), "PNG")


THEME_ICONS: dict[str, tuple[list[tuple[float, float]], str, float]] = {
    "check": ([(3.5, 8.5), (6.5, 11.5), (12.5, 4.5)], "#FFFFFF", 2.0),
    "chevron-down": ([(4, 6), (8, 10), (12, 6)], "#94A3B8", 1.8),
    "chevron-up": ([(4, 10), (8, 6), (12, 10)], "#94A3B8", 1.8),
}


def theme_icons(directory: Path) -> dict[str, str]:
    """Draw the small indicator images the stylesheet needs (no image plugins or bundled files)."""
    directory.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, (points, color, width) in THEME_ICONS.items():
        _draw_icon(directory / f"{name}.png", 16, points, color, width)
        _draw_icon(directory / f"{name}@2x.png", 32, points, color, width)
        paths[name] = (directory / f"{name}.png").as_posix()
    return paths
