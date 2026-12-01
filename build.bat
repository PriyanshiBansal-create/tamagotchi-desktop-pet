@echo off
setlocal
cd /d "%~dp0"

if not exist "assets\app_icon.png" (
    echo Missing assets\app_icon.png.
    echo Place the supplied PNG at that path, then run build.bat again.
    pause
    exit /b 1
)

py -m pip install -r requirements.txt
if errorlevel 1 goto :error
py -m pip install pyinstaller pillow
if errorlevel 1 goto :error
py tools\create_icon.py assets\app_icon.png assets\app.ico
if errorlevel 1 goto :error
py -m PyInstaller --noconfirm --clean Tamagotchi.spec
if errorlevel 1 goto :error

echo.
echo Build complete: dist\Tamagotchi.exe
pause
exit /b 0

:error
echo.
echo Build failed.
pause
exit /b 1
