from __future__ import annotations

import html

import streamlit as st

from database.db import get_all_projects
from database.prompt_db import delete_prompt, get_prompts_by_project_id
from services.i18n import tr
from services.ui import combined_prompt, render_copy_button, render_empty_state, render_page_heading, route_button


render_page_heading(
    tr("Prompt History", "سجل البرومبتات"),
    tr(
        "Open every saved prompt in one unified field, copy it, or remove an outdated version.",
        "افتح كل برومبت محفوظ داخل خانة موحدة وانسخه أو احذف النسخ القديمة.",
    ),
)

projects = get_all_projects()
if not projects:
    render_empty_state(
        tr("No projects yet", "لا توجد مشاريع بعد"),
        tr("Create a project first.", "أنشئ مشروعًا أولًا."),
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
prompts = get_prompts_by_project_id(selected_project_id)

if not prompts:
    render_empty_state(
        tr("No prompts for this project", "لا توجد برومبتات لهذا المشروع"),
        tr("Generate the first prompt from the saved project brief.", "ولّد أول برومبت من موجز المشروع المحفوظ."),
    )
    route_button(
        tr("Generate Prompt", "توليد البرومبت"),
        "generate-prompt",
        ":material/auto_awesome:",
    )
    st.stop()

st.caption(tr(f"{len(prompts)} saved prompt(s)", f"عدد البرومبتات المحفوظة: {len(prompts)}"))
for prompt in prompts:
    with st.expander(
        tr(
            f"Prompt #{prompt['id']} — {prompt['created_at']}",
            f"برومبت #{prompt['id']} — {prompt['created_at']}",
        )
    ):
        if prompt.get("creative_direction"):
            st.markdown(f"**{tr('Creative direction', 'الاتجاه الإبداعي')}**")
            st.write(prompt["creative_direction"])
        final_prompt = combined_prompt(prompt.get("main_prompt", ""), prompt.get("prohibition_prompt", ""))
        st.markdown(
            f'<div class="bs-prompt-box">{html.escape(final_prompt)}</div>',
            unsafe_allow_html=True,
        )
        render_copy_button(final_prompt, f"copy_history_prompt_{prompt['id']}")
        confirm = st.checkbox(
            tr("Confirm deletion", "تأكيد الحذف"),
            key=f"confirm_prompt_delete_{prompt['id']}",
        )
        if st.button(
            tr("Delete Prompt", "حذف البرومبت"),
            key=f"delete_prompt_{prompt['id']}",
            icon=":material/delete:",
            disabled=not confirm,
            use_container_width=True,
        ):
            if delete_prompt(prompt["id"]):
                latest = st.session_state.get("latest_prompt_result")
                if latest and latest.get("prompt_id") == prompt["id"]:
                    st.session_state.pop("latest_prompt_result", None)
                st.success(tr("Prompt deleted.", "تم حذف البرومبت."))
                st.rerun()
            else:
                st.error(tr("Prompt could not be deleted.", "تعذر حذف البرومبت."))
