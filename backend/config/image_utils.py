import logging
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

logger = logging.getLogger(__name__)


def optimize_image_to_webp(
    image_file,
    max_width: int = 1600,
    max_height: int = 1600,
    quality: int = 82,
) -> ContentFile | None:
    """Convert and resize an uploaded image to an optimized WebP ContentFile."""
    if not image_file:
        return None

    try:
        if hasattr(image_file, "seek"):
            image_file.seek(0)
        with Image.open(image_file) as img:
            if getattr(img, "is_animated", False):
                return None

            img = ImageOps.exif_transpose(img)
            if img.width > max_width or img.height > max_height:
                img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

            has_alpha = img.mode in ("RGBA", "LA") or (
                img.mode == "P" and "transparency" in img.info
            )
            target_mode = "RGBA" if has_alpha else "RGB"
            if img.mode != target_mode:
                img = img.convert(target_mode)

            buffer = BytesIO()
            img.save(buffer, format="WEBP", quality=quality, method=6)
    except (UnidentifiedImageError, OSError) as exc:
        logger.warning("Skipping WebP conversion for %s: %s", getattr(image_file, "name", "file"), exc)
        return None

    stem = Path(getattr(image_file, "name", "cover")).stem or "cover"
    return ContentFile(buffer.getvalue(), name=f"{stem}.webp")


def convert_image_field_to_webp(
    image_field,
    max_width: int = 1600,
    max_height: int = 1600,
    quality: int = 82,
) -> bool:
    """Convert an uncommitted Django ImageField file to WebP in place before saving."""
    if not image_field or getattr(image_field, "_committed", True):
        return False

    converted = optimize_image_to_webp(
        image_field.file,
        max_width=max_width,
        max_height=max_height,
        quality=quality,
    )
    if converted is None:
        return False

    image_field.save(converted.name, converted, save=False)
    return True
