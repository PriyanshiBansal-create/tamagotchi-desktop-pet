from __future__ import annotations

from PySide6.QtCore import Property, QPoint, QRect, Qt, Signal
from PySide6.QtGui import QKeyEvent, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget
from src.ui.speech_bubble import SpeechBubble
from src.config import (
    DEFAULT_WINDOW_MARGIN,
    LEFT_BUTTON_HITBOX,
    MIDDLE_BUTTON_HITBOX,
    OPEN_SCREEN_SCALE,
    RIGHT_BUTTON_HITBOX,
    SCREEN_RECT,
    NORMAL_SCALE,
)
from src.ui.hitbox_button import HitboxButton
from src.ui.screen_stack import ScreenStack


class TamagotchiWindow(QWidget):
    """Transparent, frameless top-level window that renders the shell."""

    left_button_clicked = Signal()
    middle_button_clicked = Signal()
    right_button_clicked = Signal()
    close_screen_requested = Signal()
    quit_requested = Signal()
    moved_by_user = Signal(QPoint)

    def __init__(self, shell_pixmap: QPixmap, stack: ScreenStack) -> None:
        super().__init__()
        self._shell_pixmap = shell_pixmap
        self._stack = stack
        self._pet_scale = NORMAL_SCALE
        self._drag_offset: QPoint | None = None
        self._dragging_enabled = True

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)

        self._stack.setParent(self)
        self._stack.setGeometry(SCREEN_RECT)
        self._speech = SpeechBubble()

        self.left_hitbox = HitboxButton(LEFT_BUTTON_HITBOX)
        self.middle_hitbox = HitboxButton(MIDDLE_BUTTON_HITBOX)
        self.right_hitbox = HitboxButton(RIGHT_BUTTON_HITBOX)
        for button in (self.left_hitbox, self.middle_hitbox, self.right_hitbox):
            button.setParent(self)

        self.left_hitbox.activated.connect(self.left_button_clicked.emit)
        self.middle_hitbox.activated.connect(self.middle_button_clicked.emit)
        self.right_hitbox.activated.connect(self.right_button_clicked.emit)
        self._apply_scale()

        

    @Property(float)
    def pet_scale(self) -> float:
        return self._pet_scale

    @pet_scale.setter
    def pet_scale(self, scale: float) -> None:
        self._pet_scale = max(0.1, scale)
        self._apply_scale()

    def set_dragging_enabled(self, enabled: bool) -> None:
        self._dragging_enabled = enabled
        if not enabled:
            self._drag_offset = None

    def set_passive_pet_mode(self, passive: bool) -> None:
        if passive:
            self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.clearFocus()
        else:
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.activateWindow()
            self.setFocus()

    def default_position(self) -> QPoint:
        screen = QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else QRect(0, 0, 1280, 720)
        size = self.size()
        return QPoint(
            available.right() - size.width() - DEFAULT_WINDOW_MARGIN,
            available.bottom() - size.height() - DEFAULT_WINDOW_MARGIN,
        )

    def center_position_on_current_screen(self) -> QPoint:
        screen = QApplication.screenAt(self.frameGeometry().center()) or QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else QRect(0, 0, 1280, 720)
        target_width = round(self._shell_pixmap.width() * OPEN_SCREEN_SCALE)
        target_height = round(self._shell_pixmap.height() * OPEN_SCREEN_SCALE)
        return QPoint(
            available.center().x() - target_width // 2,
            available.center().y() - target_height // 2,
        )

    def clamp_position(self, position: QPoint, scale: float | None = None) -> QPoint:
        screen = QApplication.screenAt(position) or QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else QRect(0, 0, 1280, 720)
        target_scale = self._pet_scale if scale is None else scale
        target_width = round(self._shell_pixmap.width() * target_scale)
        target_height = round(self._shell_pixmap.height() * target_scale)
        x = min(max(position.x(), available.left()), available.right() - target_width + 1)
        y = min(max(position.y(), available.top()), available.bottom() - target_height + 1)
        return QPoint(x, y)

    def move_clamped(self, position: QPoint) -> None:
        self.move(self.clamp_position(position))

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.drawPixmap(self.rect(), self._shell_pixmap)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if self._dragging_enabled and event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.pos()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._dragging_enabled and self._drag_offset is not None:

            self.move_clamped(
                event.globalPosition().toPoint() - self._drag_offset
            )

            self._speech.move(
                self.pos().x() + (self.width() - self._speech.width()) // 2,
                self.pos().y() - self._speech.height() - 28,
            )
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = None
            self.move_clamped(self.pos())
            self.moved_by_user.emit(self.pos())
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.quit_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def _apply_scale(self) -> None:
        width = round(self._shell_pixmap.width() * self._pet_scale)
        height = round(self._shell_pixmap.height() * self._pet_scale)
        self.resize(width, height)
        self._stack.setGeometry(
            round(SCREEN_RECT.x() * self._pet_scale),
            round(SCREEN_RECT.y() * self._pet_scale),
            round(SCREEN_RECT.width() * self._pet_scale),
            round(SCREEN_RECT.height() * self._pet_scale),
        )
        for button in (self.left_hitbox, self.middle_hitbox, self.right_hitbox):
            button.apply_scale(self._pet_scale)
        self.update()

    def show_message(self, text: str) -> None:
        print("WINDOW SHOW MESSAGE:", text)
        self._speech.show_message(
            self.pos(),
            self.width(),
            text,
        )

    def hide_message(self) -> None:
        self._speech.hide()

    
