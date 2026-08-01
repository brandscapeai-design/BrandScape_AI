import streamlit as st

from services.ui import apply_global_styles

from database.db import (
    init_database,
    get_all_projects
)

from database.image_db import (
    init_image_database,
    get_images_by_project_id,
    delete_image_record
)

from services.image_storage import (
    ImageStorageError,
    get_absolute_image_path,
    delete_local_image
)


# =========================================================
# Page Settings
# =========================================================

st.set_page_config(
    page_title="Image History | BrandScape AI",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# تحميل التصميم الاحترافي
apply_global_styles()


# التأكد من وجود جداول قاعدة البيانات
init_database()
init_image_database()


# =========================================================
# Page Header
# =========================================================

st.title("🖼️ مكتبة الصور")

st.write(
    """
    شاهد جميع الخلفيات المحفوظة لكل مشروع،
    ونزّلها أو احذفها من المكتبة عند الحاجة.
    """
)

st.divider()


# =========================================================
# Projects
# =========================================================

projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة حتى الآن."
    )

    st.page_link(
        "pages/1_New_Project.py",
        label="✦ إنشاء مشروع جديد",
        use_container_width=True
    )

else:
    project_options = {}

    for project in projects:
        project_label = (
            f"#{project['id']} — "
            f"{project['company_name']} — "
            f"{project['design_type']}"
        )

        project_options[project_label] = project

    selected_project_label = st.selectbox(
        "اختر المشروع",
        list(project_options.keys())
    )

    selected_project = project_options[
        selected_project_label
    ]

    selected_project_id = selected_project["id"]

    project_col1, project_col2, project_col3 = (
        st.columns(3)
    )

    with project_col1:
        st.metric(
            "اسم المشروع",
            selected_project["company_name"]
        )

    with project_col2:
        st.metric(
            "نوع التصميم",
            selected_project["design_type"]
        )

    with project_col3:
        st.metric(
            "الأسلوب",
            selected_project["visual_style"]
        )

    st.divider()

    # =====================================================
    # Saved Images
    # =====================================================

    images = get_images_by_project_id(
        selected_project_id
    )

    if not images:
        st.info(
            "لا توجد صور محفوظة لهذا المشروع."
        )

        st.page_link(
            "pages/5_Generate_Image.py",
            label="✦ توليد أول خلفية",
            use_container_width=True
        )

    else:
        st.success(
            f"عدد الصور المحفوظة لهذا المشروع: "
            f"{len(images)}"
        )

        st.write("")

        for image in images:
            image_title = (
                f"صورة #{image['id']} — "
                f"{image['model_name']} — "
                f"{image['created_at']}"
            )

            with st.expander(
                image_title,
                expanded=False
            ):
                absolute_image_path = (
                    get_absolute_image_path(
                        image["image_path"]
                    )
                )

                # الصورة على اليسار والتفاصيل على اليمين
                preview_col, details_col = st.columns(
                    [1, 1.35],
                    gap="large"
                )

                # =========================================
                # Image Preview
                # =========================================

                with preview_col:
                    with st.container(border=True):
                        if absolute_image_path.exists():
                            st.image(
                                str(absolute_image_path),
                                caption=(
                                    f"{image['aspect_ratio']} — "
                                    f"{image['created_at']}"
                                ),
                                use_container_width=True
                            )

                            with open(
                                absolute_image_path,
                                "rb"
                            ) as image_file:
                                image_bytes = (
                                    image_file.read()
                                )

                            st.download_button(
                                "⬇️ تنزيل الصورة",
                                data=image_bytes,
                                file_name=(
                                    absolute_image_path.name
                                ),
                                mime=(
                                    image["content_type"]
                                    or "image/png"
                                ),
                                key=(
                                    f"download_image_"
                                    f"{image['id']}"
                                ),
                                use_container_width=True
                            )

                        else:
                            st.error(
                                "ملف الصورة غير موجود "
                                "داخل مجلد الحفظ."
                            )

                # =========================================
                # Image Information
                # =========================================

                with details_col:
                    st.markdown("#### تفاصيل الصورة")

                    info_col1, info_col2 = st.columns(2)

                    with info_col1:
                        st.write(
                            "**رقم الصورة**"
                        )

                        st.write(
                            f"#{image['id']}"
                        )

                        st.write(
                            "**رقم الاتجاه الإبداعي**"
                        )

                        st.write(
                            f"#{image['prompt_id']}"
                        )

                    with info_col2:
                        st.write(
                            "**نسبة الأبعاد**"
                        )

                        st.write(
                            image["aspect_ratio"]
                        )

                        st.write(
                            "**تاريخ الإنشاء**"
                        )

                        st.write(
                            image["created_at"]
                        )

                    width = image.get(
                        "width"
                    )

                    height = image.get(
                        "height"
                    )

                    if width and height:
                        st.write(
                            "**أبعاد الصورة الفعلية**"
                        )

                        st.write(
                            f"{width} × {height}"
                        )

                    st.write(
                        "**نوع الملف**"
                    )

                    st.write(
                        image["content_type"]
                        or "image/png"
                    )

                    with st.expander(
                        "عرض مكان حفظ الملف"
                    ):
                        st.code(
                            image["image_path"]
                        )

                    st.divider()

                    # =====================================
                    # Delete Image
                    # =====================================

                    st.warning(
                        "حذف الصورة نهائي. سيتم حذف الملف "
                        "من الجهاز وحذف سجله من قاعدة البيانات."
                    )

                    confirm_delete = st.checkbox(
                        "أنا متأكد أنني أريد حذف هذه الصورة",
                        key=(
                            f"confirm_image_delete_"
                            f"{image['id']}"
                        )
                    )

                    delete_button = st.button(
                        "🗑️ حذف الصورة نهائيًا",
                        disabled=not confirm_delete,
                        key=(
                            f"delete_image_"
                            f"{image['id']}"
                        ),
                        use_container_width=True
                    )

                    if delete_button:
                        try:
                            # حذف الملف المحلي
                            delete_local_image(
                                image["image_path"]
                            )

                            # حذف السجل من قاعدة البيانات
                            deleted = delete_image_record(
                                image["id"]
                            )

                            if deleted:
                                latest_generation = (
                                    st.session_state.get(
                                        "latest_generation"
                                    )
                                )

                                if (
                                    latest_generation
                                    and latest_generation.get(
                                        "image_id"
                                    )
                                    == image["id"]
                                ):
                                    st.session_state.pop(
                                        "latest_generation",
                                        None
                                    )

                                    st.session_state.pop(
                                        "latest_generation_project_id",
                                        None
                                    )

                                    st.session_state.pop(
                                        "latest_generation_prompt_id",
                                        None
                                    )

                                st.success(
                                    f"تم حذف الصورة رقم "
                                    f"{image['id']} بنجاح."
                                )

                                st.rerun()

                            else:
                                st.error(
                                    "لم يتم العثور على سجل "
                                    "الصورة داخل قاعدة البيانات."
                                )

                        except ImageStorageError as error:
                            st.error(
                                "حدث خطأ أثناء حذف ملف الصورة:"
                            )

                            st.code(
                                str(error)
                            )

                        except Exception as error:
                            st.error(
                                "حدث خطأ غير متوقع "
                                "أثناء حذف الصورة:"
                            )

                            st.code(
                                str(error)
                            )