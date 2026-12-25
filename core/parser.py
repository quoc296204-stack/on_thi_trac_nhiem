import io
import re

import pdfplumber
import streamlit as st

from config import MARK, PARSER_VERSION
from core.pdf_reader import RADIO_LINE_RE, page_text

# Đầu câu hỏi: "Câu hỏi 22", "22 Câu hỏi", "Câu 22", "Question 22", "22."
QUESTION_RE = re.compile(
    r"(?m)^[ \t]*(?:"
    r"(?:Câu hỏi|Câu|Question)[ \t]*(\d{1,3})(?!\d)"
    r"|(\d{1,3})[ \t]+(?:Câu hỏi|Câu|Question)(?![a-zA-ZÀ-ỹ0-9])"
    r"|(\d{1,3})[ \t]*[\.\):][ \t]+"
    r")",
    re.IGNORECASE,
)
OPT_LINE_RE = re.compile(r"^(§)?([a-dA-D])\s*[\.\)]\s*(.*)$")
INLINE_OPT_SPLIT_RE = re.compile(r"(?:^|\s+)(§)?([a-dA-D])\s*[\.\)]\s+")
INLINE_ANS_RE = re.compile(
    r"(?i)(?:[→➜➔➡]|->)?\s*(?:đáp\s*án|dap\s*an|answer)\s*[:：]?\s*([A-D])\b"
)
KEY_HEADER_RE = re.compile(r"(?i)đáp\s*án|dap\s*an")
KEY_PAIR_RE = re.compile(r"(\d{1,3})\s*[\.\-:)]?\s*([A-Da-d])\b")
PAGE_NUM_RE = re.compile(r"(?im)^[ \t]*(?:trang|page)[ \t]*\d+(?:[ \t]*/[ \t]*\d+)?[ \t]*$")
INLINE_PAGE_NUM_RE = re.compile(r"(?i)\b(?:trang|page)\s+\d+(?:\s*/\s*\d+)?\b")

# Tiêu đề phần / bài đọc (ví dụ: "Test 1 – Party", "III. Read the passage...", "Passage 1")
SECTION_RE = re.compile(
    r"(?im)^[ \t]*(?:"
    r"(?:II|III|IV|V|VI|VII|VIII|IX|X)\.[ \t]+[^\n]+"
    r"|I\.[ \t]+(?:Read|Circle|Choose|Complete|Fill|Match|Find|Answer|Listen|Write|Đọc|Chọn|Phần)[^\n]*"
    r"|(?:Test|Part|Section|Passage|Bài\s*đọc)[ \t]+\d+[^\n]*"
    r"|(?:Read\s+the\s+(?:following\s+)?(?:passage|text|letter|email|note|article)|Reading\s+comprehension)[^\n]*"
    r")$"
)
READING_HINT_RE = re.compile(
    r"(?i)(?:read\s+the\s+(?:following\s+)?(?:passage|text|letter|email|note|article)|reading|passage|cloze|đọc\s*(?:hiểu|đoạn\s*văn))"
)

# Nhiễu đứng riêng 1 dòng (giao diện Moodle)
MOODLE_LINE_RE = re.compile(
    r"(?i)^(?:đoạn văn câu hỏi|chưa trả lời|đã trả lời|đạt điểm\s*[\d.,]+|đặt cờ|(?:\d+\s+)?câu hỏi(?:\s*\d+)?(?:\s*trả lời)?|trả lời)\s*$"
)
# Nhiễu nằm lẫn trong dòng (watermark Studocu, tag Moodle)
INLINE_NOISE_RE = re.compile(
    r"(?i)(?:"
    r":?Question\s*\d+::"
    r"|đoạn văn câu hỏi|chưa trả lời|đã trả lời|đạt điểm\s*[\d.,]+|đặt cờ"
    r"|(?:\d+\s+)?câu hỏi(?:\s*\d+)?\s*trả lời"
    r"|(?:studeersnel|studocu|messages\.\S+|lOMoARcPSD\|\S+)"
    r")"
)


def clean(s: str) -> str:
    return " ".join(s.replace(MARK, "").split())


def clean_stem(s: str) -> str:
    text = clean(s)
    return re.sub(r"^[\.\)\-:]+\s*", "", text)


def split_key(text: str):
    """Tách phần bảng đáp án ở cuối file (dạng '1-B, 2-C ...'), nếu có."""
    last = None
    for m in KEY_HEADER_RE.finditer(text):
        last = m
    if last and len(KEY_PAIR_RE.findall(text[last.end():])) >= 3:
        return text[: last.start()], text[last.start():]
    return text, ""


def split_sections(text: str):
    """Tách văn bản đề thi thành các phần theo tiêu đề mục/bài đọc."""
    matches = list(SECTION_RE.finditer(text))
    if not matches:
        return [(None, text)]

    sections = []
    if matches[0].start() > 0:
        prefix = text[: matches[0].start()].strip()
        if prefix:
            sections.append((None, prefix))

    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        header = clean(m.group(0))
        content = text[m.end():end]
        sections.append((header, content))
    return sections


