import requests


FAL_MODELS_URL = "https://api.fal.ai/v1/models"


class FalPlatformError(Exception):
    """
    خطأ خاص بالاتصال بمنصة fal.ai.
    """
    pass


def build_authorization_header(api_key):
    """
    تجهيز مفتاح fal بالشكل المطلوب في الطلب.
    """

    if not api_key or not api_key.strip():
        raise ValueError(
            "FAL_KEY is missing."
        )

    clean_key = api_key.strip()

    # منع تكرار كلمة Key إذا كانت موجودة أصلًا
    if clean_key.lower().startswith("key "):
        return clean_key

    return f"Key {clean_key}"


def test_fal_connection(api_key):
    """
    اختبار مفتاح fal.ai وقراءة عينة من
    موديلات توليد الصور النشطة.
    """

    authorization = build_authorization_header(
        api_key
    )

    headers = {
        "Authorization": authorization
    }

    parameters = {
        "limit": 5,
        "category": "text-to-image",
        "status": "active"
    }

    try:
        response = requests.get(
            FAL_MODELS_URL,
            headers=headers,
            params=parameters,
            timeout=20
        )

    except requests.RequestException as error:
        raise FalPlatformError(
            f"Could not connect to fal.ai: {error}"
        ) from error

    try:
        response_data = response.json()

    except ValueError as error:
        raise FalPlatformError(
            "fal.ai returned an invalid response."
        ) from error

    if response.status_code != 200:
        error_message = response_data.get(
            "error",
            response_data
        )

        raise FalPlatformError(
            f"fal.ai connection failed "
            f"with status {response.status_code}: "
            f"{error_message}"
        )

    models = response_data.get(
        "models",
        []
    )

    model_results = []

    for model in models:
        metadata = model.get(
            "metadata",
            {}
        )

        model_results.append(
            {
                "endpoint_id": model.get(
                    "endpoint_id",
                    "Unknown"
                ),
                "display_name": metadata.get(
                    "display_name",
                    "Unknown model"
                ),
                "category": metadata.get(
                    "category",
                    "Unknown"
                ),
                "status": metadata.get(
                    "status",
                    "Unknown"
                )
            }
        )

    return {
        "connected": True,
        "models": model_results,
        "has_more": response_data.get(
            "has_more",
            False
        )
    }