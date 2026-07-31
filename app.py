import streamlit as st


# إعدادات الصفحة
st.set_page_config(
    page_title="BrandScape AI",
    page_icon="🎨",
    layout="wide"
)


# العنوان الرئيسي
st.title("🎨 BrandScape AI")

st.subheader(
    "AI-Powered Branding Background Generator"
)

st.write(
    """
    منصة ذكية تساعد المصممين وأصحاب الشركات على إنشاء
    خلفيات احترافية متوافقة مع هوية البراند ومتطلبات التصميم.
    """
)


st.divider()


# شرح طريقة عمل الموقع
st.header("كيف يعمل الموقع؟")

step1, step2, step3 = st.columns(3)

with step1:
    st.subheader("1️⃣ أدخل المعلومات")
    st.write(
        "أدخل معلومات الشركة، الجمهور، الألوان، والأسلوب المطلوب."
    )

with step2:
    st.subheader("2️⃣ تحليل البراند")
    st.write(
        "يحلل الذكاء الاصطناعي المعلومات ويجهز اتجاهًا بصريًا مناسبًا."
    )

with step3:
    st.subheader("3️⃣ توليد الخلفية")
    st.write(
        "يتم إنشاء خلفية عالية الجودة وجاهزة لإكمال التصميم عليها."
    )


st.divider()


# خطط الاشتراك المبدئية
st.header("خطط الاشتراك")

trial_col, starter_col, pro_col = st.columns(3)

with trial_col:
    st.subheader("Free Trial")
    st.write("3 خلفيات مجانية")
    st.write("$0")
    st.button(
        "ابدأ التجربة",
        disabled=True,
        key="trial_button"
    )

with starter_col:
    st.subheader("Starter")
    st.write("30 خلفية شهريًا")
    st.write("$9 / month")
    st.button(
        "اشترك",
        disabled=True,
        key="starter_button"
    )

with pro_col:
    st.subheader("Pro")
    st.write("100 خلفية شهريًا")
    st.write("$19 / month")
    st.button(
        "اشترك الآن",
        disabled=True,
        key="pro_button"
    )


st.divider()

st.info(
    "أزرار الاشتراك غير مفعلة حاليًا. "
    "سنربطها بنظام الحسابات والدفع في مرحلة لاحقة."
)