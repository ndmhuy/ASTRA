# Nhận xét bản nháp ASTRA từ góc nhìn giáo viên THPT

Ngày 01/12/2026. Tài liệu đọc: [ASTRA-CT-draft-xingchi.md](ASTRA-CT-draft-xingchi.md), đủ 20 slide và phần hướng dẫn người nói. Tôi đặt mình vào vai giáo viên dùng đề kiểm tra, quen ma trận và đáp án nhưng không biết lập trình hay cách xây dựng AI. Nhận xét chỉ dựa trên bản nháp này; tôi không kiểm lại các tài liệu được dẫn hoặc chạy sản phẩm.

Tôi hiểu ASTRA muốn giúp giáo viên đi từ yêu cầu ra đề đến một bản đề có đáp án, lời giải và những câu cần xem lại. Tuy nhiên, sau 20 slide, tôi vẫn chưa xác định được một giáo viên hiện có thể nhận trọn gói đầu ra nào qua một lần sử dụng thành công. Bài nói giải thích rất kỹ cách nhóm tổ chức hệ thống, nhưng hình ảnh sản phẩm giáo viên cầm được còn mờ.

Bản nháp có ưu điểm là nói rõ giới hạn và không coi AI đồng ý với nhau là bảo đảm đúng. Khi dựng slide, cần giữ những giới hạn quyết định cách hiểu kết quả ngay cạnh kết quả đó. Theo hướng dẫn đầu tài liệu, nhiều từ kỹ thuật chỉ nằm trong ghi chú người nói; các góp ý dưới đây áp dụng khi nội dung ấy được nói ra hoặc đưa lên màn chiếu, không có nghĩa phải chiếu toàn bộ ghi chú.

Bốn việc nên ưu tiên: cho xem gói đầu ra ngay ở slide 01; dùng nhãn trạng thái dễ hiểu cho phần đang nghiên cứu; kể rõ giáo viên làm gì ở mỗi bước; giải thích bằng chứng về câu đúng và tệp in được trước khi kết luận về độ tin cậy.

## Slide 01 — Nói rõ giáo viên nhận được gì

**Trích bản nháp:**

> ASTRA biến yêu cầu thành đề kiểm được

> Đầu ra gồm đề học sinh, khóa/lời giải riêng và các điểm cần xem lại.

**Tôi vướng:** “Đề kiểm được” chưa nói rõ là đề kiểm tra hay đề có thể kiểm chứng. “Khóa” có thể bị hiểu là thao tác khóa đề; tôi quen gọi là đáp án hoặc bảng đáp án. Tôi chưa thấy gói đầu ra là các tệp tải về hay các mục trong ứng dụng, và phần nào đã được tạo thành công thực tế. Câu yêu cầu về đạo hàm mới cho thấy đầu vào.

**Sửa bằng lời thường:** Có thể đổi tiêu đề thành **“ASTRA hướng tới gói đề, đáp án và danh sách câu cần xem lại”**. Đưa ba hình minh họa cạnh nhau: trang đề cho học sinh; trang đáp án/lời giải dành cho giáo viên; danh sách câu cần kiểm tra. Ghi rõ hình nào là sản phẩm chạy thật, hình nào chỉ minh họa mục tiêu. Dùng “bảng đáp án” thay “khóa”. Chưa có bằng chứng về tệp xuất thành công thì giữ chữ “hướng tới”.

## Slide 02 — Giải thích CT bằng công việc ra đề

**Trích bản nháp:**

> Bốn trụ CT dẫn tới quyết định thiết kế

> trừu tượng hóa tạo slot

**Tôi vướng:** Đầu tài liệu đã giải nghĩa CT là tư duy tính toán, nhưng tôi chưa thấy bốn trụ giúp gì cho việc ra đề. “Trừu tượng hóa” rồi “slot” nối hai từ chưa quen với nhau. “Soạn–vẽ–giải–review” trộn tiếng Việt với tiếng Anh.

**Sửa bằng lời thường:** Giữ nội dung phục vụ môn học, nhưng mỗi tên đi kèm một việc: “Phân rã: chia việc soạn, vẽ, giải và rà soát”; “Nhận diện mẫu: tìm các câu có cùng cách giải”; “Trừu tượng hóa: ghi yêu cầu của mỗi câu vào một dòng”; “Thiết kế thuật toán: quy định thứ tự làm, sửa và dừng”. Có thể dùng tiêu đề **“Bốn cách tổ chức bài toán ra đề”**, với phụ đề “Bốn trụ của tư duy tính toán”. Sau đó chỉ vào cùng một câu mẫu để minh họa cả bốn cách.

