from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import (
    QEasingCurve,
    QObject,
    QPoint,
    QParallelAnimationGroup,
    QPropertyAnimation,
    QTimer,
    Signal,
)

from src.config import ANIMATION_DURATION_MS, HAPPY_FRAME_INTERVAL_MS, NORMAL_SCALE, OPEN_SCREEN_SCALE


class AnimationManager(QObject):
    """Central owner for movement, scale, and sprite-frame animations."""

    happy_frame_changed = Signal(int)
    motion_started = Signal()
    motion_finished = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._happy_frame_index = 0
        self._happy_frame_count = 1
        self._happy_timer = QTimer(self)
        self._happy_timer.setInterval(HAPPY_FRAME_INTERVAL_MS)
        self._happy_timer.timeout.connect(self._advance_happy_frame)
        self._active_motion: QParallelAnimationGroup | None = None

    def set_happy_frame_count(self, count: int) -> None:
        self._happy_frame_count = max(1, count)

    def start_happy_animation(self) -> None:
        self._happy_frame_index = 0
        self.happy_frame_changed.emit(self._happy_frame_index)
        self._happy_timer.start()

    def stop_happy_animation(self) -> None:
        self._happy_timer.stop()
        self._happy_frame_index = 0
        self.happy_frame_changed.emit(self._happy_frame_index)

    def stop(self) -> None:
        """Stop all animations during application shutdown."""
        self.stop_happy_animation()
        if self._active_motion is not None:
            self._active_motion.stop()
            self._active_motion.deleteLater()
            self._active_motion = None

    def animate_to_center(
        self,
        window: QObject,
        center_position: QPoint,
        finished: Callable[[], None] | None = None,
    ) -> None:
        self._animate_window(window, center_position, OPEN_SCREEN_SCALE, finished)

    def animate_back(
        self,
        window: QObject,
        return_position: QPoint,
        finished: Callable[[], None] | None = None,
    ) -> None:
        self._animate_window(window, return_position, NORMAL_SCALE, finished)

    def _advance_happy_frame(self) -> None:
        self._happy_frame_index = (self._happy_frame_index + 1) % self._happy_frame_count
        self.happy_frame_changed.emit(self._happy_frame_index)

    def _animate_window(
        self,
        window: QObject,
        end_position: QPoint,
        end_scale: float,
        finished: Callable[[], None] | None,
    ) -> None:
        if self._active_motion is not None:
            self._active_motion.stop()
            self._active_motion.deleteLater()

        group = QParallelAnimationGroup(self)
        move_animation = QPropertyAnimation(window, b"pos", group)
        move_animation.setDuration(ANIMATION_DURATION_MS)
        move_animation.setStartValue(window.pos())
        move_animation.setEndValue(end_position)
        move_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        scale_animation = QPropertyAnimation(window, b"pet_scale", group)
        scale_animation.setDuration(ANIMATION_DURATION_MS)
        scale_animation.setStartValue(window.pet_scale)
        scale_animation.setEndValue(end_scale)
        scale_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        group.addAnimation(move_animation)
        group.addAnimation(scale_animation)
        group.finished.connect(lambda: self._finish_motion(group, finished))
        self._active_motion = group
        self.motion_started.emit()
        group.start()

    def _finish_motion(
        self,
        group: QParallelAnimationGroup,
        finished: Callable[[], None] | None,
    ) -> None:
        if self._active_motion is group:
            self._active_motion = None
        group.deleteLater()
        self.motion_finished.emit()
        if finished is not None:
            finished()
