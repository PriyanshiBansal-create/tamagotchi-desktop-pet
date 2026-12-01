from __future__ import annotations

import random

from src.core.models import PetState


IDLE_MESSAGES = [
    "hi!",
    "pet me!",
    "what now?",
    "lets do something!",
    "im bored...",
    "thinking...",
    "today feels nice",
]

STUDY_MESSAGES = [
    "focus!",
    "you got this!",
    "keep going!",
    "one page at a time!",
    "lets study!",
    "no distractions!",
]

SLEEPY_MESSAGES = [
    "zzz...",
    "so sleepy...",
    "sweet dreams...",
    "nap time!",
    "rest well!",
]

ANGRY_MESSAGES = [
    "hey!!",
    "where'd you go?",
    "focus >:(",
    "come back!",
    "dont get distracted!",
]

HAPPY_MESSAGES = [
    "yay!!",
    "great job!",
    "im proud of you!",
    "well done!",
    "you're amazing!",
]

TASK_COMPLETE_MESSAGES = [
    "task complete!",
    "nice work!",
    "good job!",
    "another one done!",
]

POMODORO_FINISHED_MESSAGES = [
    "break time!",
    "good work!",
    "take a breather!",
]

BREAK_FINISHED_MESSAGES = [
    "back to work!",
    "lets focus!",
]


_STATE_MESSAGES = {
    PetState.IDLE: IDLE_MESSAGES,
    PetState.STUDYING: STUDY_MESSAGES,
    PetState.SLEEPY: SLEEPY_MESSAGES,
    PetState.ANGRY: ANGRY_MESSAGES,
    PetState.HAPPY: HAPPY_MESSAGES,
}


def random_state_message(state: PetState) -> str:
    return random.choice(_STATE_MESSAGES[state])


def random_task_message() -> str:
    return random.choice(TASK_COMPLETE_MESSAGES)


def random_pomodoro_finished_message() -> str:
    return random.choice(POMODORO_FINISHED_MESSAGES)


def random_break_finished_message() -> str:
    return random.choice(BREAK_FINISHED_MESSAGES)


def random_idle_message() -> str:
    return random.choice(IDLE_MESSAGES)