## Slide 03 — Ba phần cần tạo ra ba kết quả nhìn thấy

**Trích bản nháp:**

> Chia bài toán thành ba phần phụ thuộc

> Mỗi phần có trách nhiệm riêng, nhưng dùng chung dữ liệu đã kiểm.

**Tôi vướng:** “Phụ thuộc” không giúp tôi hình dung trình tự. Ví dụ “Đủ 22 câu chưa chứng minh đúng chủ đề” dễ hiểu, nên giữ, nhưng chưa nối ba phép kiểm với những thứ giáo viên được xem. Tôi cũng chưa biết đây là quy trình đã chạy liền mạch hay sơ đồ tổ chức dự kiến.

**Sửa bằng lời thường:** Đổi tiêu đề thành **“Làm rõ yêu cầu → soạn đề → kiểm tra bản nháp”**. Dưới mỗi bước ghi một kết quả: bảng yêu cầu; bản đề; danh sách lỗi/câu cần xem lại. Chỉ rõ bước nào đã nối trong bản đang trình bày, bước nào mới được kiểm riêng. Có thể nói: “Bảng yêu cầu cho biết phải có 22 câu và nội dung gì; bước kiểm tra đếm câu, đối chiếu chủ đề và kiểm đáp án.”

## Slide 04 — Cho thấy phần tài liệu đọc thiếu và cách xử lý

**Trích bản nháp:**

> Theo hợp đồng MAS lập kế hoạch

> Biên nhận cần nêu phần mất; chỉ phần đã xác lập mới có thể làm căn cứ lập kế hoạch.

**Tôi vướng:** Tôi không biết MAS là bộ phận nào, “hợp đồng” với ai, “biên nhận” có phải giấy xác nhận hay không. Ví dụ mất công thức trong tệp Word rất gần công việc của tôi, nhưng chưa cho thấy cảnh báo gì xuất hiện và tôi cần làm gì tiếp. Chuỗi xử lý có sáu bước, trong khi hướng dẫn hình ghi “Dải năm bước”.

**Sửa bằng lời thường:** Dùng tiêu đề **“Tài liệu đọc thiếu phải được báo rõ”**. Giải thích “bộ lập kế hoạch” là bộ phận chuyển yêu cầu và tài liệu thành bảng yêu cầu cho từng câu; gọi “biên nhận” là “bản báo phần đọc được và phần còn thiếu”. Minh họa một công thức bị mất và một thông báo đề xuất: *Tệp Word có công thức chưa đọc được; phần này chưa được dùng làm căn cứ ra đề.* Tiếp đó nói rõ luồng thực tế dừng, hỏi bổ sung hay tiếp tục trong phạm vi nào; không tự hứa một cách xử lý chưa được kiểm. Giới hạn về việc chưa nối vào giao diện nên hiện thành: “Đã mô tả và kiểm riêng; chưa chứng minh toàn bộ bước này chạy qua giao diện.”

## Slide 05 — Kể hết tình huống 45 phút

**Trích bản nháp:**

> Hỏi phần thiếu, giữ phần đã rõ

> yêu cầu 45 phút cần được xử lý như một khác biệt về định dạng, không âm thầm đổi khung cố định.

**Tôi vướng:** Tiêu đề rõ và có ích. Nhưng tình huống dừng ngay ở chỗ tôi muốn biết nhất: nếu tôi cần 45 phút, ASTRA có làm được không, hay yêu cầu tôi đổi lựa chọn? “Intake có trạng thái” và “cấu hình” không giúp tôi trả lời câu đó. “Khung THPT” cũng dễ khiến tôi hiểu là mọi đề ở bậc THPT đều phải 90 phút, 22 câu.

