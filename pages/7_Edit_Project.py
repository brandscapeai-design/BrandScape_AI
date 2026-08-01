import streamlit as st

from database.db import (
    init_database,
    get_all_projects,
    get_project_by_id,
    update_project
)


st.set_page_config(
    page_title="Edit Project | BrandScape AI",
    page_icon="✏️",
    layout="wide"
)


init_database()


st.title("✏️ تعديل تفاصيل المشروع")

st.write(
    """
    عدّل معلومات المشروع، ثم اضغط حفظ التعديلات.
    البرومبتات والصور السابقة ستبقى كما هي.
    """
)

st.divider()


def safe_index(options, current_value):
    """
    معرفة رقم الخيار الحالي داخل القائمة.
    """
    try:
        return options.index(current_value)

    except ValueError:
        return 0


projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة للتعديل."
    )

else:
    project_options = {}

    for project_item in projects:
        label = (
            f"#{project_item['id']} — "
            f"{project_item['company_name']} — "
            f"{project_item['design_type']}"
        )

        project_options[label] = project_item["id"]

    project_labels = list(
        project_options.keys()
    )

    requested_project_id = st.session_state.get(
        "edit_project_id"
    )

    default_project_index = 0

    if requested_project_id is not None:
        for index, label in enumerate(
            project_labels
        ):
            if (
                project_options[label]
                == requested_project_id
            ):
                default_project_index = index
                break

    selected_project_label = st.selectbox(
        "اختر المشروع الذي تريد تعديله",
        project_labels,
        index=default_project_index
    )

    selected_project_id = project_options[
        selected_project_label
    ]

    st.session_state[
        "edit_project_id"
    ] = selected_project_id

    project = get_project_by_id(
        selected_project_id
    )

    if project is None:
        st.error(
            "لم يتم العثور على المشروع."
        )

    else:
        industry_options = [
            "اختر المجال",
            "مطاعم وأغذية",
            "تجميل وعناية بالبشرة",
            "ملابس وأزياء",
            "تكنولوجيا",
            "طب وصحة",
            "تعليم",
            "عقارات",
            "سيارات",
            "مجوهرات",
            "أطفال",
            "رياضة",
            "خدمات مالية",
            "أخرى"
        ]

        design_type_options = [
            "اختر نوع التصميم",
            "Instagram Post",
            "Instagram Story",
            "Facebook Post",
            "Website Banner",
            "YouTube Thumbnail",
            "Advertisement",
            "Presentation Cover",
            "Brochure",
            "Other"
        ]

        personality_options = [
            "فاخر",
            "حديث",
            "بسيط",
            "مرح",
            "احترافي",
            "طبي",
            "تقني",
            "أنثوي",
            "جريء",
            "هادئ",
            "طبيعي",
            "مستقبلي"
        ]

        visual_style_options = [
            "اختر الأسلوب",
            "Minimal",
            "Luxury",
            "Modern",
            "Futuristic",
            "Corporate",
            "Playful",
            "Elegant",
            "Medical",
            "Tech",
            "Natural",
            "Dramatic",
            "Abstract"
        ]

        text_position_options = [
            "وسط التصميم",
            "الجهة اليمنى",
            "الجهة اليسرى",
            "أعلى التصميم",
            "أسفل التصميم",
            "بدون مساحة محددة"
        ]

        with st.form(
            f"edit_project_form_{selected_project_id}"
        ):
            st.subheader("1️⃣ معلومات الشركة")

            company_name = st.text_input(
                "اسم الشركة",
                value=project["company_name"]
            )

            industry = st.selectbox(
                "مجال الشركة",
                industry_options,
                index=safe_index(
                    industry_options,
                    project["industry"]
                )
            )

            company_description = st.text_area(
                "وصف مختصر عن الشركة",
                value=project[
                    "company_description"
                ],
                height=120
            )

            target_audience = st.text_area(
                "الفئة المستهدفة",
                value=project[
                    "target_audience"
                ] or "",
                height=100
            )

            st.divider()

            st.subheader("2️⃣ معلومات التصميم")

            design_type = st.selectbox(
                "نوع التصميم",
                design_type_options,
                index=safe_index(
                    design_type_options,
                    project["design_type"]
                )
            )

            design_goal = st.text_area(
                "هدف التصميم",
                value=project[
                    "design_goal"
                ] or "",
                height=100
            )

            brand_personality = st.multiselect(
                "شخصية البراند",
                personality_options,
                default=project[
                    "brand_personality"
                ]
            )

            visual_style = st.selectbox(
                "الأسلوب البصري المطلوب",
                visual_style_options,
                index=safe_index(
                    visual_style_options,
                    project["visual_style"]
                )
            )

            st.divider()

            st.subheader("3️⃣ الألوان والتكوين")

            color_col1, color_col2 = st.columns(2)

            with color_col1:
                primary_color = st.color_picker(
                    "اللون الأساسي",
                    project["primary_color"]
                    or "#6C4CF1"
                )

            with color_col2:
                secondary_color = st.color_picker(
                    "اللون الثانوي",
                    project["secondary_color"]
                    or "#F2C94C"
                )

            text_position = st.selectbox(
                "المساحة المطلوبة للنص",
                text_position_options,
                index=safe_index(
                    text_position_options,
                    project["text_position"]
                )
            )

            required_elements = st.text_area(
                "عناصر يُفضّل وجودها",
                value=project[
                    "required_elements"
                ] or "",
                height=100
            )

            forbidden_elements = st.text_area(
                "عناصر يجب تجنبها",
                value=project[
                    "forbidden_elements"
                ] or "",
                height=100
            )

            additional_notes = st.text_area(
                "ملاحظات إضافية",
                value=project[
                    "additional_notes"
                ] or "",
                height=100
            )

            st.divider()

            save_changes_button = (
                st.form_submit_button(
                    "💾 حفظ التعديلات",
                    use_container_width=True
                )
            )

        if save_changes_button:
            errors = []

            if not company_name.strip():
                errors.append(
                    "اسم الشركة مطلوب."
                )

            if industry == "اختر المجال":
                errors.append(
                    "يجب اختيار مجال الشركة."
                )

            if not company_description.strip():
                errors.append(
                    "وصف الشركة مطلوب."
                )

            if design_type == "اختر نوع التصميم":
                errors.append(
                    "يجب اختيار نوع التصميم."
                )

            if visual_style == "اختر الأسلوب":
                errors.append(
                    "يجب اختيار الأسلوب البصري."
                )

            if errors:
                for error in errors:
                    st.error(error)

            else:
                updated_project_data = {
                    "company_name": company_name,
                    "industry": industry,
                    "company_description": (
                        company_description
                    ),
                    "target_audience": (
                        target_audience
                    ),
                    "design_type": design_type,
                    "design_goal": design_goal,
                    "brand_personality": (
                        brand_personality
                    ),
                    "visual_style": visual_style,
                    "primary_color": primary_color,
                    "secondary_color": (
                        secondary_color
                    ),
                    "text_position": text_position,
                    "required_elements": (
                        required_elements
                    ),
                    "forbidden_elements": (
                        forbidden_elements
                    ),
                    "additional_notes": (
                        additional_notes
                    )
                }

                try:
                    updated = update_project(
                        selected_project_id,
                        updated_project_data
                    )

                    if updated:
                        st.session_state[
                            "current_project"
                        ] = updated_project_data

                        st.session_state[
                            "current_project_id"
                        ] = selected_project_id

                        st.success(
                            "✅ تم تعديل المشروع وحفظ "
                            "التغييرات بنجاح."
                        )

                        st.warning(
                            "البرومبتات والصور القديمة لم تتغير. "
                            "أنشئ برومبت جديدًا حتى يستخدم "
                            "المعلومات المعدلة."
                        )

                    else:
                        st.error(
                            "لم يتم العثور على المشروع "
                            "داخل قاعدة البيانات."
                        )

                except Exception as error:
                    st.error(
                        "حدث خطأ أثناء تعديل المشروع:"
                    )

                    st.code(
                        str(error)
                    )

        st.divider()

        if st.button(
            "⬅️ العودة إلى سجل المشاريع",
            use_container_width=True
        ):
            st.switch_page(
                "pages/2_History.py"
            )