def _clean_passage(raw_text: str) -> str:
    lines = []
    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or RADIO_LINE_RE.match(line) or MOODLE_LINE_RE.match(line) or PAGE_NUM_RE.match(line):
            continue
        line = INLINE_NOISE_RE.sub(" ", line).strip()
        if line:
            lines.append(line)
    return clean(" ".join(lines))


def parse_exam(text: str, src: str):
    body, key_text = split_key(text)
    key = {int(n): a.upper() for n, a in KEY_PAIR_RE.findall(key_text)} if key_text else {}

    body = PAGE_NUM_RE.sub("", body)

    body = re.sub(
        r"[ \t]+((?:Câu hỏi|Question)[ \t]*\d{1,3}\b|\d{1,3}[ \t]+(?:Câu hỏi|Question)\b)",
        r"\n\1",
        body,
        flags=re.IGNORECASE,
    )

    body = re.sub(
        r"(?im)^(Đoạn văn câu hỏi[ \t]*\n(?:(?!(?:Câu hỏi|Question)[ \t]*\d+\b|\d+[ \t]+(?:Câu hỏi|Question)\b|[a-dA-D][\.\)]).+\n){1,6})((?:Câu hỏi|Question)[ \t]*\d+\b|\d+[ \t]+(?:Câu hỏi|Question)\b)",
        r"\2\n\1",
        body,
    )

    questions = []
    seen_counts = {}

    for sec_header, sec_body in split_sections(body):
        starts = list(QUESTION_RE.finditer(sec_body))
        if not starts:
            continue

        passage = None
        if sec_header and READING_HINT_RE.search(sec_header):
            intro = _clean_passage(sec_body[: starts[0].start()])
            if len(intro) >= 40:
                passage = intro

        blocks = []
        for i, m in enumerate(starts):
            end = starts[i + 1].start() if i + 1 < len(starts) else len(sec_body)
            num = int(m.group(1) or m.group(2) or m.group(3))
            blocks.append([num, sec_body[m.end():end]])

        merged = []
        for num, blk in blocks:
            if merged and merged[-1][0] == num:
                merged[-1][1] += "\n" + blk
            else:
                merged.append([num, blk])

        for num, block in merged:
            inline = INLINE_ANS_RE.search(block)
            inline_ans = inline.group(1).upper() if inline else None
            block = INLINE_ANS_RE.sub("", block)

            stem_lines = []
            opt_lines = {}
            current_opt = None
            red = None

            for raw_line in block.splitlines():
                line = raw_line.strip()
                if not line or RADIO_LINE_RE.match(line) or MOODLE_LINE_RE.match(line) or PAGE_NUM_RE.match(line):
                    continue

                line = INLINE_NOISE_RE.sub(" ", line).strip()
                if not line or RADIO_LINE_RE.match(line) or MOODLE_LINE_RE.match(line):
                    continue

                m = OPT_LINE_RE.match(line)
                if m:
                    is_marked = bool(m.group(1))
                    letter = m.group(2).upper()
                    rest = m.group(3).strip()

                    extra_splits = list(INLINE_OPT_SPLIT_RE.finditer(rest))
                    if extra_splits:
                        first_part = rest[: extra_splits[0].start()].strip()
                        current_opt = letter
                        opt_lines[letter] = [first_part] if first_part else []
                        if is_marked and red is None:
                            red = letter
                        for idx, sm in enumerate(extra_splits):
                            seg_end = (
                                extra_splits[idx + 1].start()
                                if idx + 1 < len(extra_splits)
                                else len(rest)
                            )
                            sub_letter = sm.group(2).upper()
                            sub_text = rest[sm.end():seg_end].strip()
                            current_opt = sub_letter
                            opt_lines[sub_letter] = [sub_text] if sub_text else []
                            if sm.group(1) and red is None:
                                red = sub_letter
                    else:
                        current_opt = letter
                        opt_lines[letter] = [rest] if rest else []
                        if is_marked and red is None:
                            red = letter
                else:
                    if current_opt is None:
                        stem_lines.append(line)
                    else:
                        opt_lines[current_opt].append(line)

            if len(opt_lines) < 2 or "A" not in opt_lines:
                continue

            stem = clean_stem(" ".join(stem_lines))
            options = {k: clean(" ".join(v)) for k, v in opt_lines.items() if clean(" ".join(v))}
            if len(options) < 2:
                continue

            answer = red or inline_ans or key.get(num)
            if answer not in options:
                answer = None

            base_id = f"{src}::{num}"
            occ = seen_counts.get(base_id, 0)
            seen_counts[base_id] = occ + 1
            uid = base_id if occ == 0 else f"{base_id}#{occ}"

            q_item = {
                "uid": uid,
                "src": src,
                "num": num,
                "stem": stem,
                "options": options,
                "answer": answer,
            }
            if passage:
                q_item["passage"] = passage
            questions.append(q_item)
    return questions


@st.cache_data(show_spinner="Đang đọc và tách câu hỏi...")
def parse_files(files_data: tuple, _ver: str = PARSER_VERSION):
    all_q, report = [], []
    for name, data in files_data:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join(page_text(p) for p in pdf.pages)
        qs = parse_exam(text, name)
        all_q.extend(qs)
        missing = sum(1 for q in qs if q["answer"] is None)
        report.append((name, len(qs), missing))
    return all_q, report