**Sửa bằng lời thường:** Giữ tiêu đề. Viết đủ đoạn hội thoại minh họa, có nhãn “tình huống giải thích”. Trợ lý phải nhắc lại rõ môn, lớp, chủ đề, thời lượng và số câu, rồi nói đúng khả năng của bản đang trình bày khi giáo viên yêu cầu 45 phút. Nếu chưa hỗ trợ, nói thẳng: *Khung đang xét là 90 phút, 22 câu; ví dụ này chưa chứng minh ASTRA tạo được đề 45 phút.* Dùng “các yêu cầu đã chọn” thay “cấu hình”, “bước nhận và làm rõ yêu cầu” thay “intake”.

## Slide 06 — Dùng phần, câu, ý trước khi dùng tên dữ liệu

**Trích bản nháp:**

> Slot là một câu có ID; cell là ô kế hoạch ở mức câu hoặc ý.

> Smoke N4 trả 34 ô, trạng thái ready và 66 cảnh báo không chặn

**Tôi vướng:** Tôi hiểu “Phần II, câu 1, ý b” ngay, nhưng phải học thêm slot, cell, ID và P2 để nghe cùng điều đó. Đoạn về trường `matrix` và dữ liệu nội bộ không giúp tôi sử dụng ma trận đề. Số 34 và 22 có lý do, nhưng 66 cảnh báo khiến tôi chưa biết bản kế hoạch này có đáng dùng và phải xem bao nhiêu chỗ.

**Sửa bằng lời thường:** Dùng tiêu đề **“Ghi yêu cầu đến từng câu, từng ý”**. Viết “Phần I”, “Phần II”, “Phần III” đầy đủ; vẽ một câu đúng/sai có bốn dòng a–d. Giải thích: “Đề có 22 câu, nhưng có 34 mục cần ghi yêu cầu vì mỗi câu đúng/sai có bốn ý.” Thay câu về lần thử bằng: “Lần thử lập được 34 mục, còn 66 cảnh báo: 33 chủ đề do hệ thống đề xuất và 33 mục tiêu mặc định chưa được duyệt.” Cho xem cách giáo viên nhận ra các mục đó; đừng để người nghe hiểu 66 cảnh báo là 66 câu sai hoặc “ready” là đã được giáo viên duyệt.

## Slide 07 — Cần thấy một nguồn cụ thể được chọn

**Trích bản nháp:**

> RAG, tức lấy tài liệu liên quan để bổ sung ngữ cảnh cho model, truy xuất bằng ràng buộc của slot.

> độ chính xác theo chương trình từ 0,457 với truy xuất phẳng lên 0,9032 với gói chủ đề có cấu trúc.

**Tôi vướng:** RAG đã được giải thích bước đầu, nhưng lời giải thích lại chứa “ngữ cảnh”, “model”, “truy xuất”, “slot”. Ví dụ tìm tài liệu đạo hàm còn chung chung: lấy từ đâu, giáo viên có xem lại được không? Hai con số có thể bị nhớ thành tỷ lệ câu đúng dù ghi chú đã phân biệt.

**Sửa bằng lời thường:** Nói: *Trước khi soạn một câu, hệ thống tìm phần tài liệu phù hợp với chủ đề và yêu cầu của câu đó.* Cho xem một đoạn nguồn kèm tên tài liệu và vị trí, rồi một yêu cầu câu hỏi sử dụng đoạn ấy; nếu chưa có ví dụ chạy thật thì ghi là minh họa. Với số liệu, gọi đúng là “điểm khớp tài liệu với chương trình trên 40 trường hợp thử”, giải thích cách tính trước khi giữ số. Đặt ngay cạnh số: “Đo việc chọn nguồn; chưa đo đáp án đúng.” Nói rõ thiếu nguồn thì giáo viên sẽ thấy thông báo nào.

## Slide 08 — Giữ tiêu đề, làm đầy đủ ba câu minh họa

**Trích bản nháp:**

> Đổi số chưa tạo ra một dạng bài mới

> Tính đạo hàm của x² và 3x² vẫn dùng cùng quy tắc.

**Tôi vướng:** Đây là một tiêu đề dễ hiểu và một vấn đề giáo viên quan tâm. Tuy nhiên, giáo viên ngoài môn Toán có thể chưa nhận ra sự khác nhau về cách giải chỉ qua tên nhiệm vụ. Câu chuyển “Ta dùng hai cách bổ sung nhau” dễ làm tôi nghĩ hai cách ở slide sau đã là chức năng đang dùng, dù giới hạn nói còn nghiên cứu.

