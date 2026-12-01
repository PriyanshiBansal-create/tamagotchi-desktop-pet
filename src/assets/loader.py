from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtGui import QColor, QPixmap


logger = logging.getLogger(__name__)


class AssetLoader:
    """Loads pixmaps while keeping the app alive when files are missing."""

    def pixmap(self, path: Path, fallback_size: tuple[int, int] = (225, 221)) -> QPixmap:
        pixmap = QPixmap(str(path))
        if not pixmap.isNull():
            return pixmap

        logger.error("Missing or unreadable image asset: %s", path)
        fallback = QPixmap(*fallback_size)
        fallback.fill(QColor(0, 0, 0, 0))
        return fallback

    def animation_frames(self, folder: Path, fallback_size: tuple[int, int] = (225, 221)) -> list[QPixmap]:
        if not folder.exists():
            logger.error("Missing animation folder: %s", folder)
            return [self.pixmap(folder / "missing.png", fallback_size)]

        frames = [self.pixmap(path, fallback_size) for path in sorted(folder.glob("*.png"))]
        if not frames:
            logger.error("No animation frames found in: %s", folder)
            return [self.pixmap(folder / "missing.png", fallback_size)]
        return frames
