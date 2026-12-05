# Review CT — ASTRA, bản nháp Xingchi

Ngày review: 01/12/2026. Đối tượng: [ASTRA-CT-draft-xingchi.md](/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-draft-xingchi.md), 20 slide. Số slide trong báo cáo này là số của **bản nháp hiện tại**. Đây là review lập luận theo môn Computational Thinking (CT, tư duy tính toán), không phải nghiệm thu mã nguồn hay chất lượng học thuật của ASTRA.

**Kết luận:** Bản nháp đã có mục đích và thông điệp chốt ở cả 20 slide; phân rã vai trò, họ câu tham số và sửa có mục tiêu là những ví dụ CT có thể giải thích tốt. Tuy nhiên, chưa đáp ứng trọn góp ý giảng viên: slide 01 thiếu khối bài toán ngôn ngữ tự nhiên 3–4 dòng, đặc tả vào/ra có kiểu dữ liệu và cặp ví dụ vào/ra tương ứng. Nhận diện mẫu là phần yếu hơn ba trụ còn lại: slide 05, 07, 10 và 17 thường mô tả hành vi hệ thống mà chưa chỉ ra các trường hợp giống nhau và vì sao mẫu đó dẫn tới giải pháp. Slide 19 có mẫu lỗi định lượng nhưng chưa nối rõ tới quyết định tiếp theo.

**Căn cứ đã đối chiếu trực tiếp**

Số trang dưới đây tính từ trang đầu PDF, bắt đầu bằng 1. Khuôn câu S + tần suất + V + O được kiểm theo yêu cầu của nhiệm vụ này; không gán khuôn ngữ pháp ấy thành một định nghĩa CT trong bài giảng.

| Mã | Nguồn | Tiêu chí sử dụng |
| --- | --- | --- |
| C1 | [Slide01-IntroCompThinking (1).pdf](</Users/huynguyen/Downloads/Slide01-IntroCompThinking (1).pdf>) | Tr. 3–5: giải pháp có bước rõ, dữ liệu có tổ chức; định nghĩa bốn trụ. Tr. 6: CT không đồng nhất với lập trình. Tr. 10–11: phân biệt thiết kế với triển khai/đo, rồi dùng kết quả để cải tiến. |
| C3 | [Slide03-Mastering_Decomposition (1).pdf](</Users/huynguyen/Downloads/Slide03-Mastering_Decomposition (1).pdf>) | Tr. 2–5: phân rã theo cấu trúc, chức năng, dữ liệu, đối tượng, thời gian. Tr. 6: trách nhiệm đơn, dễ hiểu, có thể phát triển/kiểm riêng. Tr. 10: dùng sơ đồ phù hợp để thể hiện quan hệ. |
| C4 | [Slide04-Mastering_Pattern_Recognition (2).pdf](</Users/huynguyen/Downloads/Slide04-Mastering_Pattern_Recognition (2).pdf>) | Tr. 2: tìm tương đồng, xu hướng, đặc điểm chung hoặc lặp lại để tái sử dụng cách giải. Tr. 3–4: trích đặc trưng, phân nhóm, phân tích chuỗi, khớp mẫu. Tr. 7: mẫu nối các phần đã phân rã với mô hình trừu tượng và thuật toán. |
| C5 | [Slide05-Mastering_Abstraction (1).pdf](</Users/huynguyen/Downloads/Slide05-Mastering_Abstraction (1).pdf>) | Tr. 2: giữ thông tin quan trọng, bỏ chi tiết không cần. Tr. 3: khái quát bằng tham số, che cách thực hiện sau giao diện chức năng. Tr. 4, 6–7: trừu tượng dữ liệu/tầng/đối tượng và quan hệ giữa các trụ. |
| F3 | [IMG_6D3141A53BB1-3.jpeg](/Users/huynguyen/Downloads/IMG_6D3141A53BB1-3.jpeg) | Yêu cầu mô tả bài toán 3–4 dòng bằng ngôn ngữ con người, input, output; sample input/output; tên và kiểu dữ liệu input/output dưới mục “Abstraction of Problem Definition into Formal Specification”. Mỗi pattern cần giải thích cách áp dụng vào giải pháp. |
| F2 | [IMG_6D3141A53BB1-2.jpeg](/Users/huynguyen/Downloads/IMG_6D3141A53BB1-2.jpeg) | Yêu cầu làm rõ quan hệ pattern–algorithm; ví dụ hoặc ảnh để giải thích “Composer receives focus context”; dùng đúng tên trụ và giải thích quan hệ, không chỉ dán nhãn. |
| F1 | [IMG_6D3141A53BB1-1.jpeg](/Users/huynguyen/Downloads/IMG_6D3141A53BB1-1.jpeg) | Nhắc lại: một nhãn decomposition ở góc không được tính điểm nếu thiếu giải thích; cột Pattern phải thực sự là pattern; phần Algorithmic Design cần ví dụ/bằng chứng dễ hiểu. |

