import re

from config import MARK

# Nhiễu đứng riêng 1 dòng (nút radio OCR)
RADIO_LINE_RE = re.compile(r"^[OoCc0•○◉●]$")


def is_red(color) -> bool:
    """Nhận diện màu đỏ trên cả hệ RGB (0..1 hoặc 0..255) và CMYK (4 kênh)."""
    if not isinstance(color, (list, tuple)):
        return False
    vals = [float(x) for x in color if isinstance(x, (int, float))]
    if not vals:
        return False
    if max(vals) > 1.0:
        vals = [v / 255.0 for v in vals]
    if len(vals) == 3:
        r, g, b = vals
        return r >= 0.55 and g <= 0.35 and b <= 0.35 and (r - max(g, b)) >= 0.30
    if len(vals) == 4:
        c, m, y, k = vals
        return c <= 0.35 and m >= 0.55 and y >= 0.45 and k <= 0.45
    return False


def page_text(page) -> str:
    """Gom ký tự cấp độ char thành token/dòng để bắt chính xác ký tự lựa chọn tô đỏ."""
    chars = page.chars
    if not chars:
        return page.extract_text() or ""

    rows = {}
    for ch in chars:
        rows.setdefault(round(ch["top"] / 3), []).append(ch)

    lines = []
    for key in sorted(rows):
        row_chars = sorted(rows[key], key=lambda c: c["x0"])
        tokens = []
        cur_chars = []

        for ch in row_chars:
            txt = ch.get("text", "")
            if not txt or txt.isspace():
                if cur_chars:
                    tokens.append(cur_chars)
                    cur_chars = []
                continue

            if cur_chars:
                prev = cur_chars[-1]
                gap = ch["x0"] - prev["x1"]
                prev_w = max(prev["x1"] - prev["x0"], 2.0)
                if gap > max(2.5, prev_w * 0.65):
                    tokens.append(cur_chars)
                    cur_chars = [ch]
                else:
                    cur_chars.append(ch)
            else:
                cur_chars = [ch]

        if cur_chars:
            tokens.append(cur_chars)

        merged_tokens = []
        idx = 0
        while idx < len(tokens):
            t1 = "".join(c["text"] for c in tokens[idx])
            if (
                idx + 1 < len(tokens)
                and re.fullmatch(r"[a-dA-D]", t1)
                and "".join(c["text"] for c in tokens[idx + 1]) in (".", ")")
            ):
                merged_tokens.append(tokens[idx] + tokens[idx + 1])
                idx += 2
            else:
                merged_tokens.append(tokens[idx])
                idx += 1

        parts = []
        seen_non_radio = False
        for tok_chars in merged_tokens:
            t = "".join(c["text"] for c in tok_chars)
            has_red = any(
                is_red(c.get("non_stroking_color")) or is_red(c.get("stroking_color"))
                for c in tok_chars
            )
            if not seen_non_radio and re.fullmatch(r"[a-dA-D][\.\)]", t):
                if has_red:
                    t = MARK + t
                seen_non_radio = True
            elif not RADIO_LINE_RE.match(t):
                seen_non_radio = True
            parts.append(t)

        line = " ".join(parts).strip()
        if line:
            lines.append(line)

    return "\n".join(lines)