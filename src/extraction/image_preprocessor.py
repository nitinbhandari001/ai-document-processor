from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter


def preprocess_image(file_path: Path | str) -> Image.Image:
    """Convert image to grayscale + enhance contrast for better OCR."""
    img = Image.open(Path(file_path))
    img = img.convert("L")
    img = ImageEnhance.Contrast(img).enhance(2.0)
    img = img.filter(ImageFilter.SHARPEN)
    return img


def preprocess_image_bytes(data: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(data))
    img = img.convert("L")
    img = ImageEnhance.Contrast(img).enhance(2.0)
    img = img.filter(ImageFilter.SHARPEN)
    return img
