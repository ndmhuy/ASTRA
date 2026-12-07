# ASTRA — Tư duy thiết kế Chatbot Agent và bằng chứng cải tiến

## 1. Flow thinking

### Quyết định 1 — Thu hẹp phần AI phải tự quyết định

Tôi bắt đầu từ một nhu cầu cụ thể: giáo viên nói điều họ muốn làm, Agent giúp họ thực hiện bằng những chức năng ASTRA đã có. Với yêu cầu tạo đề, Agent phải đối chiếu loại đề được hỗ trợ, thu thập thông tin còn thiếu và xin xác nhận cấu hình trước khi chuyển sang thực hiện.

Khi thử nguyên mẫu, tôi nhận ra rằng hiểu được lời nói chưa đủ để điều phối đúng ứng dụng. Hệ thống còn phải chọn đúng thao tác, đúng đối tượng và đúng thời điểm.

Quan sát dẫn đến quyết định của tôi là: **cách diễn đạt có thể rất đa dạng, nhưng tập hành động hợp lệ của ứng dụng là hữu hạn.** Tôi tổ chức các hành động ấy thành instruction library và dùng lại luồng UI–Backend đang có. Agent chỉ được điều phối trong phạm vi ứng dụng thực sự hỗ trợ.

Như vậy, tôi giảm phần bất định phải giao cho model. Những gì ứng dụng xác định được bằng catalog, trạng thái và điều kiện thực thi thì ứng dụng chịu trách nhiệm. Chuỗi điều phối tiếp tục khi bước kế tiếp đã rõ, và dừng khi cần giáo viên xem kết quả hoặc quyết định. Đổi lại, thư viện hành động phải được cập nhật cùng ứng dụng.

### Quyết định 2 — Tách hiểu mục tiêu khỏi chọn thao tác

Có instruction library vẫn chưa giải quyết được việc chọn sai instruction. “Xem đáp án”, “kiểm tra lại đáp án” và “sửa đáp án” có từ ngữ gần nhau nhưng khác mục tiêu, chi phí và tác động lên đề.

Tôi vì thế chuyển trọng tâm từ việc yêu cầu model chọn mã thao tác sang việc yêu cầu nó biểu diễn **mục tiêu, đối tượng, phạm vi và ràng buộc**. Hệ thống dùng trạng thái thật để chuyển biểu diễn đó thành workflow.

Ví dụ, “Cho xem đáp án câu 3, đừng sửa đề” chứa một việc cần làm và một giới hạn phải giữ. Hệ thống cần thực hiện phép đọc và ngăn phép sửa. Nếu áp dụng phủ định cho toàn bộ lượt chat, nó vẫn có thể xử lý sai dù đã nhận ra đủ các từ trong câu.

**Cải tiến nằm ở việc giữ nguyên ý định của giáo viên qua bước chuyển từ ngôn ngữ sang hành động.** Tôi chấp nhận thêm phần biểu diễn và kiểm tra nếu nó giảm được các yêu cầu bị hiểu sai hoặc những lần giáo viên phải giải thích lại. Chi phí của cách biểu diễn này cần được đánh giá cùng độ đúng.

### Quyết định 3 — Biến lỗi riêng lẻ thành những nhóm tình huống có quy luật

Sửa từng câu chatbot chưa hiểu dễ khiến hệ thống chỉ tiến bộ trên những câu đã gặp. Tôi chuyển sang xem mỗi lỗi như dấu hiệu của một ranh giới chưa được thiết kế rõ: hỏi cách làm hay yêu cầu làm, xem hay sửa, đổi ý hay bổ sung, xác nhận hay chỉ nhắc lại.

Bộ tình huống được xây từ hành trình sử dụng ASTRA. Mỗi tình huống cần có mục tiêu giáo viên, trạng thái ứng dụng, kết quả mong muốn và điều không được xảy ra. Những cặp câu gần từ ngữ nhưng khác ý định giúp kiểm tra xem hệ thống có nắm đúng sự khác biệt ấy không.

