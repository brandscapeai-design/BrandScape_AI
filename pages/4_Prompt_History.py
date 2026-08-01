import streamlit as st

from database.db import (
    init_database,
    get_all_projects
)

from database.prompt_db import (
    init_prompt_database,
    get_prompts_by_project_id,
    delete_prompt
)


st.set_page_config(
    page_title="Prompt History | BrandScape AI",
    page_icon="📝",
    layout="wide"
)


# التأكد من وجود جداول قاعدة البيانات
init_database()
init_prompt_database()


st.title("📝 سجل البرومبتات")

st.write(
    """
    اختر مشروعًا لعرض جميع البرومبتات التي تم إنشاؤها
    وحفظها لهذا المشروع.
    """
)

st.divider()


# قراءة جميع المشاريع
projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة حتى الآن."
    )

else:
    # تجهيز قائمة المشاريع
    project_options = {}

    for project in projects:
        label = (
            f"#{project['id']} — "
            f"{project['company_name']} — "
            f"{project['design_type']}"
        )

        project_options[label] = project["id"]

    selected_label = st.selectbox(
        "اختر المشروع",
        list(project_options.keys())
    )

    selected_project_id = project_options[
        selected_label
    ]

    # قراءة برومبتات المشروع المحدد
    prompts = get_prompts_by_project_id(
        selected_project_id
    )

    st.divider()

    if not prompts:
        st.info(
            "لا توجد برومبتات محفوظة لهذا المشروع."
        )

    else:
        st.success(
            f"عدد البرومبتات المحفوظة لهذا المشروع: "
            f"{len(prompts)}"
        )

        for prompt in prompts:
            source = prompt["prompt_source"]

            if source == "gemini":
                source_text = "Gemini AI"
            else:
                source_text = "القالب الاحتياطي"

            prompt_title = (
                f"برومبت #{prompt['id']} — "
                f"{source_text} — "
                f"{prompt['created_at']}"
            )

            with st.expander(prompt_title):
                info_col1, info_col2, info_col3 = (
                    st.columns(3)
                )

                with info_col1:
                    st.write(
                        "**رقم البرومبت:**",
                        prompt["id"]
                    )

                with info_col2:
                    st.write(
                        "**المصدر:**",
                        source_text
                    )

                with info_col3:
                    st.write(
                        "**تاريخ الإنشاء:**",
                        prompt["created_at"]
                    )

                st.divider()

                st.subheader("🎨 الاتجاه الإبداعي")

                st.info(
                    prompt["creative_direction"]
                )

                st.subheader("📝 البرومبت الرئيسي")

                st.text_area(
                    "تعليمات توليد الخلفية",
                    value=prompt["main_prompt"],
                    height=400,
                    disabled=True,
                    key=f"main_prompt_{prompt['id']}"
                )

                st.subheader(
                    "🚫 البرومبت الإضافي لموانع الاستعمال"
                )

                st.text_area(
                    "الموانع التي يجب عدم استخدامها نهائيًا",
                    value=prompt["prohibition_prompt"],
                    height=220,
                    disabled=True,
                    key=f"prohibition_prompt_{prompt['id']}"
                )

                st.divider()

                st.warning(
                    "حذف البرومبت نهائي ولا يمكن التراجع عنه."
                )

                confirm_delete = st.checkbox(
                    "أنا متأكد أنني أريد حذف هذا البرومبت",
                    key=f"confirm_prompt_delete_{prompt['id']}"
                )

                if st.button(
                    "🗑️ حذف البرومبت",
                    disabled=not confirm_delete,
                    key=f"delete_prompt_{prompt['id']}",
                    use_container_width=True
                ):
                    deleted = delete_prompt(
                        prompt["id"]
                    )

                    if deleted:
                        st.success(
                            f"تم حذف البرومبت رقم "
                            f"{prompt['id']} بنجاح."
                        )

                        st.rerun()

                    else:
                        st.error(
                            "لم يتم العثور على البرومبت "
                            "داخل قاعدة البيانات."
                        )