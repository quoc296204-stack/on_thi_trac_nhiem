import random

import streamlit as st


# ---------- CHẾ ĐỘ 2: LÀM TRẮC NGHIỆM ----------
def render_quiz_view(ready, deck_idx, shuffle, current_deck):
    def reshuffle_quiz():
        st.session_state.seed += 1

    col1, col2 = st.columns([1, 3])
    with col1:
        st.button("🔀 Làm lại (trộn mới)", on_click=reshuffle_quiz)
    with col2:
        st.caption(f"Đang làm: **{current_deck['title']}**")

    seed = st.session_state.seed
    order = ready[:]
    if shuffle:
        random.Random(seed).shuffle(order)

    with st.form(f"quiz_{deck_idx}_{seed}"):
        picks = {}
        for n, q in enumerate(order, 1):
            labels = [f"{k}. {v}" for k, v in q["options"].items()]
            choice = st.radio(
                f"**Câu {n}** _({q['src']} - câu {q['num']})_\n\n{q['stem']}",
                labels,
                index=None,
                key=f"{deck_idx}_{seed}_{n}",
            )
            picks[n] = choice[0] if choice else None
        submitted = st.form_submit_button("Nộp bài", type="primary")

    if submitted:
        correct, wrong = 0, []
        for n, q in enumerate(order, 1):
            if picks[n] == q["answer"]:
                correct += 1
            else:
                wrong.append((n, q, picks[n]))
        total = len(order)
        st.success(f"Kết quả: **{correct}/{total}** câu đúng ({correct / total * 100:.0f}%)")
        if wrong:
            st.subheader("Các câu làm sai")
            for n, q, pick in wrong:
                your = f"{pick}. {q['options'][pick]}" if pick else "(chưa chọn)"
                right = f"{q['answer']}. {q['options'][q['answer']]}"
                st.markdown(
                    f"**Câu {n}** ({q['src']} - câu {q['num']}): {q['stem']}\n\n"
                    f"- Bạn chọn: {your}\n"
                    f"- Đáp án đúng: **{right}**"
                )
        else:
            st.balloons()