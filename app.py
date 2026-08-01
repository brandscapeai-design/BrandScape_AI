from __future__ import annotations

import streamlit as st

from database.db import init_database
from database.image_db import init_image_database
from database.prompt_db import init_prompt_database
from services.i18n import init_preferences, nav_label
from services.ui import apply_global_styles, render_app_header, render_sidebar_brand


st.set_page_config(
    page_title="BrandScape AI",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None,
)

init_preferences()
init_database()
init_prompt_database()
init_image_database()
apply_global_styles()
render_sidebar_brand()

pages = [
    st.Page(
        "pages/0_Home.py",
        title=nav_label("home"),
        icon=":material/home:",
        url_path="home",
        default=True,
    ),
    st.Page(
        "pages/1_New_Project.py",
        title=nav_label("new_project"),
        icon=":material/add_box:",
        url_path="new-project",
    ),
    st.Page(
        "pages/2_History.py",
        title=nav_label("projects"),
        icon=":material/folder_open:",
        url_path="projects",
    ),
    st.Page(
        "pages/3_AI_Analysis.py",
        title=nav_label("generate_prompt"),
        icon=":material/auto_awesome:",
        url_path="generate-prompt",
    ),
    st.Page(
        "pages/4_Prompt_History.py",
        title=nav_label("prompt_history"),
        icon=":material/history:",
        url_path="prompt-history",
    ),
    st.Page(
        "pages/5_Generate_Image.py",
        title=nav_label("generate_design"),
        icon=":material/image:",
        url_path="generate-design",
    ),
    st.Page(
        "pages/6_Image_History.py",
        title=nav_label("image_library"),
        icon=":material/photo_library:",
        url_path="image-library",
    ),
]

navigation = st.navigation(pages, position="sidebar", expanded=True)
render_app_header()
navigation.run()
