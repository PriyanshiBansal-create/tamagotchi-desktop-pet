from __future__ import annotations
import random
from src.ui.screens.edit_task_screen import EditTaskScreen
from PySide6.QtCore import QObject, QPoint, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl
from src.dialogue import (
    random_state_message,
    random_task_message,
    random_pomodoro_finished_message,
    random_break_finished_message,
)

from src.app_paths import (
    HAPPY_DIR,
    APP_ICON,
    POMODORO_BACKGROUND,
    SHELL_IMAGE,
    TASK_BACKGROUND,
    CATS_DIR,
    TIMER_COMPLETE_SOUND,
)
from src.assets.loader import AssetLoader
from src.config import HAPPY_CELEBRATION_MS, NORMAL_SCALE, SCREEN_NAMES, STUDY_PAUSE_ANGRY_MS
from src.core.animation_manager import AnimationManager
from src.core.models import PetState, PomodoroMode , Task
from src.core.pomodoro import PomodoroTimer
from src.core.productivity_monitor import ProductivityMonitor
from src.core.repositories import SettingsRepository, StatsRepository, TaskRepository
from src.core.state_manager import PetStateManager
from src.ui.screen_stack import ScreenStack
from src.ui.screens.pet_screen import PetScreen
from src.ui.screens.pomodoro_screen import PomodoroScreen
from src.ui.screens.stats_screen import StatsScreen
from src.ui.screens.task_screen import TaskScreen
from src.ui.screens.add_task_screen import AddTaskScreen
from src.ui.tamagotchi_window import TamagotchiWindow