**Đơn vị cần học và kiểm tra là tình huống có ngữ cảnh.** Tăng số câu chỉ có ý nghĩa khi mở rộng những nhu cầu hoặc ranh giới thực tế được bao phủ. Tôi giữ riêng các tình huống đánh giá để tránh dùng chính những câu đã sửa làm bằng chứng rằng hệ thống đã hiểu tốt hơn.

Bộ dữ liệu là phương pháp phát triển và kiểm chứng. Muốn khẳng định tác động riêng của nó cần một phép so sánh riêng; không quy toàn bộ tiến bộ của kiến trúc cho số lượng câu trong dataset.

### Quyết định 4 — Chỉ dùng LLM cho phần còn cần diễn giải

Khi đã xác định được những mục tiêu lặp lại và điều kiện thực hiện, một số yêu cầu đủ rõ để xử lý trực tiếp. Việc gọi LLM thêm một lần có thể tạo thời gian chờ mà không bổ sung thông tin cần thiết.

Tôi xây dựng cách xử lý có chọn lọc: yêu cầu đủ căn cứ được xử lý local; trường hợp chưa xác định chắc ý định chuyển sang LLM; thông tin chỉ giáo viên mới biết thì hỏi lại. Cả hai đường xử lý đều dùng chung bước kiểm tra và thực thi qua UI.

Tiêu chuẩn của tôi là **tiết kiệm inference trong điều kiện vẫn hoàn thành đúng mục tiêu**. Tôi cần đánh giá riêng phần local và phần fallback, vì một nhánh local nhanh và đúng chưa bảo đảm toàn bộ kiến trúc tốt hơn.

Kết quả benchmark bên dưới cho thấy ranh giới ấy rất rõ: local tạo lợi ích lớn ở nhóm nó giải quyết được, trong khi chất lượng toàn luồng hybrid vẫn cần cải thiện. Quyết định tiếp theo là giữ các đường local đã được kiểm chứng và kiểm tra những lỗi còn lại trên đường fallback, trước khi mở rộng phạm vi tự xử lý.

## 2. Benchmark — So sánh cùng tác vụ và cùng phiên bản ứng dụng

**Nguồn chính:** bộ V3 trong `astra-source-grounded-benchmark.zip`, main `35dbd02a8d92d27f67f53af6cd1c75d1c63d00e9`. Các nhánh dùng cùng alias model cấu hình `nghi/claude-haiku-5.5`, UI và native handlers. Tên model phía sau gateway chưa được xác minh độc lập.

Ba cấu hình:

- **A — Chọn thao tác trực tiếp:** model trả native operations. Đây là bản tái dựng có catalog đầy đủ, đã giới hạn thực thi.
- **B — Ngữ nghĩa, LLM-first:** model biểu diễn mục tiêu; hệ thống xử lý ngữ cảnh và lập workflow. Vẫn giữ xử lý xác nhận tường minh tại local.
- **C — Ngữ nghĩa, hybrid:** dùng local routing trước; chuyển LLM khi cần, rồi thực thi bằng cùng luồng nghiệp vụ.

Bảng dùng **38 mục tiêu có kết quả đối sánh ở cả ba cấu hình**. Kế hoạch gốc có 40 mục tiêu; hai lượt B tại H09 và H10 bị transport timeout khoảng 33 giây, được ghi riêng và loại cùng ID khỏi cả ba cột đối sánh. Một lượt mỗi cấu hình trên mỗi mục tiêu; 114 kết quả theo cấu hình tương ứng với 38 mục tiêu, không phải 114 tình huống độc lập.

