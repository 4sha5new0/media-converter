# Downloads a static Windows ffmpeg build (ffmpeg.exe + ffprobe.exe) and
# places it in .\ffmpeg_bin\ so it can be bundled into MediaConverter.exe
# by PyInstaller (see media_converter.spec).
#
# Source: BtbN/FFmpeg-Builds (https://github.com/BtbN/FFmpeg-Builds),
# GPL "essentials" build (includes libx264/libx265, needed for the H.264/
# H.265 options in this app). ffmpeg itself is licensed under the GPL;
# see THIRD_PARTY_NOTICES.md for attribution details.
#
# Usage:
#   .\download-ffmpeg.ps1
#
# Safe to re-run: skips the download if ffmpeg_bin\ already has both files.

$ErrorActionPreference = "Stop"

$dest = "ffmpeg_bin"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

if ((Test-Path "$dest\ffmpeg.exe") -and (Test-Path "$dest\ffprobe.exe")) {
    Write-Host "ffmpeg already present in $dest\, skipping download."
    exit 0
}

$url = "https://github.com/BtbN/FFmpeg-Builds/releases/latest/download/ffmpeg-master-latest-win64-gpl.zip"
$zipPath = "ffmpeg_download.zip"
$extractDir = "ffmpeg_extract_tmp"

Write-Host "Downloading ffmpeg (BtbN win64 GPL build) ..."
Invoke-WebRequest -Uri $url -OutFile $zipPath

Write-Host "Extracting..."
Remove-Item -Recurse -Force $extractDir -ErrorAction SilentlyContinue
Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force

$ffmpegExe = Get-ChildItem -Path $extractDir -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
$ffprobeExe = Get-ChildItem -Path $extractDir -Recurse -Filter "ffprobe.exe" | Select-Object -First 1

if (-not $ffmpegExe -or -not $ffprobeExe) {
    throw "Could not find ffmpeg.exe / ffprobe.exe in the downloaded archive."
}

Copy-Item $ffmpegExe.FullName "$dest\ffmpeg.exe" -Force
Copy-Item $ffprobeExe.FullName "$dest\ffprobe.exe" -Force

Remove-Item $zipPath -Force
Remove-Item -Recurse -Force $extractDir

Write-Host "Done: $dest\ffmpeg.exe and $dest\ffprobe.exe are ready to bundle." -ForegroundColor Green
