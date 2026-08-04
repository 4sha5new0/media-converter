@echo off
REM Build a standalone, no-install-required MediaConverter.exe (Windows).
REM Usage (from the project root, in cmd.exe):
REM   build.bat
REM
REM Requires Python 3.9+ on PATH. ffmpeg is downloaded automatically and
REM bundled into the exe (see download-ffmpeg.ps1 / THIRD_PARTY_NOTICES.md).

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

echo Fetching ffmpeg (for bundling)...
powershell -ExecutionPolicy Bypass -File download-ffmpeg.ps1

echo Cleaning previous build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Running PyInstaller...
pyinstaller media_converter.spec

echo.
echo Build complete: dist\MediaConverter.exe
echo ffmpeg/ffprobe are bundled inside the exe - no separate install needed.

endlocal
