import streamlit as st


def render_pdf_guide():
    """Hiển thị hướng dẫn tiền xử lý file PDF và sử dụng app cho người dùng."""
    st.subheader("📘 Hướng dẫn chuẩn bị & tiền xử lý file PDF")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            **1. Kiểm tra file PDF dạng văn bản (không phải ảnh scan)**
            - Mở thử file PDF và **bôi đen copy chữ**. Nếu không bôi đen được, hãy dùng công cụ OCR (Adobe Acrobat, Google Drive...) chuyển sang PDF có chữ trước khi tải lên.

            **2. Định dạng câu hỏi & lựa chọn chuẩn**
            - Đầu câu hỏi: `Câu 1.`, `Question 1.` hoặc `1.`
            - Các lựa chọn: `A. B. C. D.` hoặc `a) b) c) d)`
            - Nên **tắt số trang** (`Trang 1`, `Page 1`) và xóa watermark ở header/footer trước khi xuất PDF từ Word để chữ không bị xen vào giữa câu.
            """
        )

    with col2:
        st.markdown(
            """
            **3. Cách đánh dấu đáp án đúng (chọn 1 trong 3)**
            - **Tô màu đỏ** chữ cái đáp án đúng (ví dụ `C.`) trong Word trước khi xuất PDF.
            - Ghi ngay dưới câu: `Đáp án: C` (hoặc `→ Đáp án: C`, `Answer: C`).
            - Liệt kê bảng `Đáp án` ở cuối file: `1-B, 2-C, 3-A...`

            **4. Đề tiếng Anh có bài đọc (Reading / Cloze Test)**
            - Đặt tiêu đề phần rõ ràng phía trên đoạn văn (`III. Read the passage...`, `IV. Read the text...`, `Passage 1`...).
            - Thứ tự chuẩn: **Tiêu đề phần → Đoạn văn → Các câu hỏi `1., 2., ...`**
            - Các bài tự luận không có lựa chọn `A/B/C/D` sẽ được app tự động bỏ qua.
            """
        )

    with st.expander("🤖 Prompt chuẩn hóa file PDF bằng AI (Gemini / Claude / ChatGPT)", expanded=False):
        st.markdown(
            "Nếu file PDF của bạn bị lỗi font, scan ảnh, hoặc lộn xộn bố cục, hãy **đính kèm file PDF** vào **Gemini / Claude / ChatGPT** cùng prompt dưới đây, sau đó copy kết quả ra Word và lưu lại thành PDF:"
        )
        st.code(
            """Hãy trích xuất toàn bộ câu hỏi trắc nghiệm từ file PDF đính kèm và chuẩn hóa theo đúng định dạng văn bản sạch để đưa vào app ôn thi:

1. Xóa toàn bộ header, footer, số trang (Trang 1, Page 2...), watermark và các chữ thừa.
2. Giữ nguyên tiêu đề các phần bài đọc tiếng Anh (ví dụ: "III. Read the passage and choose the correct answer", "IV. Read the text and circle the best answer"), ngay bên dưới là đoạn văn bài đọc, rồi mới đến các câu hỏi đánh số 1., 2., 3...
3. Mỗi câu hỏi trắc nghiệm trình bày theo mẫu:
1. Nội dung câu hỏi
A. Lựa chọn A
B. Lựa chọn B
C. Lựa chọn C
D. Lựa chọn D
→ Đáp án: A

4. Nếu file gốc tô màu đỏ vào đáp án đúng hoặc có bảng đáp án ở cuối file, hãy đối chiếu và ghi rõ "→ Đáp án: X" ngay dưới mỗi câu.
5. Bỏ qua các phần bài tự luận viết câu không có lựa chọn A/B/C/D.""",
            language="text",
        )

    with st.expander("📄 Xem ví dụ mẫu định dạng đề tiếng Anh có bài đọc", expanded=False):
        st.code(
            """III. Read the passage and choose the correct answer
Intelligence pills
Some scientists have predicted that healthy adults and children may one day take drugs...

1. Only children will take pills to improve their intellectual performance.
A. Right    B. Wrong    C. Doesn't say
→ Đáp án: B""",
            language="text",
        )