Các số slide 7/8/11/19/20/23 xuất hiện trong ảnh là số của bài trình bày được góp ý lúc đó. Không mặc định chúng trùng nội dung với slide cùng số trong bản nháp mới. Báo cáo áp dụng tiêu chí trong ảnh vào nội dung hiện tại.

**Các phát hiện cần xử lý trước khi dựng deck**

1. **F01 — Thiếu đặc tả bài toán bắt buộc; slide 01, dòng 40.** “Đầu vào gồm ý định, định dạng và tài liệu tùy chọn” mới là danh mục; “đầu ra gồm đề học sinh, khóa/lời giải riêng…” chưa có tên/kiểu dữ liệu. Ví dụ chỉ có lời yêu cầu, chưa có output tương ứng. Các con số 22 slot/34 cell ở slide 06 không thay được đặc tả vào/ra của toàn bài toán. Bổ sung đủ ba phần theo F3, rồi dùng lại cùng một ví dụ qua các trụ. Đây là thiếu sót trực tiếp so với góp ý, không chỉ là lựa chọn biên tập.

2. **F02 — Pattern chưa dẫn tới giải pháp; slide 05/07/10/17, dòng 134/178/246/405.** “Trợ lý hỏi”, “bộ truy xuất tìm”, “LLM đề xuất”, “bộ kiểm từ chối” là các hành động của giải pháp. Chúng chưa tự chứng minh nhóm đã nhận ra mẫu gì trong bài toán. Với mỗi nhãn nhận diện mẫu, cần có ít nhất hai trường hợp minh họa, đặc điểm chung, rồi một câu giải thích “vì các trường hợp cùng có X, nhóm chọn Y”. C4 tr. 2–4 và F1–F3 là căn cứ. Không cần bịa tần suất người dùng: có thể ghi rõ đây là các tình huống tự tạo để giải thích giả thuyết thiết kế.

3. **F03 — Phép trừu tượng hóa chưa thể hiện rõ phần được bỏ; slide 06/07/12/16/17/18, dòng 156/178/290/383/405/427.** Nêu tên slot, context, ý định hoặc revision mới cho thấy mô hình được giữ. Cần nói mô hình phục vụ quyết định nào và bỏ chi tiết nào ở đúng ranh giới đó. Ví dụ: revision/hash đủ cho cửa kiểm phê duyệt, nhưng nội dung đầy đủ vẫn cần cho giáo viên; không được hiểu “bỏ” là xóa thông tin cần cho giải hoặc review. Slide 09 đã thể hiện tốt hơn: thay hệ số riêng bằng tham số a và giữ điều kiện hợp lệ (C5 tr. 2–3, 6).

4. **F04 — Một số nhãn trụ dễ gây hiểu sai; slide 01/15/19/20, dòng 44/360/453/482.** “Xác định bài toán” ở slide 01 là bước chuẩn bị, không phải trụ thứ năm. Slide 15 chủ yếu là đo sau triển khai; nó cung cấp phản hồi cho thuật toán, không tự là một thuật toán. Slide 19 nêu “nhận diện nguyên nhân lỗi” nhưng cần chỉ đặc điểm lặp lại giữa các lỗi để chứng minh pattern recognition. Slide 20 nên diễn đạt “nhận ra cấu trúc lặp → xây mô hình chung”, thay vì để “nhận diện mẫu tạo cấu trúc đề” mang nghĩa mẫu tự tạo ra cấu trúc. Không cần gắn đủ bốn nhãn ở mọi slide (C1 tr. 5, 10–11; C4 tr. 7).

