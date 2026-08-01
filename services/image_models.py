IMAGE_MODELS = {
    "nano_banana_2": {
        "display_name": "Nano Banana 2",
        "model_id": "fal-ai/nano-banana-2",
        "tier": "متوازن",
        "description": (
            "موديل سريع وقوي لفهم التعليمات "
            "وتوليد خلفيات احترافية."
        )
    },

    "gpt_image_2": {
        "display_name": "GPT Image 2",
        "model_id": "openai/gpt-image-2",
        "tier": "احترافي",
        "description": (
            "موديل احترافي بفهم قوي للتكوين "
            "والتفاصيل والتعليمات المعقدة."
        )
    },

    "nano_banana_pro": {
        "display_name": "Nano Banana Pro",
        "model_id": "fal-ai/nano-banana-pro",
        "tier": "Premium",
        "description": (
            "موديل عالي الجودة للمشاهد المركبة "
            "والنتائج النهائية الدقيقة."
        )
    }
}


def get_all_image_models():
    """
    إرجاع جميع موديلات الصور المتاحة.
    """
    return IMAGE_MODELS


def get_image_model(model_key):
    """
    قراءة معلومات موديل واحد باستخدام مفتاحه.
    """
    model = IMAGE_MODELS.get(model_key)

    if model is None:
        raise ValueError(
            f"Unknown image model: {model_key}"
        )

    return model