import json

from google import genai


# الشكل المطلوب من Gemini
PROMPT_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "creative_direction": {
            "type": "string",
            "description": (
                "ملخص عربي واضح يشرح الفكرة البصرية "
                "والاتجاه الإبداعي المقترح."
            )
        },
        "prompt": {
            "type": "string",
            "description": (
                "A complete professional English prompt "
                "for generating a branding background."
            )
        },
        "negative_prompt": {
            "type": "string",
            "description": (
                "An English list of unwanted visual elements."
            )
        }
    },
    "required": [
        "creative_direction",
        "prompt",
        "negative_prompt"
    ],
    "additionalProperties": False
}


SYSTEM_INSTRUCTION = """
You are a senior branding art director, commercial visual designer,
and expert AI image prompt engineer.

Your job is to analyze branding information written in Arabic,
English, or a mixture of both, and convert it into a precise
professional image-generation prompt.

Follow these rules carefully:

1. Understand the business, design objective, target audience,
   industry, and emotional message of the brand.

2. Do not translate the user's information mechanically.
   Convert it into a strong professional visual direction.

3. The primary brand color is always the dominant visual color.

4. The primary color must control approximately 70 to 80 percent
   of the visual composition.

5. The secondary brand color is only a supporting accent color.

6. The secondary color should occupy approximately 20 to 30 percent
   of the visual composition.

7. Never reverse, swap, or reinterpret the roles of the primary
   and secondary colors.

8. When the primary color is white or #ffffff, the overall canvas
   must remain predominantly white or refined off-white.

9. When the primary color is white, use the secondary color only
   for controlled accents, curves, shadows, gradients, borders,
   lighting details, or supporting visual elements.

10. Never make the secondary color the dominant background unless
    the user explicitly requests it.

11. The Arabic creative direction must clearly explain which color
    is dominant and which color is supporting.

12. The English image prompt must explicitly state the correct
    color hierarchy.

13. Preserve the requested design format, visual style,
    typography position, and prohibited elements.

14. When the user gives vague instructions such as "be creative"
    or "add suitable elements", intelligently choose visual elements
    based on the industry and brand personality.

15. Describe the composition, lighting, atmosphere, depth,
    materials, visual hierarchy, abstract forms, and negative space.

16. Keep clear negative space in the exact position requested
    by the user.

17. The main prompt must be written entirely in English.

18. The negative prompt must be written entirely in English.

19. The creative direction must be written in clear Arabic.

20. The generated image must be a background only.

21. Do not request visible text, words, letters, slogans,
    brand names, logos, signatures, or watermarks inside the image.

22. Avoid people and faces unless the user explicitly requests them.

23. Do not invent false claims about the company or its services.

24. Produce a commercially usable, polished, professional result.

25. Do not include explanations outside the required JSON response.
""".strip()


def generate_professional_prompt(
    project,
    api_key,
    model_name="gemini-3.6-flash"
):
    """
    إرسال معلومات المشروع إلى Gemini
    واستقبال اتجاه إبداعي وPrompt احترافي.
    """

    if not api_key or not api_key.strip():
        raise ValueError(
            "Gemini API key is missing."
        )

    client = genai.Client(
        api_key=api_key
    )

    project_json = json.dumps(
        project,
        ensure_ascii=False,
        indent=2
    )

    primary_color = project.get(
        "primary_color",
        "Not specified"
    )

    secondary_color = project.get(
        "secondary_color",
        "Not specified"
    )

    user_input = f"""
Analyze the following branding project carefully.

Create a professional visual direction and a detailed
image-generation prompt for a high-quality commercial
branding background.

IMPORTANT COLOR RULE:

The dominant primary color is:
{primary_color}

The supporting secondary color is:
{secondary_color}

The primary color must dominate approximately 70 to 80 percent
of the visual composition.

The secondary color must only support approximately 20 to 30 percent
of the visual composition.

Never reverse these two color roles.

If the primary color is white or #ffffff, create a predominantly
white or refined off-white background.

In that case, use the secondary color only for controlled accents,
curves, shadows, subtle gradients, borders, and supporting details.

Do not use the secondary color as the main background.

The user may enter vague instructions such as:
"add suitable elements" or "be creative".

When this happens, intelligently select suitable visual elements
based on the industry, target audience, brand personality,
design objective, and visual style.

Do not ignore any restriction entered by the user.

Project information:

{project_json}
""".strip()

    interaction = client.interactions.create(
        model=model_name,
        system_instruction=SYSTEM_INSTRUCTION,
        input=user_input,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": PROMPT_RESPONSE_SCHEMA
        },
        store=False
    )

    if not interaction.output_text:
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    result = json.loads(
        interaction.output_text
    )

    required_fields = [
        "creative_direction",
        "prompt",
        "negative_prompt"
    ]

    for field in required_fields:
        value = result.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"Gemini response is missing: {field}"
            )

      # قفل نهائي للألوان نضيفه نحن تلقائيًا
    color_lock = f"""
STRICT COLOR HIERARCHY:

Use {primary_color} as the dominant visual color across approximately
70 to 80 percent of the composition.

Use {secondary_color} only as a supporting accent across approximately
20 to 30 percent of the composition.

Do not reverse these roles.

If the primary color is white or #ffffff, keep the overall background
predominantly white or refined off-white.

Never use the secondary color as the dominant background.
""".strip()

    result["prompt"] = (
        color_lock
        + "\n\n"
        + result["prompt"].strip()
    )

    strict_prohibition = (
        "DO NOT USE ANY OF THE FOLLOWING UNDER ANY CIRCUMSTANCES:"
    )

    result["negative_prompt"] = (
        strict_prohibition
        + "\n\n"
        + result["negative_prompt"].strip().rstrip(",")
        + ", reversed color hierarchy"
        + ", secondary brand color used as dominant background"
        + ", incorrect brand colors"
    )

    return result