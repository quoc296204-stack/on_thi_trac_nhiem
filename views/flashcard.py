import random

import streamlit as st

from config import FRAGMENT
from core.progress import get_progress, persist_progress


# ---------- CHẾ ĐỘ 1: THẺ HỌC (FLASHCARD - CHẠY TRONG FRAGMENT RIÊNG) ----------
@FRAGMENT
def render_flashcard_view(ready, deck_idx, shuffle, decks, all_ready):
    progress = get_progress()
    card_map = {q["uid"]: q for q in ready}
    all_ids = list(card_map.keys())
    files_sig = (deck_idx, tuple(all_ids), shuffle)

    if "fc_deck" not in st.session_state or st.session_state.get("fc_sig") != files_sig:
        deck = all_ids[:]
        if shuffle:
            random.shuffle(deck)
        st.session_state.fc_deck = deck
        st.session_state.fc_sig = files_sig
        st.session_state.fc_idx = 0
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False
        st.session_state.fc_warn = False
        st.session_state.fc_picked = None

    learned_deck = sum(1 for cid in all_ids if progress.get(cid, False))
    total_deck = len(all_ids)
    learned_global = sum(1 for q in all_ready if progress.get(q["uid"], False))
    total_global = len(all_ready)

    prog_label = f"Đã thuộc đề này: {learned_deck}/{total_deck} thẻ"
    if len(decks) > 1:
        prog_label += f" (Tổng toàn bộ: {learned_global}/{total_global})"

    def reset_deck_progress():
        for cid in all_ids:
            progress.pop(cid, None)
        persist_progress()
        deck = all_ids[:]
        if shuffle:
            random.shuffle(deck)
        st.session_state.fc_deck = deck
        st.session_state.fc_idx = 0
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False
        st.session_state.fc_warn = False
        st.session_state.fc_picked = None

    top1, top2, top3 = st.columns([3, 1.3, 1])
    with top1:
        st.progress(
            learned_deck / total_deck if total_deck else 0.0,
            text=prog_label,
        )
    with top2:
        only_unlearned = st.checkbox("Chỉ ôn thẻ chưa thuộc", value=False)
    with top3:
        st.button("♻️ Đặt lại đề này", use_container_width=True, on_click=reset_deck_progress)

    active_deck = [
        cid
        for cid in st.session_state.fc_deck
        if not only_unlearned or not progress.get(cid, False)
    ]

    if not active_deck:
        st.success("🎉 Bạn đã thuộc hết tất cả thẻ trong đề này!")
        st.balloons()
        return

    total_active = len(active_deck)
    st.session_state.fc_idx %= total_active
    idx = st.session_state.fc_idx
    cur_id = active_deck[idx]
    cur_q = card_map[cur_id]
    is_learned = progress.get(cur_id, False)
    radio_key = f"fc_pick_{deck_idx}_{cur_id}_{idx}"

    def go_prev():
        st.session_state.fc_idx = (st.session_state.fc_idx - 1) % total_active
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False
        st.session_state.fc_warn = False
        st.session_state.fc_picked = None

    def go_next():
        st.session_state.fc_idx = (st.session_state.fc_idx + 1) % total_active
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False
        st.session_state.fc_warn = False
        st.session_state.fc_picked = None

    def on_check():
        picked_val = st.session_state.get(radio_key)
        if not picked_val:
            st.session_state.fc_warn = True
        else:
            st.session_state.fc_picked = picked_val[0]
            st.session_state.fc_warn = False
            st.session_state.fc_checked = True
            st.session_state.fc_flipped = True

    def on_flip():
        picked_val = st.session_state.get(radio_key)
        if picked_val:
            st.session_state.fc_picked = picked_val[0]
        st.session_state.fc_warn = False
        st.session_state.fc_flipped = True

    def on_unflip():
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False

    def on_mark(status: bool):
        progress[cur_id] = status
        persist_progress()
        st.session_state.fc_flipped = False
        st.session_state.fc_checked = False
        st.session_state.fc_warn = False
        st.session_state.fc_picked = None
        if not (only_unlearned and status):
            st.session_state.fc_idx = (st.session_state.fc_idx + 1) % total_active

    # Thanh điều hướng <- Thẻ trước | Số thẻ | Thẻ sau ->
    nav1, nav2, nav3 = st.columns([1.2, 2.6, 1.2])
    with nav1:
        st.button("⬅️ Thẻ trước (←)", use_container_width=True, on_click=go_prev)
    with nav2:
        status_badge = "✅ Đã thuộc" if is_learned else "📖 Chưa thuộc"
        st.markdown(
            f"<div style='text-align:center; padding-top:6px; font-weight:600;'>"
            f"Thẻ {idx + 1} / {total_active} &nbsp;•&nbsp; {status_badge}"
            f"</div>",
            unsafe_allow_html=True,
        )
    with nav3:
        st.button("Thẻ tiếp theo (→) ➡️", use_container_width=True, on_click=go_next)

    # Khung thẻ học chính
    with st.container(border=True):
        st.caption(f"{cur_q['src']} • Câu {cur_q['num']}")
        if cur_q.get("passage"):
            with st.expander("📖 Đoạn văn bài đọc", expanded=True):
                st.markdown(cur_q["passage"])
        st.markdown(f"### {cur_q['stem']}")

        option_labels = [f"{k}. {v}" for k, v in cur_q["options"].items()]

        if not st.session_state.fc_flipped:
            st.radio(
                "Chọn đáp án của bạn:",
                option_labels,
                index=None,
                key=radio_key,
            )

            if st.session_state.fc_warn:
                st.warning("Hãy tích chọn một đáp án trước khi bấm Check, hoặc bấm Lật thẻ để xem đáp án.")

            act1, act2 = st.columns(2)
            with act1:
                st.button("🔍 Check đáp án", type="primary", use_container_width=True, on_click=on_check)
            with act2:
                st.button("🔄 Lật thẻ (Xem đáp án)", use_container_width=True, on_click=on_flip)
        else:
            picked_letter = st.session_state.get("fc_picked")
            ans_k = cur_q["answer"]

            for k, v in cur_q["options"].items():
                if k == ans_k:
                    st.markdown(f"✅ **{k}. {v}** _(Đáp án đúng)_")
                elif st.session_state.fc_checked and k == picked_letter:
                    st.markdown(f"❌ ~~{k}. {v}~~ _(Bạn chọn)_")
                else:
                    st.markdown(f"▫️ {k}. {v}")

            st.divider()
            if st.session_state.fc_checked and picked_letter:
                if picked_letter == ans_k:
                    st.success(f"🎉 Chính xác! Đáp án đúng là **{ans_k}. {cur_q['options'][ans_k]}**")
                else:
                    st.error(
                        f"❌ Sai rồi! Bạn chọn **{picked_letter}**, đáp án đúng là **{ans_k}. {cur_q['options'][ans_k]}**"
                    )
            else:
                st.info(f"💡 **Đáp án đúng:** {ans_k}. {cur_q['options'][ans_k]}")

            flip_b1, flip_b2, flip_b3 = st.columns(3)
            with flip_b1:
                st.button("↩️ Lật lại mặt trước", use_container_width=True, on_click=on_unflip)
            with flip_b2:
                st.button(
                    "✅ Đánh dấu đã thuộc",
                    type="primary",
                    use_container_width=True,
                    on_click=on_mark,
                    args=(True,),
                )
            with flip_b3:
                st.button(
                    "🔁 Chưa thuộc",
                    use_container_width=True,
                    on_click=on_mark,
                    args=(False,),
                )