from config import MAX_QUESTIONS_PER_EXAM


def ensure_uids(raw_questions: list) -> list:
    normalized = []
    seen = {}
    for q in raw_questions:
        item = dict(q)
        if not item.get("uid"):
            base = f"{item.get('src', 'file')}::{item.get('num', 0)}"
            cnt = seen.get(base, 0)
            seen[base] = cnt + 1
            item["uid"] = base if cnt == 0 else f"{base}#{cnt}"
        normalized.append(item)
    return normalized


def build_exam_decks(ready_questions: list, max_size: int = MAX_QUESTIONS_PER_EXAM) -> list:
    by_src = {}
    for q in ready_questions:
        by_src.setdefault(q["src"], []).append(q)

    decks = []
    for src, qs in by_src.items():
        total = len(qs)
        if total <= max_size:
            decks.append({
                "title": f"{src} ({total} câu)",
                "short_title": src,
                "questions": qs,
            })
        else:
            num_parts = (total + max_size - 1) // max_size
            for part_idx in range(num_parts):
                start = part_idx * max_size
                chunk = qs[start : start + max_size]
                end = start + len(chunk)
                decks.append({
                    "title": f"{src} — Đề {part_idx + 1}/{num_parts} (câu {start + 1}–{end} • {len(chunk)} câu)",
                    "short_title": f"Đề {part_idx + 1}/{num_parts} ({src})",
                    "questions": chunk,
                })
    return decks