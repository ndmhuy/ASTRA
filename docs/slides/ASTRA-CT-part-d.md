## D1 — Cùng câu 5, khác ý định: xem, kiểm hay sửa?

**Mục đích:** Đưa lời nói về đúng thao tác của ứng dụng.

**Mẫu → quyết định:** Cùng “đáp án câu 5”, khác động từ/phủ định → tách hiểu ý định khỏi thực thi.

- **Đã có mã (`1ace642`):** thư viện chỉ dẫn/hành động hữu hạn → lớp diễn giải ý định, tham số → kiểm đúng đề, phiên bản, quyền/xác nhận → thực thi, quan sát kết quả.
- **Đề xuất trước khi vá lỗi:** chốt bộ tình huống và kết quả mong đợi, gồm cách nói tương đương, phủ định, đổi đề, kết quả muộn; kiểm quy trình trước, đo hiểu ngôn ngữ riêng.

**Ví dụ tự tạo cho bộ kiểm đề xuất — Phần I:**

| Lời giáo viên | Ý định cần phân biệt |
| --- | --- |
| “Cho xem đáp án câu 5.” | Đọc đáp án. |
| “Kiểm đáp án câu 5.” | Kiểm tra, chưa tự sửa. |
| “Sửa đáp án câu 5 thành B.” | Yêu cầu ghi B qua kiểm quyền/xác nhận. |
| “Đừng đổi đáp án câu 5.” | Giữ đáp án. |

**Bằng chứng:** **197 mục offline**, khung ý định gán sẵn, **0 lần gọi mô hình AI**. Pha tự động 27/11: **8 lần gọi, 7 khung phản hồi hợp lệ, 1 hết hạn**. Kết quả thao tác: **4 luồng thành công + 1 lỗi sản phẩm được sửa sau + 2 ca loại do bộ chạy thử + 1 hết hạn; 0 lần ghi đề**. Chưa đo hiểu lời người dùng mới.

**Chốt:** Hiểu đúng lời, được phép làm và làm xong cần bằng chứng riêng.

**Ghi chú người nói:** Bốn câu là ví dụ đề xuất, chưa xác nhận bốn thao tác đã chạy thật. Offline gồm 153 bản ghi ngữ nghĩa, 21 kịch bản/28 lượt và 23 ca đối kháng; chia 101 mục phát triển/96 mục đánh giá. Nhãn tổng hợp cần xem lại, mới là tập ban đầu so với mục tiêu khoảng 700 mục. Hai thành công cục bộ không gọi AI; số lần gọi về sau của phiên lên 12, khác pha 8 lần trên. Pha này không yêu cầu sinh/duyệt/xuất đề; khung hợp lệ chưa chứng minh thao tác thành công.

**Nguồn:** [Agent, §3](ASTRA-CT-agent-evidence.md); [cross-check D1](crosscheck-d.md); [kiểm nguồn, bảng số liệu/kiến trúc](review-evidence.md).

---

## D2 — Xếp cấu hình bằng cả kết quả và tài nguyên

**Mục đích:** Đọc bảng kết quả pipeline, tức quy trình sinh–giải–rà soát–sửa đề.

**Báo cáo v2 (quy trình sau tối ưu), chưa kiểm độc lập nhãn “đúng”/biên nhận:** Bộ nguyên hàm–tích phân; **3 lượt mang nhãn 101/202/303 × 22 câu = 66 câu/cấu hình**. Xếp trong mẫu theo số câu được ghi nhận đúng, rồi ít báo động thừa; chưa phải ưu thế thống kê.

| Hạng | Cách chạy v2 — Haiku 5.5 (nhãn báo cáo) | Format/PDF: đúng cấu trúc, tạo được PDF | Đúng/66 | Báo động thừa: câu đúng bị đánh dấu | Giây TB/đề 22 câu | Token ghi nhận TB/đề |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Song song + sửa có mục tiêu | 3/3 | **65/66** | **0** | **186.2 ± 28.1** | **161,344 ± 14,327** |
| 2 | Tuần tự + sửa có mục tiêu | 3/3 | **65/66** | **2** | 223.8 ± 38.7 | ≥144,887 |
| 3 | Song song, trước sửa | 3/3 | 63/66 | 1 | 148.4 ± 26.8 | 139,002 ± 12,973 |
| 4 | Tuần tự, trước sửa | 3/3 | 55/66 | 4 | 182.6 ± 11.9 | ≥126,372 |

**Sau sửa:** quan sát **0 câu từ đúng thành sai trong 6 lượt** (3 × 2 cấu hình). Mỗi cấu hình vẫn có **1 câu sai không bị đánh dấu**.

**Ví dụ, mẫu → quyết định:** Cùng 65/66 nhưng số cảnh báo thừa khác nhau → xét thêm phát hiện lỗi, thời gian và token, không chỉ tỷ lệ đúng.

**Tham chiếu lịch sử, không đối chứng:** Sinh một lượt (one-shot), **Haiku 5.5 theo báo cáo**: **50/66; 93.3 giây; 9,792 token/lượt**. So với mốc hệ thống này, song song v2 dùng khoảng **2× thời gian / 16.5× token ghi nhận**. Không quy tác dụng riêng cho vòng sửa hoặc suy thành so sánh trực tiếp Haiku–Opus.

