import streamlit as st


# ---------- CHẾ ĐỘ 3: XEM ĐÁP ÁN ----------
def render_answer_key_view(ready, current_deck):
    st.caption(f"Danh sách câu hỏi và đáp án của **{current_deck['title']}**.")
    for q in ready:
        st.markdown(f"**{q['src']} - câu {q['num']}**: {q['stem']}")
        for k, v in q["options"].items():
            mark = "✅" if k == q["answer"] else "▫️"
            st.markdown(f"{mark} {k}. {v}")
        st.divider()