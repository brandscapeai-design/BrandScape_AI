import streamlit as st

from database.db import init_database, save_project

st.set_page_config(
    page_title="New Project | BrandScape AI",
    page_icon="✨",
    layout="wide"
)

init_database()


# إعداد الصفحة
st.set_page_config(
    page_title="New Project | BrandScape AI",
    page_icon="✨",
    layout="wide"
)


# عنوان الصفحة
st.title("✨ إنشاء مشروع جديد")

st.write(
    """
    أدخل معلومات الشركة والتصميم المطلوب.
    سيستخدم النظام هذه المعلومات لاحقًا لتحليل البراند
    وإنشاء خلفية مناسبة له.
    """
)

st.divider()


# النموذج
with st.form("brand_brief_form"):

    st.subheader("1️⃣ معلومات الشركة")

    company_name = st.text_input(
        "اسم الشركة",
        placeholder="مثال: Nova Cosmetics"
    )

    industry = st.selectbox(
        "مجال الشركة",
        [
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
    )

    company_description = st.text_area(
        "وصف مختصر عن الشركة",
        placeholder=(
            "اكتب ماذا تقدم الشركة، وما الذي يميزها، "
            "وما الصورة التي تريد أن تظهر بها أمام الجمهور."
        ),
        height=120
    )

    target_audience = st.text_area(
        "الفئة المستهدفة",
        placeholder=(
            "مثال: نساء من عمر 20 إلى 40 عامًا، "
            "يهتممن بالعناية بالبشرة والمنتجات الطبيعية."
        ),
        height=100
    )

    st.divider()


    st.subheader("2️⃣ معلومات التصميم")

    design_type = st.selectbox(
        "نوع التصميم",
        [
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
    )

    design_goal = st.text_area(
        "هدف التصميم",
        placeholder=(
            "مثال: الإعلان عن منتج جديد، زيادة المبيعات، "
            "تعريف الجمهور بالخدمة، أو تقديم عرض خاص."
        ),
        height=100
    )

    brand_personality = st.multiselect(
        "شخصية البراند",
        [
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
    )

    visual_style = st.selectbox(
        "الأسلوب البصري المطلوب",
        [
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
    )

    st.divider()


    st.subheader("3️⃣ الألوان والتكوين")

    color_col1, color_col2 = st.columns(2)

    with color_col1:
        primary_color = st.color_picker(
            "اللون الأساسي",
            "#6C4CF1"
        )

    with color_col2:
        secondary_color = st.color_picker(
            "اللون الثانوي",
            "#F2C94C"
        )

    text_position = st.selectbox(
        "المساحة المطلوبة للنص",
        [
            "وسط التصميم",
            "الجهة اليمنى",
            "الجهة اليسرى",
            "أعلى التصميم",
            "أسفل التصميم",
            "بدون مساحة محددة"
        ]
    )

    required_elements = st.text_area(
        "عناصر يُفضّل وجودها",
        placeholder=(
            "مثال: إضاءة ناعمة، منصة للمنتج، أشكال هندسية، "
            "ملمس رخامي، أوراق نباتية..."
        ),
        height=100
    )

    forbidden_elements = st.text_area(
        "عناصر يجب تجنبها",
        placeholder=(
            "مثال: الأشخاص، النصوص داخل الصورة، "
            "الألوان الصارخة، الزخارف الكثيرة..."
        ),
        height=100
    )

    additional_notes = st.text_area(
        "ملاحظات إضافية",
        placeholder="أي تفاصيل أخرى تريد أن يعرفها النظام.",
        height=100
    )

    st.divider()

    submit_button = st.form_submit_button(
        "حفظ معلومات المشروع",
        use_container_width=True
    )


# بعد الضغط على زر حفظ معلومات المشروع
if submit_button:

    errors = []

    if not company_name.strip():
        errors.append("اسم الشركة مطلوب.")

    if industry == "اختر المجال":
        errors.append("يجب اختيار مجال الشركة.")

    if not company_description.strip():
        errors.append("وصف الشركة مطلوب.")

    if design_type == "اختر نوع التصميم":
        errors.append("يجب اختيار نوع التصميم.")

    if visual_style == "اختر الأسلوب":
        errors.append("يجب اختيار الأسلوب البصري.")

    # إذا كانت هناك أخطاء، يتم عرضها
    if errors:
        for error in errors:
            st.error(error)

    # إذا كانت المعلومات صحيحة، يتم حفظ المشروع
    else:
        project_data = {
            "company_name": company_name,
            "industry": industry,
            "company_description": company_description,
            "target_audience": target_audience,
            "design_type": design_type,
            "design_goal": design_goal,
            "brand_personality": brand_personality,
            "visual_style": visual_style,
            "primary_color": primary_color,
            "secondary_color": secondary_color,
            "text_position": text_position,
            "required_elements": required_elements,
            "forbidden_elements": forbidden_elements,
            "additional_notes": additional_notes
        }

        try:
            # حفظ المشروع داخل قاعدة البيانات
            project_id = save_project(project_data)

            # حفظ نسخة مؤقتة داخل Streamlit
            st.session_state["current_project"] = project_data
            st.session_state["current_project_id"] = project_id

            st.success(
                f"✅ تم حفظ المشروع بنجاح. رقم المشروع: {project_id}"
            )

            st.subheader("ملخص المشروع")

            st.write("**رقم المشروع:**", project_id)
            st.write("**اسم الشركة:**", company_name)
            st.write("**المجال:**", industry)
            st.write("**نوع التصميم:**", design_type)
            st.write("**الأسلوب:**", visual_style)

            if brand_personality:
                st.write(
                    "**شخصية البراند:**",
                    ", ".join(brand_personality)
                )
            else:
                st.write(
                    "**شخصية البراند:** لم يتم تحديدها"
                )

        except Exception as error:
            st.error(
                f"حدث خطأ أثناء حفظ المشروع: {error}"
            )