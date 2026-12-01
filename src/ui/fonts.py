from __future__ import annotations

from PySide6.QtGui import QFont, QFontDatabase

from src.config import PIXEL_FONT_FAMILIES


def pixel_font(size: int, bold: bool = False) -> QFont:
    """Returns the best available pixel-like font on the current system."""

    available = set(QFontDatabase.families())
    family = next((name for name in PIXEL_FONT_FAMILIES if name in available), "Consolas")
    weight = QFont.Weight.Bold if bold else QFont.Weight.Normal
    font = QFont(family, size, weight)
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    return font
