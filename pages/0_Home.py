from __future__ import annotations

from pathlib import Path

import streamlit as st

from services.i18n import tr
from services.ui import (
    PROJECT_ROOT,
    icon_svg,
    image_to_data_uri,
    render_section_title,
)


# =========================================================
# Hero
# =========================================================

hero_uri = image_to_data_uri(PROJECT_ROOT / "assets" / "hero_visual.svg")

hero_title = tr(
    "Create the complete visual.",
    "صمّم المشهد البصري المتكامل.",
)

hero_highlight = tr(
    "Add the words later.",
    "وأضف النص لاحقًا.",
)

hero_description = tr(
    (
        "Turn a brand brief into a polished advertising visual with intentional "
        "composition, controlled brand colors and clear typography space — "
        "without any embedded text."
    ),
    (
        "حوّل موجز البراند إلى تصميم إعلاني احترافي بتكوين مدروس وألوان مضبوطة "
        "ومساحة واضحة للكتابة لاحقًا، بدون أي نص داخل التصميم."
    ),
)

start_project_label = tr(
    "Start a New Project",
    "ابدأ مشروعًا جديدًا",
)

generate_design_label = tr(
    "Generate a Design",
    "ولّد تصميمًا",
)

hero_html = (
    f'<section class="bs-hero" style="background-image:url(\'{hero_uri}\')">'
    '<div class="bs-hero-content">'
    '<div class="bs-hero-kicker">BrandScape AI Creative Studio</div>'
    f'<h1>{hero_title}<br><span>{hero_highlight}</span></h1>'
    f'<p>{hero_description}</p>'
    '<div class="bs-hero-actions">'
    f'<a class="bs-hero-button" href="./new-project" target="_self">'
    f'{start_project_label}'
    '</a>'
    f'<a class="bs-hero-button secondary" href="./generate-design" target="_self">'
    f'{generate_design_label}'
    '</a>'
    '</div>'
    '</div>'
    '</section>'
)

st.markdown(hero_html, unsafe_allow_html=True)


# =========================================================
# Examples
# =========================================================

render_section_title(
    "01",
    tr(
        "From Text-Free Visual to Final Artwork",
        "من التصميم بدون نص إلى النسخة النهائية",
    ),
    tr(
        (
            "Each generated visual branches into a final Arabic version "
            "and a final English version."
        ),
        (
            "كل تصميم مولّد يتفرع إلى نسخة نهائية عربية "
            "ونسخة نهائية إنجليزية."
        ),
    ),
)

examples_dir = Path(PROJECT_ROOT) / "assets" / "examples"


def build_example_image(path: Path, label: str) -> str:
    if path.exists():
        image_uri = image_to_data_uri(path)
        content = f'<img src="{image_uri}" alt="{label}">'
    else:
        placeholder = tr(
            "Add the example image here",
            "أضف صورة المثال هنا",
        )

        content = (
            '<div class="bs-example-placeholder">'
            f'{placeholder}'
            '</div>'
        )

    return (
        '<div class="bs-example-item">'
        f'<div class="bs-example-label">{label}</div>'
        f'<div class="bs-example-frame">{content}</div>'
        '</div>'
    )


for example_number in (1, 2):
    arabic_design = build_example_image(
        examples_dir / f"example_{example_number}_ar.png",
        tr(
            "Final Arabic Design",
            "التصميم النهائي بالعربي",
        ),
    )

    text_free_design = build_example_image(
        examples_dir / f"example_{example_number}_base.png",
        tr(
            "AI Text-Free Design",
            "التصميم المولّد بدون نص",
        ),
    )

    english_design = build_example_image(
        examples_dir / f"example_{example_number}_en.png",
        tr(
            "Final English Design",
            "التصميم النهائي بالإنجليزي",
        ),
    )

    example_html = (
        '<div class="bs-example-block">'
        '<div class="bs-example-flow">'
        f'{arabic_design}'
        f'<div class="bs-flow-arrow reverse">'
        f'{icon_svg("arrow", 28)}'
        '</div>'
        f'{text_free_design}'
        '<div class="bs-flow-arrow">'
        f'{icon_svg("arrow", 28)}'
        '</div>'
        f'{english_design}'
        '</div>'
        '</div>'
    )

    st.markdown(
        example_html,
        unsafe_allow_html=True,
    )


# =========================================================
# Workflow
# =========================================================

render_section_title(
    "02",
    tr(
        "A Clear Creative Workflow",
        "مسار إبداعي واضح",
    ),
    tr(
        (
            "Move from the company brief to a production-ready visual "
            "through a focused sequence."
        ),
        (
            "انتقل من معلومات الشركة إلى تصميم جاهز "
            "بخطوات مركزة وواضحة."
        ),
    ),
)

