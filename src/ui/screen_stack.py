from __future__ import annotations

from PySide6.QtWidgets import QStackedWidget, QWidget


class ScreenStack(QStackedWidget):
    """Named stack for widgets rendered inside the shell screen."""

    def __init__(self) -> None:
        super().__init__()
        self._screens: dict[str, QWidget] = {}

    def add_named_screen(self, name: str, widget: QWidget) -> None:
        self._screens[name] = widget
        self.addWidget(widget)

    def show_screen(self, name: str) -> QWidget | None:
        widget = self._screens.get(name)
        if widget is not None:
            self.setCurrentWidget(widget)
        return widget

    def screen(self, name: str) -> QWidget | None:
        return self._screens.get(name)
