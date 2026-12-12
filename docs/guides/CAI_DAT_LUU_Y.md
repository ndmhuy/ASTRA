# Ghi chú cài đặt ASTRA (nguyên liệu cho hướng dẫn sử dụng)

Ghi ngày 12/12/2026, `main` 975f198.

## Cần cài trước

| Thứ | Phiên bản | Ghi chú |
| :--- | :--- | :--- |
| Git | bất kỳ | App tải thêm kho tham chiếu Toán qua Git. |
| Python | **đúng 3.11** (CPython) | Xem giải thích bên dưới. |
| Node.js | 24 trở lên | Để build giao diện. |
| Trình biên dịch LaTeX | không bắt buộc | Không có thì app tự tải Tectonic 0.17.0. |
| Poppler | nên có nếu dùng PDF scan | Bước đọc hình trong lập kế hoạch cần nó. |

### Vì sao đúng Python 3.11
Bộ lập kế hoạch (`src/astra_mas/`) được đóng gói sẵn dạng đã biên dịch (`.pyc`), không kèm mã nguồn.
File `.pyc` chỉ nạp được bằng đúng phiên bản Python đã tạo ra nó.
Với bản khác, app vẫn mở và các phần còn lại vẫn chạy, nhưng đề THPT tạo qua Chat báo chưa chạy được bước lập kế hoạch.

## Cài và chạy

macOS:

```bash
brew install python@3.11
```

```bash
git clone https://github.com/ndmhuy/ASTRA.git
```

```bash
cd ASTRA && python3.11 scripts/run_app.py
```

Windows: cài CPython 3.11, clone, rồi chạy `.\start.cmd`.

Mở `http://localhost:8001`, dán API key vào **Kết nối AI**. Key được lưu ở file `.env` trên máy.

## Lỗi dễ gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| Đã cài 3.11 mà vẫn không lập kế hoạch được | Thư mục `.venv` tạo bằng bản Python khác được dùng lại | Xóa `.venv` hoặc clone mới, chạy bằng `python3.11`. |
| `masPlanningAvailable=false` khi mới mở | Chưa nhập key, hoặc đang ở chế độ demo | Nhập key. |
| Chỉ bấm được Toán và V-ACT | Đang ở chế độ demo | Chạy bản thường, không đặt `EXAM_DEMO_MODE`. |
| Lần xem PDF đầu rất lâu | Tectonic đang tải gói TeX (đo được khoảng 5 đến 10 phút) | Chờ, cần mạng. |
| Lần xem PDF đầu báo lỗi quá thời gian | `main` hiện cắt ở 300 giây | Bấm thử lại. PR #124 nâng lên 1800 giây, **chưa merge**. |
| Cổng 8001 đang bận | App cũ chưa tắt | Tắt nó, hoặc thêm `--port 8004`. |

## Đã kiểm trên máy thật

| Máy | Đã kiểm |
| :--- | :--- |
| Mac (Apple silicon) | Python 3.11.18: app khởi động, 8 mẫu đề mở, smoke MAS đạt, 18/18 test MAS. |
| 2 máy Windows | PDF với Tectonic tự cài, bộ test (Python không phải 3.11 nên phần MAS bị bỏ qua hoặc chưa kiểm riêng). |

Chưa kiểm: sinh đề và lập kế hoạch bằng AI thật.
