"""
Utility functions for image validation and processing.
"""

import base64
import io
from typing import Optional

import numpy as np
from PIL import Image
from fastapi import UploadFile

# Maximum file size: 10MB
MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024

# Allowed MIME types
ALLOWED_MIME_TYPES: set[str] = {"image/jpeg", "image/png"}

# Allowed extensions
ALLOWED_EXTENSIONS: set[str] = {".jpg", ".jpeg", ".png"}


async def validate_image(file: UploadFile) -> Image.Image:
    """
    Validate uploaded file is a valid JPEG/PNG image within size limits.

    Args:
        file: The uploaded file from the request.

    Returns:
        PIL Image object if validation passes.

    Raises:
        ValueError: If validation fails with a descriptive error message.
    """
    # Check file extension first so we can gracefully handle missing MIME types
    filename: str = file.filename or "unknown"
    extension: str = ""
    if "." in filename:
        extension = f".{filename.rsplit('.', 1)[1].lower()}"

    if extension and extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Invalid file extension: '{extension}'. "
            f"Accepted formats: JPEG (.jpg, .jpeg) and PNG (.png)."
        )

    # Check MIME type (allow common unknown/octet-stream from some file pickers)
    mime_type: str = file.content_type or ""
    mime_ok: bool = mime_type in ALLOWED_MIME_TYPES
    generic_mime: bool = mime_type in {"", "application/octet-stream"}

    if not mime_ok and not generic_mime:
        raise ValueError(
            f"Invalid file type: '{file.content_type}'. "
            f"Please upload a JPEG or PNG image."
        )

    # Read file content
    content: bytes = await file.read()

    # Check file size
    file_size: int = len(content)
    if file_size == 0:
        raise ValueError("The uploaded file is empty. Please upload a valid image.")

    if file_size > MAX_FILE_SIZE_BYTES:
        size_mb: float = file_size / (1024 * 1024)
        raise ValueError(
            f"File size ({size_mb:.1f}MB) exceeds the maximum allowed size of 10MB. "
            f"Please upload a smaller image."
        )

    # Try to open as image
    try:
        image: Image.Image = Image.open(io.BytesIO(content))
        image.verify()
        # Re-open after verify (verify() can leave the file in a bad state)
        image = Image.open(io.BytesIO(content))
        image.load()
    except Exception:
        raise ValueError(
            "The uploaded file could not be read as a valid image. "
            "Please ensure it is a valid JPEG or PNG file."
        )

    # Convert to RGB if necessary
    if image.mode != "RGB":
        image = image.convert("RGB")

    # Validate this looks like a chest X-ray, not random wallpaper
    if not _is_chest_xray(image):
        raise ValueError(
            "The uploaded image does not appear to be a chest X-ray. "
            "Please upload a medical chest X-ray image (JPEG or PNG)."
        )

    return image


def _is_chest_xray(image: Image.Image) -> bool:
    """
    Heuristic check to detect if image is a chest X-ray or a random image.
    
    Chest X-rays have distinctive characteristics:
    - Predominantly grayscale (low saturation, high brightness uniformity)
    - Medical imaging patterns (smooth gradients, specific structure)
    - Typical aspect ratio for chest X-rays (portrait: height >= width * 0.9)
    
    Args:
        image: PIL Image object converted to RGB
        
    Returns:
        True if image appears to be a chest X-ray, False otherwise
    """
    try:
        # Resize for analysis
        img_array: np.ndarray = np.array(image.resize((224, 224)))
        
        # Check grayscale-ness: chest X-rays are grayscale
        # Calculate R, G, B channel variance - should be low for X-rays
        r = img_array[:, :, 0].astype(float)
        g = img_array[:, :, 1].astype(float)
        b = img_array[:, :, 2].astype(float)
        
        # RGB channels should be very similar for grayscale X-rays
        rg_diff = np.mean(np.abs(r - g))
        rb_diff = np.mean(np.abs(r - b))
        gb_diff = np.mean(np.abs(g - b))
        avg_channel_diff = (rg_diff + rb_diff + gb_diff) / 3.0
        
        # Grayscale image: channel differences should be < 15 on average
        # Wallpaper/colored images typically have > 25
        is_grayscale = avg_channel_diff < 20
        
        # Check for low saturation using RGB max/min
        # saturation = (max - min) / max for each pixel
        rgb_max = np.maximum(np.maximum(r, g), b)
        rgb_min = np.minimum(np.minimum(r, g), b)
        
        # Avoid division by zero
        saturation = np.zeros_like(rgb_max)
        nonzero_mask = rgb_max > 0
        saturation[nonzero_mask] = (rgb_max[nonzero_mask] - rgb_min[nonzero_mask]) / rgb_max[nonzero_mask]
        
        avg_saturation = np.mean(saturation)
        
        # X-rays should have very low saturation (< 0.15)
        # Colored images typically have > 0.3
        is_low_saturation = avg_saturation < 0.20
        
        # Check aspect ratio: chest X-rays are typically portrait (H >= W * 0.85)
        width, height = image.size
        aspect_ratio = height / max(width, 1)
        is_portrait = aspect_ratio >= 0.85
        
        # Brightness check: X-rays should have moderate to high brightness
        # (medical images are well-exposed)
        brightness = np.mean(img_array) / 255.0
        is_bright_enough = brightness > 0.25  # Not too dark
        
        # Image should be relatively large (at least 100x100 after resize)
        # but this is already checked in preprocessing
        
        # Decision logic:
        # Strong indicators: grayscale + low saturation + portrait aspect
        # Wallpapers typically fail multiple checks
        checks_passed = sum([
            is_grayscale,
            is_low_saturation,
            is_portrait,
            is_bright_enough
        ])
        
        # Require at least 3 of 4 checks to pass
        # This allows some flexibility while rejecting obvious non-medical images
        return checks_passed >= 3
        
    except Exception:
        # If analysis fails, allow the image to proceed
        # (validation error will be caught earlier)
        return True


def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
    """
    Convert a PIL Image to a base64-encoded string.

    Args:
        image: PIL Image object.
        format: Image format for encoding (default: PNG).

    Returns:
        Base64-encoded string of the image.
    """
    buffer: io.BytesIO = io.BytesIO()
    image.save(buffer, format=format)
    buffer.seek(0)
    encoded: str = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return encoded


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in bytes to a human-readable string.

    Args:
        size_bytes: File size in bytes.

    Returns:
        Formatted string (e.g., '2.5 MB').
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
