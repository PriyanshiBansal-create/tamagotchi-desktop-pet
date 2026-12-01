from __future__ import annotations

import ctypes
import logging
import sys
from ctypes import wintypes

from PySide6.QtCore import QObject, QTimer, Signal

from src.config import (
    DISTRACTION_KEYWORDS,
    INACTIVITY_ANGRY_SECONDS,
    PRODUCTIVITY_MONITOR_INTERVAL_MS,
)


logger = logging.getLogger(__name__)


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


class ProductivityMonitor(QObject):
    """Polls OS-level idle time and active window title for productivity state."""

    status_changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.is_inactive = False
        self.is_distracted = False
        self.active_window_title = ""
        self._timer = QTimer(self)
        self._timer.setInterval(PRODUCTIVITY_MONITOR_INTERVAL_MS)
        self._timer.timeout.connect(self.check_now)

    def start(self) -> None:
        self.check_now()
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()

    def check_now(self) -> None:
        previous = (self.is_inactive, self.is_distracted, self.active_window_title)
        idle_seconds = self._idle_seconds()
        self.active_window_title = self._foreground_window_title()
        title_lower = self.active_window_title.lower()
        self.is_inactive = idle_seconds >= INACTIVITY_ANGRY_SECONDS
        self.is_distracted = any(keyword in title_lower for keyword in DISTRACTION_KEYWORDS)
        current = (self.is_inactive, self.is_distracted, self.active_window_title)
        if current != previous:
            self.status_changed.emit()

    def _idle_seconds(self) -> float:
        if sys.platform != "win32":
            return 0.0
        try:
            info = LASTINPUTINFO()
            info.cbSize = ctypes.sizeof(LASTINPUTINFO)
            if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
                return 0.0
            tick_count = ctypes.windll.kernel32.GetTickCount()
            return max(0, (tick_count - info.dwTime) / 1000)
        except Exception as error:
            logger.error("Could not read global idle time: %s", error)
            return 0.0

    def _foreground_window_title(self) -> str:
        if sys.platform != "win32":
            return ""
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            if not hwnd:
                return ""
            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return ""
            buffer = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buffer, length + 1)
            return buffer.value
        except Exception as error:
            logger.error("Could not read foreground window title: %s", error)
            return ""
