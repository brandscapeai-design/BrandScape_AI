def clean_value(value, default_text="Not specified"):
    """
    تنظيف القيمة قبل إضافتها إلى الـ Prompt.
    """
    if value is None:
        return default_text

    if isinstance(value, str) and not value.strip():
        return default_text

    return value


def build_background_prompt(project):
    """
    بناء Prompt احترافي لخلفية براندنج
    اعتمادًا على بيانات المشروع.
    """

    personalities = project.get("brand_personality", [])

    if personalities:
        personality_text = ", ".join(personalities)
    else:
        personality_text = "Professional and brand-appropriate"

    company_name = clean_value(
        project.get("company_name")
    )

    industry = clean_value(
        project.get("industry")
    )

    company_description = clean_value(
        project.get("company_description")
    )

    target_audience = clean_value(
        project.get("target_audience")
    )

    design_type = clean_value(
        project.get("design_type")
    )

    design_goal = clean_value(
        project.get("design_goal")
    )

    visual_style = clean_value(
        project.get("visual_style")
    )

    primary_color = clean_value(
        project.get("primary_color")
    )

    secondary_color = clean_value(
        project.get("secondary_color")
    )

    text_position = clean_value(
        project.get("text_position")
    )

    required_elements = clean_value(
        project.get("required_elements")
    )

    forbidden_elements = clean_value(
        project.get("forbidden_elements")
    )

    additional_notes = clean_value(
        project.get("additional_notes")
    )

    prompt = f"""
Create a high-quality professional branding background.

Brand name:
{company_name}

Industry:
{industry}

Company description:
{company_description}

Target audience:
{target_audience}

Design format:
{design_type}

Design objective:
{design_goal}

Brand personality:
{personality_text}

Visual style:
{visual_style}

Primary brand color:
{primary_color}

Secondary brand color:
{secondary_color}

Composition requirements:
Create a visually balanced composition suitable for professional branding.
Keep clear negative space for typography in this position:
{text_position}

Preferred visual elements:
{required_elements}

Additional creative notes:
{additional_notes}

Important output requirements:
Background only.
No written words.
No logos.
No watermarks.
No random letters.
No distorted text.
Professional commercial design quality.
Clean composition.
High visual hierarchy.
Suitable for adding typography and brand content later.
High resolution.
""".strip()

    negative_prompt = f"""
text, words, letters, typography, logo, watermark,
signature, low resolution, blurry image, distorted shapes,
bad composition, visual clutter, poor lighting,
unprofessional design, low quality, pixelation,
unwanted objects, {forbidden_elements}
""".strip()

    return {
        "prompt": prompt,
        "negative_prompt": negative_prompt
    }