5. **F05 — Quy trình hợp lý nhưng một số quy tắc chưa đủ cụ thể để người nghe lần theo; slide 04/07/10/11/16, dòng 110/178/246/268/383.** Những động từ “xác định phạm vi”, “khớp yêu cầu”, “kiểm gần trùng”, “thử–đo–chọn”, “kiểm khả năng” cần ít nhất một điều kiện đầu vào, một quyết định và kết quả minh họa. Slide 14 và 18 đã có ví dụ rẽ nhánh rõ hơn. Đưa giới hạn một lượt sửa ở slide 14 lên sơ đồ để thấy điều kiện dừng. Không đòi model sinh câu giống hệt mỗi lần: tính rõ ràng nằm ở quy tắc điều phối/kiểm nhận; đầu ra LLM vẫn có bất định (C1 tr. 3–5; F2).

6. **F06 — Khuôn câu đúng hình thức chưa đồng nghĩa đã tìm thấy pattern; toàn bộ các mục “Câu mẫu”.** Cả 40 câu có bốn trường tách bằng dấu `|`, nhưng nhiều câu là quy tắc triển khai hoặc cam kết báo cáo. Tám câu cần lưu ý thêm về trường tần suất, liệt kê bên dưới. Đổi “khi” thành “mỗi khi” chỉ sửa cách diễn đạt, không bổ sung bằng chứng nhận diện mẫu. Giữ phân biệt quan sát, giả thuyết và quy tắc để tránh biến nhu cầu giả định thành kết quả khảo sát.

**Kiểm đủ 20 slide: bốn trụ, mục đích và thông điệp**

Tất cả 20 slide đều có **Mục đích** và **Thông điệp chốt** rõ trong bản Markdown. Bảng này đánh giá lập luận bên dưới các trường ấy, không coi sự có mặt của trường là bằng chứng đạt CT. Các hình hiện là chỉ dẫn dựng deck, chưa phải hình hay ảnh ứng dụng đã được xem.

