from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap

from src.config import STATS_FONT_SIZE
from src.ui.fonts import pixel_font
from src.ui.screens.base import ScreenWidget


class StatsScreen(ScreenWidget):
    """Placeholder screen for future statistics."""

    def __init__(self, background: QPixmap) -> None:
        super().__init__()
        self._background = background

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.scale(self.width() / self._background.width(), self.height() / self._background.height())
        painter.drawPixmap(
            15.9,
            17,
            191,
            180,
            self._background,
        )
        painter.setPen(Qt.GlobalColor.black)
        painter.setFont(pixel_font(STATS_FONT_SIZE, bold=True))
        painter.drawText(self._background.rect(), Qt.AlignmentFlag.AlignCenter, "COMING SOON")