| Chỉ số trên cùng 38 mục tiêu | A — Thao tác trực tiếp | B — Ngữ nghĩa, LLM-first | C — Ngữ nghĩa, hybrid |
| --- | ---: | ---: | ---: |
| Hoàn thành đúng toàn bộ mục tiêu | 27/38 | **34/38** | 30/38 |
| Tỉ lệ hoàn thành | 71,1% | **89,5%** | 78,9% |
| Tín hiệu hỏi lại không cần thiết¹ | 9 | **3** | 5 |
| Số lần gọi Chat model | 38 | 39 | **32** |
| Trung vị thời gian xử lý tác vụ² | 5,735 giây | 5,133 giây | **5,016 giây** |
| P95 thời gian xử lý tác vụ² | 8,586 giây | 8,723 giây | 10,800 giây |
| Tác vụ đúng mà không gọi Chat model | 1 | 1 | **7** |
| Input tokens được gateway báo cáo | 192.946 | 312.725 | 256.682 |
| Output tokens được gateway báo cáo | 3.429 | 4.100 | 3.623 |
| Cache-read tokens, ghi riêng | 26.112 | 177.408 | 150.528 |
| Chi phí quy đổi ước tính³, USD | 0,020514 | 0,045569 | 0,037879 |

¹ Đây là chỉ báo tự động của harness, không phải số lần giáo viên thật báo khó chịu hay khảo sát người dùng.

² Thời gian hoạt động tính từ gửi yêu cầu qua các lượt kịch bản, có cả ca không đạt. Không tính thời gian người thật đọc, suy nghĩ và gõ; không phải thời gian sinh một đề đầy đủ. P95 trên 38 mục tiêu là thống kê mô tả của tập thử.

³ Archive quy đổi theo gói mua: `r = 120000 / (26030 × 50000000)` USD/quota-unit; ước tính bằng `(input + output + cache-read + cache-create) × r`, với các hệ số giả định bằng 1. Chưa xác minh được gateway có tính cache riêng và quy đổi các loại token thế nào. Đây là ước tính theo giả định của archive, **không phải hóa đơn được phân bổ cho từng nhánh**. Các loại token được giữ riêng để có thể tính lại khi biết cách tính phí.

## 3. Những cải tiến mà số liệu thực sự hỗ trợ

### Tầng ngữ nghĩa cho kết quả tốt hơn trên tập đối sánh V3

B hoàn thành thêm **7/38 mục tiêu** so với A, tương đương **+18,4 điểm phần trăm**. Tín hiệu hỏi lại không cần thiết giảm **9 → 3**. Trung vị thời gian xử lý tác vụ giảm khoảng **10,5%**.

Đánh đổi là lượng thông tin đưa vào model lớn hơn: input token tăng khoảng **62,1%**, cùng với cache-read và chi phí quy đổi tăng. Kết quả hỗ trợ việc ưu tiên biểu diễn và xử lý ý định rõ ràng hơn trên tập thử này. A/B khác cả prompt, contract và cách xử lý ngữ nghĩa, nên đây là hiệu quả của **gói thiết kế**, chưa cô lập riêng một trường hay một kỹ thuật.

Nhóm ngữ nghĩa/ngữ cảnh E2 được định nghĩa trong cùng bộ thử cũng cho thấy A đạt **24/32**, B đạt **30/32**: 24 cặp cùng đạt, 6 cặp chỉ B đạt, không có cặp chỉ A đạt và 2 cặp cùng không đạt. Đây là nhóm con chồng lấn của bộ thử, không được cộng thêm vào mẫu số 38.

### Local routing mang lại lợi ích rõ ở những trường hợp đã được giải quyết chắc chắn

Trong nhóm **7 mục tiêu hybrid hoàn thành local**, cả B và C đều đạt **7/7**. C dùng **0 call**, so với **6 call** của B; B vốn đã xử lý một mục tiêu không cần model. Trung vị thời gian xử lý giảm từ **4,531 giây xuống 0,063 giây**.

