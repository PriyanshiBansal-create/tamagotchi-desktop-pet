from __future__ import annotations

import sys
from pathlib import Path


class WindowsStartupManager:
    """Windows Run-key integration, kept separate until startup is enabled in UI."""

    RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
    VALUE_NAME = "Tamagotchi"

    def is_supported(self) -> bool:
        return sys.platform == "win32"

    def executable_path(self) -> Path:
        return Path(sys.executable if getattr(sys, "frozen", False) else sys.argv[0]).resolve()

    def is_enabled(self) -> bool:
        if not self.is_supported():
            return False
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.RUN_KEY) as key:
                winreg.QueryValueEx(key, self.VALUE_NAME)
            return True
        except FileNotFoundError:
            return False

    def set_enabled(self, enabled: bool) -> None:
        """Enable or remove startup registration when a future setting calls this."""
        if not self.is_supported():
            return
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, self.RUN_KEY, 0, winreg.KEY_SET_VALUE
        ) as key:
            if enabled:
                winreg.SetValueEx(key, self.VALUE_NAME, 0, winreg.REG_SZ, f'"{self.executable_path()}"')
            else:
                try:
                    winreg.DeleteValue(key, self.VALUE_NAME)
                except FileNotFoundError:
                    pass
