from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPainter, QPixmap , QMouseEvent , QColor , QKeyEvent

from src.app_paths import UI_DIR
from src.assets.loader import AssetLoader
from src.ui.screens.base import ScreenWidget
from PySide6.QtGui import QPainter

from src.ui.fonts import pixel_font
from src.config import (
    ADD_BG_X,
    ADD_BG_Y,
    ADD_BG_WIDTH,
    ADD_BG_HEIGHT,
    ADD_BACK_BUTTON_RECT,
    ADD_CIRCLE_X,
    ADD_CIRCLE_Y,
    ADD_CIRCLE_SIZE,
    TASK_TEXT_X,
    TASK_LIST_RECT,
    TASK_TEXT_Y_OFFSET,
    TASK_FONT_SIZE,
    EDIT_DELETE_BUTTON_RECT
)
class EditTaskScreen(ScreenWidget):

    close_requested = Signal()
    task_edited = Signal(int, str)
    task_deleted = Signal(int)

    def __init__(self):
        super().__init__()

        loader = AssetLoader()

        self._background = loader.pixmap(
            UI_DIR / "edit_task_background.png"
        )
        self._heart = loader.pixmap(
            UI_DIR / "heart.png"
        )

        self._back_button = loader.pixmap(
            UI_DIR / "back_button.png"
        )
        self._delete_button = loader.pixmap(
            UI_DIR / "delete_button.png"
        )
        self._circle = loader.pixmap(
            UI_DIR / "circle.png"
        )
        
        self._draft_text = ""
        self._editing_index = -1
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def on_opened(self):
        self.setFocus()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing,
            False,
        )

        painter.scale(
            self.width() / self._background.width(),
            self.height() / self._background.height(),
        )

        painter.drawPixmap(
            ADD_BG_X,
            ADD_BG_Y,
            ADD_BG_WIDTH,
            ADD_BG_HEIGHT,
            self._background,
        )
        painter.drawPixmap(
           27 ,
            30,
            24,
            24,
            self._heart,
        )

        painter.drawPixmap(
            173,
            30,
            24,
            24,
            self._heart,
        )
        painter.drawPixmap(
            ADD_CIRCLE_X,
            ADD_CIRCLE_Y,
            ADD_CIRCLE_SIZE,
            ADD_CIRCLE_SIZE,
            self._circle,
        )

        painter.setPen(QColor("#87A7D9"))
        painter.setFont(pixel_font(TASK_FONT_SIZE))

        painter.drawText(
            TASK_TEXT_X,
            TASK_LIST_RECT.y() + TASK_TEXT_Y_OFFSET,
            self._draft_text + "_",
        )
        painter.drawPixmap(
            EDIT_DELETE_BUTTON_RECT,
            self._delete_button,
        )
        painter.drawPixmap(
            ADD_BACK_BUTTON_RECT,
            self._back_button,
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:

        scale_x = self.width() / self._background.width()
        scale_y = self.height() / self._background.height()

        x = event.position().x() / scale_x
        y = event.position().y() / scale_y

        if EDIT_DELETE_BUTTON_RECT.contains(int(x), int(y)):
            self.task_deleted.emit(self._editing_index)
            return

        if ADD_BACK_BUTTON_RECT.contains(int(x), int(y)):
            self.close_requested.emit()
            return

        super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:

        key = event.key()

        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):

            text = self._draft_text.strip()

            if text:

                self.task_edited.emit(
                    self._editing_index,
                    text,
                )

            return

        elif key == Qt.Key.Key_Backspace:
            self._draft_text = self._draft_text[:-1]

        else:
            text = event.text()

            if (
                text
                and text.isprintable()
                and len(self._draft_text) < 32
            ):
                self._draft_text += text

        self.update()
                    