class PetController(QObject):
    """Coordinates window input, pet state, screens, persistence, and animations."""

    RANDOM_DIALOGUE_MIN_MS = 45_000
    RANDOM_DIALOGUE_MAX_MS = 90_000

    def __init__(self) -> None:
        super().__init__()
        self.assets = AssetLoader()
        self.settings = SettingsRepository()
        self.tasks = TaskRepository()
        self.stats = StatsRepository()
        self.stats.ensure_exists()

        self.state_manager = PetStateManager()
        self.animation_manager = AnimationManager()
        self.pomodoro = PomodoroTimer()
        self.productivity_monitor = ProductivityMonitor()
        self.stack = ScreenStack()

        self.pet_screen = PetScreen()

        self.task_screen = TaskScreen(
            self.assets.pixmap(TASK_BACKGROUND),
            self.tasks,
        )

        self.add_task_screen = AddTaskScreen()
        self.edit_task_screen = EditTaskScreen()

        self.pomodoro_screen = PomodoroScreen(
            self.assets.pixmap(POMODORO_BACKGROUND),
        )
        self.stats_screen = StatsScreen(self.assets.pixmap(TASK_BACKGROUND))
        self._register_screens()

        shell = self.assets.pixmap(SHELL_IMAGE, fallback_size=(504, 609))
        self.window = TamagotchiWindow(shell, self.stack)
        self.window.setWindowIcon(QIcon(str(APP_ICON)))
        self._return_position: QPoint | None = None
        self._current_screen = SCREEN_NAMES["PET"]
        self._pending_pet_message: str | None = None
        self._task_celebration_pending = False
        self._happy_override_active = False
        self._is_shutting_down = False
        self._celebration_timer = QTimer(self)
        self._celebration_timer.setSingleShot(True)
        self._celebration_timer.setInterval(HAPPY_CELEBRATION_MS)
        self._celebration_timer.timeout.connect(self._end_celebration)
        self._study_pause_angry = False
        self._study_pause_timer = QTimer(self)
        self._dialogue_timer = QTimer(self)
        self._dialogue_timer.setSingleShot(True)
        self._dialogue_timer.timeout.connect(self._random_dialogue)
        self._study_pause_timer.setSingleShot(True)
        self._study_pause_timer.setInterval(STUDY_PAUSE_ANGRY_MS)
        self._study_pause_timer.timeout.connect(self._on_study_pause_overdue)

        self._load_pet_assets()
        self._connect_signals()
        self._restore_window_position()
        self.stack.show_screen(SCREEN_NAMES["PET"])
        self.window.set_passive_pet_mode(True)
        self.productivity_monitor.start()
        self._resolve_pet_state()
        self._schedule_random_dialogue()
        self._timer_complete_sound = QSoundEffect(self)
        self._timer_complete_sound.setSource(
            QUrl.fromLocalFile(str(TIMER_COMPLETE_SOUND))
        )
        self._timer_complete_sound.setVolume(0.5)
        
        
        

    def show(self) -> None:
        self.window.show()

    def open_from_tray(self) -> None:
        """Restore and focus the pet from the system-tray menu."""
        self.window.showNormal()
        self.window.raise_()
        self.window.activateWindow()

    def shutdown(self) -> None:
        """Stop recurring work explicitly before Qt tears down its event loop."""
        if self._is_shutting_down:
            return
        self._is_shutting_down = True
        self._dialogue_timer.stop()
        self._study_pause_timer.stop()
        self._celebration_timer.stop()
        self.pomodoro.stop()
        self.productivity_monitor.stop()
        self.animation_manager.stop()
        self._timer_complete_sound.stop()
        self.window.hide_message()
        self.window.hide()

    def open_tasks(self) -> None:
        """Toggle the Tasks screen."""
        if self._current_screen == SCREEN_NAMES["TASKS"]:
            self.close_active_screen()
        elif self._current_screen == SCREEN_NAMES["PET"]:
            self._open_screen(SCREEN_NAMES["TASKS"])

    def open_add_task(self) -> None:

        self.stack.show_screen("ADD_TASK")

    def close_add_task(self) -> None:

        self.stack.show_screen(SCREEN_NAMES["TASKS"])
 
    def open_pomodoro(self) -> None:
        """Toggle the Pomodoro screen."""
        if self._current_screen == SCREEN_NAMES["POMODORO"]:
            self.close_active_screen()
        elif self._current_screen == SCREEN_NAMES["PET"]:
            self._open_screen(SCREEN_NAMES["POMODORO"])


    def open_stats(self) -> None:
        """Toggle the Stats screen."""
        if self._current_screen == SCREEN_NAMES["STATS"]:
            self.close_active_screen()
        elif self._current_screen == SCREEN_NAMES["PET"]:
            self._open_screen(SCREEN_NAMES["STATS"])

    def close_active_screen(self) -> None:
        if self._current_screen == SCREEN_NAMES["PET"]:
            return
        active = self.stack.currentWidget()
        if hasattr(active, "on_closed"):
            active.on_closed()
        self.stack.show_screen(SCREEN_NAMES["PET"])
        target = self._return_position or self.window.pos()
        self.animation_manager.animate_back(
            self.window,
            self.window.clamp_position(target, NORMAL_SCALE),
            self._after_screen_closed,
        )

    def _register_screens(self) -> None:
        self.stack.add_named_screen(
            SCREEN_NAMES["PET"],
            self.pet_screen,
        )

        self.stack.add_named_screen(
            SCREEN_NAMES["TASKS"],
            self.task_screen,
        )

        self.stack.add_named_screen(
            "ADD_TASK",
            self.add_task_screen,
        )

        self.stack.add_named_screen(
            "EDIT_TASK",
            self.edit_task_screen,
        )

        self.stack.add_named_screen(
            SCREEN_NAMES["POMODORO"],
            self.pomodoro_screen,
        )

        self.stack.add_named_screen(
            SCREEN_NAMES["STATS"],
            self.stats_screen,
        )

    def _load_pet_assets(self) -> None:
        cat_sprites = {
            PetState.IDLE: self.assets.pixmap(CATS_DIR / "idle.png"),
            PetState.STUDYING: self.assets.pixmap(CATS_DIR / "studying.png"),
            PetState.SLEEPY: self.assets.pixmap(CATS_DIR / "sleepy.png"),
            PetState.ANGRY: self.assets.pixmap(CATS_DIR / "angry.png"),
        }
        happy_frames = self.assets.animation_frames(HAPPY_DIR)
        self.animation_manager.set_happy_frame_count(len(happy_frames))
        self.pet_screen.set_assets(cat_sprites, happy_frames)

    def _connect_signals(self) -> None:
        self.window.left_button_clicked.connect(self.open_tasks)
        self.window.middle_button_clicked.connect(self.open_pomodoro)
        self.window.right_button_clicked.connect(self.open_stats)
        self.window.close_screen_requested.connect(self.close_active_screen)
        self.window.moved_by_user.connect(lambda pos: self.settings.save_position(pos.x(), pos.y()))

        self.state_manager.state_changed.connect(self._on_pet_state_changed)
        self.animation_manager.happy_frame_changed.connect(self.pet_screen.set_happy_frame)
        self.animation_manager.motion_started.connect(lambda: self.window.set_dragging_enabled(False))
        self.animation_manager.motion_finished.connect(lambda: self.window.set_dragging_enabled(True))

        self.pomodoro.mode_changed.connect(self._on_pomodoro_mode_changed)
        self.pomodoro.tick.connect(self.pomodoro_screen.set_timer)
        self.pomodoro.study_finished.connect(self._on_study_finished)
        self.pomodoro.session_finished.connect(
            self._play_timer_complete_sound
        )
        self.pomodoro.session_finished.connect(self._on_pomodoro_session_finished)
        self.pomodoro.running_changed.connect(self.pomodoro_screen.set_running)
        self.pomodoro.running_changed.connect(self._on_pomodoro_running_changed)
        self.pomodoro_screen.start_requested.connect(self.pomodoro.start)
        self.pomodoro_screen.pause_requested.connect(self.pomodoro.pause)
        self.pomodoro_screen.reset_requested.connect(self.pomodoro.reset_current_mode)
        self.task_screen.task_completed.connect(self._on_task_completed)
        self.task_screen.open_add_requested.connect(self.open_add_task)
        self.productivity_monitor.status_changed.connect(self._resolve_pet_state)
        self.add_task_screen.close_requested.connect(self.close_add_task)
        self.edit_task_screen.close_requested.connect(self.close_edit_task)
        self.add_task_screen.task_created.connect(self._add_task)
        self.edit_task_screen.task_edited.connect(self._edit_task)
        self.task_screen.edit_requested.connect(self.open_edit_task)
        self.edit_task_screen.task_deleted.connect(self._delete_task)
        self.pomodoro_screen.study_requested.connect(
            self._switch_to_study
            )

        self.pomodoro_screen.break_requested.connect(
                self._switch_to_break
            )
    def _restore_window_position(self) -> None:
        data = self.settings.load()
        position = data.get("window", {}).get("position")
        if isinstance(position, dict) and {"x", "y"} <= set(position):
            point = QPoint(int(position["x"]), int(position["y"]))
        else:
            point = self.window.default_position()
            self.settings.save_position(point.x(), point.y())
        self.window.move_clamped(point)

    def _open_screen(self, name: str) -> bool:
        if self._current_screen != SCREEN_NAMES["PET"]:
            return False
        self._return_position = self.window.pos()
        self._current_screen = name
        self.window.hide_message()
        widget = self.stack.show_screen(name)
        self.window.set_passive_pet_mode(False)
        self.animation_manager.animate_to_center(
            self.window,
            self.window.center_position_on_current_screen(),
            lambda: self._after_screen_opened(widget),
        )
        return True

    def _after_screen_opened(self, widget) -> None:
        if hasattr(widget, "on_opened"):
            widget.on_opened()

    def _after_screen_closed(self) -> None:
        self._current_screen = SCREEN_NAMES["PET"]
        self.window.set_passive_pet_mode(True)
        self.settings.save_position(self.window.pos().x(), self.window.pos().y())
        self._show_pending_pet_message()
        self._play_pending_task_celebration()

    def _on_pet_state_changed(self, state: PetState):

        print("STATE CHANGED:", state)

        message = random_state_message(state)

        print("STATE MESSAGE:", message)

        self.pet_screen.set_state(state)

        self._show_pet_message(message)

        if state == PetState.HAPPY:
            self.animation_manager.start_happy_animation()
        else:
            self.animation_manager.stop_happy_animation()

    def _on_pomodoro_mode_changed(self, mode: PomodoroMode) -> None:
        self._refresh_study_pause_timer()
        self._resolve_pet_state()

    def _on_study_finished(self) -> None:
        self._show_pet_message(random_pomodoro_finished_message())
        self._celebrate()  

    def _on_pomodoro_session_finished(self) -> None:
        if self.pomodoro.mode == PomodoroMode.BREAK:
            self._show_pet_message(random_break_finished_message())

    def _play_timer_complete_sound(self) -> None:
        self._timer_complete_sound.play()

    def _celebrate(self) -> None:
        """Start an immediate celebration for events not tied to the task UI."""
        if self._happy_override_active:
            return
        self._happy_override_active = True
        self._resolve_pet_state()
        self._celebration_timer.start()

    def _on_task_completed(self) -> None:
        self._show_pet_message(random_task_message())
        self._task_celebration_pending = True

    def _play_pending_task_celebration(self) -> None:
        """Play one queued task reaction once the pet is visible again."""
        if (
            not self._task_celebration_pending
            or self._current_screen != SCREEN_NAMES["PET"]
            or self._happy_override_active
        ):
            return

        self._task_celebration_pending = False
        self._celebrate()

    def _end_celebration(self) -> None:
        self._happy_override_active = False
        self._resolve_pet_state()
        # A task may have been completed while another celebration was running.
        self._play_pending_task_celebration()

    def _on_pomodoro_running_changed(self, running: bool) -> None:
        if running:
            self._study_pause_angry = False
        self._refresh_study_pause_timer()
        self._resolve_pet_state()

    def _refresh_study_pause_timer(self) -> None:
        should_watch_pause = (
            not self.pomodoro.is_running
            and self.pomodoro.mode == PomodoroMode.STUDY
            and self.pomodoro.has_started_current_mode
        )
        if should_watch_pause:
            if not self._study_pause_timer.isActive() and not self._study_pause_angry:
                self._study_pause_timer.start()
        else:
            self._study_pause_timer.stop()
            self._study_pause_angry = False

    def _on_study_pause_overdue(self) -> None:
        self._study_pause_angry = True
        self._resolve_pet_state()

    def _resolve_pet_state(self) -> None:
        if self._happy_override_active:
            state = PetState.HAPPY
        elif (
            self.productivity_monitor.is_distracted
            or self.productivity_monitor.is_inactive
            or self._study_pause_angry
        ):
            state = PetState.ANGRY
        elif self.pomodoro.is_running and self.pomodoro.mode == PomodoroMode.BREAK:
            state = PetState.SLEEPY
        elif self.pomodoro.is_running and self.pomodoro.mode == PomodoroMode.STUDY:
            state = PetState.STUDYING
        else:
            state = PetState.IDLE
        print(state)
        self.state_manager.set_state(state)

    def _add_task(self, text: str) -> None:

        self.task_screen._tasks.append(Task(text=text))

        self.task_screen._save()

        self.task_screen._clamp_selection()

        self.task_screen.update()

        self.stack.show_screen(SCREEN_NAMES["TASKS"])

    def open_edit_task(self, index: int) -> None:

        self.edit_task_screen._draft_text = (
            self.task_screen._tasks[index].text
        )

        self.edit_task_screen._editing_index = index

        self.stack.show_screen("EDIT_TASK")

    def _edit_task(self, index: int, text: str) -> None:

        if 0 <= index < len(self.task_screen._tasks):

            self.task_screen._tasks[index].text = text

            self.task_screen._save()

            self.task_screen.update()

        self.stack.show_screen(SCREEN_NAMES["TASKS"])

    def close_edit_task(self) -> None:

        self.stack.show_screen(SCREEN_NAMES["TASKS"])

    def _delete_task(self, index: int) -> None:

        if 0 <= index < len(self.task_screen._tasks):

            del self.task_screen._tasks[index]

            self.task_screen._save()

            self.task_screen._clamp_selection()

            self.task_screen.update()

        self.stack.show_screen(SCREEN_NAMES["TASKS"])

    def _switch_to_study(self) -> None:
        self.pomodoro.switch_to_study()


    def _switch_to_break(self) -> None:
        self.pomodoro.switch_to_break()

    def _random_dialogue(self) -> None:

        if self._current_screen == SCREEN_NAMES["PET"]:
            self._show_pet_message(random_state_message(self.state_manager.state))

        self._schedule_random_dialogue()

    def _schedule_random_dialogue(self) -> None:
        self._dialogue_timer.start(
            random.randint(
                self.RANDOM_DIALOGUE_MIN_MS,
                self.RANDOM_DIALOGUE_MAX_MS,
            )
        )

    def _show_pet_message(self, message: str) -> None:
        if self._current_screen == SCREEN_NAMES["PET"]:
            self.window.show_message(message)
            return

        self._pending_pet_message = message

    def _show_pending_pet_message(self) -> None:
        if not self._pending_pet_message:
            return

        message = self._pending_pet_message
        self._pending_pet_message = None
        self.window.show_message(message)
