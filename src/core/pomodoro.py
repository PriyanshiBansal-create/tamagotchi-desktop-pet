from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, Signal

from src.config import BREAK_DURATION_SECONDS, POMODORO_TICK_MS, STUDY_DURATION_SECONDS
from src.core.models import PomodoroMode


class PomodoroTimer(QObject):
    """Looping 50/10 Pomodoro state machine."""

    mode_changed = Signal(PomodoroMode)
    tick = Signal(int, PomodoroMode)
    study_finished = Signal()
    session_finished = Signal()
    running_changed = Signal(bool)

    def __init__(self) -> None:
        super().__init__()
        self._mode = PomodoroMode.STUDY
        self._remaining_seconds = STUDY_DURATION_SECONDS
        self._has_started_current_mode = False
        self._timer = QTimer(self)
        self._timer.setInterval(POMODORO_TICK_MS)
        self._timer.timeout.connect(self._on_tick)

    @property
    def mode(self) -> PomodoroMode:
        return self._mode

    @property
    def remaining_seconds(self) -> int:
        return self._remaining_seconds

    @property
    def is_running(self) -> bool:
        return self._timer.isActive()

    @property
    def has_started_current_mode(self) -> bool:
        return self._has_started_current_mode

    def start(self) -> None:
        self._has_started_current_mode = True
        if not self._timer.isActive():
            self._timer.start()
            self.running_changed.emit(True)
        self.tick.emit(self._remaining_seconds, self._mode)

    def stop(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
            self.running_changed.emit(False)

    def pause(self) -> None:
        self.stop()

    def reset(self) -> None:
        was_running = self._timer.isActive()
        self._timer.stop()
        self._has_started_current_mode = False
        if was_running:
            self.running_changed.emit(False)
        self._set_mode(PomodoroMode.STUDY)

    def reset_current_mode(self) -> None:
        was_running = self._timer.isActive()
        self._timer.stop()
        self._has_started_current_mode = False
        if was_running:
            self.running_changed.emit(False)
        self._remaining_seconds = (
            STUDY_DURATION_SECONDS if self._mode == PomodoroMode.STUDY else BREAK_DURATION_SECONDS
        )
        self.tick.emit(self._remaining_seconds, self._mode)
    def switch_to_study(self) -> None:
        was_running = self._timer.isActive()
        self._timer.stop()

        if was_running:
            self.running_changed.emit(False)

        self._has_started_current_mode = False
        self._set_mode(PomodoroMode.STUDY)


    def switch_to_break(self) -> None:
        was_running = self._timer.isActive()
        self._timer.stop()

        if was_running:
            self.running_changed.emit(False)

        self._has_started_current_mode = False
        self._set_mode(PomodoroMode.BREAK)
    def _on_tick(self) -> None:
        self._remaining_seconds = max(0, self._remaining_seconds - 1)
        self.tick.emit(self._remaining_seconds, self._mode)
        if self._remaining_seconds > 0:
            return

        self.session_finished.emit()

        if self._mode == PomodoroMode.STUDY:
            self.study_finished.emit()
            self._set_mode(PomodoroMode.BREAK)
        else:
            self._set_mode(PomodoroMode.STUDY)

    def _set_mode(self, mode: PomodoroMode) -> None:
        self._mode = mode
        self._has_started_current_mode = self._timer.isActive()
        self._remaining_seconds = (
            STUDY_DURATION_SECONDS if mode == PomodoroMode.STUDY else BREAK_DURATION_SECONDS
        )
        self.mode_changed.emit(mode)
        self.tick.emit(self._remaining_seconds, self._mode)
