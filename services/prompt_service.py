from __future__ import annotations

from services.options import (
    BRAND_PERSONALITIES,
    DESIGN_TYPES,
    INDUSTRIES,
    TEXT_POSITIONS,
    VISUAL_STYLES,
    label_for,
    personality_labels,
)


def _clean(value, fallback="Not specified") -> str:
    if isinstance(value, list):
        value = ", ".join(str(item) for item in value if item)
    value = str(value or "").strip()
    return value or fallback


def build_fallback_prompt(project: dict) -> dict[str, str]:
    """Create a strong local prompt when the remote prompt service is unavailable."""
    primary = _clean(project.get("primary_color"), "#6C4CF1")
    secondary = _clean(project.get("secondary_color"), "#F2C94C")
    accent = _clean(project.get("accent_color"), "#22D3EE")
    personality = ", ".join(personality_labels(project.get("brand_personality", []))) or "professional"

    industry = label_for(INDUSTRIES, project.get("industry", ""))
    design_type = label_for(DESIGN_TYPES, project.get("design_type", ""))
    visual_style = label_for(VISUAL_STYLES, project.get("visual_style", ""))
    text_position = label_for(TEXT_POSITIONS, project.get("text_position", ""))

    prompt = f"""
Create a complete, premium, commercially usable advertising visual for the brand {_clean(project.get('company_name'))} in the {industry} industry.

Business context:
- What the company offers: {_clean(project.get('company_offer'))}
- Competitive advantage: {_clean(project.get('company_advantage'))}
- Desired audience perception: {_clean(project.get('audience_perception'))}
- Target audience: {_clean(project.get('target_audience'))}
- Design objective: {_clean(project.get('design_goal'))}

Creative direction:
Use a {visual_style} visual language with a {personality} brand personality. Build a complete advertising composition rather than a plain background. Include a clear focal area, intentional visual hierarchy, professional lighting, refined depth, controlled materials, balanced abstract or industry-relevant elements, and a polished commercial finish. Preserve clear negative space for later typography at: {text_position}. Output format: {design_type}.

Strict color hierarchy:
- Primary color {primary}: approximately 50% of the composition and the dominant visual foundation.
- Secondary color {secondary}: approximately 35% of the composition as the supporting color.
- Accent color {accent}: approximately 15% of the composition, used only to emphasize important visual details.
Never swap these roles. Keep the ratio visually recognizable and balanced.

Preferred elements: {_clean(project.get('required_elements'))}
Additional notes: {_clean(project.get('additional_notes'))}

The result must look like a finished professional ad visual ready for a designer to add typography later. Do not generate any text inside the image.
""".strip()

    negative = f"""
No visible text, no words, no letters, no numbers, no typography, no slogans, no brand name, no logo, no watermark, no signature, no random glyphs, no distorted writing, no placeholder text, no UI elements, no mock text blocks, no reversed color hierarchy, no incorrect color proportions, no unfinished background-only composition, no low-resolution details, no clutter, no amateur layout. Avoid these user-specified elements: {_clean(project.get('forbidden_elements'), 'none beyond the universal restrictions')}.
""".strip()

    creative_direction = (
        f"Complete text-free commercial visual using {primary} at 50%, "
        f"{secondary} at 35%, and {accent} at 15%, with negative space at {text_position}."
    )

    return {
        "creative_direction": creative_direction,
        "prompt": prompt,
        "negative_prompt": negative,
    }


def generate_smart_prompt(project: dict, api_key: str | None, model_name: str | None = None) -> tuple[dict[str, str], bool]:
    """Return (result, used_remote_service). Provider imports are lazy for stable app startup."""
    if not api_key:
        return build_fallback_prompt(project), False

    try:
        from services.providers.gemini_prompt_provider import generate_professional_prompt

        result = generate_professional_prompt(
            project=project,
            api_key=api_key,
            model_name=model_name or "gemini-3.6-flash",
        )
        return result, True
    except Exception:
        return build_fallback_prompt(project), False
