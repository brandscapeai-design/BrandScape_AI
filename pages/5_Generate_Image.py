from __future__ import annotations

import html

import streamlit as st

from database.db import get_all_projects
from database.image_db import save_generated_image
from database.prompt_db import get_prompts_by_project_id
from services.i18n import get_language, tr
from services.config import get_secret
from services.image_models import DEFAULT_QUALITY_TIER, QUALITY_TIERS, get_quality_tier, model_key_for_tier
from services.image_storage import get_absolute_image_path, save_image_from_url
from services.options import ASPECT_RATIOS
from services.ui import (
    combined_prompt,
    render_copy_button,
    render_empty_state,
    render_image_skeleton,
    render_page_heading,
    route_button,
)


render_page_heading(
    tr("Generate Design", "توليد التصميم"),
    tr(
        "Choose a saved prompt, select the quality level, and generate a complete professional visual without embedded text.",
        "اختر برومبتًا محفوظًا وحدد مستوى الجودة ثم ولّد تصميمًا احترافيًا متكاملًا بدون نص داخلي.",
    ),
)

projects = get_all_projects()
if not projects:
    render_empty_state(
        tr("No project is available", "لا يوجد مشروع متاح"),
        tr("Create a project and generate its prompt first.", "أنشئ مشروعًا وولّد البرومبت الخاص به أولًا."),
    )
    st.stop()

project_ids = [project["id"] for project in projects]
default_project_id = st.session_state.get("current_project_id")
project_index = project_ids.index(default_project_id) if default_project_id in project_ids else 0
selected_project_id = st.selectbox(
    tr("Choose a project", "اختر المشروع"),
    project_ids,
    index=project_index,
    format_func=lambda project_id: next(
        f"#{item['id']} — {item['company_name']}" for item in projects if item["id"] == project_id
    ),
)
st.session_state["current_project_id"] = selected_project_id

prompts = get_prompts_by_project_id(selected_project_id)
if not prompts:
    render_empty_state(
        tr("This project has no prompt", "لا يوجد برومبت لهذا المشروع"),
        tr("Generate a prompt before creating the design.", "ولّد برومبتًا قبل إنشاء التصميم."),
    )
    route_button(
        tr("Generate Prompt", "توليد البرومبت"),
        "generate-prompt",
        ":material/auto_awesome:",
    )
    st.stop()

prompt_ids = [prompt["id"] for prompt in prompts]
latest_prompt = st.session_state.get("latest_prompt_result")
default_prompt_id = latest_prompt.get("prompt_id") if latest_prompt else prompt_ids[0]
prompt_index = prompt_ids.index(default_prompt_id) if default_prompt_id in prompt_ids else 0
selected_prompt_id = st.selectbox(
    tr("Choose a saved prompt", "اختر برومبتًا محفوظًا"),
    prompt_ids,
    index=prompt_index,
    format_func=lambda prompt_id: next(
        tr(
            f"Prompt #{item['id']} — {item['created_at']}",
            f"برومبت #{item['id']} — {item['created_at']}",
        )
        for item in prompts
        if item["id"] == prompt_id
    ),
)
selected_prompt = next(item for item in prompts if item["id"] == selected_prompt_id)
final_prompt = combined_prompt(selected_prompt["main_prompt"], selected_prompt["prohibition_prompt"])

with st.expander(tr("Prompt preview", "معاينة البرومبت"), expanded=False):
    st.markdown(f'<div class="bs-prompt-box">{html.escape(final_prompt)}</div>', unsafe_allow_html=True)
    render_copy_button(final_prompt, f"copy_generation_prompt_{selected_prompt_id}")

