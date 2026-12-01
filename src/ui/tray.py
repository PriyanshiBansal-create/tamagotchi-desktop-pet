from __future__ import annotations

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon

from src.core.pet_controller import PetController


class SystemTrayController(QSystemTrayIcon):
    """Owns the tray menu so the pet remains controllable without a title bar."""

    def __init__(self, icon: QIcon, controller: PetController, app: QApplication) -> None:
        super().__init__(icon, app)
        self._controller = controller
        self._app = app
        menu = QMenu()

        open_action = QAction("Open", menu)
        open_action.triggered.connect(controller.open_from_tray)
        menu.addAction(open_action)

        settings_action = QAction("Settings", menu)
        settings_action.triggered.connect(self._show_settings_placeholder)
        menu.addAction(settings_action)

        startup_action = QAction("Launch at Startup", menu)
        startup_action.triggered.connect(self._show_startup_placeholder)
        menu.addAction(startup_action)

        menu.addSeparator()
        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(app.quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.setToolTip("Tamagotchi")
        self.show()

    def _show_settings_placeholder(self) -> None:
        QMessageBox.information(None, "Tamagotchi", "Settings are not available yet.")

    def _show_startup_placeholder(self) -> None:
        QMessageBox.information(
            None,
            "Tamagotchi",
            "Launch at Startup is prepared but not enabled yet.",
        )
