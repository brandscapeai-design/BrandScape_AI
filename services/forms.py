from __future__ import annotations

import streamlit as st

from services.i18n import tr
from services.options import (
    BRAND_PERSONALITIES,
    DESIGN_TYPES,
    INDUSTRIES,
    TEXT_POSITIONS,
    VISUAL_STYLES,
    form_options,
    label_for,
    normalize_value,
)
from services.ui import render_color_ratio


def _value(project: dict | None, name: str, default=""):
    return (project or {}).get(name, default)


def render_project_fields(prefix: str, project: dict | None = None) -> dict:
    st.markdown(f"### {tr('Company information', 'معلومات الشركة')}")
    company_name = st.text_input(
        tr("Company name", "اسم الشركة"),
        value=_value(project, "company_name"),
        placeholder=tr("Example: Nova Cosmetics", "مثال: Nova Cosmetics"),
        key=f"{prefix}_company_name",
    )

    current_industry = normalize_value(INDUSTRIES, _value(project, "industry", "food"), "food")
    industry_values = form_options(INDUSTRIES, current_industry)
    industry = st.selectbox(
        tr("Industry", "مجال الشركة"),
        industry_values,
        index=industry_values.index(current_industry),
        format_func=lambda value: label_for(INDUSTRIES, value),
        key=f"{prefix}_industry",
    )

    company_offer = st.text_area(
        tr("What does the company offer?", "ماذا تقدم الشركة؟"),
        value=_value(project, "company_offer") or _value(project, "company_description"),
        placeholder=tr(
            "Describe the products or services the company provides.",
            "اكتب المنتجات أو الخدمات التي تقدمها الشركة.",
        ),
        height=105,
        key=f"{prefix}_company_offer",
    )
    company_advantage = st.text_area(
        tr("What makes the company different?", "ما الذي يميز الشركة؟"),
        value=_value(project, "company_advantage"),
        placeholder=tr(
            "Explain the main competitive advantage or point of difference.",
            "اشرح الميزة التنافسية أو نقطة الاختلاف الأساسية.",
        ),
        height=105,
        key=f"{prefix}_company_advantage",
    )
    audience_perception = st.text_area(
        tr("How should the audience perceive the brand?", "كيف تريد أن يراك الجمهور؟"),
        value=_value(project, "audience_perception"),
        placeholder=tr(
            "Example: premium, trustworthy, modern and caring.",
            "مثال: فاخر، موثوق، عصري ويهتم بالعميل.",
        ),
        height=105,
        key=f"{prefix}_audience_perception",
    )
    target_audience = st.text_area(
        tr("Target audience", "الفئة المستهدفة"),
        value=_value(project, "target_audience"),
        placeholder=tr(
            "Describe age range, interests, location or customer type.",
            "حدّد العمر والاهتمامات والموقع أو نوع العميل.",
        ),
        height=95,
        key=f"{prefix}_target_audience",
    )

    st.divider()
    st.markdown(f"### {tr('Design information', 'معلومات التصميم')}")

    current_design_type = normalize_value(DESIGN_TYPES, _value(project, "design_type", "instagram_post"), "instagram_post")
    design_type_values = form_options(DESIGN_TYPES, current_design_type)
    design_type = st.selectbox(
        tr("Design format", "نوع التصميم"),
        design_type_values,
        index=design_type_values.index(current_design_type),
        format_func=lambda value: label_for(DESIGN_TYPES, value),
        key=f"{prefix}_design_type",
    )
    design_goal = st.text_area(
        tr("Design objective", "هدف التصميم"),
        value=_value(project, "design_goal"),
        placeholder=tr(
            "Example: launch a product, promote a service or announce an offer.",
            "مثال: إطلاق منتج، الترويج لخدمة أو الإعلان عن عرض.",
        ),
        height=95,
        key=f"{prefix}_design_goal",
    )

    current_personalities = [
        normalize_value(BRAND_PERSONALITIES, item, item)
        for item in _value(project, "brand_personality", [])
    ]
    personality_values = form_options(BRAND_PERSONALITIES)
    for item in current_personalities:
        if item not in personality_values:
            personality_values.insert(0, item)
    brand_personality = st.multiselect(
        tr("Brand personality", "شخصية البراند"),
        personality_values,
        default=[item for item in current_personalities if item in personality_values],
        format_func=lambda value: label_for(BRAND_PERSONALITIES, value),
        key=f"{prefix}_brand_personality",
    )

    current_style = normalize_value(VISUAL_STYLES, _value(project, "visual_style", "modern"), "modern")
    style_values = form_options(VISUAL_STYLES, current_style)
    visual_style = st.selectbox(
        tr("Visual style", "الأسلوب البصري المطلوب"),
        style_values,
        index=style_values.index(current_style),
        format_func=lambda value: label_for(VISUAL_STYLES, value),
        key=f"{prefix}_visual_style",
    )

    st.divider()
    st.markdown(f"### {tr('Colors and composition', 'الألوان والتكوين')}")
    color_col1, color_col2, color_col3 = st.columns(3)
    with color_col1:
        primary_color = st.color_picker(
            tr("Primary color", "اللون الرئيسي"),
            _value(project, "primary_color", "#6C4CF1"),
            key=f"{prefix}_primary_color",
        )
        render_color_ratio(primary_color, tr("Primary", "الرئيسي"), 50)
    with color_col2:
        secondary_color = st.color_picker(
            tr("Secondary color", "اللون الثانوي"),
            _value(project, "secondary_color", "#F2C94C"),
            key=f"{prefix}_secondary_color",
        )
        render_color_ratio(secondary_color, tr("Secondary", "الثانوي"), 35)
    with color_col3:
        accent_color = st.color_picker(
            tr("Accent color", "لون إبراز الملامح"),
            _value(project, "accent_color", "#22D3EE"),
            key=f"{prefix}_accent_color",
        )
        render_color_ratio(accent_color, tr("Accent", "الإبراز"), 15)

    current_position = normalize_value(TEXT_POSITIONS, _value(project, "text_position", "flexible"), "flexible")
    position_values = form_options(TEXT_POSITIONS, current_position)
    text_position = st.selectbox(
        tr("Negative space for later typography", "مساحة إضافة النص لاحقًا"),
        position_values,
        index=position_values.index(current_position),
        format_func=lambda value: label_for(TEXT_POSITIONS, value),
        key=f"{prefix}_text_position",
    )
    required_elements = st.text_area(
        tr("Preferred visual elements", "عناصر يُفضّل وجودها"),
        value=_value(project, "required_elements"),
        placeholder=tr(
            "Example: soft lighting, product platform, refined curves or abstract forms.",
            "مثال: إضاءة ناعمة، منصة للمنتج، منحنيات راقية أو أشكال تجريدية.",
        ),
        height=95,
        key=f"{prefix}_required_elements",
    )
    forbidden_elements = st.text_area(
        tr("Elements to avoid", "عناصر يجب تجنبها"),
        value=_value(project, "forbidden_elements"),
        placeholder=tr(
            "The platform always blocks text, logos and watermarks. Add any extra restrictions here.",
            "المنصة تمنع النصوص والشعارات والعلامات المائية تلقائيًا. أضف أي قيود أخرى هنا.",
        ),
        height=95,
        key=f"{prefix}_forbidden_elements",
    )
    additional_notes = st.text_area(
        tr("Additional creative notes", "ملاحظات إبداعية إضافية"),
        value=_value(project, "additional_notes"),
        placeholder=tr("Add any other useful direction.", "أضف أي توجيهات أخرى مفيدة."),
        height=90,
        key=f"{prefix}_additional_notes",
    )

    return {
        "company_name": company_name,
        "industry": industry,
        "company_offer": company_offer,
        "company_advantage": company_advantage,
        "audience_perception": audience_perception,
        "target_audience": target_audience,
        "design_type": design_type,
        "design_goal": design_goal,
        "brand_personality": brand_personality,
        "visual_style": visual_style,
        "primary_color": primary_color,
        "secondary_color": secondary_color,
        "accent_color": accent_color,
        "text_position": text_position,
        "required_elements": required_elements,
        "forbidden_elements": forbidden_elements,
        "additional_notes": additional_notes,
    }


def validate_project_data(data: dict) -> list[str]:
    errors = []
    if not data["company_name"].strip():
        errors.append(tr("Company name is required.", "اسم الشركة مطلوب."))
    if not data["company_offer"].strip():
        errors.append(tr("Please explain what the company offers.", "اكتب ماذا تقدم الشركة."))
    if not data["company_advantage"].strip():
        errors.append(tr("Please explain what makes the company different.", "اكتب ما الذي يميز الشركة."))
    if not data["audience_perception"].strip():
        errors.append(tr("Please describe the desired audience perception.", "اكتب كيف تريد أن يراك الجمهور."))
    return errors
