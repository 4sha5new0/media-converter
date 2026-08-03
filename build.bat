@echo off
REM Build a standalone, no-install-required MediaConverter.exe (Windows).
REM Usage (from the project root, in cmd.exe):
REM   build.bat
REM
REM Requires Python 3.9+ on PATH. ffmpeg is NOT bundled - see README.

setlocal

echo == Media Converter build ==

if not exist ".venv" (
    echo Creating virtual environment .venv...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing dependencies...
python -m pip install --upgrade pip >nul
pip install -r requirements-dev.txt

echo Cleaning previous build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Running PyInstaller...
pyinstaller media_converter.spec

echo.
echo Build complete: dist\MediaConverter.exe
echo This is a single portable exe - no installer needed.
echo Remember: ffmpeg.exe / ffprobe.exe must be on PATH (or placed next
echo to MediaConverter.exe) for audio/video conversion to work.

endlocal
