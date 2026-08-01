from pathlib import Path

import streamlit as st


PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

GLOBAL_STYLE_PATH = (
    PROJECT_ROOT
    / "assets"
    / "styles.css"
)


def apply_global_styles():
    """
    تحميل ملف التصميم المركزي الخاص بـ BrandScape AI.
    """

    if not GLOBAL_STYLE_PATH.exists():
        st.error(
            "لم يتم العثور على ملف التصميم:"
        )

        st.code(
            str(GLOBAL_STYLE_PATH)
        )

        return

    st.html(
        GLOBAL_STYLE_PATH
    )