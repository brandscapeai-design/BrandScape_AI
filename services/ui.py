from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import streamlit as st

from services.i18n import (
    get_language,
    get_theme,
    init_preferences,
    is_rtl,
    switch_language,
    switch_theme,
    tr,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "assets"


ICONS = {
    "logo": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 3.5 6.5 12 11l8.5-4.5L12 2Z"/><path d="m3.5 11 8.5 4.5 8.5-4.5"/><path d="m3.5 15.5 8.5 4.5 8.5-4.5"/></svg>',
    "brief": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h8l4 4v14H7z"/><path d="M15 3v5h5M10 12h6M10 16h6"/></svg>',
    "prompt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/><path d="M8 9h8M8 13h5"/></svg>',
    "palette": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18h1.2a2 2 0 0 0 0-4H12a2 2 0 0 1 0-4h4a5 5 0 0 0 5-5c0-3-4-5-9-5Z"/><path d="M7.5 9h.01M10 6.5h.01M15 7h.01M17.5 10h.01"/></svg>',
    "image": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 16 4-4 3 3 2-2 4 4M8 9h.01"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M14 7l5 5-5 5"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>',
}


def icon_svg(name: str, size: int = 22) -> str:
    raw = ICONS.get(name, ICONS["image"])
    return (
        raw.replace(
            "<svg ",
            f'<svg width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ',
            1,
        )
    )


def image_to_data_uri(path: Path) -> str:
    if not path.exists():
        return ""
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _theme_tokens(theme: str) -> dict[str, str]:
    if theme == "light":
        return {
            "bg": "#f5f7fb",
            "bg_soft": "#eef2f8",
            "surface": "rgba(255,255,255,.92)",
            "surface_strong": "#ffffff",
            "surface_hover": "#f8faff",
            "border": "rgba(54,69,99,.16)",
            "border_strong": "rgba(111,76,255,.42)",
            "text": "#111827",
            "text_soft": "#44506a",
            "muted": "#6b7280",
            "shadow": "0 20px 55px rgba(36,46,80,.12)",
            "header": "rgba(255,255,255,.86)",
            "sidebar": "#ffffff",
            "input": "#ffffff",
            "hero_overlay": "linear-gradient(90deg,rgba(8,12,28,.90) 0%,rgba(8,12,28,.76) 44%,rgba(8,12,28,.18) 100%)",
        }
    return {
        "bg": "#070b14",
        "bg_soft": "#0b1120",
        "surface": "rgba(15,23,42,.88)",
        "surface_strong": "#111827",
        "surface_hover": "#172036",
        "border": "rgba(148,163,184,.17)",
        "border_strong": "rgba(124,92,255,.48)",
        "text": "#f8fafc",
        "text_soft": "#cbd5e1",
        "muted": "#91a0b8",
        "shadow": "0 22px 70px rgba(0,0,0,.30)",
        "header": "rgba(10,16,30,.84)",
        "sidebar": "#0a1020",
        "input": "#111827",
        "hero_overlay": "linear-gradient(90deg,rgba(5,8,20,.96) 0%,rgba(5,8,20,.78) 48%,rgba(5,8,20,.10) 100%)",
    }


def apply_global_styles() -> None:
    init_preferences()
    theme = get_theme()
    direction = "rtl" if is_rtl() else "ltr"
    tokens = _theme_tokens(theme)
    css_path = ASSETS_DIR / "styles.css"
    base_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

    st.markdown(
        f"""
        <style>
        :root {{
            --bs-bg: {tokens['bg']};
            --bs-bg-soft: {tokens['bg_soft']};
            --bs-surface: {tokens['surface']};
            --bs-surface-strong: {tokens['surface_strong']};
            --bs-surface-hover: {tokens['surface_hover']};
            --bs-border: {tokens['border']};
            --bs-border-strong: {tokens['border_strong']};
            --bs-text: {tokens['text']};
            --bs-text-soft: {tokens['text_soft']};
            --bs-muted: {tokens['muted']};
            --bs-shadow: {tokens['shadow']};
            --bs-header: {tokens['header']};
            --bs-sidebar: {tokens['sidebar']};
            --bs-input: {tokens['input']};
            --bs-hero-overlay: {tokens['hero_overlay']};
            --primary-color: #745cff;
            --background-color: {tokens['bg']};
            --secondary-background-color: {tokens['bg_soft']};
            --text-color: {tokens['text']};
        }}
        [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {{ direction: {direction}; }}
        input, textarea, [data-baseweb="select"] {{ direction: {direction}; text-align: {'right' if direction == 'rtl' else 'left'}; }}
        {base_css}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_app_header() -> None:
    with st.container(key="app_header"):
        brand_col, language_col, theme_col = st.columns([6, 1.05, 1.05], vertical_alignment="center")
        with brand_col:
            st.markdown(
                f"""
                <div class="bs-brand-lockup">
                    <span class="bs-brand-mark">{icon_svg('logo', 24)}</span>
                    <span>BrandScape AI</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with language_col:
            language_label = "العربية" if get_language() == "en" else "English"
            if st.button(
                language_label,
                key="global_language_toggle",
                icon=":material/language:",
                use_container_width=True,
            ):
                switch_language()
                st.rerun()
        with theme_col:
            target_is_light = get_theme() == "dark"
            theme_label = tr("Light", "فاتح") if target_is_light else tr("Dark", "داكن")
            theme_icon = ":material/light_mode:" if target_is_light else ":material/dark_mode:"
            if st.button(
                theme_label,
                key="global_theme_toggle",
                icon=theme_icon,
                use_container_width=True,
            ):
                switch_theme()
                st.rerun()


def render_sidebar_brand() -> None:
    with st.sidebar:
        st.markdown(
            f"""
            <div class="bs-sidebar-brand">
                <span class="bs-brand-mark">{icon_svg('logo', 21)}</span>
                <div><strong>BrandScape AI</strong><small>{tr('Creative workspace', 'مساحة العمل الإبداعية')}</small></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_page_heading(title: str, description: str) -> None:
    st.markdown(
        f"""
        <section class="bs-page-heading">
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(number: str, title: str, description: str = "") -> None:
    st.markdown(
        f"""
        <div class="bs-section-heading">
            <span>{html.escape(number)}</span>
            <div><h2>{html.escape(title)}</h2><p>{html.escape(description)}</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_color_ratio(color: str, label: str, percentage: int) -> None:
    safe_color = html.escape(color)
    st.markdown(
        f"""
        <div class="bs-color-ratio">
            <span class="bs-color-swatch" style="background:{safe_color}"></span>
            <div><strong>{html.escape(label)}</strong><small>{percentage}%</small></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_prompt_skeleton(slot) -> None:
    slot.markdown(
        """
        <div class="bs-skeleton-panel" aria-label="Loading">
            <div class="bs-skeleton-line w-35"></div>
            <div class="bs-skeleton-line w-100"></div>
            <div class="bs-skeleton-line w-92"></div>
            <div class="bs-skeleton-line w-96"></div>
            <div class="bs-skeleton-line w-78"></div>
            <div class="bs-skeleton-line w-88"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_image_skeleton(slot) -> None:
    slot.markdown(
        """
        <div class="bs-skeleton-image" aria-label="Loading">
            <div class="bs-skeleton-image-inner"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_copy_button(text: str, key: str) -> None:
    label = tr("Copy Prompt", "نسخ البرومبت")
    copied = tr("Prompt copied", "تم نسخ البرومبت")
    text_b64 = base64.b64encode(text.encode("utf-8")).decode("ascii")
    label_b64 = base64.b64encode(label.encode("utf-8")).decode("ascii")
    copied_b64 = base64.b64encode(copied.encode("utf-8")).decode("ascii")
    component = f"""
    <!doctype html>
    <html><head><meta charset="utf-8"><style>
    *{{box-sizing:border-box}} body{{margin:0;background:transparent;font-family:Arial,sans-serif}}
    button{{width:100%;height:42px;border-radius:11px;border:1px solid rgba(116,92,255,.55);background:linear-gradient(135deg,#745cff,#5068f7);color:white;font-weight:700;cursor:pointer}}
    button:hover{{filter:brightness(1.08)}} .status{{font-size:12px;margin-top:6px;color:#6d7b93;min-height:16px;text-align:center}}
    </style></head><body>
    <button id="copy"></button><div class="status" id="status"></div>
    <script>
    const decode=(value)=>new TextDecoder().decode(Uint8Array.from(atob(value),c=>c.charCodeAt(0)));
    const text=decode("{text_b64}"); const label=decode("{label_b64}"); const copied=decode("{copied_b64}");
    const button=document.getElementById('copy'); button.textContent=label;
    button.addEventListener('click', async()=>{{
      try{{await navigator.clipboard.writeText(text);document.getElementById('status').textContent=copied;}}
      catch(e){{
        const area=document.createElement('textarea');area.value=text;document.body.appendChild(area);area.select();document.execCommand('copy');area.remove();document.getElementById('status').textContent=copied;
      }}
    }});
    </script></body></html>
    """
    st.iframe(component, height=68)


def route_button(label: str, url_path: str, icon: str, *, primary: bool = False) -> None:
    st.link_button(
        label,
        f"./{url_path.lstrip('/')}",
        icon=icon,
        type="primary" if primary else "secondary",
        use_container_width=True,
    )


def combined_prompt(main_prompt: str, prohibition_prompt: str) -> str:
    main = (main_prompt or "").strip()
    restrictions = (prohibition_prompt or "").strip()
    if not restrictions:
        return main
    return f"{main}\n\nMANDATORY RESTRICTIONS:\n{restrictions}"


def render_empty_state(title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="bs-empty-state">
            <div class="bs-card-icon">{icon_svg('image', 24)}</div>
            <h3>{html.escape(title)}</h3><p>{html.escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