| Slide hiện tại | Đánh giá CT và phần cần làm rõ |
| --- | --- |
| 01 — ASTRA biến yêu cầu thành đề kiểm được | Mục tiêu gói đề xem xét được là rõ. Thiếu bài toán 3–4 dòng, kiểu dữ liệu và sample output: F01. Sửa nhãn “Trụ CT” theo F04. |
| 02 — Bốn trụ CT dẫn tới quyết định thiết kế | Gọi đúng cả bốn trụ và có ánh xạ quyết định. Giữ làm bản đồ dẫn đường; câu “phần nào lặp lại” cần trỏ tới các trường hợp cụ thể ở 06/08, không chỉ tới tên chức năng. |
| 03 — Chia bài toán thành ba phần phụ thuộc | Phân rã theo chức năng hợp với C3 tr. 3; ví dụ đủ số/đúng chủ đề/đúng đáp án giúp phân biệt trách nhiệm. Thêm đầu ra bàn giao của từng nhánh để thấy vì sao ba phần có thể kiểm riêng dù có phụ thuộc. |
| 04 — Tách các bước đọc và hiểu đầu vào | Có phân rã công việc và thứ tự xử lý hợp lý; cần một ví dụ phần đọc thiếu dẫn tới tiếp tục hay dừng theo điều kiện nào. “Quyết định kể” liệt kê sáu bước nhưng “Hình” yêu cầu dải năm bước: thống nhất cách nhóm bước. |
| 05 — Hỏi phần thiếu, giữ phần đã rõ | Quyết định lưu trạng thái/hỏi phần thiếu có lý do. Nhãn pattern còn dựa vào một câu nhu cầu giả định; thêm hai yêu cầu thiếu cùng trường và chỉ cách điền/hỏi dùng chung. Ví dụ mâu thuẫn 45/90 phút cần thể hiện câu hỏi làm rõ hoặc kết quả xử lý, không chỉ nêu “cần được xử lý”. |
| 06 — Mỗi câu có địa chỉ và ràng buộc | Mẫu bốn ý a–d của P2 và phép tính 22 slot/34 cell là ví dụ rõ. Nối thẳng “cấu trúc lặp → địa chỉ (phần, câu, ý) → kiểm/sửa đúng ô”; chỉ rõ bỏ cách diễn đạt riêng nào khi ánh xạ vào ô, vẫn giữ văn bản gốc ở đâu về mặt khái niệm. |
| 07 — Chọn nguồn theo câu đang cần soạn | RAG được giải thích, nhưng “câu đạo hàm cần tài liệu đạo hàm” chưa chứng minh mẫu hay cách lọc. Cần hai slot có đặc trưng chung và một gói context cụ thể có trường/giá trị; nêu một tài liệu được nhận và một tài liệu bị loại. Đây cũng là cách trả lời góp ý “focus context” trong F2. |
| 08 — Đổi số chưa tạo ra một dạng bài mới | Ví dụ x² và 3x² làm rõ bất biến phương pháp; đây là phần pattern mạnh. Nối trực tiếp sang 09: cùng quy tắc suy luận cho phép dùng cùng họ tham số. Đổi nhiệm vụ sang xét đồng biến là khác mục tiêu, không mặc định đã giữ nguyên ràng buộc slot. |
| 09 — Biến đổi tham số bằng luật kiểm được | Khái quát hóa đúng theo C5 tr. 3; a khác 0 bảo đảm a, 2a, 4a, 8a phân biệt. Có luật, miền và hai kết quả nên lập luận khá đầy đủ. Giữ nhãn đề xuất và nói rõ chỉ tạo biến thể trong cùng họ. |
| 10 — Dùng LLM để đề xuất dạng câu mới | Mục đích và kiểm phạm vi rõ; phương trình tiếp tuyến y = 2ax − a phù hợp ví dụ. Riêng nhãn nhận diện mẫu chưa được chứng minh: việc LLM tạo câu khác không tự là mẫu nhóm đã nhận ra. Nối từ mẫu thiếu đa dạng ở 08 sang yêu cầu đề xuất khác mục tiêu, rồi giải thích cách phân loại và nhận/loại ứng viên. |
| 11 — Chọn mô hình theo phép kiểm nhiệm vụ | Chọn theo nhiệm vụ là hợp lý, nhưng lịch sử thử vài model chưa đủ mô tả thuật toán chọn. Nếu giữ nhãn thuật toán, nêu ứng viên, tiêu chí bắt buộc, quy tắc chọn khi nhiều ứng viên đạt và trường hợp không ai đạt; phần chưa có quy tắc phải ghi là hướng đề xuất. |
| 12 — Tách người soạn khỏi người giải | Phân rã trách nhiệm và ranh giới dữ liệu được giải thích bằng việc không gửi khóa Composer cho Solver. Đây là ví dụ tốt, không phải nhãn ở góc. Bổ sung một cặp gói gửi/gói giữ lại để làm rõ giao diện trừu tượng; dùng tiêu chí dừng phân rã của C3 tr. 6 để bảo vệ mức chia vai trò. |
| 13 — Chạy theo quan hệ phụ thuộc của việc | Quan hệ P2 xong trước → Solver P2 chạy, Reviewer đợi đủ là thuật toán có lý do. Đồ thị song song hợp lệ; không cần ép thành chuỗi tuyến tính. Nêu dữ liệu nào phải sẵn sàng trên cạnh và giữ giới hạn tài nguyên/mức song song trong chú thích. |
| 14 — Sửa đúng câu và đúng tác nhân | Cây Composer/Solver, ưu tiên Composer khi có cả hai lỗi, giữ câu không liên quan: lập luận CT rõ. Cho người nghe lần hai ví dụ tới trạng thái sau sửa; ghi một lượt sửa, không Reviewer vòng hai và còn cờ lên hình để tránh hiểu là vòng lặp tới khi đúng. |
| 15 — Đo tác dụng của một lượt sửa | Mục đích/takeaway khớp bảng 55→65 và 63→65 trên 66 câu. Đây là bằng chứng đo cho thiết kế 13–14; không coi việc vẽ biểu đồ là trụ thuật toán. Giữ phạm vi hẹp và tránh chuyển kết quả hai cấu hình thành quy luật mọi lượt chạy. |
| 16 — Hội thoại đi qua công cụ có ràng buộc | Phân rã hiểu/thực thi và trừu tượng ý định hợp lý. Ví dụ hiện chỉ nêu tên hành động; thêm một mục tiêu/tham số minh họa, điều kiện kiểm và kết quả xác nhận hoặc từ chối để thấy lời nói được chuyển thành thao tác ra sao. |
| 17 — Hành động theo đúng phiên làm việc | Trừu tượng phiên/revision và chặn kết quả muộn có lý do. “Này/vừa rồi” mới được gọi tên, chưa được so sánh giữa các tình huống; thêm hai tham chiếu và một trường hợp đổi phiên để nối mẫu phụ thuộc ngữ cảnh tới quyết định lưu trạng thái. |
| 18 — Duyệt và xuất đúng phiên bản của đề | r1 được duyệt, sửa thành r2 thì phải duyệt lại là ví dụ trừu tượng/thuật toán rõ. Viết điều kiện khớp revision và dấu vân tay trên sơ đồ; giải thích đây là nhận diện bản được duyệt, không chứng minh chất lượng đề. |
| 19 — Đánh giá riêng từng lời khẳng định | Phân rã tiêu chí đo là hợp lý và bảng tránh gộp sai loại bằng chứng. Dùng chính 6/9 thất bại cùng hợp đồng Solver P3 để nói đặc điểm lặp và quyết định kiểm tra tiếp; phân loại lỗi đơn lẻ chưa đủ chứng minh nhận diện mẫu. |
| 20 — Bốn trụ CT khép thành vòng cải tiến | Tổng kết bốn quyết định có nội dung, tốt hơn dán bốn nhãn. Cần một chuỗi nối lại cụ thể: mẫu ở 08 → tham số hóa 09 → luật kiểm → kết quả/giới hạn; hoặc lỗi tương đương 66/3 = 22 → đề xuất kiểm theo giá trị → phép đo tiếp theo. Giữ rõ phần đề xuất chưa replay. |