**Sửa bằng lời thường:** Giữ tiêu đề. Đặt ba đề bài ngắn cạnh nhau: tính giá trị đạo hàm của hai hàm chỉ khác hệ số; đọc một bảng dấu đạo hàm để tìm khoảng đồng biến. Dưới hai câu đầu ghi “cùng các bước giải”; dưới câu thứ ba ghi “đổi nhiệm vụ, cần cách suy luận khác”. Gọi “họ câu hỏi” là “nhóm câu dùng cùng cách giải”. Chuyển bằng: *Nhóm đang đề xuất hai hướng tạo thêm câu; chưa có kết quả thử so sánh hai hướng này.*

## Slide 09 — Cho xem một biến thể hoàn chỉnh, ghi rõ đang đề xuất

**Trích bản nháp:**

> Mutation là phép biến đổi có luật trên một họ câu hỏi.

> Khóa là 4a; nhiễu có thể là a, 2a, 8a.

**Tôi vướng:** “Mutation” không cần thiết với tôi. “Khóa” và “nhiễu” khiến ví dụ khó đọc hơn một câu trắc nghiệm hoàn chỉnh. Kiểm bốn giá trị khác nhau chưa cho biết các đáp án sai có phù hợp lỗi học sinh thường mắc hay không. Tôi cũng cần biết chức năng này chưa được quan sát trong ASTRA.

**Sửa bằng lời thường:** Có thể dùng tiêu đề **“Hướng đề xuất: đổi số và tính lại toàn bộ đáp án”**. Ví dụ minh họa: *Cho f(x) = 2x². Tính f′(2). A. 2; B. 4; C. 8; D. 16. Đáp án đúng: C.* Sau đó đổi hệ số 2 thành 3 và cho thấy phải đổi cả đáp án đúng thành 12 cùng các lựa chọn khác. Giải thích “phương án nhiễu” là “đáp án sai để học sinh lựa chọn”, và tách việc chúng khác nhau khỏi việc chúng có giá trị sư phạm. Giữ nhãn đề xuất theo yêu cầu cuối bản nháp; có thể diễn đạt dễ hiểu: “Đang nghiên cứu, chưa có kết quả thử so sánh.”

## Slide 10 — “Dạng mới” là mới so với nhóm câu ban đầu

**Trích bản nháp:**

> Dùng LLM để đề xuất dạng câu mới

> LLM mở rộng không gian ứng viên; phép kiểm quyết định ứng viên nào được giữ.

**Tôi vướng:** Tôi chưa biết LLM là gì; “augmentation”, “trục đã thay đổi”, “không gian ứng viên” đều xa ngôn ngữ ra đề. Câu tiếp tuyến là một dạng Toán quen thuộc, nên “dạng mới” dễ bị hiểu quá mức. Tôi hiểu điều cần bảo vệ là không tự đổi yêu cầu kiểm tra của giáo viên.

**Sửa bằng lời thường:** Dùng tiêu đề **“Hướng đề xuất: nhờ AI gợi ý cách hỏi khác”**. Nếu cần tên LLM cho môn học, giải thích là “mô hình AI tạo văn bản”. Thay câu chốt bằng: *AI đưa ra các câu gợi ý; chỉ giữ câu đúng nội dung và đúng mục tiêu đã chọn.* Dùng tiếp f(x) = 2x²: từ hỏi f′(2) sang viết tiếp tuyến tại x = 1, với kết quả y = 4x − 2. Ghi “khác cách hỏi ban đầu”, và chỉ rõ đây là mục tiêu kiểm tra khác, chưa được phép tự thay vào chỗ chỉ yêu cầu tính đạo hàm. Giữ nhãn đang đề xuất, chưa có kết quả so sánh.

## Slide 11 — Giáo viên cần biết chọn AI ảnh hưởng gì đến đề

**Trích bản nháp:**

> provider có thể cấu hình, đầu ra theo schema, phép kiểm số học bằng code

> Nhóm dùng `nghi/claude-haiku-5.5` cho E-R4 sau tiền kiểm Composer trên hai bộ đề.

**Tôi vướng:** Tôi phải hiểu nhiều tên dịch vụ, quy cách dữ liệu và mã thí nghiệm nhưng chưa biết mô hình được chọn giúp tôi điều gì. “Vấp hợp đồng P3” là không trả đúng mẫu hay giải sai Toán? Hai việc đó khác nhau với người dùng. Bản nháp cũng nói các tên mô hình chưa được xác minh độc lập, nên dùng tên làm điểm nhấn khó tạo niềm tin.

