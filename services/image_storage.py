from datetime import datetime
from pathlib import Path
from uuid import uuid4

import requests


# مسار مجلد المشروع الرئيسي
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# المجلد الذي ستُحفظ الصور داخله
GENERATED_IMAGES_DIR = (
    PROJECT_ROOT
    / "generated_images"
)


class ImageStorageError(Exception):
    """
    خطأ خاص بتنزيل أو حذف الصورة المحلية.
    """
    pass


def get_file_extension(content_type):
    """
    تحديد امتداد الصورة حسب نوع الملف.
    """
    content_type = (
        content_type
        or ""
    ).lower()

    if "jpeg" in content_type:
        return ".jpg"

    if "webp" in content_type:
        return ".webp"

    return ".png"


def save_image_from_url(
    image_url,
    project_id,
    content_type="image/png"
):
    """
    تنزيل الصورة من رابط fal.ai
    وحفظها داخل مجلد generated_images.
    """

    if not image_url or not image_url.strip():
        raise ValueError(
            "Image URL is missing."
        )

    # إنشاء المجلد إذا لم يكن موجودًا
    GENERATED_IMAGES_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    extension = get_file_extension(
        content_type
    )

    current_time = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    unique_part = uuid4().hex[:8]

    file_name = (
        f"project_{project_id}_"
        f"{current_time}_"
        f"{unique_part}"
        f"{extension}"
    )

    absolute_path = (
        GENERATED_IMAGES_DIR
        / file_name
    )

    try:
        response = requests.get(
            image_url,
            timeout=120
        )

        response.raise_for_status()

    except requests.RequestException as error:
        raise ImageStorageError(
            f"Could not download generated image: {error}"
        ) from error

    if not response.content:
        raise ImageStorageError(
            "The downloaded image file is empty."
        )

    try:
        absolute_path.write_bytes(
            response.content
        )

    except OSError as error:
        raise ImageStorageError(
            f"Could not save image locally: {error}"
        ) from error

    # نخزن مسارًا نسبيًا حتى يبقى المشروع قابلًا للنقل
    relative_path = absolute_path.relative_to(
        PROJECT_ROOT
    )

    return relative_path.as_posix()


def get_absolute_image_path(relative_path):
    """
    تحويل المسار المحفوظ في قاعدة البيانات
    إلى مسار كامل داخل الجهاز.
    """
    return (
        PROJECT_ROOT
        / Path(relative_path)
    )


def delete_local_image(relative_path):
    """
    حذف ملف الصورة من مجلد generated_images.
    """

    if not relative_path:
        return False

    absolute_path = get_absolute_image_path(
        relative_path
    )

    if not absolute_path.exists():
        return False

    try:
        absolute_path.unlink()

    except OSError as error:
        raise ImageStorageError(
            f"Could not delete image file: {error}"
        ) from error

    return True