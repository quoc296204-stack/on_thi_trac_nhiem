from pathlib import Path

import streamlit as st

MARK = "§"  # đánh dấu lựa chọn được tô đỏ (đáp án đúng)
PROGRESS_FILE = Path(__file__).resolve().with_name("tien_do.json")
PARSER_VERSION = "v6"
MAX_QUESTIONS_PER_EXAM = 50
FRAGMENT = getattr(st, "fragment", lambda f: f)