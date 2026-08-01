from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GENERATED_IMAGES_DIR = PROJECT_ROOT / "generated_images"


class ImageStorageError(Exception):
    pass


def get_file_extension(content_type: str | None) -> str:
    value = (content_type or "").lower()
    if "jpeg" in value or "jpg" in value:
        return ".jpg"
    if "webp" in value:
        return ".webp"
    return ".png"


def save_image_from_url(image_url: str, project_id: int, content_type: str = "image/png") -> str:
    if not image_url or not image_url.strip():
        raise ValueError("Image URL is missing")
    GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    file_name = (
        f"project_{project_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_"
        f"{uuid4().hex[:8]}{get_file_extension(content_type)}"
    )
    absolute_path = GENERATED_IMAGES_DIR / file_name
    try:
        response = requests.get(image_url, timeout=120)
        response.raise_for_status()
        if not response.content:
            raise ImageStorageError("Downloaded image is empty")
        absolute_path.write_bytes(response.content)
    except (requests.RequestException, OSError) as error:
        raise ImageStorageError("Could not save the generated image") from error
    return absolute_path.relative_to(PROJECT_ROOT).as_posix()


def get_absolute_image_path(relative_path: str) -> Path:
    path = (PROJECT_ROOT / Path(relative_path)).resolve()
    root = PROJECT_ROOT.resolve()
    if root not in path.parents and path != root:
        raise ImageStorageError("Invalid image path")
    return path


def delete_local_image(relative_path: str) -> bool:
    if not relative_path:
        return False
    absolute_path = get_absolute_image_path(relative_path)
    if not absolute_path.exists():
        return False
    try:
        absolute_path.unlink()
    except OSError as error:
        raise ImageStorageError("Could not delete image file") from error
    return True