Đây là bằng chứng về một nhóm tác vụ mà hệ thống thực sự có thể giải quyết trực tiếp. Nhóm được xác định sau khi quan sát đường local, vì vậy không suy rộng mức giảm thời gian này thành mức cải thiện của toàn ứng dụng.

### Hybrid chưa đạt yêu cầu về độ đúng của toàn bộ luồng

Trên toàn bộ 38 mục tiêu, C giảm **17,9%** số call so với B và giảm khoảng **16,9%** chi phí theo giả định quy đổi. Nhưng số mục tiêu đạt giảm từ **34 xuống 30**; trung vị chỉ giảm **2,3%**, còn P95 tăng khoảng **23,8%**.

Cả 7 mục tiêu local đều đạt. **Tám mục tiêu không đạt của C đều đã đi qua fallback.** Trên 31 mục tiêu có fallback ở C, B đạt 27 và C đạt 23. Vì mỗi mục tiêu chỉ có một lượt chạy ở mỗi cấu hình, dữ liệu chưa xác định được phần chênh lệch đến từ biến thiên model, ngữ cảnh hay logic điều phối.

Với ưu tiên độ chính xác, kết quả hiện tại ủng hộ việc dùng **B làm mốc chất lượng**, giữ các đường local đã chứng minh có ích và tiếp tục cải thiện đường fallback của C. Chưa có cơ sở để tuyên bố hybrid vượt trội trên mọi mục tiêu.

## 4. Câu kết cho phần trình bày

> “Quá trình thiết kế của tôi đi từ việc nhờ AI hiểu yêu cầu đến việc phân định rõ trách nhiệm giữa AI và ứng dụng. Ứng dụng giữ tập hành động hợp lệ và điều kiện thực thi; tầng ngữ nghĩa giữ đúng mục tiêu của giáo viên; dữ liệu tình huống giúp kiểm tra các ranh giới; local routing giảm phần suy luận không cần thiết. Benchmark cho thấy lợi ích rõ của tầng ngữ nghĩa và của các đường local đã xử lý đúng, đồng thời chỉ ra rằng chất lượng fallback vẫn quyết định hiệu quả của toàn bộ hệ thống. Vì vậy, tiêu chí cải tiến của tôi là giảm công sức, thời gian và chi phí trong điều kiện vẫn đạt đúng mục tiêu người dùng.”

## Nguồn và phạm vi xác minh

- `astra-source-grounded-benchmark.zip → architectural-decision-v3/results/analysis.json`: `matched`, `unresolved`, `all_profiles`, `cohorts`, `scores`.
- `architectural-decision-v3/results/wire.jsonl`: số call, token, model alias và lỗi transport; số call và token trên nhóm 38 đã được cộng lại, khớp bảng.
- `architectural-decision-v3/SCORECARDS.md`, `PROTOCOL.md`, `EXECUTIVE_SUMMARY.md`, `DATASET_INVENTORY.md`: cấu hình, phép so sánh, giá quy đổi, nguồn dữ liệu và giới hạn.
- Kết quả đạt/không đạt và thời gian V3 được tổng hợp từ `analysis.json`/`SCORECARDS.md`. ZIP này không kèm `architectural-decision-v3/results/trials.jsonl`, nên tài liệu không tuyên bố đã chấm lại mọi trạng thái UI của V3 từ raw trials.
- Các phiên bản benchmark cũ được đọc để đối chiếu, không cộng vào mẫu số V3. Panel trong ảnh có 79 PASS, 4 FAIL, 13 BLOCKED và 24 NOT_RUN trên 120 ca kế hoạch là một phép thử UI có kiểm soát khác; không biến thành 120 tình huống LLM live.
- Các tác vụ được tác giả thiết kế dựa trên ứng dụng; không có mẫu ngẫu nhiên đại diện giáo viên hay kết quả khảo sát người thật trong bảng này. Không có đợt chạy API mới nào được thực hiện để soạn tài liệu.

