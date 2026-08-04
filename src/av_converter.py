"""
Audio/video format conversion by shelling out to ffmpeg.

ffmpeg/ffprobe resolution order:
  1. Bundled binaries in ffmpeg_bin/ (either next to this source tree in
     development, or embedded in the frozen .exe and extracted to
     sys._MEIPASS/ffmpeg_bin/ at runtime by PyInstaller).
  2. ffmpeg/ffprobe found on PATH.

See download-ffmpeg.ps1 for how ffmpeg_bin/ gets populated on Windows.
"""

import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Audio
# ---------------------------------------------------------------------------

AUDIO_LOSSLESS_FORMATS = {"FLAC", "WAV", "AIFF"}
AUDIO_LOSSY_FORMATS = {"MP3", "AAC", "M4A", "OGG", "OPUS"}

AUDIO_TARGET_FORMATS = ["MP3", "AAC", "M4A", "OGG", "OPUS", "FLAC", "WAV", "AIFF"]

_AUDIO_CODEC_MAP = {
    "MP3": "libmp3lame",
    "AAC": "aac",
    "M4A": "aac",
    "OGG": "libvorbis",
    "OPUS": "libopus",
    "FLAC": "flac",
    "WAV": "pcm_s16le",
    "AIFF": "pcm_s16be",
}

AUDIO_EXT_MAP = {
    "MP3": ".mp3",
    "AAC": ".aac",
    "M4A": ".m4a",
    "OGG": ".ogg",
    "OPUS": ".opus",
    "FLAC": ".flac",
    "WAV": ".wav",
    "AIFF": ".aiff",
}

_AUDIO_BITRATE_CODECS = {"MP3", "AAC", "M4A", "OGG", "OPUS"}


def audio_is_lossless(target_format: str) -> bool:
    return target_format in AUDIO_LOSSLESS_FORMATS


def build_audio_command(src, dst, target_format, bitrate_kbps=192, flac_level=5):
    codec = _AUDIO_CODEC_MAP[target_format]
    cmd = [ffmpeg_path(), "-y", "-i", src, "-vn", "-acodec", codec]
    if target_format in _AUDIO_BITRATE_CODECS:
        cmd += ["-b:a", f"{int(bitrate_kbps)}k"]
    if target_format == "FLAC":
        cmd += ["-compression_level", str(int(flac_level))]
    cmd.append(dst)
    return cmd


# ---------------------------------------------------------------------------
# Video
# ---------------------------------------------------------------------------

VIDEO_CONTAINERS = ["MP4", "MKV", "WEBM", "MOV", "AVI"]
VIDEO_CODECS = ["H264", "H265", "VP9", "AV1", "COPY"]
VIDEO_AUDIO_CODECS = ["AAC", "MP3", "OPUS", "COPY"]

CONTAINER_EXT = {
    "MP4": ".mp4",
    "MKV": ".mkv",
    "WEBM": ".webm",
    "MOV": ".mov",
    "AVI": ".avi",
}

_VIDEO_CODEC_MAP = {
    "H264": "libx264",
    "H265": "libx265",
    "VP9": "libvpx-vp9",
    "AV1": "libaom-av1",
    "COPY": "copy",
}

PRESETS = ["ultrafast", "fast", "medium", "slow", "veryslow"]


def video_is_lossless(video_codec: str, crf: int) -> bool:
    """Only meaningful for x264/x265: crf=0 is mathematically lossless."""
    return video_codec in ("H264", "H265") and int(crf) == 0


def build_video_command(
    src,
    dst,
    video_codec,
    crf=23,
    preset="medium",
    audio_codec="AAC",
    audio_bitrate_kbps=192,
):
    cmd = [ffmpeg_path(), "-y", "-i", src]

    vcodec = _VIDEO_CODEC_MAP[video_codec]
    cmd += ["-c:v", vcodec]
    if vcodec != "copy":
        cmd += ["-crf", str(int(crf)), "-preset", preset]

    if audio_codec == "COPY":
        cmd += ["-c:a", "copy"]
    else:
        acodec = _AUDIO_CODEC_MAP.get(audio_codec, "aac")
        cmd += ["-c:a", acodec, "-b:a", f"{int(audio_bitrate_kbps)}k"]

    cmd.append(dst)
    return cmd


# ---------------------------------------------------------------------------
# Shared plumbing
# ---------------------------------------------------------------------------


def _bundled_bin_dir() -> Path:
    """Directory to look for bundled ffmpeg_bin/, in dev or frozen (.exe) mode."""
    if getattr(sys, "frozen", False):
        # PyInstaller onefile extracts embedded data/binaries to sys._MEIPASS
        # at runtime; falls back to the exe's own folder just in case.
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    else:
        # src/av_converter.py -> project root is one level up
        base = Path(__file__).resolve().parent.parent
    return base / "ffmpeg_bin"


def _resolve(binary_name: str) -> str:
    exe_name = f"{binary_name}.exe" if sys.platform == "win32" else binary_name
    bundled = _bundled_bin_dir() / exe_name
    if bundled.is_file():
        return str(bundled)
    return shutil.which(binary_name) or binary_name


def ffmpeg_path() -> str:
    return _resolve("ffmpeg")


def ffprobe_path() -> str:
    return _resolve("ffprobe")


def check_ffmpeg_available() -> bool:
    try:
        subprocess.run(
            [ffmpeg_path(), "-version"],
            capture_output=True,
            check=True,
            timeout=5,
        )
        return True
    except Exception:
        return False


def run_command(cmd, on_line=None) -> int:
    """Run cmd, streaming stdout/stderr lines to on_line(line). Returns exit code."""
    creationflags = 0
    if hasattr(subprocess, "CREATE_NO_WINDOW"):
        creationflags = subprocess.CREATE_NO_WINDOW  # avoid flashing a console on Windows

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creationflags,
    )
    for line in process.stdout:
        if on_line:
            on_line(line.rstrip())
    process.wait()
    return process.returncode
