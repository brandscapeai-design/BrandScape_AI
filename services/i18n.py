from __future__ import annotations

import streamlit as st


DEFAULT_LANGUAGE = "en"
DEFAULT_THEME = "dark"
SUPPORTED_LANGUAGES = {"en", "ar"}
SUPPORTED_THEMES = {"dark", "light"}


NAV_LABELS = {
    "home": {"en": "Home", "ar": "الصفحة الرئيسية"},
    "new_project": {"en": "New Project", "ar": "مشروع جديد"},
    "projects": {"en": "Project History & Edit", "ar": "سجل المشاريع والتعديل"},
    "generate_prompt": {"en": "Generate Prompt", "ar": "توليد البرومبت"},
    "prompt_history": {"en": "Prompt History", "ar": "سجل البرومبتات"},
    "generate_design": {"en": "Generate Design", "ar": "توليد التصميم"},
    "image_library": {"en": "Image Library", "ar": "مكتبة الصور"},
}


def init_preferences() -> None:
    """Initialize shared interface preferences for the multipage app."""
    language = st.session_state.get("language", DEFAULT_LANGUAGE)
    theme = st.session_state.get("theme", DEFAULT_THEME)

    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE
    if theme not in SUPPORTED_THEMES:
        theme = DEFAULT_THEME

    st.session_state["language"] = language
    st.session_state["theme"] = theme


def get_language() -> str:
    init_preferences()
    return st.session_state["language"]


def get_theme() -> str:
    init_preferences()
    return st.session_state["theme"]


def is_rtl() -> bool:
    return get_language() == "ar"


def tr(english: str, arabic: str) -> str:
    return arabic if get_language() == "ar" else english


def nav_label(name: str) -> str:
    values = NAV_LABELS[name]
    return values[get_language()]


def switch_language() -> None:
    st.session_state["language"] = "ar" if get_language() == "en" else "en"


def switch_theme() -> None:
    st.session_state["theme"] = "light" if get_theme() == "dark" else "dark"
