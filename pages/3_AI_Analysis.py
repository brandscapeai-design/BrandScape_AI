from __future__ import annotations

import html

import streamlit as st

from database.db import get_all_projects, get_project_by_id
from database.prompt_db import save_project_prompt
from services.i18n import tr
from services.config import get_secret
from services.prompt_service import generate_smart_prompt
from services.ui import (
    combined_prompt,
    render_copy_button,
    render_empty_state,
    render_page_heading,
    render_prompt_skeleton,
    route_button,
)


render_page_heading(
    tr("Generate Prompt", "توليد البرومبت"),
    tr(
        "Turn a saved brand brief into one complete, production-ready image prompt with every visual direction and restriction in a single place.",
        "حوّل موجز البراند المحفوظ إلى برومبت واحد جاهز للتوليد يجمع جميع التوجيهات والقيود في مكان واحد.",
    ),
)

projects = get_all_projects()
if not projects:
    render_empty_state(
        tr("No project is available", "لا يوجد مشروع متاح"),
        tr("Create and save a project before generating a prompt.", "أنشئ مشروعًا واحفظه قبل توليد البرومبت."),
    )
    route_button(
        tr("Create a New Project", "إنشاء مشروع جديد"),
        "new-project",
        ":material/add_box:",
    )
    st.stop()

project_ids = [project["id"] for project in projects]
default_id = st.session_state.get("current_project_id")
index = project_ids.index(default_id) if default_id in project_ids else 0
selected_project_id = st.selectbox(
    tr("Choose a project", "اختر المشروع"),
    project_ids,
    index=index,
    format_func=lambda project_id: next(
        f"#{item['id']} — {item['company_name']}" for item in projects if item["id"] == project_id
    ),
)
selected_project = get_project_by_id(selected_project_id)

summary_col1, summary_col2, summary_col3 = st.columns(3)
with summary_col1:
    st.metric(tr("Company", "الشركة"), selected_project["company_name"])
with summary_col2:
    st.metric(tr("Primary color", "اللون الرئيسي"), selected_project.get("primary_color", ""))
with summary_col3:
    st.metric(tr("Design format", "نوع التصميم"), selected_project.get("design_type", ""))

skeleton_slot = st.empty()
if st.button(
    tr("Generate Prompt", "توليد البرومبت"),
    type="primary",
    icon=":material/auto_awesome:",
    use_container_width=True,
):
    render_prompt_skeleton(skeleton_slot)
    try:
        api_key = get_secret("GEMINI_API_KEY", "")
        model_name = get_secret("GEMINI_MODEL", "gemini-3.6-flash")
        result, _ = generate_smart_prompt(selected_project, api_key, model_name)
        prompt_id = save_project_prompt(
            project_id=selected_project_id,
            creative_direction=result["creative_direction"],
            main_prompt=result["prompt"],
            prohibition_prompt=result["negative_prompt"],
            prompt_source="smart_engine",
        )
        st.session_state["latest_prompt_result"] = {
            "prompt_id": prompt_id,
            "project_id": selected_project_id,
            **result,
        }
        st.session_state["current_project_id"] = selected_project_id
    except Exception:
        st.error(
            tr(
                "The prompt could not be generated. Please try again.",
                "تعذر توليد البرومبت. حاول مرة أخرى.",
            ),
            icon=":material/error:",
        )
    finally:
        skeleton_slot.empty()

latest = st.session_state.get("latest_prompt_result")
if latest and latest.get("project_id") == selected_project_id:
    st.success(
        tr(
            f"Prompt #{latest['prompt_id']} is ready and saved.",
            f"البرومبت رقم {latest['prompt_id']} جاهز ومحفوظ.",
        ),
        icon=":material/check_circle:",
    )
    with st.expander(tr("Creative direction", "الاتجاه الإبداعي"), expanded=False):
        st.write(latest.get("creative_direction", ""))

    final_prompt = combined_prompt(latest.get("prompt", ""), latest.get("negative_prompt", ""))
    st.markdown(f"### {tr('Final Prompt', 'البرومبت النهائي')}")
    st.markdown(
        f'<div class="bs-prompt-box">{html.escape(final_prompt)}</div>',
        unsafe_allow_html=True,
    )
    render_copy_button(final_prompt, f"copy_latest_prompt_{latest['prompt_id']}")
    route_button(
        tr("Continue to Generate Design", "الانتقال إلى توليد التصميم"),
        "generate-design",
        ":material/image:",
        primary=True,
    )
