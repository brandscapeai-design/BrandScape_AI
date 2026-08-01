from __future__ import annotations

import streamlit as st

from database.db import get_all_projects
from database.image_db import delete_image_record, get_images_by_project_id
from services.i18n import tr
from services.image_storage import ImageStorageError, delete_local_image, get_absolute_image_path
from services.ui import render_empty_state, render_page_heading, route_button


render_page_heading(
    tr("Image Library", "مكتبة الصور"),
    tr(
        "Review, download and manage the designs generated for each project.",
        "راجع التصاميم المولّدة لكل مشروع ونزّلها أو احذفها.",
    ),
)

projects = get_all_projects()
if not projects:
    render_empty_state(
        tr("No projects yet", "لا توجد مشاريع بعد"),
        tr("Create a project to start building the image library.", "أنشئ مشروعًا لبدء مكتبة الصور."),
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
st.session_state["current_project_id"] = selected_project_id
images = get_images_by_project_id(selected_project_id)

if not images:
    render_empty_state(
        tr("No designs for this project", "لا توجد تصاميم لهذا المشروع"),
        tr("Generate the first design to add it to the library.", "ولّد أول تصميم لإضافته إلى المكتبة."),
    )
    route_button(
        tr("Generate Design", "توليد التصميم"),
        "generate-design",
        ":material/image:",
    )
    st.stop()

st.caption(tr(f"{len(images)} saved design(s)", f"عدد التصاميم المحفوظة: {len(images)}"))
for image in images:
    with st.expander(
        tr(
            f"Design #{image['id']} — {image['created_at']}",
            f"تصميم #{image['id']} — {image['created_at']}",
        )
    ):
        try:
            image_path = get_absolute_image_path(image["image_path"])
        except ImageStorageError:
            image_path = None

        preview_col, details_col = st.columns([1.4, 1], gap="large")
        with preview_col:
            if image_path and image_path.exists():
                st.image(str(image_path), use_container_width=True)
                st.download_button(
                    tr("Download Design", "تنزيل التصميم"),
                    data=image_path.read_bytes(),
                    file_name=image_path.name,
                    mime=image.get("content_type") or "image/png",
                    key=f"download_image_{image['id']}",
                    icon=":material/download:",
                    use_container_width=True,
                )
            else:
                st.error(
                    tr(
                        "The image file is no longer available.",
                        "ملف الصورة لم يعد متوفرًا.",
                    )
                )

        with details_col:
            st.markdown(f"### {tr('Design details', 'تفاصيل التصميم')}")
            st.write(f"**{tr('Design number', 'رقم التصميم')}:** #{image['id']}")
            st.write(f"**{tr('Prompt number', 'رقم البرومبت')}:** #{image['prompt_id']}")
            st.write(f"**{tr('Aspect ratio', 'نسبة الأبعاد')}:** {image['aspect_ratio']}")
            st.write(f"**{tr('Created', 'تاريخ الإنشاء')}:** {image['created_at']}")
            if image.get("width") and image.get("height"):
                st.write(f"**{tr('Dimensions', 'الأبعاد')}:** {image['width']} × {image['height']}")
            st.write(f"**{tr('File type', 'نوع الملف')}:** {image.get('content_type') or 'image/png'}")

            st.divider()
            confirm = st.checkbox(
                tr("Confirm deletion", "تأكيد الحذف"),
                key=f"confirm_image_delete_{image['id']}",
            )
            if st.button(
                tr("Delete Design", "حذف التصميم"),
                key=f"delete_image_{image['id']}",
                icon=":material/delete:",
                disabled=not confirm,
                use_container_width=True,
            ):
                try:
                    delete_local_image(image.get("image_path", ""))
                except ImageStorageError:
                    pass
                if delete_image_record(image["id"]):
                    latest = st.session_state.get("latest_generation")
                    if latest and latest.get("image_id") == image["id"]:
                        st.session_state.pop("latest_generation", None)
                    st.success(tr("Design deleted.", "تم حذف التصميم."))
                    st.rerun()
                else:
                    st.error(tr("Design could not be deleted.", "تعذر حذف التصميم."))