**Sửa bằng lời thường:** Đổi tiêu đề thành **“Thử AI trên việc cụ thể trước khi chọn”**. Bảng chiếu chỉ cần: việc được giao; có trả đủ các mục yêu cầu không; nội dung đúng đến đâu; thời gian; giới hạn đã biết. Nói “trả thiếu hoặc sai cấu trúc của phần trả lời ngắn” khi đó đúng là lỗi được đo, và phân biệt với đáp án sai. Để các chuỗi tên mô hình trong ghi chú hoặc nguồn. Nếu không có phép so sánh đủ mạnh, kết luận chỉ là “được chọn cho phép thử này”, kèm lý do đã quan sát.

## Slide 12 — Làm rõ “người soạn” và “người giải” đều là nhiệm vụ của AI

**Trích bản nháp:**

> Tách người soạn khỏi người giải

> Composer soạn câu; Illustrator tạo mã hình; Solver giải từ nội dung học sinh; Reviewer đối chiếu câu, lời giải và ràng buộc.

**Tôi vướng:** Tiêu đề có thể khiến tôi tưởng có người thật kiểm đề. Bốn tên tiếng Anh tạo thêm gánh nặng ghi nhớ. Ý không cho bộ giải xem đáp án của bộ soạn rất dễ hiểu và nên làm hình chính, nhưng “giải độc lập” chưa có nghĩa được chuyên gia độc lập xác nhận.

**Sửa bằng lời thường:** Dùng tiêu đề **“Bộ giải thử không được xem đáp án của bộ soạn”**. Gọi bốn nhiệm vụ là soạn câu, tạo hình, giải thử và rà soát; nói rõ đây là các nhiệm vụ do AI thực hiện. Với câu f(x) = 2x² ở trên, cho bộ giải thấy đề và bốn lựa chọn, che phần đánh dấu đáp án C cùng lời giải của bộ soạn. Sau đó mới so sánh kết quả. Giữ lời nhắc: AI có thể cùng mắc một lỗi. Việc bộ rà soát không nhận ảnh PDF đã dựng cũng cần giải thích, vì kiểm nội dung chưa bảo đảm trang in và hình dễ đọc.

## Slide 13 — Nối cách làm đồng thời với thời gian chờ

**Trích bản nháp:**

> Concurrency là số lượt Composer được chạy đồng thời

> P2 hoàn thành trước P1 thì Solver P2 có thể bắt đầu trong lúc P1 còn soạn.

**Tôi vướng:** Ví dụ đủ rõ sau khi đổi tên các bộ phận sang tiếng Việt. Tiêu đề “Chạy theo quan hệ phụ thuộc của việc” còn trừu tượng. Những từ “quota”, “latency”, “generic pipeline-v3” không giúp tôi hiểu lợi ích.

**Sửa bằng lời thường:** Dùng tiêu đề **“Các phần có thể làm cùng lúc để giảm thời gian chờ”**. Trên ba làn Phần I–III, ghi “đang soạn”, “đang giải thử”, rồi “ghép và rà soát toàn đề”. Nói: *Phần II soạn xong có thể được giải thử ngay, trong lúc Phần I còn đang soạn.* Chỉ rõ đây là khả năng chạy đồng thời; bản mặc định trong nguồn không phải lúc nào cũng làm ba phần cùng lúc. Đưa số giây thực đo sang slide 15, với đúng điều kiện của phép thử.

## Slide 14 — Giáo viên cần biết bản sửa đã được kiểm lại đến đâu

**Trích bản nháp:**

> Với từng ID có lỗi hành động được

> Không có Reviewer vòng hai chứng nhận bản sửa.

**Tôi vướng:** “Lỗi hành động được” không phải cách nói thông dụng; “câu bị cờ” nên là “câu bị đánh dấu cần xem lại”. Ví dụ phân biệt lỗi đề và lỗi lời giải tốt. Nhưng nếu slide chỉ chiếu cây sửa lỗi, tôi dễ tưởng câu sửa xong đã được rà soát đủ lần và an toàn để dùng.

