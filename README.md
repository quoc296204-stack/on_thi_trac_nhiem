# 📝 Ôn thi trắc nghiệm từ file PDF

Ứng dụng web xây dựng bằng **Streamlit** và **pdfplumber**, giúp tách câu hỏi trắc nghiệm từ file PDF đề thi (tự động nhận diện đáp án tô đỏ, đáp án inline hoặc bảng đáp án cuối file) và ôn tập qua 3 chế độ: **Thẻ học (Flashcard)**, **Làm trắc nghiệm**, và **Xem đáp án**.

---

## ✨ Tính năng chính

- **Tải lên nhiều file PDF cùng lúc:** Hỗ trợ kéo thả nhiều đề thi PDF, tự động lọc nhiễu văn bản từ đề xuất/export (như tag Moodle, watermark Studocu, ký tự nút radio OCR).
- **Nhận diện đáp án linh hoạt:**
  - Tự động phát hiện ký tự lựa chọn (`a. b. c. d.` hoặc `A. B. C. D.`) được **tô đỏ** (hỗ trợ cả hệ màu RGB và CMYK).
  - Nhận diện đáp án ghi ngay trong câu (ví dụ: `Đáp án: B`, `Answer: C`).
  - Tách bảng đáp án ở cuối file (ví dụ: `1-B, 2-C, 3-A...`).
  - Hỗ trợ **nhập tay bổ sung** trực tiếp trên giao diện cho những câu chưa nhận diện được đáp án.
- **Tự động chia đề:** Các file có nhiều hơn `50` câu sẽ được chia thành các đề nhỏ (tối đa 50 câu/đề) ở thanh bên trái để tiện ôn tập.
- **3 chế độ học tập:**
  - **🃏 Thẻ học (Flashcard):** Chọn thử đáp án hoặc lật thẻ xem đáp án, đánh dấu *đã thuộc / chưa thuộc*, lọc *"Chỉ ôn thẻ chưa thuộc"*, hỗ trợ phím mũi tên trái (`←`) / phải (`→`) để chuyển thẻ nhanh. Tiến độ được lưu tự động vào file `tien_do.json`.
  - **✍️ Làm trắc nghiệm:** Làm toàn bộ câu hỏi trong đề, nộp bài để chấm điểm ngay và xem lại chi tiết các câu làm sai. Hỗ trợ trộn thứ tự câu hỏi.
  - **📋 Xem đáp án:** Hiển thị nhanh toàn bộ câu hỏi và đáp án đúng của đề đang chọn.

---

## 📁 Cấu trúc thư mục

```text
NLP_trac_nghiem/
├── app.py                  # Điểm vào chính của ứng dụng Streamlit
├── config.py               # Cấu hình (số câu/đề, file lưu tiến độ, phiên bản parser)
├── requirements.txt        # Danh sách thư viện phụ thuộc
├── core/
│   ├── pdf_reader.py       # Đọc ký tự PDF và nhận diện chữ cái tô đỏ
│   ├── parser.py           # Tách câu hỏi, lựa chọn, đáp án và lọc nhiễu
│   ├── decks.py            # Chuẩn hóa UID và chia danh sách đề
│   └── progress.py         # Đọc/ghi tiến độ học vào tien_do.json
├── ui/
│   └── hotkeys.py          # Hỗ trợ phím tắt <- / -> cho chế độ Thẻ học
└── views/
    ├── flashcard.py        # Giao diện chế độ Thẻ học
    ├── quiz.py             # Giao diện chế độ Làm trắc nghiệm
    └── answer_key.py       # Giao diện chế độ Xem đáp án
```

---

## 🚀 Cài đặt và chạy ứng dụng

### 1. Tạo môi trường ảo và cài thư viện

Trên **Windows (PowerShell)**:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Trên **macOS / Linux**:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Chạy ứng dụng

```bash
streamlit run app.py
```

> **Lưu ý trên Windows:** Nếu gặp lỗi `Fatal error in launcher` do thư mục `venv` từng bị di chuyển hoặc đổi tên, bạn có thể chạy trực tiếp bằng:
> ```powershell
> .\venv\Scripts\python.exe -m streamlit run app.py
> ```

---

## ⚙️ Cấu hình

Bạn có thể điều chỉnh các thông số mặc định trong `config.py`:

| Biến | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `MAX_QUESTIONS_PER_EXAM` | `50` | Số câu hỏi tối đa trong mỗi đề khi tự động chia đề |
| `PROGRESS_FILE` | `tien_do.json` | File JSON lưu trạng thái các thẻ đã thuộc |
| `PARSER_VERSION` | `"v6"` | Chuỗi phiên bản parser để làm mới cache khi thay đổi logic tách đề |