**Giới hạn chọn mô hình:** Opus 5.5 medium (mức suy luận vừa) xuất hiện ở các cấu hình trước, không được thử trong v2. Chưa có phép thử đối chứng quét các mức suy luận để kết luận mô hình tốt nhất nói chung.

**Chốt:** Trong mẫu, có kết quả tốt hơn sau sửa nhưng vẫn sót lỗi và tốn tài nguyên.

**Ghi chú người nói:** Nhãn lượt chưa chứng minh ba lần lấy mẫu ngẫu nhiên độc lập. Hai lượt nhãn 101 sau sửa hoàn tất nhờ chạy tiếp từ điểm lưu; 3/3 chưa phải đều đạt ngay. Giây trung bình ba lượt tính tới PDF, chưa gồm chuẩn bị/chấm/sửa mã hay giáo viên duyệt; ± là độ phân tán nguồn báo, token chưa phải hóa đơn. One-shot dùng điều kiện lịch sử khác; dưới hợp đồng v2 chặt hơn chỉ vượt 1/3 lượt. Chưa chạy lại hay chấm độc lập các kết quả này.

**Nguồn:** ASTRA `1ace642:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, §§3–5, runtime `3cd28cd`; [kiểm nguồn E6, E8 và giới hạn token](review-evidence.md).

---

## D3 — Còn thiếu phép thử nào trước khi dùng trọn luồng?

**Mục đích:** Chuyển giới hạn bằng chứng thành các phép thử tiếp theo.

| Khoảng trống — trạng thái hiện có | Phép thử tiếp theo — **đề xuất** |
| --- | --- |
| **Toàn luồng E-R4, bộ khác D2:** **3/12 lượt theo lịch** tới TEX, tệp dàn trang; cả ba thuộc bộ giải tích hẹp (`case_01`): 2/6 tắt, 1/6 bật truy xuất, chỉ **1 cặp hoàn tất**; **chưa ghi nhận PDF thành công**. | Kiểm lỗi lời giải Phần III và môi trường tạo PDF; chạy lại đủ 12 lượt, giữ cả lượt lỗi trong mẫu số. |
| **Truy xuất bổ sung nguồn (RAG), báo cáo 6 cặp bật/tắt:** bước soạn đầu tiên dùng thêm **21.3k token/đề**; độ phủ dấu vết nguồn (**provenance**) **0→100%**. | Đối chiếu đúng nguồn/nội dung, chấm mù độc lập và đo tài nguyên toàn luồng; gắn thông tin nguồn chưa chứng minh câu đúng. |
| **Biến đổi câu theo luật và AI gợi ý dạng khác:** chưa có bộ thử ASTRA đo mức tăng đa dạng. | Cùng ma trận, so sánh độ đúng, nhóm cách suy luận, gần trùng và thời gian giáo viên sửa. |
| **Hội thoại:** kiểm offline và phản hồi thật hợp lệ chưa chứng minh hoàn tất học thuật qua chat. | Thử với người dùng mới, gồm phủ định/đổi đề; theo dõi từ lời nói → sinh đề → giáo viên duyệt → đúng PDF của bản đã duyệt. |

**Phép đo truy xuất riêng E-R2:** 40 ca (32 dương/8 cần báo thiếu); điểm khớp mã chương trình **0.4570→0.9032** là trung bình **31 ca dương có nhãn**. Kết quả báo thiếu/từ chối **7/8** được tính riêng; chưa đo đáp án đúng.

**Ví dụ, mẫu → quyết định:** Báo cáo quy **6/9 lượt lỗi E-R4** cho đơn vị/dấu % trong lời giải Phần III → ưu tiên kiểm định dạng này rồi đo lại toàn luồng trước khi kết luận về lợi ích RAG.

**Chốt:** Cần bằng chứng nối các tầng; báo cáo kết quả và kiểm chứng độc lập phải được ghi riêng.

**Ghi chú người nói:** E-R4: 2 bộ đề × 3 nhãn lượt × 2 nhánh; một lượt có nhiều lần gọi/chạy tiếp từ điểm lưu. Bộ đề tổng hợp (`case_02`) chưa hoàn tất. Nguồn phân biệt lỗi tạo PDF với chưa thử tạo; chưa mở biên nhận từng lượt, nên không nói cả 12 đều biên dịch. Phân loại lỗi 6/9 theo báo cáo chưa loại trừ ảnh hưởng RAG. Độ phủ nguồn tính trên vị trí câu yêu cầu, chỉ kiểm mã tài liệu/mã chương trình; 21.3k chỉ thuộc bộ soạn lượt đầu. Chấm tự động cùng họ AI chưa thay nhãn chuyên gia; các phép thử tiếp theo chưa được chạy ở đây.

**Nguồn:** ASTRA `1ace642:docs/reports/RAG_BENCHMARK_REPORT.md`, §§3, 5 và `src/exam_baseline/benchmarks/rag_ablation.py:413–430`; [cross-check, mẫu số và trạng thái](crosscheck-d.md); [kiểm nguồn E1–E2, E9–E10](review-evidence.md); [agent, §1 và §3](ASTRA-CT-agent-evidence.md).
