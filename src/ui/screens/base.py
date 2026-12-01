from __future__ import annotations

from PySide6.QtWidgets import QWidget


class ScreenWidget(QWidget):
    """Base class for UI drawn inside the Tamagotchi screen rectangle."""

    def on_opened(self) -> None:
        pass

    def on_closed(self) -> None:
        pass
