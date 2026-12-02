from pathlib import Path
from uuid import uuid4
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


# Storage configuration
STORAGE_ROOT = Path(__file__).resolve().parent.parent / "storage"

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


# Validate and store an image
def save_image(
    content: bytes,
    category: str,
    dimensions: tuple[int, int] = (512, 512),
):

    if category not in {"learners"}:
        raise ValueError("Invalid storage category.")

    try:
        with Image.open(BytesIO(content)) as source:
            if source.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported image format.")

            if source.width * source.height > 100_000_000:
                raise ValueError("Image exceeds safe processing dimensions.")

            image = ImageOps.exif_transpose(source).convert("RGB")
            image.thumbnail(dimensions, Image.Resampling.LANCZOS)

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ValueError("Invalid image file.")

    # Create storage directory
    directory = STORAGE_ROOT / category
    directory.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    filename = f"{uuid4().hex}.webp"

    image.save(
        directory / filename,
        format="WEBP",
        quality=90,
    )

    return f"/api/storage/{category}/{filename}"

# Delete a stored learner image
def delete_image(image_path: str | None):
    if not image_path:
        return

    prefix = "/api/storage/learners/"

    if not image_path.startswith(prefix):
        return

    filename = image_path.removeprefix(prefix)

    # Prevent deletion outside the learner image directory
    if Path(filename).name != filename:
        return

    if not filename.endswith(".webp"):
        return

    path = STORAGE_ROOT / "learners" / filename
    path.unlink(missing_ok=True)