workflow_cards = [
    {
        "icon": "brief",
        "title": tr(
            "Structured Brand Brief",
            "موجز براند منظم",
        ),
        "description": tr(
            (
                "Capture the offer, competitive advantage, audience perception, "
                "format and visual direction."
            ),
            (
                "اجمع ما تقدمه الشركة وميزتها والانطباع المطلوب "
                "والمقاس والاتجاه البصري."
            ),
        ),
    },
    {
        "icon": "prompt",
        "title": tr(
            "One Professional Prompt",
            "برومبت احترافي واحد",
        ),
        "description": tr(
            (
                "Generate one complete prompt that combines the visual direction "
                "and every restriction."
            ),
            (
                "ولّد برومبتًا واحدًا يجمع الاتجاه البصري "
                "وجميع القيود."
            ),
        ),
    },
    {
        "icon": "palette",
        "title": tr(
            "Controlled Color Hierarchy",
            "توزيع ألوان مضبوط",
        ),
        "description": tr(
            (
                "Primary 50%, secondary 35%, and accent 15% "
                "for a balanced brand composition."
            ),
            (
                "الرئيسي 50% والثانوي 35% ولون الإبراز 15% "
                "لتكوين متوازن."
            ),
        ),
    },
    {
        "icon": "image",
        "title": tr(
            "Complete Text-Free Visual",
            "تصميم متكامل بدون نص",
        ),
        "description": tr(
            (
                "Produce a polished commercial composition ready for final "
                "typography and brand content."
            ),
            (
                "أنشئ تكوينًا تجاريًا احترافيًا جاهزًا "
                "لإضافة النص وهوية البراند لاحقًا."
            ),
        ),
    },
]

workflow_cards_html = "".join(
    (
        '<article class="bs-card">'
        f'<div class="bs-card-icon">{icon_svg(card["icon"], 23)}</div>'
        f'<h3>{card["title"]}</h3>'
        f'<p>{card["description"]}</p>'
        '</article>'
    )
    for card in workflow_cards
)

st.markdown(
    f'<div class="bs-card-grid">{workflow_cards_html}</div>',
    unsafe_allow_html=True,
)


# =========================================================
# Plans
# =========================================================

render_section_title(
    "03",
    tr(
        "Simple Monthly Plans",
        "خطط شهرية بسيطة",
    ),
    tr(
        "Choose the plan that fits your creative workload.",
        "اختر الخطة المناسبة لحجم عملك الإبداعي.",
    ),
)

plans = [
    {
        "name": tr(
            "Free",
            "مجاني",
        ),
        "price": "$0",
        "note": tr(
            "Explore the core workflow.",
            "جرّب مسار العمل الأساسي.",
        ),
        "action": tr(
            "Your current plan",
            "خطتك الحالية",
        ),
        "current": True,
        "featured": False,
    },
    {
        "name": tr(
            "Professional",
            "الاحترافي",
        ),
        "price": "$15",
        "note": tr(
            "For regular individual use.",
            "للاستخدام الفردي المنتظم.",
        ),
        "action": tr(
            "Subscribe now",
            "اشترك الآن",
        ),
        "current": False,
        "featured": True,
    },
    {
        "name": tr(
            "Advanced",
            "المتقدم",
        ),
        "price": "$35",
        "note": tr(
            "For growing creative production.",
            "للإنتاج الإبداعي المتنامي.",
        ),
        "action": tr(
            "Subscribe now",
            "اشترك الآن",
        ),
        "current": False,
        "featured": False,
    },
]

monthly_label = tr(
    "/ month",
    "/ شهريًا",
)

plan_cards = []

for plan in plans:
    card_class = "bs-plan-card"

    if plan["featured"]:
        card_class += " featured"

    action_class = "bs-plan-action"

    if plan["current"]:
        action_class += " current"

    monthly_text = monthly_label if plan["price"] != "$0" else ""

    plan_cards.append(
        (
            f'<article class="{card_class}">'
            f'<h3>{plan["name"]}</h3>'
            '<div class="bs-plan-price">'
            f'{plan["price"]}'
            f'<small>{monthly_text}</small>'
            '</div>'
            f'<div class="bs-plan-note">{plan["note"]}</div>'
            f'<div class="{action_class}">{plan["action"]}</div>'
            '</article>'
        )
    )

st.markdown(
    f'<div class="bs-plan-grid">{"".join(plan_cards)}</div>',
    unsafe_allow_html=True,
)


# =========================================================
# Footer
# =========================================================

footer_text = tr(
    "Complete visuals. No embedded typography.",
    "تصاميم متكاملة بدون كتابة داخلية.",
)

footer_html = (
    '<footer class="bs-footer">'
    '<span>© 2026 BrandScape AI</span>'
    f'<span>{footer_text}</span>'
    '</footer>'
)

st.markdown(
    footer_html,
    unsafe_allow_html=True,
)