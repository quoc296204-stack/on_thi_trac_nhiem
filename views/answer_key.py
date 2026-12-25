import streamlit as st


# ---------- CHẾ ĐỘ 3: XEM ĐÁP ÁN ----------
def render_answer_key_view(ready, current_deck):
    st.caption(f"Danh sách câu hỏi và đáp án của **{current_deck['title']}**.")
    last_passage = None
    for q in ready:
        passage = q.get("passage")
        if passage and passage != last_passage:
            st.info(f"📖 **Đoạn văn bài đọc:**\n\n{passage}")
        last_passage = passage
        st.markdown(f"**{q['src']} - câu {q['num']}**: {q['stem']}")
        for k, v in q["options"].items():
            mark = "✅" if k == q["answer"] else "▫️"
            st.markdown(f"{mark} {k}. {v}")
        st.divider()