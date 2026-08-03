"""
File signature ("magic bytes") detection.

Detects the *actual* underlying format of a file by inspecting its
binary header, independent of the file extension. Used to warn the
user when a file's extension does not match its real content
(e.g. a file named "photo.jpg" that is actually a PNG).

This module never raises on unreadable/garbage files: unknown files
simply detect as (None, None).
"""

from pathlib import Path

# Each entry: (format_name, category, [rule, rule, ...])
# A "rule" is a list of (offset, magic_bytes) pairs that must ALL match
# (logical AND) for that rule to be satisfied. A format matches if ANY
# of its rules is satisfied (logical OR between rules).
_SIGNATURES = [
    # ---- Images ----
    ("JPEG", "image", [[(0, b"\xFF\xD8\xFF")]]),
    ("PNG", "image", [[(0, b"\x89PNG\r\n\x1a\n")]]),
    ("GIF", "image", [[(0, b"GIF87a")], [(0, b"GIF89a")]]),
    ("BMP", "image", [[(0, b"BM")]]),
    ("WEBP", "image", [[(0, b"RIFF"), (8, b"WEBP")]]),
    ("TIFF", "image", [[(0, b"II*\x00")], [(0, b"MM\x00*")]]),
    ("ICO", "image", [[(0, b"\x00\x00\x01\x00")]]),
    # ---- Audio ----
    ("FLAC", "audio", [[(0, b"fLaC")]]),
    ("WAV", "audio", [[(0, b"RIFF"), (8, b"WAVE")]]),
    ("OGG", "audio", [[(0, b"OggS")]]),
    ("AIFF", "audio", [[(0, b"FORM"), (8, b"AIFF")]]),
    (
        "MP3",
        "audio",
        [
            [(0, b"ID3")],
            [(0, b"\xFF\xFB")],
            [(0, b"\xFF\xF3")],
            [(0, b"\xFF\xF2")],
            [(0, b"\xFF\xE3")],
        ],
    ),
    ("M4A", "audio", [[(4, b"ftypM4A")]]),
    # ---- Video (checked before the generic MP4 "ftyp" rule) ----
    ("MOV", "video", [[(4, b"ftypqt")]]),
    ("MP4", "video", [[(4, b"ftyp")]]),
    ("MKV", "video", [[(0, b"\x1a\x45\xdf\xa3")]]),  # also matches WEBM (see note below)
    ("AVI", "video", [[(0, b"RIFF"), (8, b"AVI ")]]),
    ("FLV", "video", [[(0, b"FLV\x01")]]),
]

# Extension -> expected format name. Note: .webm is mapped to "MKV" because
# both use the same EBML container signature and cannot be distinguished
# from the first bytes alone; this pairing is treated as a non-mismatch
# in check_mismatch() below.
EXTENSION_MAP = {
    ".jpg": "JPEG", ".jpeg": "JPEG", ".jfif": "JPEG",
    ".png": "PNG",
    ".gif": "GIF",
    ".bmp": "BMP",
    ".webp": "WEBP",
    ".tif": "TIFF", ".tiff": "TIFF",
    ".ico": "ICO",
    ".flac": "FLAC",
    ".wav": "WAV",
    ".ogg": "OGG", ".oga": "OGG",
    ".aiff": "AIFF", ".aif": "AIFF",
    ".mp3": "MP3",
    ".m4a": "M4A",
    ".mov": "MOV",
    ".mp4": "MP4", ".m4v": "MP4",
    ".mkv": "MKV",
    ".webm": "MKV",
    ".avi": "AVI",
    ".flv": "FLV",
}

CATEGORY_OF_FORMAT = {name: category for name, category, _ in _SIGNATURES}

# Fallback: category guessed purely from extension, used when the header
# doesn't match any known signature (e.g. truncated/corrupt file) so the
# GUI can still route the file to a sensible settings tab.
_EXTENSION_CATEGORY_FALLBACK = {
    ext: CATEGORY_OF_FORMAT.get(fmt) for ext, fmt in EXTENSION_MAP.items()
}


def detect_format(path):
    """Return (format_name, category) based on file header, or (None, None)."""
    try:
        with open(path, "rb") as f:
            head = f.read(64)
    except OSError:
        return None, None
    for name, category, rules in _SIGNATURES:
        for rule in rules:
            if all(
                len(head) >= offset + len(magic) and head[offset:offset + len(magic)] == magic
                for offset, magic in rule
            ):
                return name, category
    return None, None


def expected_format_from_extension(path):
    """Return the format name that the extension implies, or None."""
    ext = Path(path).suffix.lower()
    return EXTENSION_MAP.get(ext)


def guess_category(path, detected_category):
    """Best-effort category for GUI routing: detected header first, then extension."""
    if detected_category:
        return detected_category
    ext = Path(path).suffix.lower()
    return _EXTENSION_CATEGORY_FALLBACK.get(ext)


def check_mismatch(path):
    """
    Inspect a file and report whether its extension matches its real content.

    Returns a dict:
        path       - original path
        detected   - detected format name, or None if unrecognized
        expected   - format implied by the extension, or None if unknown ext
        category   - best-effort category ("image"/"audio"/"video"/None)
        mismatch   - True if detected and expected formats disagree
    """
    detected, detected_category = detect_format(path)
    expected = expected_format_from_extension(path)
    mismatch = detected is not None and expected is not None and detected != expected
    # .mkv/.webm share a signature and can't be told apart from header bytes;
    # don't flag that pairing as a mismatch.
    if mismatch and {detected, expected} <= {"MKV", "WEBM"}:
        mismatch = False
    category = guess_category(path, detected_category)
    return {
        "path": path,
        "detected": detected,
        "expected": expected,
        "category": category,
        "mismatch": mismatch,
    }
