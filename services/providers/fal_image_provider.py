import os

import fal_client

from services.image_models import get_image_model


# تحويل النسب إلى أبعاد مناسبة لـ GPT Image 2
GPT_IMAGE_SIZES = {
    "1:1": {
        "width": 1024,
        "height": 1024
    },
    "4:5": {
        "width": 1024,
        "height": 1280
    },
    "5:4": {
        "width": 1280,
        "height": 1024
    },
    "9:16": {
        "width": 1024,
        "height": 1792
    },
    "16:9": {
        "width": 1792,
        "height": 1024
    },
    "3:4": {
        "width": 960,
        "height": 1280
    },
    "4:3": {
        "width": 1280,
        "height": 960
    },
    "2:3": {
        "width": 1024,
        "height": 1536
    },
    "3:2": {
        "width": 1536,
        "height": 1024
    }
}


NANO_BANANA_ASPECT_RATIOS = {
    "1:1",
    "4:5",
    "5:4",
    "9:16",
    "16:9",
    "3:4",
    "4:3",
    "2:3",
    "3:2",
    "21:9"
}


class FalImageGenerationError(Exception):
    """
    خطأ خاص بعملية توليد الصور عبر fal.ai.
    """
    pass


def build_final_prompt(
    main_prompt,
    prohibition_prompt
):
    """
    دمج البرومبت الرئيسي مع برومبت الموانع.

    الموديلات الحالية لا تستخدم حقلًا منفصلًا
    باسم negative_prompt، لذلك ندمج الموانع
    داخل الطلب النهائي بصيغة واضحة وقطعية.
    """

    if not main_prompt or not main_prompt.strip():
        raise ValueError(
            "Main prompt is missing."
        )

    final_prompt = main_prompt.strip()

    if prohibition_prompt and prohibition_prompt.strip():
        final_prompt += (
            "\n\n"
            "MANDATORY PROHIBITIONS:\n"
            "The following restrictions are absolute. "
            "Do not ignore, reinterpret, or violate them.\n\n"
            + prohibition_prompt.strip()
        )

    return final_prompt


def build_model_arguments(
    model_key,
    final_prompt,
    aspect_ratio="1:1"
):
    """
    تجهيز الإعدادات المناسبة لكل موديل.
    """

    if model_key in {
        "nano_banana_2",
        "nano_banana_pro"
    }:
        if aspect_ratio not in NANO_BANANA_ASPECT_RATIOS:
            raise ValueError(
                f"Unsupported aspect ratio "
                f"for Nano Banana: {aspect_ratio}"
            )

        return {
            "prompt": final_prompt,
            "num_images": 1,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
            "safety_tolerance": "4",
            "resolution": "1K",
            "limit_generations": True
        }

    if model_key == "gpt_image_2":
        image_size = GPT_IMAGE_SIZES.get(
            aspect_ratio
        )

        if image_size is None:
            raise ValueError(
                f"Unsupported aspect ratio "
                f"for GPT Image 2: {aspect_ratio}"
            )

        return {
            "prompt": final_prompt,
            "image_size": image_size,
            "quality": "medium",
            "num_images": 1,
            "output_format": "png"
        }

    raise ValueError(
        f"Unsupported image model: {model_key}"
    )


def generate_image(
    fal_key,
    model_key,
    main_prompt,
    prohibition_prompt,
    aspect_ratio="1:1"
):
    """
    إرسال طلب توليد صورة إلى fal.ai
    وإرجاع النتيجة بشكل موحد.
    """

    if not fal_key or not fal_key.strip():
        raise ValueError(
            "FAL_KEY is missing."
        )

    # قراءة معلومات الموديل من الملف المركزي
    model = get_image_model(
        model_key
    )

    # تجهيز البرومبت النهائي
    final_prompt = build_final_prompt(
        main_prompt=main_prompt,
        prohibition_prompt=prohibition_prompt
    )

    # تجهيز إعدادات الموديل
    arguments = build_model_arguments(
        model_key=model_key,
        final_prompt=final_prompt,
        aspect_ratio=aspect_ratio
    )

    # fal-client يقرأ المفتاح من متغير البيئة
    os.environ["FAL_KEY"] = fal_key.strip()

    try:
        result = fal_client.subscribe(
            model["model_id"],
            arguments=arguments,
            with_logs=True,
            client_timeout=300
        )

    except Exception as error:
        raise FalImageGenerationError(
            f"fal.ai image generation failed: {error}"
        ) from error

    if not isinstance(result, dict):
        raise FalImageGenerationError(
            "fal.ai returned an invalid result."
        )

    images = result.get(
        "images",
        []
    )

    if not images:
        raise FalImageGenerationError(
            "fal.ai did not return any images."
        )

    first_image = images[0]

    image_url = first_image.get(
        "url"
    )

    if not image_url:
        raise FalImageGenerationError(
            "The generated image URL is missing."
        )

    return {
        "model_key": model_key,
        "model_id": model["model_id"],
        "model_name": model["display_name"],
        "aspect_ratio": aspect_ratio,
        "image_url": image_url,
        "width": first_image.get("width"),
        "height": first_image.get("height"),
        "content_type": first_image.get(
            "content_type",
            "image/png"
        ),
        "final_prompt": final_prompt,
        "raw_result": result
    }