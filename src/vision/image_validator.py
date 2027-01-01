
"""
Image validation and preprocessing for industrial inspection.
"""

from pathlib import Path
from PIL import Image, ImageOps, UnidentifiedImageError


SUPPORTED_FORMATS = {"JPEG", "PNG", "WEBP"}

MAX_FILE_SIZE_MB = 15
MIN_IMAGE_DIMENSION = 64
MAX_IMAGE_DIMENSION = 8192


def validate_image(image_path: str | Path) -> dict:
    """
    Validate an uploaded image before sending it to the VLM.

    Returns:
        Dictionary containing validation status and metadata.
    """

    path = Path(image_path)

    if not path.exists():
        return {
            "valid": False,
            "error": "Image file does not exist."
        }

    if not path.is_file():
        return {
            "valid": False,
            "error": "Provided path is not a file."
        }

    file_size_mb = path.stat().st_size / (1024 * 1024)

    if file_size_mb > MAX_FILE_SIZE_MB:
        return {
            "valid": False,
            "error": f"Image exceeds {MAX_FILE_SIZE_MB} MB limit."
        }

    try:
        with Image.open(path) as image:

            image_format = image.format

            if image_format not in SUPPORTED_FORMATS:
                return {
                    "valid": False,
                    "error": f"Unsupported image format: {image_format}"
                }

            width, height = image.size

            if width < MIN_IMAGE_DIMENSION or height < MIN_IMAGE_DIMENSION:
                return {
                    "valid": False,
                    "error": "Image dimensions are too small."
                }

            if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
                return {
                    "valid": False,
                    "error": "Image dimensions exceed the supported limit."
                }

            # Verify that the image data can actually be decoded.
            image.verify()

        return {
            "valid": True,
            "format": image_format,
            "width": width,
            "height": height,
            "file_size_mb": round(file_size_mb, 2)
        }

    except (UnidentifiedImageError, OSError, ValueError) as error:
        return {
            "valid": False,
            "error": f"Invalid or corrupted image: {error}"
        }


def load_image(image_path: str | Path) -> Image.Image:
    """
    Load an image, apply EXIF orientation and convert it to RGB.

    Returns:
        A new RGB PIL Image object owned by the caller.
    """

    path = Path(image_path)

    with Image.open(path) as image:
        corrected_image = ImageOps.exif_transpose(image)
        return corrected_image.convert("RGB")