**Sửa bằng lời thường:** Giữ ý tiêu đề, có thể viết **“Sửa câu hỏi hay chỉ giải lại?”**. Dùng ví dụ: *Hai lựa chọn 22 và 66/3 cùng giá trị: phải sửa câu hỏi. Nếu chỉ lời giải tính nhầm trên câu hỏi vẫn hợp lệ: giữ câu, giải lại.* Nói rõ sửa câu thì phải giải lại câu mới; câu khác được giữ. Đặt ngay dưới hình: “Chỉ có một lượt sửa nội dung; chưa có lượt rà soát thứ hai xác nhận bản sửa.” Cho biết giáo viên thấy dấu cần xem lại ở đâu khi vấn đề chưa giải quyết.

## Slide 15 — Giải thích người chấm, mẫu thử và đơn vị thời gian

**Trích bản nháp:**

> ba seed 101, 202, 303; mỗi cấu hình có 66 câu nguyên hàm/tích phân.

> Tuần tự | 55/66 | 65/66 | 182,6 → 223,8 giây

**Tôi vướng:** “Seed” chưa có nghĩa với tôi. Tôi cần biết ai chấm đúng, dùng đáp án chuẩn nào và có giáo viên kiểm độc lập hay chưa. Bảng cũng chưa nói số giây là trung bình cho một đề hay tổng cho 66 câu. Điểm trước sửa của hai cách chạy khác nhau; tôi không thể từ đó suy ra làm đồng thời khiến AI giỏi Toán hơn.

**Sửa bằng lời thường:** Dùng tiêu đề **“Trong bộ thử này, sửa một lượt giúp tăng số câu đúng”**. Nói “ba lượt thử có mã 101, 202, 303; tổng 66 câu cho mỗi cách chạy”. Nêu người/cách chấm và chuẩn đối chiếu đúng như nguồn; chưa kiểm độc lập thì nói rõ chưa kiểm. Nhãn thời gian phải ghi đúng là trung bình hay tổng, tính cho bao nhiêu đề và xử lý thời gian chạy tiếp ra sao; bản nháp hiện chưa giúp tôi xác định. Chiếu số câu còn sai cạnh số đúng: “65/66; còn một câu sai không bị đánh dấu”. Giữ phạm vi nguyên hàm/tích phân cạnh bảng, vì ví dụ kể xuyên bài lại là đạo hàm. Chưa thể xem 98,5% là mức bảo đảm cho đề tôi sẽ dùng.

## Slide 16 — Thể hiện thao tác thật xuất hiện sau lời nói

**Trích bản nháp:**

> Model trả khung mục tiêu và tham số; code đối chiếu khả năng hiện có, gắn ID/trạng thái thật và chuyển tới handler của React.

> lời model nói “đã tạo” không phải biên nhận có job mới.

**Tôi vướng:** Cả chuỗi xử lý nội bộ che mất điều giáo viên quan sát: nói xong thì ứng dụng hiện gì, khi nào bắt đầu soạn, khi nào cần xác nhận? “Job” là một lượt công việc đang xử lý, nhưng tôi không cần biết tên kỹ thuật ấy để dùng sản phẩm.

**Sửa bằng lời thường:** Đổi tiêu đề thành **“Nói yêu cầu → xác nhận thao tác → xem kết quả thực tế”**. Minh họa lời giáo viên, phần tóm tắt yêu cầu, xác nhận hiện có và trạng thái công việc trên màn hình. Phân biệt “đã nhận yêu cầu”, “đang soạn” và “đã có đề” bằng kết quả quan sát được. Nói: *Câu trả lời “đã tạo” của AI chưa đủ; ứng dụng phải thực sự có lượt soạn và kết quả tương ứng.* Nếu chỉ là sơ đồ hoặc kiểm mô phỏng, ghi rõ; không dựng thành bằng chứng đã sinh đề thật qua hội thoại.

## Slide 17 — Kể tình huống hai đề bằng tên dễ nhớ

**Trích bản nháp:**

> Workspace là phiên đề đang thao tác; revision là phiên bản nội dung.

> kết quả muộn không được tự áp cấu hình hoặc hành động vào đề mới.

**Tôi vướng:** Hai từ đã được giải nghĩa nhưng vẫn có thể bỏ khỏi lời nói. Tình huống chuyển đề rất thực tế. Tôi chưa biết sau khi bị chặn, kết quả muộn nằm ở đề cũ, bị bỏ qua hay có thông báo; đây là phần người dùng cần nhìn thấy. Kịch bản “chưa soạn” cũng cần được thể hiện như một yêu cầu phải tôn trọng.

