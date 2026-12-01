from __future__ import annotations

from PySide6.QtCore import QRect, Signal
from PySide6.QtWidgets import QPushButton


class HitboxButton(QPushButton):
    """Invisible button aligned over artwork drawn into the shell image."""

    activated = Signal()

    def __init__(self, base_rect: QRect) -> None:
        super().__init__()
        self.base_rect = QRect(base_rect)
        self.setFlat(True)
        self.setCursor(QtCursor.pointing_hand())
        self.setStyleSheet("background: transparent; border: none;")
        self.clicked.connect(self.activated.emit)

    def apply_scale(self, scale: float) -> None:
        self.setGeometry(
            round(self.base_rect.x() * scale),
            round(self.base_rect.y() * scale),
            round(self.base_rect.width() * scale),
            round(self.base_rect.height() * scale),
        )


class QtCursor:
    @staticmethod
    def pointing_hand():
        from PySide6.QtCore import Qt

        return Qt.CursorShape.PointingHandCursor
