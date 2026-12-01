from __future__ import annotations

import logging

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent, QPainter, QPixmap

from src.config import (
    POMODORO_TIMER_FONT_SIZE,
    STUDY_DURATION_SECONDS,
    POMODORO_BG_X,
    POMODORO_BG_Y,
    POMODORO_BG_WIDTH,
    POMODORO_BG_HEIGHT,
    POMODORO_BAR_X,
    POMODORO_BAR_Y,
    POMODORO_BAR_WIDTH,
    POMODORO_BAR_HEIGHT,
    RESTART_BUTTON_X,
    RESTART_BUTTON_Y,
    START_BUTTON_X,
    START_BUTTON_Y,
    POMODORO_TIMER_X,
    POMODORO_TIMER_Y,
    POMODORO_TIMER_COLOR,
    START_BUTTON_RECT,
    RESTART_BUTTON_RECT,
    STUDY_BUTTON_RECT,
    BREAK_BUTTON_RECT

)
from src.app_paths import UI_DIR
from src.assets.loader import AssetLoader
from src.core.models import PomodoroMode
from src.ui.fonts import pixel_font
from src.ui.screens.base import ScreenWidget


logger = logging.getLogger(__name__)


class PomodoroScreen(ScreenWidget):
    """Painted Pomodoro screen with manual Start, Pause, and Reset controls."""

    start_requested = Signal()
    pause_requested = Signal()
    reset_requested = Signal()

    study_requested = Signal()
    break_requested = Signal()

    def __init__(
                self,
                background: QPixmap,
            ) -> None:
        super().__init__()
        self._background = background
        loader = AssetLoader()

        self._study_bar = loader.pixmap(
            UI_DIR / "pomodoro_study_bar.png"
        )

        self._break_bar = loader.pixmap(
            UI_DIR / "pomodoro_break_bar.png"
        )

        self._start_button = loader.pixmap(
            UI_DIR / "start_button.png"
        )

        self._pause_button = loader.pixmap(
            UI_DIR / "pause_button.png"
        )

        self._restart_button = loader.pixmap(
            UI_DIR / "restart_button.png"
)
        self._mode = PomodoroMode.STUDY
        self._remaining_seconds = STUDY_DURATION_SECONDS
        self._running = False
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def on_opened(self) -> None:
        self.setFocus()
        self.update()

    def on_closed(self) -> None:
        self.update()

    def set_timer(self, remaining_seconds: int, mode: PomodoroMode) -> None:
        self._remaining_seconds = remaining_seconds
        self._mode = mode
        self.update()

    def set_running(self, running: bool) -> None:
        self._running = running
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        background = self._current_background()
        painter.scale(self.width() / background.width(), self.height() / background.height())
        painter.drawPixmap(
            POMODORO_BG_X,
            POMODORO_BG_Y,
            POMODORO_BG_WIDTH,
            POMODORO_BG_HEIGHT,
            background,
        )
        bar = (
            self._study_bar
            if self._mode == PomodoroMode.STUDY
            else self._break_bar
        )

        painter.drawPixmap(
            POMODORO_BAR_X,
            POMODORO_BAR_Y,
            POMODORO_BAR_WIDTH,
            POMODORO_BAR_HEIGHT,
            bar
        )
        self._draw_timer(painter)

        button = (
            self._pause_button
            if self._running
            else self._start_button
        )

        painter.drawPixmap(
            START_BUTTON_X,
            START_BUTTON_Y,
            88,
            14,
            button,
        )

        painter.drawPixmap(
            RESTART_BUTTON_X,
            RESTART_BUTTON_Y,
            88,
            14,
            self._restart_button,
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        background = self._current_background()
        position = event.position().toPoint()
        native_x = round(position.x() * 225 / max(1, self.width()))
        native_y = round(position.y() * 221 / max(1, self.height()))
        native_position = QPoint(native_x, native_y)

        print(native_x, native_y)

        if BREAK_BUTTON_RECT.contains(native_position):
            print("BREAK CLICKED")
            self.break_requested.emit()
            return
        if STUDY_BUTTON_RECT.contains(native_position):
            self.study_requested.emit()
            return

        elif BREAK_BUTTON_RECT.contains(native_position):
            self.break_requested.emit()
            return
        elif START_BUTTON_RECT.contains(native_position):
            if self._running:
                self._pause()
            else:
                self._start()

        elif RESTART_BUTTON_RECT.contains(native_position):
            self._reset()
        else:
            super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_S:
            self._start()
        elif event.key() == Qt.Key.Key_P:
            self._pause()
        elif event.key() == Qt.Key.Key_R:
            self._reset()
        else:
            super().keyPressEvent(event)

    def _current_background(self) -> QPixmap:
        return self._background

    def _draw_timer(self, painter: QPainter) -> None:
        minutes = self._remaining_seconds // 60
        seconds = self._remaining_seconds % 60
        text = f"{minutes:02d}:{seconds:02d}"
        painter.setPen(QColor(POMODORO_TIMER_COLOR))
        painter.setFont(pixel_font(POMODORO_TIMER_FONT_SIZE, bold=True))
        metrics = painter.fontMetrics()
        text_width = metrics.horizontalAdvance(text)

        x = POMODORO_TIMER_X - text_width // 2

        painter.drawText(
            x,
            POMODORO_TIMER_Y,
            text,
        )


    def _start(self) -> None:
        self.start_requested.emit()

    def _pause(self) -> None:
        self.pause_requested.emit()

    def _reset(self) -> None:
        self.reset_requested.emit()

    