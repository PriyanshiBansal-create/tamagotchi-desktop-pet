# Tamagotchi

Tamagotchi is a PySide6 desktop productivity companion inspired by classic virtual pets. The pet itself is the application: a frameless, transparent, always-on-top Tamagotchi shell that lives directly on the desktop.

The app combines:

- A virtual desktop cat pet
- An editable task list
- A looping 50/10 Pomodoro timer
- A placeholder stats screen for future expansion

## Installation

Create and activate a Python virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running the Application

Run the app from the project root:

```powershell
python -m src.main
```

## Windows release build

1. Place the application-icon PNG at `assets/app_icon.png`.
2. Double-click `build.bat` (or run it from PowerShell).
3. Start the packaged application with `dist\Tamagotchi.exe`.

The build script installs the packaging dependencies, produces `assets/app.ico` with
16, 32, 48, 64, 128, and 256 pixel images, and runs PyInstaller in windowed mode.
All shipped assets are bundled with the executable; user settings and task data are
stored under `%LOCALAPPDATA%\Tamagotchi\data` in packaged builds.

The app has a system-tray menu with Open, Settings, Launch at Startup, and Quit.
The latter two settings are placeholders; Windows startup registry support is kept
in `src/core/startup.py` for a future settings screen.

## Project Structure

```text
assets/
  cats/        Static cat state sprites
  happy/       Happy animation frames
  shell/       Tamagotchi shell artwork
  ui/          Screen background artwork

data/
  settings.json
  tasks.json
  stats.json

src/
  main.py
  app_paths.py
  config.py
  assets/
  core/
  ui/
```

## Dependencies

- Python 3.10+
- PySide6

The application creates default data files automatically if they are missing, empty, or invalid.
