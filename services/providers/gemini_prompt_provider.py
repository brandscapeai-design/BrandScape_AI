from __future__ import annotations

import json


PROMPT_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "creative_direction": {"type": "string"},
        "prompt": {"type": "string"},
        "negative_prompt": {"type": "string"},
    },
    "required": ["creative_direction", "prompt", "negative_prompt"],
    "additionalProperties": False,
}

SYSTEM_INSTRUCTION = """
You are a senior branding art director, commercial visual designer, and expert image-generation prompt engineer.
Analyze the user's brand brief and create a complete professional advertising visual direction, not a plain background.

Mandatory rules:
1. The output image must contain no visible text, words, letters, numbers, typography, slogans, brand names, logos, signatures, watermarks, random glyphs, or mock text blocks.
2. The visual must be complete and commercially polished, with a focal point, intentional hierarchy, lighting, depth, materials, atmosphere, and purposeful negative space for typography to be added later by a designer.
3. Enforce the exact color hierarchy: primary color 50%, secondary color 35%, accent color 15%. Never swap or reinterpret these roles.
4. Preserve the requested design format, visual style, text-space position, audience, objective, preferred elements, and forbidden elements.
5. When instructions are vague, intelligently select appropriate elements based on the industry and brand personality.
6. Do not invent business claims.
7. Write the main prompt and negative prompt entirely in English.
8. Write the creative direction in the same language used by the majority of the project input when possible.
9. Return only valid JSON matching the schema.
""".strip()


def generate_professional_prompt(project: dict, api_key: str, model_name: str = "gemini-3.6-flash") -> dict[str, str]:
    if not api_key or not api_key.strip():
        raise ValueError("API key is missing")

    from google import genai

    client = genai.Client(api_key=api_key.strip())
    project_json = json.dumps(project, ensure_ascii=False, indent=2)
    primary = project.get("primary_color", "#6C4CF1")
    secondary = project.get("secondary_color", "#F2C94C")
    accent = project.get("accent_color", "#22D3EE")

    user_input = f"""
Create a professional image-generation prompt from this project brief.

Exact color hierarchy:
- Primary {primary}: 50%
- Secondary {secondary}: 35%
- Accent {accent}: 15%

The image must be a complete advertising visual with absolutely no text embedded inside it.

Project data:
{project_json}
""".strip()

    interaction = client.interactions.create(
        model=model_name,
        system_instruction=SYSTEM_INSTRUCTION,
        input=user_input,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": PROMPT_RESPONSE_SCHEMA,
        },
        store=False,
    )

    if not interaction.output_text:
        raise RuntimeError("Empty prompt response")

    result = json.loads(interaction.output_text)
    for field in ("creative_direction", "prompt", "negative_prompt"):
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise ValueError(f"Missing field: {field}")

    color_lock = f"""
STRICT COLOR HIERARCHY:
Use {primary} as the primary color across approximately 50% of the composition.
Use {secondary} as the secondary color across approximately 35% of the composition.
Use {accent} only as an accent across approximately 15% of the composition.
Do not swap these roles or allow the accent color to dominate.
""".strip()

    no_text_lock = """
ABSOLUTE TEXT-FREE REQUIREMENT:
Create a complete professional advertising visual with no visible text, words, letters, numbers, typography, slogans, brand names, logos, signatures, watermarks, random glyphs, mock text, or placeholder writing anywhere in the image.
""".strip()

    result["prompt"] = f"{color_lock}\n\n{no_text_lock}\n\n{result['prompt'].strip()}"
    result["negative_prompt"] = (
        "No text, no words, no letters, no numbers, no typography, no logo, no watermark, "
        "no random glyphs, no mock text, no placeholder writing, no reversed color hierarchy, "
        "no incorrect color proportions, no plain unfinished background, "
        + result["negative_prompt"].strip().lstrip(", ")
    )
    return result