**Kiểm khuôn S + tần suất + V + O**

Các câu như “Một câu P2 trong khung Toán đang xét | luôn | chứa | bốn ý a–d” (06) có chủ thể, phạm vi và tính lặp rõ. “Giáo viên | đôi khi | nêu | mục tiêu trước định dạng” (05) đúng khuôn nhưng vẫn chỉ là giả thuyết như bản nháp đã ghi. Một quy tắc “Bộ kiểm | trước mỗi… | kiểm…” cũng đúng khuôn, nhưng là câu về giải pháp, cần một mẫu của bài toán để giải thích vì sao có quy tắc đó.

| Slide / câu / dòng | Trường hiện tại | Nhận xét và hướng chỉnh trong lần biên tập sau |
| --- | --- | --- |
| 02 / câu 2 / 72 | “khi nhiều trường hợp có chung ràng buộc” | Điều kiện áp dụng, chưa nói tần suất rõ. Có thể dùng “với mỗi nhóm trường hợp có chung ràng buộc”, rồi đưa ví dụ nhóm. |
| 05 / câu 2 / 144 | “khi yêu cầu còn mơ hồ” | Điều kiện của quy tắc hỏi. “Mỗi khi yêu cầu thiếu thông tin bắt buộc” rõ tính lặp hơn nếu đúng phạm vi quy tắc; không suy thành bằng chứng người dùng thường mơ hồ. |
| 08 / câu 1 / 209 | “dù đổi hệ số nhiều lần” | Có ý lặp nhưng chủ yếu là nhượng bộ. “Ở mọi biến thể chỉ đổi hệ số trong họ đang xét” làm rõ phạm vi bất biến; vẫn cần hai ví dụ như x² và 3x². |
| 08 / câu 2 / 210 | “khi dùng lại một ma trận” | Điều kiện cộng nhu cầu “có thể cần”, chưa là quan sát lặp. Giữ ở phần giả thuyết nhu cầu; không đổi thành “luôn cần” để ép khuôn. |
| 13 / câu 1 / 321 | “khi phần đó sẵn sàng” | Điều kiện khởi chạy. “Mỗi khi phần đó đủ điều kiện xử lý” rõ hơn nếu trình bày quy tắc; cần định nghĩa “đủ điều kiện”. |
| 15 / câu 2 / 366 | “trong cả hai cấu hình được báo cáo” | Đây là phạm vi hai kết quả đo, không phải tần suất tổng quát. Đặt ở phần kết quả thực nghiệm; không sửa thành “luôn tăng”. |
| 17 / câu 2 / 415 | “khi phiên làm việc không còn khớp” | Điều kiện từ chối. Có thể viết “mỗi khi phiên làm việc không còn khớp” và giữ một phản ví dụ kết quả muộn. |
| 18 / câu 2 / 437 | “khi tạo revision mới” | Điều kiện làm mất hiệu lực. “Mỗi khi làm thay đổi nội dung đã duyệt” diễn đạt tính lặp; liên kết rõ với revision/hash, không mở rộng sang mọi thay đổi giao diện. |

