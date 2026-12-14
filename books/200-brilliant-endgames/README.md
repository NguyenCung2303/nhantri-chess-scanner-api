# 200 Brilliant Endgames (Irving Chernev) — Bản dịch tiếng Việt

Dữ liệu sách đã số hóa để web dạy cờ vua đọc và hiển thị. Phạm vi hiện tại: **trang in 10–19** (Lời tòa soạn + Thế cờ tàn 1–9), trạng thái `draft`.

## Cấu trúc thư mục

```
books/200-brilliant-endgames/
├── book.content.json              # Nội dung sách (nguồn dữ liệu chính)
├── lesson-book.json               # Bố cục từng trang để dựng sách trên web
├── xem-thu-sach-lat-trang.html    # Bản xem thử sách lật trang (mở trực tiếp bằng trình duyệt)
├── xem-truoc-trang-10-11-17-19.png# Ảnh chụp xem trước vài trang
└── scripts/                       # Script đã dùng để tạo dữ liệu
```

## `book.content.json` (schema `nt-chess-book/1`)

Nội dung có cấu trúc, không phụ thuộc giao diện.

| Trường | Ý nghĩa |
|---|---|
| `schemaVersion`, `id`, `title`, `subtitle.vi`, `author`, `editors`, `editionYear` | Thông tin sách |
| `language` / `originalLanguage` | `vi` / `en` |
| `coverage` | Phạm vi trang in (`printedPages`) và mô tả nội dung đã có |
| `source` | Tên file Word gốc, mã `sha256`, ghi chú đối chiếu với PDF |
| `translatorNotes` | Ghi chú của người dịch (không thuộc sách gốc) |
| `sections[]` | Phần văn bản (vd. Lời tòa soạn): `id`, `type`, `title`, `printedPage`, `content`, `signature` |
| `problems[]` | 9 thế cờ tàn (xem dưới) |

Mỗi phần tử trong `problems[]`:

- `id`, `number`, `title`, `composer`, `year`, `award`, `task` (vd. “Trắng đi và thắng”), `printedPage`
- `board`: `fen`, `orientation`, `pieces.white` / `pieces.black` (dạng `e2P`, `f8K`…)
- `content`: các khối lời bình
- `solution`:
  - `pgn`: PGN đầy đủ kèm biến
  - `moves[]`: nước chính, mỗi nước có `san`, `uci`, `fenAfter`, `variations`
  - `mainline`, `result`, `resultVi`, `finalState`
- `review`: thế cờ và câu hỏi ôn tập

Toàn bộ FEN và nước đi đã được kiểm tra bằng thư viện `python-chess`.

## `lesson-book.json`

Bố cục trang cho trình dựng sách: `settings.sourceContent` trỏ tới `book.content.json`, `settings.pageAspect` = 0.707 (khổ A). `pages[]` gồm 10 trang, mỗi trang có `id`, `title`, `printedPage`, `background` và `elements[]`. Phần tử có `type` là `text` hoặc `chessboard`, vị trí `x`, `y`, `width`, `height` tính theo **% kích thước trang**, cùng `style`.

## Script (`scripts/`)

| File | Công dụng |
|---|---|
| `pgns.py` | Bảng FEN + PGN (có biến) của 9 thế cờ |
| `verify.py` | Kiểm tra FEN/PGN bằng `python-chess`, in kết thúc từng nhánh (chiếu hết / hòa pat) |
| `build.py` | Đọc file Word gốc → tạo `book.content.json` |
| `lessonbook.py` | `book.content.json` → `lesson-book.json` |
| `mkflip.py` + `flip_template.html` | Tạo `xem-thu-sach-lat-trang.html` (nhúng dữ liệu và ảnh quân cờ) |

Cách chạy (cần `pip install chess`):

```bash
python build.py book.content.json
python lessonbook.py book.content.json lesson-book.json
python mkflip.py xem-thu-sach-lat-trang.html
```

Lưu ý: các script còn đường dẫn cứng từ môi trường tạo ra chúng (`/tmp/scripts`, `/tmp/src/book.docx`, thư mục ảnh quân cờ của NhanTri-Codex-Scanner). Cần sửa các đường dẫn này trước khi chạy lại. Web chỉ cần đọc hai file JSON, không cần chạy script.

## Đọc từ dự án khác

Link raw (sau khi PR được merge vào `main`):

```
https://raw.githubusercontent.com/NguyenCung2303/nhantri-chess-scanner-api/main/books/200-brilliant-endgames/book.content.json
https://raw.githubusercontent.com/NguyenCung2303/nhantri-chess-scanner-api/main/books/200-brilliant-endgames/lesson-book.json
```