**Sửa bằng lời thường:** Có thể đổi tiêu đề thành **“Đang làm đề A, kết quả không được rơi sang đề B”**. Dùng “đề Đạo hàm” và “đề Tích phân”, thay vì các mã phiên. Cho thấy giáo viên chỉ yêu cầu xem cấu trúc thì chưa bắt đầu soạn. Sau khi đổi đề, chỉ rõ hành vi thực tế khi kết quả cũ quay về; nếu chưa được kiểm thì ghi câu hỏi đó còn mở, không tự chọn cách xử lý để minh họa như tính năng thật. Bốn tình huống hội thoại được báo thành công chưa bao gồm sinh, duyệt hoặc xuất đề thật; giới hạn này cần được nói ngay cạnh kết quả.

## Slide 18 — Nối bản được duyệt với đúng tệp giáo viên nhận

**Trích bản nháp:**

> Phê duyệt gắn với revision và dấu vân tay nội dung

> PDF còn cần preview đã biên dịch sẵn

**Tôi vướng:** Tôi hiểu cần duyệt lại sau khi sửa. “Dấu vân tay nội dung” đã có giải thích trong bản nháp, nhưng tôi chỉ cần biết hệ thống nhận ra đúng bản được duyệt; “preview đã biên dịch” vẫn khó hiểu. Đây là chỗ nên cho xem đầu ra thật, nhưng chưa có hình hoặc ví dụ cho biết giáo viên tải được gì.

**Sửa bằng lời thường:** Dùng tiêu đề **“Sửa đề xong phải duyệt lại trước khi xuất”**. Minh họa: “Bản 1 đã duyệt → sửa một câu → bản 2 cần duyệt lại → xuất đúng bản 2”. Nói “bản PDF xem trước phải được tạo thành công” thay cho cách diễn đạt kỹ thuật. Đặt trang đề học sinh cạnh phần đáp án/lời giải riêng, ghi rõ định dạng và trạng thái đã kiểm của từng đầu ra. Nếu chưa có bằng chứng xuất trọn gói thành công, gọi đây là quy trình được mô tả. Không cần chiếu các chi tiết mã giao diện; cần giữ lời nhắc rằng bấm mở bản xem trước chưa chứng minh đã kiểm kỹ.

## Slide 19 — Nói thẳng đã có đề in được trong phép thử hay chưa

**Trích bản nháp:**

> N8: 3/12 lượt tới tệp TEX cuối; PDF đều compile_failed

> N9 có 197 bản ghi/kịch bản offline với ý định gán sẵn

**Tôi vướng:** Đây là thông tin ảnh hưởng mạnh nhất đến quyết định thử dùng nhưng lại chứa nhiều từ tôi không hiểu. TEX là tệp dàn trang còn cần chuyển thành PDF; “compile_failed” ở đây là bước tạo PDF bị lỗi. Tôi cần nghe rõ phép thử được dẫn chưa tạo được bản PDF để in. “197 kịch bản” cũng dễ bị nhớ thành 197 lần AI hiểu đúng lời giáo viên mới, trong khi ý định đã được chỉ sẵn. Tiêu đề hiện tại chưa báo trước các giới hạn quan trọng này.

**Sửa bằng lời thường:** Đổi tiêu đề thành **“Đã kiểm được gì, còn thiếu gì để giáo viên dùng?”**. Hàng về đầu ra viết: “Trong phép thử 12 lượt này, 3 lượt tạo được tệp dàn trang cuối; bước tạo PDF đều thất bại.” Hàng về hội thoại viết: “197 tình huống kiểm quy trình với ý định đã được chỉ sẵn; chưa đo khả năng tự hiểu người dùng mới.” Giữ 65/66 cùng phạm vi riêng của phép thử đó; không ghép hai bộ thử thành tỷ lệ chung. Trả lời rõ: chưa có bằng chứng toàn trình nào trong bài nói cho thấy cùng một lượt đã nhận yêu cầu, sinh, duyệt rồi xuất gói đề in được? Nếu có bằng chứng khác, cần bổ sung đúng lượt; nếu chưa có, nói chưa có.

## Slide 20 — Kết bằng lợi ích và phần giáo viên còn phải kiểm