st.markdown(f"### {tr('Quality level', 'مستوى الجودة')}")
tier_keys = [tier["key"] for tier in QUALITY_TIERS]
default_tier_index = tier_keys.index(DEFAULT_QUALITY_TIER)
selected_tier = st.radio(
    tr("Generation quality", "جودة التوليد"),
    tier_keys,
    index=default_tier_index,
    horizontal=True,
    format_func=lambda key: (
        get_quality_tier(key)["name_ar"] if get_language() == "ar" else get_quality_tier(key)["name_en"]
    ),
    label_visibility="collapsed",
)
tier_data = get_quality_tier(selected_tier)
st.caption(tier_data["description_ar"] if get_language() == "ar" else tier_data["description_en"])

aspect_ratio = st.selectbox(
    tr("Aspect ratio", "نسبة الأبعاد"),
    ASPECT_RATIOS,
    index=0,
)

skeleton_slot = st.empty()
if st.button(
    tr("Generate Design", "توليد التصميم"),
    type="primary",
    icon=":material/image:",
    use_container_width=True,
):
    render_image_skeleton(skeleton_slot)
    try:
        from services.providers.fal_image_provider import generate_image

        fal_key = get_secret("FAL_KEY", "")
        model_key = model_key_for_tier(selected_tier)
        result = generate_image(
            fal_key=fal_key,
            model_key=model_key,
            main_prompt=selected_prompt["main_prompt"],
            prohibition_prompt=selected_prompt["prohibition_prompt"],
            aspect_ratio=aspect_ratio,
        )
        relative_path = save_image_from_url(
            result["image_url"],
            project_id=selected_project_id,
            content_type=result.get("content_type", "image/png"),
        )
        image_id = save_generated_image(
            project_id=selected_project_id,
            prompt_id=selected_prompt_id,
            model_key=result["model_key"],
            model_id=result["model_id"],
            model_name=result["model_name"],
            aspect_ratio=aspect_ratio,
            image_path=relative_path,
            original_url=result.get("image_url"),
            width=result.get("width"),
            height=result.get("height"),
            content_type=result.get("content_type"),
        )
        st.session_state["latest_generation"] = {
            "image_id": image_id,
            "project_id": selected_project_id,
            "prompt_id": selected_prompt_id,
            "image_path": relative_path,
            "aspect_ratio": aspect_ratio,
            "content_type": result.get("content_type", "image/png"),
            "width": result.get("width"),
            "height": result.get("height"),
        }
    except Exception:
        st.error(
            tr(
                "The design could not be generated. Check your service key and try again.",
                "تعذر توليد التصميم. تحقق من مفتاح الخدمة وحاول مرة أخرى.",
            ),
            icon=":material/error:",
        )
    finally:
        skeleton_slot.empty()

latest_generation = st.session_state.get("latest_generation")
if latest_generation and latest_generation.get("project_id") == selected_project_id:
    image_path = get_absolute_image_path(latest_generation["image_path"])
    if image_path.exists():
        st.success(
            tr(
                f"Design #{latest_generation['image_id']} is ready and saved.",
                f"التصميم رقم {latest_generation['image_id']} جاهز ومحفوظ.",
            ),
            icon=":material/check_circle:",
        )
        preview_col, details_col = st.columns([1.45, 1], gap="large")
        with preview_col:
            st.image(str(image_path), use_container_width=True)
        with details_col:
            st.markdown(f"### {tr('Design details', 'تفاصيل التصميم')}")
            st.write(f"**{tr('Aspect ratio', 'نسبة الأبعاد')}:** {latest_generation['aspect_ratio']}")
            width = latest_generation.get("width")
            height = latest_generation.get("height")
            if width and height:
                st.write(f"**{tr('Dimensions', 'الأبعاد')}:** {width} × {height}")
            image_bytes = image_path.read_bytes()
            st.download_button(
                tr("Download Design", "تنزيل التصميم"),
                data=image_bytes,
                file_name=image_path.name,
                mime=latest_generation.get("content_type", "image/png"),
                icon=":material/download:",
                use_container_width=True,
            )
            route_button(
                tr("Open Image Library", "فتح مكتبة الصور"),
                "image-library",
                ":material/photo_library:",
            )
