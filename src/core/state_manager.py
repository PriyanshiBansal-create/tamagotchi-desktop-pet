from __future__ import annotations

from PySide6.QtCore import QObject, Signal

from src.core.models import PetState


class PetStateManager(QObject):
    """Owns the current pet state and emits changes for renderers."""

    state_changed = Signal(PetState)

    def __init__(self) -> None:
        super().__init__()
        self._state = PetState.IDLE

    @property
    def state(self) -> PetState:
        return self._state

    def set_state(self, state: PetState) -> None:
        if state == self._state:
            return
        self._state = state
        self.state_changed.emit(state)
