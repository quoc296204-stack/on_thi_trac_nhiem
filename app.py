import streamlit as st

st.set_page_config(page_title="Ôn thi trắc nghiệm", page_icon="📝", layout="wide")

from config import MAX_QUESTIONS_PER_EXAM, PARSER_VERSION
from core.decks import build_exam_decks, ensure_uids
from core.parser import KEY_PAIR_RE, parse_files
from core.progress import get_progress
from ui.guide import render_pdf_guide
from ui.hotkeys import bind_flashcard_hotkeys
from views.answer_key import render_answer_key_view
from views.flashcard import render_flashcard_view
from views.quiz import render_quiz_view

# ---------- UI ----------
st.title("📝 Ôn thi trắc nghiệm từ file PDF")

with st.sidebar:
    st.header("1. Tải đề thi")
    uploaded = st.file_uploader(
        "Thả file PDF đề thi (có đáp án) vào đây",
        type="pdf",
        accept_multiple_files=True,
    )
    shuffle = st.checkbox("Trộn thứ tự câu", value=True)
    with st.expander("📘 Mẹo xử lý file PDF", expanded=False):
        st.caption(
            "• Dùng PDF có lớp text (copy được chữ).\n"
            "• Câu hỏi: `Câu 1.` / `Question 1.` / `1.` + lựa chọn `A. B. C. D.`\n"
            "• Đáp án: tô đỏ chữ cái, ghi `Đáp án: X`, hoặc bảng cuối file.\n"
            "• Bài đọc tiếng Anh: đặt tiêu đề phần (`III. Read the passage...`) trước đoạn văn rồi mới tới câu `1., 2.`\n"
            "• Nên tắt số trang (`Trang 1...`) khi xuất PDF từ Word."
        )

if not uploaded:
    st.info("Thả một hoặc nhiều file PDF đề thi vào thanh bên trái để bắt đầu.")
    render_pdf_guide()
    st.stop()

files_data = tuple((f.name, f.getvalue()) for f in uploaded)
raw_questions, report = parse_files(files_data, PARSER_VERSION)
questions = ensure_uids(raw_questions)

with st.sidebar:
    st.subheader("Kết quả tách file")
    for name, n, miss in report:
        split_note = (
            f" → chia {(n + MAX_QUESTIONS_PER_EXAM - 1) // MAX_QUESTIONS_PER_EXAM} đề"
            if n > MAX_QUESTIONS_PER_EXAM
            else ""
        )
        st.write(f"**{name}**: {n} câu{split_note}, thiếu đáp án: {miss}")

if not questions:
    st.error(
        "Không tìm thấy câu trắc nghiệm nào. Đề cần có các lựa chọn `a. b. c. d.` "
        "hoặc `A. B. C. D.` nằm dưới câu hỏi."
    )
    st.stop()

missing_qs = [q for q in questions if q["answer"] is None]
if missing_qs:
    with st.expander(f"⚠️ {len(missing_qs)} câu chưa có đáp án - nhập tay (tùy chọn)", expanded=True):
        st.caption(
            "App tìm đáp án theo chữ cái tô đỏ, hoặc theo bảng đáp án cuối file. "
            "Câu nào chưa có thì nhập theo dạng `1-B, 2-C, 3-A ...` (số câu gốc)."
        )
        manual_text = st.text_area("Đáp án", key="manual_key", height=100)
        manual = {int(n): a.upper() for n, a in KEY_PAIR_RE.findall(manual_text)}
        for q in missing_qs:
            if q["num"] in manual and manual[q["num"]] in q["options"]:
                q["answer"] = manual[q["num"]]

all_ready = [q for q in questions if q["answer"]]
if not all_ready:
    st.warning("Chưa có câu nào có đáp án. Hãy kiểm tra file PDF có tô đỏ ký tự đáp án hoặc nhập đáp án ở ô phía trên.")
    st.stop()

decks = build_exam_decks(all_ready, MAX_QUESTIONS_PER_EXAM)

if "selected_deck_idx" not in st.session_state:
    st.session_state.selected_deck_idx = 0
st.session_state.selected_deck_idx %= len(decks)
deck_idx = st.session_state.selected_deck_idx


def select_deck(idx: int):
    st.session_state.selected_deck_idx = idx


# Danh sách đề ở thanh bên trái (Sidebar)
progress = get_progress()
single_file = len({q["src"] for q in all_ready}) == 1

with st.sidebar:
    st.divider()
    st.subheader(f"2. Danh sách đề ({len(decks)} đề)")
    for i, d in enumerate(decks):
        d_qs = d["questions"]
        d_total = len(d_qs)
        d_learned = sum(1 for q in d_qs if progress.get(q["uid"], False))
        done_icon = "✅ " if d_learned == d_total and d_total > 0 else ""

        if len(decks) > 1 and single_file:
            label = f"{done_icon}Đề {i + 1}/{len(decks)} ({d_learned}/{d_total})"
        else:
            label = f"{done_icon}{d['short_title']} ({d_learned}/{d_total})"

        st.button(
            label,
            key=f"sidebar_deck_{i}",
            type="primary" if i == deck_idx else "secondary",
            use_container_width=True,
            help=d["title"],
            on_click=select_deck,
            args=(i,),
        )

current_deck = decks[deck_idx]
ready = current_deck["questions"]

if "seed" not in st.session_state:
    st.session_state.seed = 0

if len(decks) > 1:
    st.caption(f"📂 Đang mở: **{current_deck['title']}**")

# Thanh chuyển chế độ thay cho st.tabs để KHÔNG render ngầm 50 câu hỏi của tab khác
mode = st.radio(
    "Chế độ học",
    ["🃏 Thẻ học", "✍️ Làm trắc nghiệm", "📋 Xem đáp án"],
    horizontal=True,
    label_visibility="collapsed",
)
st.divider()

if mode == "🃏 Thẻ học":
    bind_flashcard_hotkeys()
    render_flashcard_view(ready, deck_idx, shuffle, decks, all_ready)
elif mode == "✍️ Làm trắc nghiệm":
    render_quiz_view(ready, deck_idx, shuffle, current_deck)
else:
    render_answer_key_view(ready, current_deck)