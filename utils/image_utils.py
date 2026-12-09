import base64
from io import BytesIO
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from config.settings import SUPPORTED_IMAGE_TYPES

MIME_BY_EXT = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

def validate_and_encode_image(
    image_bytes: bytes,
    filename: str,
    declared_mime: str | None,
    max_size_mb: int,
) -> tuple[str, str]:
    if not image_bytes:
        raise ValueError("The uploaded file is empty.")
    if len(image_bytes) > max_size_mb * 1024 * 1024:
        raise ValueError(f"Image exceeds the {max_size_mb} MB size limit.")
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_IMAGE_TYPES:
        raise ValueError("Unsupported image type. Upload JPG, PNG, or WEBP.")
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError):
        raise ValueError("The uploaded file is not a valid image.")
    mime_type = MIME_BY_EXT.get(extension, declared_mime or "image/jpeg")
    return base64.b64encode(image_bytes).decode("ascii"), mime_type