Không cần gán tất cả 40 câu thành “pattern đã phát hiện”. Chỉ rõ câu nào là mẫu cấu trúc, câu nào là quy tắc thực thi, kết quả đo hoặc giả thuyết giúp tránh lỗi mà F1 đã nêu về cột Pattern.

**Gợi ý tối thiểu để slide 01 đáp ứng F3**

Các đoạn sau là ví dụ biên tập do reviewer đề xuất, không phải schema API đã xác minh hay đoạn đã sửa vào bản nháp.

Mô tả bài toán bằng bốn dòng ngôn ngữ tự nhiên:

> Giáo viên cần soạn đề theo môn, nội dung và cấu trúc đã chọn.<br>
> Giáo viên cung cấp yêu cầu bằng lời và có thể kèm tài liệu tham khảo.<br>
> Bài toán là tạo các câu phù hợp, giải và kiểm tra chúng, đồng thời chỉ rõ phần chưa chắc chắn.<br>
> Kết quả cần có đề cho học sinh, đáp án/lời giải riêng và điểm cần giáo viên xem lại trước khi dùng.

Dưới tiêu đề giảng viên yêu cầu, **“Abstraction of Problem Definition into Formal Specification”**, có thể dùng mô hình khái niệm sau:

| Thành phần | Tên và kiểu dữ liệu gợi ý | Ý nghĩa |
| --- | --- | --- |
| Input | `request: String` | Yêu cầu nguyên văn của giáo viên. |
| Input | `format: Optional<FormatSpec>` | Cấu trúc đã chọn, nếu có. `FormatSpec` là record gồm môn `String`, lớp `Integer`, danh sách phần `List<PartSpec>` và thời lượng `Integer`; mỗi phần nêu loại câu và số câu. |
| Input | `references: List<Reference>` | Có thể rỗng. Mỗi phần tử gồm nhận diện nguồn và nội dung được cung cấp; thông tin đọc được/đọc thiếu phải còn phân biệt trong xử lý. |
| Output | `result: CandidatePackage or UnresolvedReport` | Hoặc gói đề ứng viên, hoặc báo cáo thông tin thiếu/xung đột cản trở xử lý; đây là tên khái niệm, không khẳng định tên trạng thái API. |
| Output thành công | `CandidatePackage {studentPaper: Document, key: List<Answer>, solutions: List<Solution>, findings: List<Finding>}` | Có đề học sinh và dữ liệu riêng của giáo viên, gắn câu bằng ID. “Ứng viên” không có nghĩa đã được giáo viên duyệt. |
| Output chưa giải quyết | `UnresolvedReport {issues: List<Finding>}` | Nêu thiếu gì hoặc xung đột gì, thay vì tạo đề dựa trên giả định không được công khai. |

Ví dụ vào/ra tương ứng có thể dùng ví dụ đạo hàm tự tạo đã có ở 08–09, với phạm vi nhỏ được ghi rõ:

- **Input minh họa:** `request = "Soạn một câu trắc nghiệm Toán 12 về giá trị đạo hàm"`; cấu trúc một câu bốn lựa chọn; tài liệu tham khảo rỗng. Đây là bài toán thu nhỏ để giải thích, không phải tuyên bố khung THPT cố định cho phép một câu.
- **Output minh họa:** đề học sinh: “Cho f(x) = 2x². Tính f′(2). A. 2; B. 4; C. 8; D. 16.” Dữ liệu giáo viên: khóa C; lời giải “f′(x) = 4x, nên f′(2) = 8”; không có phát hiện trong riêng ví dụ tự tạo này. ID câu nối đề với khóa/lời giải.
- **Nối với toàn hệ thống:** đầu vào 22 câu theo khung đang kể phải cho ra đủ cấu trúc 12 P1 + 4 P2 + 6 P3, với 34 đơn vị trả lời như 06. Không dùng output một câu làm bằng chứng đã đáp ứng đầu vào 22 câu.

