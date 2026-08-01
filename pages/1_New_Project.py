from __future__ import annotations

import streamlit as st

from database.db import save_project
from services.forms import render_project_fields, validate_project_data
from services.i18n import tr
from services.ui import render_page_heading, route_button


render_page_heading(
    tr("Create a New Project", "إنشاء مشروع جديد"),
    tr(
        "Build a detailed brand brief that the platform will use to generate one professional prompt and a complete text-free design.",
        "أنشئ موجز براند دقيقًا تستخدمه المنصة لتوليد برومبت احترافي وتصميم متكامل بدون نص.",
    ),
)

with st.form("new_project_form", clear_on_submit=False):
    project_data = render_project_fields("new_project")
    st.divider()
    submitted = st.form_submit_button(
        tr("Save Project", "حفظ المشروع"),
        type="primary",
        icon=":material/save:",
        use_container_width=True,
    )

if submitted:
    errors = validate_project_data(project_data)
    if errors:
        for error in errors:
            st.error(error, icon=":material/error:")
    else:
        try:
            project_id = save_project(project_data)
            st.session_state["current_project_id"] = project_id
            st.success(
                tr(
                    f"Project #{project_id} was saved successfully.",
                    f"تم حفظ المشروع رقم {project_id} بنجاح.",
                ),
                icon=":material/check_circle:",
            )
            action_col1, action_col2 = st.columns(2)
            with action_col1:
                route_button(
                    tr("Generate its prompt", "توليد البرومبت للمشروع"),
                    "generate-prompt",
                    ":material/auto_awesome:",
                )
            with action_col2:
                route_button(
                    tr("Open Project History & Edit", "فتح سجل المشاريع والتعديل"),
                    "projects",
                    ":material/folder_open:",
                )
        except Exception:
            st.error(
                tr(
                    "The project could not be saved. Please try again.",
                    "تعذر حفظ المشروع. حاول مرة أخرى.",
                ),
                icon=":material/error:",
            )
