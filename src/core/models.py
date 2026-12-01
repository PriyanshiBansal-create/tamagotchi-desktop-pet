from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4


class PetState(str, Enum):
    IDLE = "idle"
    STUDYING = "studying"
    HAPPY = "happy"
    SLEEPY = "sleepy"
    ANGRY = "angry"


class PomodoroMode(str, Enum):
    STUDY = "study"
    BREAK = "break"


@dataclass
class Task:
    text: str
    completed: bool = False
    id: str = field(default_factory=lambda: uuid4().hex)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=str(data.get("id") or uuid4().hex),
            text=str(data.get("text") or ""),
            completed=bool(data.get("completed", False)),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "completed": self.completed,
        }