Nêu phần giữ/bỏ của phép trừu tượng: giữ môn, phạm vi, cấu trúc, nguồn và địa chỉ để sinh/kiểm; với riêng bài toán kiểm số lượng/địa chỉ có thể tạm bỏ câu chữ cụ thể. Không bỏ câu chữ, công thức hay hình khi bài toán chuyển sang giải và review nội dung. Như vậy cùng một ví dụ thể hiện được mục tiêu của mô hình, đúng tinh thần C5.

**Các nối pattern → solution cần hiện trong bài nói hoặc trên hình**

| Slide | Mẫu cần chỉ ra | Quyết định được giải thích bởi mẫu |
| --- | --- | --- |
| 05 | Hai yêu cầu tự tạo đều đã có môn/chủ đề nhưng thiếu cùng thông tin cần thiết. | Lưu các trường đã rõ và chỉ hỏi trường thiếu; ghi đây là giả thuyết thiết kế, không phải thống kê giáo viên. |
| 06 | Bốn câu P2 của cùng khung đều chứa bốn ý a–d. | Dùng mô hình ô có địa chỉ (phần, câu, ý), từ đó kiểm 34 cell và sửa đúng vị trí. |
| 07 | Hai câu x² và 3x² cùng cần quy tắc đạo hàm lũy thừa, còn câu tiếp tuyến cần thêm thông tin về phương trình tiếp tuyến. | Nhóm theo đặc trưng nhiệm vụ để chọn context phù hợp; cho thấy gói gửi Composer khác nhau ở đâu. Cần xác minh trường context thật nếu dùng ảnh/chụp dữ liệu ứng dụng. |
| 08 → 09 | Đổi hệ số không đổi quy tắc suy luận của họ đang xét. | Khái quát f(x) = ax²; sinh a trong miền, tính khóa/nhiễu rồi kiểm hợp lệ. Đây là nối mẫu–trừu tượng–thuật toán rõ nhất hiện có. |
| 08 → 10 | Nhiều biến thể vẫn cùng phép suy luận, nên tăng số câu chưa đạt mục tiêu nhiều họ. | Đề xuất LLM mở rộng ứng viên theo mục tiêu khác được cho phép; kiểm lại slot và họ. Chưa có số đo thì giữ nhãn đề xuất. |
| 17 | Các cách nói “này/vừa rồi” đều cần đối tượng và trạng thái hội thoại để xác định ý nghĩa; đổi phiên làm đối tượng cũ không còn phù hợp. | Truyền và kiểm workspace/revision cùng tác vụ chờ, chặn hành động từ kết quả cũ. Dùng các cặp tình huống tự tạo để minh họa, không tuyên bố đã đo hiểu ngôn ngữ. |
| 19 → 20 | Theo số liệu bản nháp dẫn lại, 6/9 lượt thất bại cùng vấp hợp đồng Solver P3. | Ưu tiên điều tra/kiểm hợp đồng đó rồi đo lại hoàn tất toàn luồng. Đây là hướng cải tiến được suy ra; chưa là bằng chứng đã sửa xong hay đã replay. |

Thứ tự sửa nên là F01 trước, rồi hoàn thiện các nối mẫu–giải pháp, sau đó làm rõ phần giữ/bỏ của trừu tượng và các điều kiện thuật toán. Các mục đích/takeaway sẵn có dùng được; không cần thêm nhãn CT để bù cho phần giải thích thiếu. Khi dựng deck, đưa ví dụ và điều kiện quyết định lên hình, vì các ghi chú nguồn và giới hạn dài sẽ không tự hiện trước người nghe.

Phạm vi xác minh: đã đọc bản nháp, đối chiếu văn bản bốn PDF và xem trực tiếp cả ba ảnh góp ý. Không chạy ASTRA, benchmark, model hay giao diện; các số liệu và trạng thái sản phẩm trong bản nháp được xét về cách lập luận, không được nghiệm thu lại. Chỉ tạo tệp review này; không sửa bản nháp.