---

## 📄 Định dạng PDF đầu vào khuyến nghị

- File PDF chứa văn bản (text-based PDF, không phải ảnh scan thuần chưa OCR).
- Câu hỏi bắt đầu bằng các dạng phổ biến như: `Câu 1`, `Câu hỏi 1`, `Question 1`, `1.`, `1)`.
- Các lựa chọn nằm bên dưới câu hỏi theo dạng `a. b. c. d.` hoặc `A. B. C. D.` (hoặc `a) b) c) d)`).
- Đáp án đúng được tô đỏ ở ký tự lựa chọn, ghi rõ `Đáp án: X`, hoặc liệt kê trong bảng đáp án cuối file.

---

## 🛠️ Hướng dẫn tiền xử lý file PDF trước khi đưa vào app

Để app tách câu hỏi, đáp án và bài đọc chính xác nhất (đặc biệt với đề tiếng Anh hoặc đề xuất từ Word/web), bạn nên kiểm tra nhanh các điểm sau trước khi tải file lên:

### 1. Kiểm tra loại PDF (Text PDF vs. Scan ảnh)
- Thử mở file PDF và **bôi đen copy thử một đoạn chữ**.
- Nếu **không bôi đen được** (file dạng ảnh scan), bạn cần chạy **OCR** trước (bằng Adobe Acrobat, Google Drive, hoặc công cụ OCR trực tuyến) rồi lưu lại thành PDF có lớp văn bản.

### 2. Chuẩn hóa định dạng câu hỏi & đáp án
- **Đánh số câu rõ ràng:** Mỗi câu nên bắt đầu bằng `Câu 1.`, `Question 1.` hoặc `1.` ở đầu dòng.
- **Lựa chọn `A. B. C. D.`:** Mỗi lựa chọn nên có dấu chấm hoặc ngoặc đơn (`A.`, `B.`, `C.`, `D.` hoặc `A)`, `B)`...), tránh dính sát vào chữ phía trước.
- **Đánh dấu đáp án đúng (chọn 1 trong 3 cách):**
  1. Tô màu **đỏ** trực tiếp vào chữ cái lựa chọn (ví dụ tô đỏ chữ `C.` trong Word trước khi xuất PDF).
  2. Ghi đáp án ngay dưới mỗi câu theo mẫu `Đáp án: C` hoặc `Answer: C` (có thể có mũi tên `→ Đáp án: C`).
  3. Đặt **bảng đáp án ở cuối file** với tiêu đề `Đáp án` và các cặp `1-B, 2-C, 3-A...` (hoặc `1. B`, `2. C`).

### 3. Xử lý đề tiếng Anh có bài đọc (Reading / Cloze Test)
- **Đặt tiêu đề phần rõ ràng phía trên đoạn văn**, ví dụ:
  - `III. Read the passage and choose the correct answer`
  - `IV. Read the text and circle the best answer`
  - `Passage 1` hoặc `Reading comprehension`
- **Thứ tự chuẩn:** Tiêu đề phần → Đoạn văn bài đọc → Các câu hỏi `1.`, `2.`, `3.`...
  App sẽ tự động tách riêng đoạn văn bài đọc, không làm dính bài đọc vào đáp án câu trước đó, và hiển thị kèm đoạn văn cho từng câu hỏi tương ứng.
- **Lưu ý với bài tự luận / điền từ không có A/B/C/D** (như *Write ONE word for each space*, *Complete the second sentence...*): vì app chỉ hỗ trợ trắc nghiệm có ít nhất 2 lựa chọn (`A.`, `B.`...), các phần tự luận này sẽ được tự động bỏ qua.

### 4. Loại bỏ nhiễu header / footer (nếu có)
- Nếu tự xuất PDF từ Word/Google Docs, nên **tắt số trang** (`Trang 1`, `Page 1`) và xóa watermark ở header/footer để tránh số trang xen vào giữa đoạn văn bài đọc.
- Với file tải từ web (Moodle, Studocu...), app đã tự động lọc các nhãn phổ biến (`Đoạn văn câu hỏi`, `Chưa trả lời`, `Đạt điểm...`, watermark Studocu), nhưng nếu file có định dạng lạ bị lỗi tách, bạn có thể copy nội dung sang Word, dọn nhanh các dòng thừa rồi xuất lại PDF sạch.
