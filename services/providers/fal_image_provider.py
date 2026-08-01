from __future__ import annotations

import os

from services.image_models import get_image_model


GPT_IMAGE_SIZES = {
    "1:1": {"width": 1024, "height": 1024},
    "4:5": {"width": 1024, "height": 1280},
    "5:4": {"width": 1280, "height": 1024},
    "9:16": {"width": 1024, "height": 1792},
    "16:9": {"width": 1792, "height": 1024},
    "3:4": {"width": 960, "height": 1280},
    "4:3": {"width": 1280, "height": 960},
    "2:3": {"width": 1024, "height": 1536},
    "3:2": {"width": 1536, "height": 1024},
}
NANO_BANANA_ASPECT_RATIOS = set(GPT_IMAGE_SIZES) | {"21:9"}


class ImageGenerationError(Exception):
    pass


def build_final_prompt(main_prompt: str, prohibition_prompt: str) -> str:
    if not main_prompt or not main_prompt.strip():
        raise ValueError("Main prompt is missing")
    final_prompt = main_prompt.strip()
    if prohibition_prompt and prohibition_prompt.strip():
        final_prompt += (
            "\n\nMANDATORY RESTRICTIONS:\n"
            "These restrictions are absolute and must not be ignored.\n"
            + prohibition_prompt.strip()
        )
    return final_prompt


def build_model_arguments(model_key: str, final_prompt: str, aspect_ratio: str = "1:1") -> dict:
    if model_key in {"nano_banana_2", "nano_banana_pro"}:
        if aspect_ratio not in NANO_BANANA_ASPECT_RATIOS:
            raise ValueError(f"Unsupported aspect ratio: {aspect_ratio}")
        return {
            "prompt": final_prompt,
            "num_images": 1,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
            "safety_tolerance": "4",
            "resolution": "1K",
            "limit_generations": True,
        }
    if model_key == "gpt_image_2":
        if aspect_ratio not in GPT_IMAGE_SIZES:
            raise ValueError(f"Unsupported aspect ratio: {aspect_ratio}")
        return {
            "prompt": final_prompt,
            "image_size": GPT_IMAGE_SIZES[aspect_ratio],
            "quality": "medium",
            "num_images": 1,
            "output_format": "png",
        }
    raise ValueError(f"Unsupported image model: {model_key}")


def generate_image(fal_key: str, model_key: str, main_prompt: str, prohibition_prompt: str, aspect_ratio: str = "1:1") -> dict:
    if not fal_key or not fal_key.strip():
        raise ValueError("Image service key is missing")

    import fal_client

    model = get_image_model(model_key)
    final_prompt = build_final_prompt(main_prompt, prohibition_prompt)
    arguments = build_model_arguments(model_key, final_prompt, aspect_ratio)
    os.environ["FAL_KEY"] = fal_key.strip()

    try:
        result = fal_client.subscribe(
            model["model_id"],
            arguments=arguments,
            with_logs=False,
            client_timeout=300,
        )
    except Exception as error:
        raise ImageGenerationError("Image generation failed") from error

    if not isinstance(result, dict) or not result.get("images"):
        raise ImageGenerationError("No image was returned")
    first_image = result["images"][0]
    if not first_image.get("url"):
        raise ImageGenerationError("Generated image URL is missing")

    return {
        "model_key": model_key,
        "model_id": model["model_id"],
        "model_name": model["internal_name"],
        "aspect_ratio": aspect_ratio,
        "image_url": first_image["url"],
        "width": first_image.get("width"),
        "height": first_image.get("height"),
        "content_type": first_image.get("content_type", "image/png"),
        "final_prompt": final_prompt,
    }
