# Build a standalone, no-install-required MediaConverter.exe (Windows).
# Usage (from the project root, in PowerShell):
#   .\build.ps1
#
# Requires Python 3.9+ on PATH. ffmpeg is NOT bundled — see README.

$ErrorActionPreference = "Stop"

Write-Host "== Media Converter build ==" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment (.venv)..."
    python -m venv .venv
}

Write-Host "Installing dependencies..."
. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip | Out-Null
pip install -r requirements-dev.txt

Write-Host "Cleaning previous build artifacts..."
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue

Write-Host "Running PyInstaller..."
pyinstaller media_converter.spec

Write-Host ""
Write-Host "Build complete: dist\MediaConverter.exe" -ForegroundColor Green
Write-Host "This is a single portable exe - no installer needed." -ForegroundColor Green
Write-Host "Remember: ffmpeg.exe / ffprobe.exe must be on PATH (or placed next" -ForegroundColor Yellow
Write-Host "to MediaConverter.exe) for audio/video conversion to work." -ForegroundColor Yellow
