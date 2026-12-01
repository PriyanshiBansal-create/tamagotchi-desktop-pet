from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)


class JsonStore:
    """Small JSON store that repairs missing, empty, or invalid files."""

    def __init__(self, path: Path, default_data: dict[str, Any]) -> None:
        self.path = path
        self.default_data = default_data

    def load(self) -> dict[str, Any]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists() or self.path.stat().st_size == 0:
            logger.warning("Creating default data file: %s", self.path)
            self.save(self.default_data)
            return dict(self.default_data)

        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            logger.error("Could not read %s: %s. Using defaults.", self.path, error)
            self.save(self.default_data)
            return dict(self.default_data)

        if not isinstance(data, dict):
            logger.error("Expected object in %s. Using defaults.", self.path)
            self.save(self.default_data)
            return dict(self.default_data)

        merged = dict(self.default_data)
        merged.update(data)
        return merged

    def save(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.path.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=2)
        except OSError as error:
            logger.error("Could not write %s: %s", self.path, error)
