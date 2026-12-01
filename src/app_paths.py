import os
import sys
from pathlib import Path


def resource_path(*parts: str) -> Path:
    """Return a bundled resource path when frozen, or a project path in development."""
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base_dir.joinpath(*parts)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = resource_path("assets")

# User data must not live beside the executable: PyInstaller's one-file bundle is
# temporary and Program Files is typically not writable.
if getattr(sys, "frozen", False):
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Tamagotchi" / "data"
else:
    DATA_DIR = PROJECT_ROOT / "data"

SETTINGS_FILE = DATA_DIR / "settings.json"
TASKS_FILE = DATA_DIR / "tasks.json"
STATS_FILE = DATA_DIR / "stats.json"

SHELL_IMAGE = ASSETS_DIR / "shell" / "tamagotchi_shell.png"
APP_ICON = ASSETS_DIR / "app.ico"
TIMER_COMPLETE_SOUND = ASSETS_DIR / "audio" / "timer_complete.wav"

CATS_DIR = ASSETS_DIR / "cats"
HAPPY_DIR = ASSETS_DIR / "happy"
UI_DIR = ASSETS_DIR / "ui"

TASK_BACKGROUND = UI_DIR / "task_background.png"
POMODORO_BACKGROUND = UI_DIR / "pomodoro_background.png"
