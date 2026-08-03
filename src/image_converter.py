"""
Image format conversion using Pillow.
"""

from PIL import Image

LOSSLESS_IMAGE_FORMATS = {"PNG", "BMP", "TIFF", "GIF", "ICO"}
# WEBP straddles both: it has a genuine lossless mode (see webp_lossless option).

PIL_FORMAT_MAP = {
    "JPEG": "JPEG",
    "PNG": "PNG",
    "BMP": "BMP",
    "GIF": "GIF",
    "TIFF": "TIFF",
    "WEBP": "WEBP",
    "ICO": "ICO",
}

EXT_FOR_FORMAT = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "BMP": ".bmp",
    "GIF": ".gif",
    "TIFF": ".tiff",
    "WEBP": ".webp",
    "ICO": ".ico",
}

TARGET_FORMATS = list(PIL_FORMAT_MAP.keys())


def is_lossless(target_format: str, webp_lossless: bool = False) -> bool:
    if target_format == "WEBP":
        return webp_lossless
    return target_format in LOSSLESS_IMAGE_FORMATS


def convert_image(
    src_path: str,
    dst_path: str,
    target_format: str,
    quality: int = 90,
    png_compress_level: int = 6,
    webp_lossless: bool = False,
) -> None:
    """Convert src_path to dst_path in target_format. Raises on failure."""
    fmt = PIL_FORMAT_MAP[target_format]
    with Image.open(src_path) as img:
        img.load()
        save_kwargs = {}

        if fmt == "JPEG":
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            save_kwargs["quality"] = int(quality)
            save_kwargs["optimize"] = True

        elif fmt == "PNG":
            save_kwargs["compress_level"] = int(png_compress_level)

        elif fmt == "WEBP":
            save_kwargs["quality"] = int(quality)
            save_kwargs["lossless"] = bool(webp_lossless)

        elif fmt == "GIF":
            if img.mode not in ("P", "L"):
                img = img.convert("P", palette=Image.ADAPTIVE)

        elif fmt == "ICO":
            # Pillow needs explicit sizes for ICO; use the source size (capped).
            w, h = img.size
            size = min(max(w, h), 256)
            save_kwargs["sizes"] = [(size, size)]

        img.save(dst_path, format=fmt, **save_kwargs)
