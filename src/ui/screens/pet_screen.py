from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap

from src.config import SCREEN_RECT
from src.core.models import PetState
from src.ui.screens.base import ScreenWidget


class PetScreen(ScreenWidget):
    """Renders the current cat sprite centered in the Tamagotchi screen."""

    def __init__(self) -> None:
        super().__init__()
        self._state = PetState.IDLE
        self._cat_sprites: dict[PetState, QPixmap] = {}
        self._happy_frames: list[QPixmap] = []
        self._happy_frame_index = 0

    def set_assets(
        self,
        cat_sprites: dict[PetState, QPixmap],
        happy_frames: list[QPixmap],
    ) -> None:
        self._cat_sprites = cat_sprites
        self._happy_frames = happy_frames
        self.update()

    def set_state(self, state: PetState) -> None:
        self._state = state
        self.update()

    def set_happy_frame(self, index: int) -> None:
        self._happy_frame_index = index
        self.update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        pixmap = self._current_pixmap()
        if pixmap.isNull():
            return

        painter = QPainter(self)
        painter.scale(self.width() / SCREEN_RECT.width(), self.height() / SCREEN_RECT.height())
        x = (SCREEN_RECT.width() - pixmap.width()) // 2
        y = (SCREEN_RECT.height() - pixmap.height()) // 2
        painter.drawPixmap(x, y, pixmap)

    def _current_pixmap(self) -> QPixmap:
        if self._state == PetState.HAPPY and self._happy_frames:
            return self._happy_frames[self._happy_frame_index % len(self._happy_frames)]
        return self._cat_sprites.get(self._state, QPixmap())
