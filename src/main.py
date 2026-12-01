from __future__ import annotations
from PySide6.QtGui import QFontDatabase, QIcon
import logging
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from src.app_paths import APP_ICON, ASSETS_DIR
from src.core.pet_controller import PetController
from src.ui.tray import SystemTrayController


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("Tamagotchi")
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(str(APP_ICON)))

    # Load Pixel Operator font
    font_id = QFontDatabase.addApplicationFont(
        str(ASSETS_DIR / "fonts" / "PixelOperator.ttf")
    )

    if font_id == -1:
        print("❌ Failed to load Pixel Operator")
    else:
        families = QFontDatabase.applicationFontFamilies(font_id)
        print("✅ Loaded font families:", families)

    controller = PetController()
    tray = SystemTrayController(app.windowIcon(), controller, app)
    app.aboutToQuit.connect(controller.shutdown)
    controller.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
