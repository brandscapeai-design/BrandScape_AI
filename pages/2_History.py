from __future__ import annotations

import html

import streamlit as st

from database.db import delete_project, get_all_projects, update_project
from database.image_db import get_images_by_project_id
from services.forms import render_project_fields, validate_project_data
from services.i18n import tr
from services.image_storage import delete_local_image
from services.options import (
    DESIGN_TYPES,
    INDUSTRIES,
    TEXT_POSITIONS,
    VISUAL_STYLES,
    label_for,
    personality_labels,
)
from services.ui import render_color_ratio, render_empty_state, render_page_heading, route_button


render_page_heading(
    tr("Project History & Edit", "سجل المشاريع والتعديل"),
    tr(
        "Review every saved project, edit it directly here, or remove it when it is no longer needed.",
        "راجع جميع المشاريع المحفوظة وعدّل أي مشروع من نفس الصفحة أو احذفه عند عدم الحاجة إليه.",
    ),
)

projects = get_all_projects()
if not projects:
    render_empty_state(
        tr("No projects yet", "لا توجد مشاريع بعد"),
        tr("Create your first project to begin the workflow.", "أنشئ مشروعك الأول لبدء مسار العمل."),
    )
    route_button(
        tr("Create a New Project", "إنشاء مشروع جديد"),
        "new-project",
        ":material/add_box:",
    )
    st.stop()

st.caption(tr(f"{len(projects)} saved project(s)", f"عدد المشاريع المحفوظة: {len(projects)}"))

for project in projects:
    project_id = project["id"]
    editing = st.session_state.get("editing_project_id") == project_id
    title = tr(
        f"Project #{project_id} — {project['company_name']}",
        f"مشروع #{project_id} — {project['company_name']}",
    )

    with st.expander(title, expanded=editing):
        if editing:
            with st.form(f"edit_project_form_{project_id}"):
                edited_data = render_project_fields(f"edit_{project_id}", project)
                save_col, cancel_col = st.columns(2)
                with save_col:
                    save_changes = st.form_submit_button(
                        tr("Save Changes", "حفظ التعديلات"),
                        type="primary",
                        icon=":material/save:",
                        use_container_width=True,
                    )
                with cancel_col:
                    cancel_edit = st.form_submit_button(
                        tr("Cancel", "إلغاء"),
                        icon=":material/close:",
                        use_container_width=True,
                    )

            if cancel_edit:
                st.session_state.pop("editing_project_id", None)
                st.rerun()

            if save_changes:
                errors = validate_project_data(edited_data)
                if errors:
                    for error in errors:
                        st.error(error, icon=":material/error:")
                else:
                    if update_project(project_id, edited_data):
                        st.session_state.pop("editing_project_id", None)
                        st.success(
                            tr("Project updated successfully.", "تم تعديل المشروع بنجاح."),
                            icon=":material/check_circle:",
                        )
                        st.rerun()
                    else:
                        st.error(tr("No changes were saved.", "لم يتم حفظ أي تعديل."))
            continue

        info_left, info_right = st.columns([1.45, 1])
        with info_left:
            st.markdown(
                f"""
                <div class="bs-meta-grid">
                    <div class="bs-meta-item"><small>{tr('Industry', 'المجال')}</small><strong>{html.escape(label_for(INDUSTRIES, project.get('industry', '')))}</strong></div>
                    <div class="bs-meta-item"><small>{tr('Design format', 'نوع التصميم')}</small><strong>{html.escape(label_for(DESIGN_TYPES, project.get('design_type', '')))}</strong></div>
                    <div class="bs-meta-item"><small>{tr('Visual style', 'الأسلوب البصري')}</small><strong>{html.escape(label_for(VISUAL_STYLES, project.get('visual_style', '')))}</strong></div>
                    <div class="bs-meta-item"><small>{tr('Created', 'تاريخ الإنشاء')}</small><strong>{html.escape(project.get('created_at', ''))}</strong></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(f"**{tr('What the company offers', 'ماذا تقدم الشركة')}**")
            st.write(project.get("company_offer") or project.get("company_description") or tr("Not specified", "غير محدد"))
            st.markdown(f"**{tr('What makes it different', 'ما الذي يميز الشركة')}**")
            st.write(project.get("company_advantage") or tr("Not specified", "غير محدد"))
            st.markdown(f"**{tr('Desired audience perception', 'كيف تريد أن يراك الجمهور')}**")
            st.write(project.get("audience_perception") or tr("Not specified", "غير محدد"))
            st.markdown(f"**{tr('Target audience', 'الفئة المستهدفة')}**")
            st.write(project.get("target_audience") or tr("Not specified", "غير محدد"))
            st.markdown(f"**{tr('Design objective', 'هدف التصميم')}**")
            st.write(project.get("design_goal") or tr("Not specified", "غير محدد"))
            personalities = personality_labels(project.get("brand_personality", []))
            st.markdown(f"**{tr('Brand personality', 'شخصية البراند')}**")
            st.write(", ".join(personalities) if personalities else tr("Not specified", "غير محدد"))
            st.markdown(f"**{tr('Typography space', 'مساحة إضافة النص لاحقًا')}**")
            st.write(label_for(TEXT_POSITIONS, project.get("text_position", "")))

        with info_right:
            render_color_ratio(project.get("primary_color", "#6C4CF1"), tr("Primary color", "اللون الرئيسي"), 50)
            render_color_ratio(project.get("secondary_color", "#F2C94C"), tr("Secondary color", "اللون الثانوي"), 35)
            render_color_ratio(project.get("accent_color", "#22D3EE"), tr("Accent color", "لون الإبراز"), 15)

            if project.get("required_elements"):
                st.markdown(f"**{tr('Preferred elements', 'العناصر المفضلة')}**")
                st.write(project["required_elements"])
            if project.get("forbidden_elements"):
                st.markdown(f"**{tr('Extra restrictions', 'القيود الإضافية')}**")
                st.write(project["forbidden_elements"])
            if project.get("additional_notes"):
                st.markdown(f"**{tr('Additional notes', 'ملاحظات إضافية')}**")
                st.write(project["additional_notes"])

        st.divider()
        edit_col, delete_col = st.columns(2)
        with edit_col:
            if st.button(
                tr("Edit Project", "تعديل المشروع"),
                key=f"edit_project_{project_id}",
                icon=":material/edit:",
                use_container_width=True,
            ):
                st.session_state["editing_project_id"] = project_id
                st.rerun()

        with delete_col:
            confirm = st.checkbox(
                tr("Confirm deletion", "تأكيد الحذف"),
                key=f"confirm_project_delete_{project_id}",
            )
            if st.button(
                tr("Delete Project", "حذف المشروع"),
                key=f"delete_project_{project_id}",
                icon=":material/delete:",
                disabled=not confirm,
                use_container_width=True,
            ):
                # Remove local image files before deleting their database records.
                for image in get_images_by_project_id(project_id):
                    try:
                        delete_local_image(image.get("image_path", ""))
                    except Exception:
                        pass
                if delete_project(project_id):
                    if st.session_state.get("current_project_id") == project_id:
                        st.session_state.pop("current_project_id", None)
                    st.success(tr("Project deleted.", "تم حذف المشروع."))
                    st.rerun()
                else:
                    st.error(tr("Project could not be deleted.", "تعذر حذف المشروع."))
