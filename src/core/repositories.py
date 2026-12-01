from __future__ import annotations

from typing import Any

from src.app_paths import SETTINGS_FILE, STATS_FILE, TASKS_FILE
from src.core.models import Task
from src.core.storage import JsonStore


class SettingsRepository:
    def __init__(self) -> None:
        self.store = JsonStore(
            SETTINGS_FILE,
            {
                "window": {
                    "position": None,
                    "preferences": {},
                }
            },
        )

    def load(self) -> dict[str, Any]:
        return self.store.load()

    def save_position(self, x: int, y: int) -> None:
        data = self.load()
        window = data.setdefault("window", {})
        window["position"] = {"x": int(x), "y": int(y)}
        self.store.save(data)


class TaskRepository:
    def __init__(self) -> None:
        self.store = JsonStore(TASKS_FILE, {"tasks": []})

    def load_tasks(self) -> list[Task]:
        data = self.store.load()
        raw_tasks = data.get("tasks", [])
        if not isinstance(raw_tasks, list):
            raw_tasks = []
        return [Task.from_dict(item) for item in raw_tasks if isinstance(item, dict)]

    def save_tasks(self, tasks: list[Task]) -> None:
        self.store.save({"tasks": [task.to_dict() for task in tasks]})


class StatsRepository:
    def __init__(self) -> None:
        self.store = JsonStore(STATS_FILE, {"stats": {}})

    def ensure_exists(self) -> None:
        self.store.load()

    def save(self) -> None:
        self.store.save(self.store.load())
