from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, QTimer, QRect
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath , QFontMetrics , QPainterPath , QPen
from PySide6.QtWidgets import QWidget


class SpeechBubble(QWidget):

    def __init__(self) -> None:
        super().__init__(None)

        self._text = ""

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.hide()

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(
        self,
        parent_pos: QPoint,
        parent_width: int,
        text: str,
    ) -> None:

        self._text = text

        font = QFont("Pixel Operator")
        font.setPixelSize(16)

        fm = QFontMetrics(font)

        width = fm.horizontalAdvance(text) + 30
        height = fm.height() + 24

        self.resize(width, height)

        self.move(
            parent_pos.x() + (parent_width - width) // 2,
            parent_pos.y() - height + 25,
        )

        print("Bubble text:", text)
        print("Bubble position:",
            parent_pos.x() + (parent_width - width)//2,
            parent_pos.y() - height - 28)

        self.show()

        self.raise_()

        self._timer.start(4000)

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        radius = 17
        arrow_width = 18
        arrow_height = 10

        w = self.width()
        h = self.height() - arrow_height

        cx = w // 2

        bubble = QPainterPath()

        # Start top-left after corner
        bubble.moveTo(radius, 0)

        # Top
        bubble.lineTo(w - radius, 0)
        bubble.quadTo(w, 0, w, radius)

        # Right
        bubble.lineTo(w, h - radius)
        bubble.quadTo(w, h, w - radius, h)

        # Bottom right to arrow
        bubble.lineTo(cx + arrow_width // 2, h)

        # Arrow
        bubble.lineTo(cx, h + arrow_height)
        bubble.lineTo(cx - arrow_width // 2, h)

        # Bottom left
        bubble.lineTo(radius, h)
        bubble.quadTo(0, h, 0, h - radius)

        # Left
        bubble.lineTo(0, radius)
        bubble.quadTo(0, 0, radius, 0)

        bubble.closeSubpath()

        # Fill
        painter.fillPath(bubble, QColor("#FFFFFF"))

        # Border
        pen = QPen(QColor("#A9BEE6"))
        pen.setWidth(2)
        painter.setPen(pen)

        painter.drawPath(bubble)

        # Font
        font = QFont("Pixel Operator")
        font.setPixelSize(17)
        painter.setFont(font)

        painter.setPen(QColor("#6D8FC7"))

        text_rect = QRect(
            0,
            0,
            w,
            h,
        )

        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignCenter,
            self._text,
        )