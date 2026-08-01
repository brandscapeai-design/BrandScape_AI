import streamlit as st

from database.db import (
    init_database,
    get_all_projects,
    delete_project
)


st.set_page_config(
    page_title="Project History | BrandScape AI",
    page_icon="📁",
    layout="wide"
)


init_database()


st.title("📁 المشاريع المحفوظة")

st.write(
    """
    تعرض هذه الصفحة جميع مشاريع البراند المحفوظة.
    يمكنك عرض تفاصيل المشروع أو تعديلها أو حذف المشروع.
    """
)

st.divider()


projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة حتى الآن."
    )

else:
    st.success(
        f"عدد المشاريع المحفوظة: {len(projects)}"
    )

    for project in projects:
        project_title = (
            f"مشروع #{project['id']} — "
            f"{project['company_name']}"
        )

        with st.expander(project_title):
            col1, col2 = st.columns(2)

            with col1:
                st.write(
                    "**اسم الشركة:**",
                    project["company_name"]
                )

                st.write(
                    "**مجال الشركة:**",
                    project["industry"]
                )

                st.write(
                    "**نوع التصميم:**",
                    project["design_type"]
                )

                st.write(
                    "**الأسلوب البصري:**",
                    project["visual_style"]
                )

                st.write(
                    "**تاريخ الإنشاء:**",
                    project["created_at"]
                )

            with col2:
                st.write(
                    "**اللون الأساسي:**",
                    project["primary_color"]
                )

                st.color_picker(
                    "معاينة اللون الأساسي",
                    project["primary_color"],
                    disabled=True,
                    key=f"history_primary_{project['id']}"
                )

                st.write(
                    "**اللون الثانوي:**",
                    project["secondary_color"]
                )

                st.color_picker(
                    "معاينة اللون الثانوي",
                    project["secondary_color"],
                    disabled=True,
                    key=f"history_secondary_{project['id']}"
                )

            st.divider()

            st.write(
                "**وصف الشركة:**",
                project["company_description"]
            )

            st.write(
                "**الفئة المستهدفة:**",
                project["target_audience"]
                or "لم يتم تحديدها"
            )

            st.write(
                "**هدف التصميم:**",
                project["design_goal"]
                or "لم يتم تحديده"
            )

            personalities = project[
                "brand_personality"
            ]

            if personalities:
                st.write(
                    "**شخصية البراند:**",
                    ", ".join(personalities)
                )
            else:
                st.write(
                    "**شخصية البراند:** لم يتم تحديدها"
                )

            st.write(
                "**مكان النص:**",
                project["text_position"]
            )

            st.write(
                "**العناصر المطلوبة:**",
                project["required_elements"]
                or "لا توجد عناصر محددة"
            )

            st.write(
                "**العناصر الممنوعة:**",
                project["forbidden_elements"]
                or "لا توجد عناصر محددة"
            )

            st.write(
                "**الملاحظات الإضافية:**",
                project["additional_notes"]
                or "لا توجد ملاحظات"
            )

            st.divider()

            if st.button(
                "✏️ تعديل تفاصيل المشروع",
                key=f"edit_project_{project['id']}",
                use_container_width=True
            ):
                st.session_state[
                    "edit_project_id"
                ] = project["id"]

                st.switch_page(
                    "pages/7_Edit_Project.py"
                )

            st.divider()

            st.warning(
                "حذف المشروع نهائي ولا يمكن التراجع عنه."
            )

            confirm_delete = st.checkbox(
                "أنا متأكد أنني أريد حذف هذا المشروع",
                key=f"confirm_delete_{project['id']}"
            )

            if st.button(
                "🗑️ حذف المشروع",
                disabled=not confirm_delete,
                key=f"delete_project_{project['id']}",
                use_container_width=True
            ):
                deleted = delete_project(
                    project["id"]
                )

                if deleted:
                    st.success(
                        f"تم حذف المشروع رقم "
                        f"{project['id']} بنجاح."
                    )

                    st.rerun()

                else:
                    st.error(
                        "لم يتم العثور على المشروع "
                        "داخل قاعدة البيانات."
                    )