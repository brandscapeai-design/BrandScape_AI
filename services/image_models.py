from __future__ import annotations


# Internal provider/model names stay in the backend. The interface only shows quality tiers.
IMAGE_MODELS = {
    "nano_banana_pro": {
        "model_id": "fal-ai/nano-banana-pro",
        "internal_name": "Nano Banana Pro",
        "tier_key": "standard",
    },
    "nano_banana_2": {
        "model_id": "fal-ai/nano-banana-2",
        "internal_name": "Nano Banana 2",
        "tier_key": "professional",
    },
    "gpt_image_2": {
        "model_id": "openai/gpt-image-2",
        "internal_name": "GPT Image 2",
        "tier_key": "advanced",
    },
}

QUALITY_TIERS = [
    {
        "key": "standard",
        "model_key": "nano_banana_pro",
        "name_en": "Standard",
        "name_ar": "القياسي",
        "description_en": "Reliable quality for straightforward visual concepts.",
        "description_ar": "جودة موثوقة للأفكار البصرية المباشرة.",
    },
    {
        "key": "professional",
        "model_key": "nano_banana_2",
        "name_en": "Professional",
        "name_ar": "الاحترافي",
        "description_en": "Balanced detail and prompt understanding for regular production.",
        "description_ar": "توازن قوي بين التفاصيل وفهم التعليمات للإنتاج المنتظم.",
    },
    {
        "key": "advanced",
        "model_key": "gpt_image_2",
        "name_en": "Advanced",
        "name_ar": "المتقدم",
        "description_en": "The default option for complex, high-detail commercial visuals.",
        "description_ar": "الخيار الافتراضي للتصاميم التجارية المعقدة وعالية التفاصيل.",
    },
]

DEFAULT_QUALITY_TIER = "advanced"


def get_image_model(model_key: str) -> dict:
    try:
        return IMAGE_MODELS[model_key]
    except KeyError as error:
        raise ValueError(f"Unknown image model: {model_key}") from error


def get_quality_tier(tier_key: str) -> dict:
    for tier in QUALITY_TIERS:
        if tier["key"] == tier_key:
            return tier
    raise ValueError(f"Unknown quality tier: {tier_key}")


def model_key_for_tier(tier_key: str) -> str:
    return get_quality_tier(tier_key)["model_key"]
