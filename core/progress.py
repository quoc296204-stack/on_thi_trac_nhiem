import json

import streamlit as st

from config import PROGRESS_FILE


def get_progress() -> dict:
    if "progress_cache" not in st.session_state:
        if PROGRESS_FILE.exists():
            try:
                st.session_state.progress_cache = json.loads(
                    PROGRESS_FILE.read_text(encoding="utf-8")
                )
            except Exception:
                st.session_state.progress_cache = {}
        else:
            st.session_state.progress_cache = {}
    return st.session_state.progress_cache


def persist_progress():
    PROGRESS_FILE.write_text(
        json.dumps(get_progress(), ensure_ascii=False, indent=2), encoding="utf-8"
    )