**Trích bản nháp:**

> Bốn trụ CT khép thành vòng cải tiến

> ASTRA giúp nhóm biến yêu cầu mơ hồ thành những bước và điều kiện có thể kiểm chứng.

**Tôi vướng:** Câu kết trả lời nhóm học được gì, nhưng tôi vẫn cần một câu trả lời về việc ASTRA giúp giáo viên được gì. Ví dụ 66/3 và 22 rất dễ hiểu và nên giữ: câu trả lời trông khác nhau vẫn có thể cùng đúng. Cách kiểm bổ sung ở cuối bài còn là đề xuất, không được nghe thành lỗi đã sửa xong.

**Sửa bằng lời thường:** Có thể dùng tiêu đề **“Bốn cách tổ chức bài toán giúp kiểm đề ra sao?”** để giữ mục tiêu môn học. Kết bằng ba ý cụ thể: “Yêu cầu được ghi đến từng câu/ý”; “Bản nháp có đáp án, lời giải và điểm cần xem lại theo mục tiêu thiết kế”; “Giáo viên vẫn cần kiểm nội dung và bản in; các phép thử được dẫn còn lỗi và chưa chứng minh đầu ra toàn trình.” Dưới ví dụ 66/3 = 22 ghi: “Lỗi còn sót trong phép thử; cách kiểm bổ sung đang được đề xuất.” Nhắc lại gói đầu ra ở slide 01 cùng đúng trạng thái bằng chứng, để tôi không chỉ nhớ tên các bộ phận AI.

## Sau khi đọc, tôi trả lời bốn câu hỏi

**ASTRA giải quyết vấn đề gì?** Giáo viên cần đề đúng phạm vi, đủ cấu trúc, có đáp án đáng kiểm và tài liệu dùng được. Chỉ nhờ AI viết một lượt khó biết câu nào sai, sai ở đâu và sửa có làm đổi những câu khác không. ASTRA đề xuất tổ chức việc đó thành các bước làm rõ yêu cầu, soạn, giải thử, rà soát và sửa đúng câu. Bài nói chưa chứng minh giáo viên thực tế tiết kiệm bao nhiêu thời gian.

**Sản phẩm đầu ra là gì?** Theo mô tả, đó là gói đề dành cho học sinh, bảng đáp án/lời giải riêng cho giáo viên và những điểm cần xem lại, gắn với bản đề đã duyệt. Tôi chưa xác nhận được từ bản nháp rằng trọn gói ấy đã được tạo, duyệt và xuất thành tệp in được trong cùng một lượt sử dụng. Cần cho thấy một gói thật, nói rõ định dạng, phần còn thiếu và cách giáo viên mở từng phần.

**Vì sao có thể tin?** Có cơ sở để thử xem xét: yêu cầu có địa chỉ câu/ý; bộ giải thử không nhận riêng đáp án của bộ soạn; có đối chiếu và sửa theo nguồn lỗi; phê duyệt gắn với đúng phiên bản; báo cáo giữ cả kết quả thất bại. Bộ thử hẹp được dẫn cũng ghi nhận số câu được chấm đúng tăng sau sửa. Những điều này giúp tôi lần lại và kiểm tra kết quả. Chúng chưa đủ để giao đề cho học sinh mà không kiểm: cách chấm cần được nói rõ, vẫn có câu sai không bị đánh dấu, và kiểm nội dung chưa bảo đảm có PDF in được.

**Điều gì còn chưa rõ?** Tôi còn cần biết khả năng đang dùng được qua giao diện so với phần mới kiểm riêng; kết quả với môn/chủ đề ngoài bộ thử; khả năng đọc đủ công thức và hình; cách xử lý yêu cầu 45 phút; khả năng tạo trọn gói PDF; thời gian giáo viên phải sửa; chi phí thực trả cho một đề được chấp nhận. Hai hướng tạo câu đa dạng chưa có kết quả so sánh. Các phép thử hội thoại chưa chứng minh việc hiểu tự do và hoàn tất sinh–duyệt–xuất với giáo viên mới. Vì vậy, hiện tôi xem đây là một hướng hỗ trợ ra đề có cách kiểm tra và giới hạn được giải thích, còn mức sẵn sàng để dùng trong lớp cần bằng chứng trực tiếp hơn.
