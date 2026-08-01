from __future__ import annotations

import os

import streamlit as st


def get_secret(name: str, default: str = "") -> str:
    """Read a Streamlit secret safely, with an environment variable fallback."""
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = os.getenv(name, default)
    return str(value or default)
