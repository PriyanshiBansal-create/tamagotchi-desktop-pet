from __future__ import annotations

from PySide6.QtCore import Qt, Signal , QTimer

from PySide6.QtGui import QColor, QKeyEvent, QPainter, QPixmap , QMouseEvent



from src.app_paths import UI_DIR
from src.assets.loader import AssetLoader
from src.core.models import Task
from src.core.repositories import TaskRepository
from src.ui.fonts import pixel_font
from src.ui.screens.base import ScreenWidget
from src.config import (
    TASK_CHECKBOX_X,
    TASK_CHECKBOX_SIZE,
    TASK_FONT_SIZE,
    TASK_LIST_RECT,
    TASK_ROW_HEIGHT,
    TASK_TEXT_X,
    TASK_TEXT_Y_OFFSET,
    TASK_ADD_BUTTON_RECT,
    TASK_BG_X,
    TASK_BG_Y,
    TASK_BG_WIDTH,
    TASK_BG_HEIGHT
)


class TaskScreen(ScreenWidget):
    """Pixel-painted task list with keyboard-only editing."""

    close_requested = Signal()
    task_completed = Signal()
    open_add_requested = Signal()
    edit_requested = Signal(int)

    def __init__(self, background: QPixmap, repository: TaskRepository) -> None:
        super().__init__()
        self._background = background
        loader = AssetLoader()

        self._circle = loader.pixmap(UI_DIR / "circle.png")
        self._circle_complete = loader.pixmap(UI_DIR / "circle_complete.png")
        self._add_button = loader.pixmap(UI_DIR / "add_task_button.png")
        self._heart = loader.pixmap(UI_DIR / "heart.png")
        self._repository = repository
        self._tasks = self._repository.load_tasks()
        self._selected_index = 0
        self._scroll_index = 0
        self._mode = "normal"
        self._draft_text = ""
        self._completion_timers = {}
        self._task_opacity = {}
        self._fade_timers = {}
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._clamp_selection()

    def on_opened(self) -> None:
        self.setFocus()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.scale(self.width() / self._background.width(), self.height() / self._background.height())
        painter.drawPixmap(
            TASK_BG_X,
            TASK_BG_Y,
            TASK_BG_WIDTH,
            TASK_BG_HEIGHT,
            self._background,
        )
        self._draw_tasks(painter)
        #if self._mode in {"add", "edit"}:
            #self._draw_text_popup(painter)
        #elif self._mode == "confirm_delete":
            #self._draw_confirm_popup(painter)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        x = event.position().x()
        y = event.position().y()

        self._handle_mouse_click(x, y)

        super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self._mode in {"add", "edit"}:
            self._handle_text_entry(event)
            return
        if self._mode == "confirm_delete":
            self._handle_delete_confirmation(event)
            return

        key = event.key()
        if key == Qt.Key.Key_Up:
            self._move_selection(-1)
        elif key == Qt.Key.Key_Down:
            self._move_selection(1)
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._begin_edit()
        elif key == Qt.Key.Key_Delete:
            self._begin_delete_confirmation()
        elif event.text() == "+":
            self._begin_add()
        else:
            super().keyPressEvent(event)

    def _draw_tasks(self, painter: QPainter) -> None:

        painter.setFont(pixel_font(TASK_FONT_SIZE))
        painter.setPen(QColor("#87A7D9"))

        visible_rows = 3

        visible_tasks = self._tasks[
            self._scroll_index:
            self._scroll_index + visible_rows
        ]

        # Draw hearts beside the title
        painter.drawPixmap(
            27,      # x
            30,       # y
            24,      # width
            24,      # height
            self._heart,
        )

        painter.drawPixmap(
            173,     # x
            30,       # y
            24,      # width
            24,      # height
            self._heart,
        )

        for row, task in enumerate(visible_tasks):

            y = (
                TASK_LIST_RECT.y()
                + row * TASK_ROW_HEIGHT
            )

            selected = (
                self._scroll_index + row
            ) == self._selected_index

            opacity = self._task_opacity.get(
                task.text,
                1.0,
            )

            painter.setOpacity(opacity)

            self._draw_checkbox(
                painter,
                TASK_CHECKBOX_X,
                y + 2,
                task.completed,
                selected,
            )

            if selected:
                painter.setFont(pixel_font(TASK_FONT_SIZE + 1))
            else:
                painter.setFont(pixel_font(TASK_FONT_SIZE))

            painter.drawText(
                TASK_TEXT_X,
                y + TASK_TEXT_Y_OFFSET,
                self._fit_text(
                    painter,
                    task.text,
                    140,
                ),
            )

            painter.setOpacity(1.0)

        painter.drawPixmap(
            TASK_ADD_BUTTON_RECT,
            self._add_button,
        )

    def _draw_checkbox(
    self,
    painter: QPainter,
    x: int,
    y: int,
    checked: bool,
    selected: bool = False,
) -> None:

        pixmap = (
            self._circle_complete
            if checked
            else self._circle
        )

        if selected:
            size = TASK_CHECKBOX_SIZE + 4
            x -= 2
            y -= 2
        else:
            size = TASK_CHECKBOX_SIZE

        painter.drawPixmap(
            x,
            y,
            size,
            size,
            pixmap,
        )


    def _handle_text_entry(self, event: QKeyEvent) -> None:
        key = event.key()
        if key == Qt.Key.Key_Escape:
            self._mode = "normal"
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._commit_text_entry()
        elif key == Qt.Key.Key_Backspace:
            self._draft_text = self._draft_text[:-1]
        else:
            text = event.text()
            if text and text.isprintable() and len(self._draft_text) < 32:
                self._draft_text += text
        self.update()

    def _handle_delete_confirmation(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Y):
            self._delete_selected()
        elif event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_N):
            self._mode = "normal"
            self.update()

    def _begin_add(self) -> None:

        if len(self._tasks) >= 3:
            return

        self._mode = "add"
        self._draft_text = ""
        self.update()

    def _begin_edit(self) -> None:
        if not self._tasks:
            return
        self._mode = "edit"
        self._draft_text = self._tasks[self._selected_index].text
        self.update()

    def _begin_delete_confirmation(self) -> None:
        if not self._tasks:
            return
        self._mode = "confirm_delete"
        self.update()

    def _commit_text_entry(self) -> None:
        text = self._draft_text.strip()
        if text:
            if self._mode == "add":

                if len(self._tasks) < 3:
                    self._tasks.append(Task(text=text))
                    self._selected_index = len(self._tasks) - 1
            elif self._mode == "edit" and self._tasks:
                self._tasks[self._selected_index].text = text
            self._save()
        self._mode = "normal"
        self._draft_text = ""
        self._clamp_selection()
        self.update()

    def _move_selection(self, delta: int) -> None:
        if not self._tasks:
            return
        self._selected_index = max(0, min(len(self._tasks) - 1, self._selected_index + delta))
        self._sync_scroll()
        self.update()

    def _toggle_selected(self) -> None:

        if not self._tasks:
            return

        task = self._tasks[self._selected_index]

        task.completed = not task.completed

        if task.completed:

            self.task_completed.emit()

            self._task_opacity[task.text] = 1.0

            fade_timer = QTimer(self)

            fade_timer.timeout.connect(
                lambda text=task.text: self._fade_task(text)
            )

            fade_timer.start(100)
            fade_timer.stop()

            self._fade_timers[task.text] = fade_timer

            timer = QTimer(self)
            timer.setSingleShot(True)

            timer.timeout.connect(
                lambda text=task.text: self._delete_if_still_completed(text)
            )

            timer.start(10000)
            fade_start = QTimer(self)
            fade_start.setSingleShot(True)

            fade_start.timeout.connect(fade_timer.start)

            fade_start.start(8000)

            self._completion_timers[task.text] = timer

        else:

            timer = self._completion_timers.pop(task.text, None)

            if timer:
                timer.stop()

            fade_timer = self._fade_timers.pop(task.text, None)

            if fade_timer:
                fade_timer.stop()

            self._task_opacity[task.text] = 1.0

        self._save()
        self.update()

    def _delete_selected(self) -> None:
        if self._tasks:
            del self._tasks[self._selected_index]
            self._save()
        self._mode = "normal"
        self._clamp_selection()
        self.update()

    def _delete_if_still_completed(self, text: str):

        for i, task in enumerate(self._tasks):

            if task.text == text:

                if not task.completed:
                    return

                del self._tasks[i]

                self._completion_timers.pop(text, None)
                self._fade_timers.pop(text, None)
                self._task_opacity.pop(text, None)

                self._save()

                self._clamp_selection()

                self.update()

                return

    def _fade_task(self, text: str):

        for task in self._tasks:

            if task.text == text:

                if not task.completed:
                    return

                opacity = self._task_opacity.get(text, 1.0)

                opacity -= 0.25

                self._task_opacity[text] = max(opacity, 0.0)

                self.update()

                if opacity <= 0:

                    timer = self._fade_timers.pop(text, None)

                    if timer:
                        timer.stop()

                return

    def _save(self) -> None:
        self._repository.save_tasks(self._tasks)

    def _clamp_selection(self) -> None:
        if not self._tasks:
            self._selected_index = 0
            self._scroll_index = 0
            return
        self._selected_index = max(0, min(self._selected_index, len(self._tasks) - 1))
        self._sync_scroll()

    def _sync_scroll(self) -> None:
        visible_rows = max(1, TASK_LIST_RECT.height() // TASK_ROW_HEIGHT)
        if self._selected_index < self._scroll_index:
            self._scroll_index = self._selected_index
        elif self._selected_index >= self._scroll_index + visible_rows:
            self._scroll_index = self._selected_index - visible_rows + 1

    def _fit_text(self, painter: QPainter, text: str, max_width: int) -> str:
        metrics = painter.fontMetrics()
        if metrics.horizontalAdvance(text) <= max_width:
            return text
        trimmed = text
        while trimmed and metrics.horizontalAdvance(trimmed + "...") > max_width:
            trimmed = trimmed[:-1]
        return trimmed + "..." if trimmed else "..."
    def _handle_mouse_click(self, x: float, y: float) -> None:
        scale_x = self.width() / self._background.width()
        scale_y = self.height() / self._background.height()

        x /= scale_x
        y /= scale_y
        print(f"Clicked: ({x}, {y})")
        if TASK_ADD_BUTTON_RECT.contains(int(x), int(y)):
            self.open_add_requested.emit()
            return
        for row in range(min(3, len(self._tasks))):

            task_y = TASK_LIST_RECT.y() + row * TASK_ROW_HEIGHT + 2

            circle_left = TASK_CHECKBOX_X
            circle_top = task_y
            circle_right = circle_left + TASK_CHECKBOX_SIZE
            circle_bottom = circle_top + TASK_CHECKBOX_SIZE
            text_left = TASK_TEXT_X
            text_right = TASK_LIST_RECT.right()
            text_top = task_y
            text_bottom = task_y + TASK_ROW_HEIGHT
            print(
    f"Row {row}: "
    f"left={circle_left}, "
    f"top={circle_top}, "
    f"right={circle_right}, "
    f"bottom={circle_bottom}"
)

            if (
                circle_left <= x <= circle_right
                and
                circle_top <= y <= circle_bottom
            ):

                index = self._scroll_index + row

                if index < len(self._tasks):

                    self._selected_index = index
                    self._toggle_selected()

                return
            
            if (
                text_left <= x <= text_right
                and
                text_top <= y <= text_bottom
            ):

                index = self._scroll_index + row

                if index < len(self._tasks):
                    self.edit_requested.emit(index)

                return