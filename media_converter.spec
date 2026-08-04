# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec: builds a single portable .exe with no installer and no
# console window. Run via build.ps1 / build.bat (Windows) using:
#   pyinstaller media_converter.spec
#
# Bundles ffmpeg.exe/ffprobe.exe from ffmpeg_bin/ into the exe if present.
# Run download-ffmpeg.ps1 first to populate ffmpeg_bin/ (build.ps1/build.bat
# and the GitHub Actions workflow do this automatically).

import os

block_cipher = None

_ffmpeg_binaries = []
if os.path.exists(os.path.join('ffmpeg_bin', 'ffmpeg.exe')) and os.path.exists(
    os.path.join('ffmpeg_bin', 'ffprobe.exe')
):
    _ffmpeg_binaries = [
        (os.path.join('ffmpeg_bin', 'ffmpeg.exe'), 'ffmpeg_bin'),
        (os.path.join('ffmpeg_bin', 'ffprobe.exe'), 'ffmpeg_bin'),
    ]
else:
    print(
        "WARNING: ffmpeg_bin/ffmpeg.exe or ffprobe.exe not found - building "
        "WITHOUT bundled ffmpeg. Run download-ffmpeg.ps1 first to bundle it. "
        "The app will still work if ffmpeg is on PATH at runtime."
    )

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=_ffmpeg_binaries,
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MediaConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,           # UPX-packed onefile exes are a common AV false-positive trigger
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,       # no console window (GUI app)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',   # company/product metadata; see version_info.txt
)
