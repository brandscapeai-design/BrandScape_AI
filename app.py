import streamlit as st

from services.ui import apply_global_styles


# يجب أن يكون أول أمر Streamlit
st.set_page_config(
    page_title="BrandScape AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# تحميل التصميم العام
apply_global_styles()


# =========================================================
# Hero Section
# =========================================================

st.markdown(
    """
    <div style="
        max-width: 900px;
        padding-top: 10px;
        margin-bottom: 18px;
    ">
        <h1 style="
            margin: 0;
            font-size: clamp(2.7rem, 6vw, 5rem);
            line-height: 1.12;
            letter-spacing: -0.05em;
            font-weight: 800;
        ">
            صمّم خلفيات براندنج
            <span style="
                color: #67e8f9;
                white-space: nowrap;
            ">
                بالذكاء الاصطناعي
            </span>
        </h1>
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <p style="
        max-width: 750px;
        margin: 0 0 30px 0;
        color: #aebbd0;
        font-size: 1.12rem;
        line-height: 1.9;
    ">
        حوّل فكرة البراند إلى خلفية بصرية احترافية خلال دقائق،
        مع تحكم كامل بالألوان والأسلوب والمقاس ومساحة النص.
    </p>
    """,
    unsafe_allow_html=True
)


action_col1, action_col2, empty_col = st.columns(
    [1.2, 1.05, 3]
)


with action_col1:
    st.page_link(
        "pages/1_New_Project.py",
        label="✦ ابدأ مشروعًا جديدًا",
        use_container_width=True
    )


with action_col2:
    st.page_link(
        "pages/5_Generate_Image.py",
        label="توليد خلفية",
        use_container_width=True
    )


st.write("")
st.write("")


# =========================================================
# Main Benefits
# =========================================================

st.subheader("أفكارك تستحق نتيجة أقوى")

st.caption(
    "من الفكرة الأولى وحتى الخلفية النهائية، "
    "كل خطوة مصممة لتكون واضحة وسريعة واحترافية."
)


benefit_col1, benefit_col2, benefit_col3, benefit_col4 = (
    st.columns(4)
)


with benefit_col1:
    with st.container(border=True):
        st.markdown("### ✦")
        st.markdown("#### تصميم بضغطة زر")

        st.write(
            """
            أدخل معلومات البراند ودع المنصة تحوّلها
            إلى اتجاه بصري متكامل.
            """
        )


with benefit_col2:
    with st.container(border=True):
        st.markdown("### ◈")
        st.markdown("#### هنا يبدأ الإبداع")

        st.write(
            """
            اكتشف أفكارًا بصرية جديدة مصممة
            خصيصًا لهوية مشروعك.
            """
        )


with benefit_col3:
    with st.container(border=True):
        st.markdown("### ◌")
        st.markdown("#### خطط مرنة ومناسبة")

        st.write(
            """
            اختر الخطة المناسبة لاستخدامك،
            بدون تكاليف كبيرة أو تعقيد.
            """
        )


with benefit_col4:
    with st.container(border=True):
        st.markdown("### ◆")
        st.markdown("#### نتائج تليق ببراندك")

        st.write(
            """
            خلفيات تجارية نظيفة وجاهزة
            لإضافة النصوص والهوية عليها.
            """
        )


st.write("")
st.divider()


# =========================================================
# Platform Highlights
# =========================================================

highlight_col1, highlight_col2, highlight_col3, highlight_col4 = (
    st.columns(4)
)


with highlight_col1:
    with st.container(border=True):
        st.metric(
            label="تجربة الاستخدام",
            value="سهلة",
            help="خطوات واضحة من بداية المشروع حتى النتيجة."
        )


with highlight_col2:
    with st.container(border=True):
        st.metric(
            label="خيارات التصميم",
            value="مرنة",
            help="تحكم بالألوان والمقاس والأسلوب البصري."
        )


with highlight_col3:
    with st.container(border=True):
        st.metric(
            label="حفظ المشاريع",
            value="تلقائي",
            help="حفظ المشاريع والنتائج داخل سجلات منظمة."
        )


with highlight_col4:
    with st.container(border=True):
        st.metric(
            label="جودة النتائج",
            value="احترافية",
            help="نتائج مناسبة للاستخدام التجاري والإعلاني."
        )


st.write("")
st.divider()


# =========================================================
# Workflow
# =========================================================

st.subheader("من فكرة بسيطة إلى خلفية جاهزة")

st.caption(
    "ثلاث خطوات فقط تفصل بين معلومات البراند والنتيجة النهائية."
)


step_col1, step_col2, step_col3 = st.columns(3)


with step_col1:
    with st.container(border=True):
        st.markdown(
            """
            <div style="
                color: #67e8f9;
                font-size: 14px;
                font-weight: 700;
                margin-bottom: 8px;
            ">
                الخطوة 01
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### أدخل تفاصيل البراند")

        st.write(
            """
            أضف نشاط الشركة والجمهور المستهدف والألوان
            وشخصية البراند وهدف التصميم.
            """
        )


with step_col2:
    with st.container(border=True):
        st.markdown(
            """
            <div style="
                color: #67e8f9;
                font-size: 14px;
                font-weight: 700;
                margin-bottom: 8px;
            ">
                الخطوة 02
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### ابنِ الاتجاه الإبداعي")

        st.write(
            """
            يتم تحليل تفاصيل المشروع وتحويلها إلى
            وصف بصري دقيق ومتكامل.
            """
        )


with step_col3:
    with st.container(border=True):
        st.markdown(
            """
            <div style="
                color: #67e8f9;
                font-size: 14px;
                font-weight: 700;
                margin-bottom: 8px;
            ">
                الخطوة 03
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### ولّد واحفظ النتيجة")

        st.write(
            """
            اختر المقاس والجودة، ثم احفظ الخلفية
            داخل سجل المشروع مباشرة.
            """
        )


st.write("")
st.divider()


# =========================================================
# Features
# =========================================================

st.subheader("كل أدواتك في مكان واحد")

feature_col1, feature_col2 = st.columns(2)


with feature_col1:
    with st.container(border=True):
        st.markdown("#### فهم ذكي لهوية البراند")

        st.write(
            """
            تحويل معلومات العميل إلى رؤية بصرية واضحة،
            مع احترام شخصية البراند وألوانه وأسلوبه.
            """
        )

        st.page_link(
            "pages/3_AI_Analysis.py",
            label="فتح تحليل المشروع ←"
        )


    with st.container(border=True):
        st.markdown("#### سجل كامل للأفكار")

        st.write(
            """
            الاحتفاظ بجميع الاتجاهات الإبداعية
            والأوصاف التي تم إنشاؤها لكل مشروع.
            """
        )

        st.page_link(
            "pages/4_Prompt_History.py",
            label="فتح سجل الأفكار ←"
        )


with feature_col2:
    with st.container(border=True):
        st.markdown("#### تحكم كامل بالنتيجة")

        st.write(
            """
            اختر نسبة الأبعاد والجودة والأسلوب
            المناسب لكل منشور أو إعلان.
            """
        )

        st.page_link(
            "pages/5_Generate_Image.py",
            label="فتح مولّد الخلفيات ←"
        )


    with st.container(border=True):
        st.markdown("#### مكتبة نتائج منظمة")

        st.write(
            """
            شاهد الصور السابقة ونزّلها واحذفها
            من خلال سجل خاص بكل مشروع.
            """
        )

        st.page_link(
            "pages/6_Image_History.py",
            label="فتح مكتبة الصور ←"
        )


st.write("")
st.divider()


# =========================================================
# Plans
# =========================================================

st.subheader("خطط مناسبة لكل مرحلة")

st.caption(
    "ابدأ بخطة بسيطة، ثم انتقل إلى خطة أكبر عندما ينمو استخدامك."
)


plan_col1, plan_col2, plan_col3 = st.columns(3)


with plan_col1:
    with st.container(border=True):
        st.markdown("### تجربة مجانية")
        st.markdown("## $0")

        st.caption(
            "للتعرف على المنصة وتجربة طريقة العمل"
        )

        st.write("✓ إنشاء المشاريع")
        st.write("✓ تحليل تفاصيل البراند")
        st.write("✓ رصيد تجريبي محدود")
        st.write("✓ حفظ المشاريع")

        st.button(
            "الخطة الحالية",
            disabled=True,
            use_container_width=True,
            key="free_plan_button"
        )


with plan_col2:
    with st.container(border=True):
        st.markdown("### Starter")
        st.markdown("## $9")

        st.caption(
            "شهريًا — للمصممين وأصحاب المشاريع"
        )

        st.write("✓ جميع ميزات الخطة المجانية")
        st.write("✓ رصيد توليد شهري")
        st.write("✓ سجل كامل للنتائج")
        st.write("✓ خيارات تصميم إضافية")

        st.button(
            "قريبًا",
            disabled=True,
            use_container_width=True,
            key="starter_plan_button"
        )


with plan_col3:
    with st.container(border=True):
        st.markdown("### Pro ✦")
        st.markdown("## $19")

        st.caption(
            "شهريًا — للشركات والفرق الإبداعية"
        )

        st.write("✓ جميع ميزات Starter")
        st.write("✓ رصيد توليد أكبر")
        st.write("✓ أعلى خيارات الجودة")
        st.write("✓ أولوية في المعالجة")

        st.button(
            "قريبًا",
            disabled=True,
            use_container_width=True,
            key="pro_plan_button"
        )


# =========================================================
# Footer
# =========================================================

st.markdown(
    """
    <div style="
        margin-top: 55px;
        padding-top: 24px;
        border-top: 1px solid rgba(148, 163, 184, 0.12);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
        flex-wrap: wrap;
        color: #64748b;
        font-size: 14px;
    ">
        <span>© 2026 BrandScape AI</span>
        <span>حوّل أفكارك إلى خلفيات تليق ببراندك ✦</span>
    </div>
    """,
    unsafe_allow_html=True
)