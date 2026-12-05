# Lecture note: ASTRA, From teacher brief to reviewable exam

> Số slide trong file này theo bản deck lúc viết. Sau đó deck có thêm một slide ở vị trí 50, nên từ "Slide 50" trong file trở đi, số trên deck hiện tại lớn hơn 1. Bản note đúng số nằm trong speaker notes của deck.

## Cách dùng

- Mỗi slide có **Nói** (lời gợi ý, nói theo ý, không cần đọc nguyên văn) và có thể có **Chuyển** (câu nối sang slide sau).
- **Giải thích thêm** dành cho người đọc tài liệu và cho phần hỏi đáp. Không cần nói ra nếu không ai hỏi. Nội dung chỉ lấy từ slide và phụ lục.
- Số slide tính theo bản slide cuối, 82 slide. Các bảng benchmark dày có số trang in riêng ở góc dưới, đừng nhầm với số slide.
- Đọc mục **Chỗ nhóm cần chốt trước khi trình bày** ở cuối file trước khi tập.

## Mạch bài nói

| Phần | Slide | Nội dung | Thời lượng gợi ý |
|---|---|---|---|
| 1. Bài toán | 1–11 | Định nghĩa, ví dụ, input và output, phạm vi | 2 phút |
| 2. Luồng chính | 12–16 | Chia ASTRA thành 5 thành phần | 45 giây |
| 3. Input intake and exam modeling | 17–27 | Đọc file của giáo viên, mô hình hóa đề thi | 2 phút 15 giây |
| 4. Knowledge retrieval and planning | 28–42 | Corpus, plan row, đa dạng câu hỏi, chuẩn bị dữ liệu | 2 phút 45 giây |
| 5. Generation and verification | 43–67 | Bốn vai AI, tốc độ, sửa lỗi, benchmark | 4 phút 15 giây |
| 6. Review and export | 68–69 | Giáo viên duyệt và xuất đề | 40 giây |
| 7. Workspace and chatbot | 70–78 | Chatbot và benchmark của chatbot | 1 phút 30 giây |
| 8. Khảo sát người dùng | 79–80 | Điểm đánh giá đề V-ACT | 30 giây |
| 9. Kết | 81–82 | Tổng kết, cảm ơn | 20 giây |

Tổng khoảng 15 phút. Đây là **ước lượng, chưa tập thử**. 82 slide trong 15 phút là trung bình khoảng 11 giây một slide, nên slide ngăn phần và slide hiện dần phải lướt nhanh. Ở các bảng dày chỉ chỉ vào một hàng hoặc một ô. Phần **Nói** viết đủ ý hơn mức có thể nói hết trong thời gian này, khi tập hãy cắt bớt.

### Bốn trụ cột computational thinking

Slide 15 nêu vòng lặp của nhóm: chia bài toán; trong mỗi phần thì tìm pattern, abstract, thiết kế các bước; cần thì chia tiếp.

| Trụ cột | Nghĩa ngắn gọn trong bài này | Slide mang nhãn này |
|---|---|---|
| Decomposition | Chia bài toán thành phần nhỏ | 13–15, 18–19, 25, 29–31, 36, 39, 46, 49 |
| Pattern recognition | Tìm điều lặp lại (bảng Pattern, Consequence, Solution) | 20–21, 24, 26, 32, 35, 37, 40, 48, 50, 55, 60, 68, 71 |
| Abstraction | Chọn cái giữ lại, bỏ phần không cần | 6–8, 22, 25, 33, 36, 44, 51, 72 (slide 68 có thêm một dòng abstraction) |
| Algorithm design (có slide ghi "Algorithmic design") | Sắp thành các bước có thứ tự | 16, 23, 27, 34, 38, 42, 57, 62, 64, 69, 73 |

---

## Phần 1. Bài toán (slide 1–11)

### Slide 1 · ASTRA: From teacher brief to reviewable exam
- **Nói:** Chào mọi người, chúng em là Group 1. Hôm nay chúng em trình bày ASTRA, hệ thống đi từ yêu cầu của giáo viên đến một đề thi sẵn sàng để giáo viên xem lại. Bốn chữ bên phải là hành trình đó: Specify, Generate, Verify, Approve, tức là nêu yêu cầu, tạo đề, kiểm tra và phê duyệt.
- **Chuyển:** Trước hết là bài toán.
- **Giải thích thêm:** "Teacher brief" ở tiêu đề là yêu cầu của giáo viên. Từ slide 37, "brief" còn mang nghĩa riêng: một bộ lựa chọn về cách hỏi cho một câu.

### Slide 2 · Problem definition
- **Nói:** Giáo viên mô tả đề họ cần, và có thể gửi kèm ma trận đề hoặc tài liệu tham khảo. ASTRA chuẩn bị đề cho học sinh và đáp án. Giáo viên là người xem lại và phê duyệt.
- **Chuyển:** Một ví dụ cụ thể.

### Slide 3 · Problem definition: An example
- **Nói:** Giáo viên chỉ cần gõ "hóa thpt, chỉ có phần hóa hữu cơ". Bên phải là một đoạn đề trắc nghiệm hóa hữu cơ: hỏi về ester, carbohydrate, lên men glucose và monomer.
- **Chuyển:** Bây giờ chúng em định nghĩa chính xác đầu vào và đầu ra.

### Slide 4 · Formal definition: Inputs
- **Nói:** Có ba loại đầu vào. Teacher prompt nêu chủ đề, phạm vi chương trình, độ khó và quy tắc riêng. Hai loại còn lại là tùy chọn: ma trận đề, và tài liệu tham khảo như chương trình học, đề mẫu và file hỗ trợ.
- **Giải thích thêm:** Exam matrix (ma trận đề) quy định số câu, thời gian, các phần, cách chấm điểm, chủ đề và độ khó của từng câu.

### Slide 5 · Formal definition: Outputs
- **Nói:** Đầu ra gồm đề cho học sinh, có câu hỏi, hình và chỗ làm bài. Đáp án cho giáo viên có từng câu, từng hình, đáp án đúng và lời giải từng bước. Hệ thống xuất được PDF, DOCX, LaTeX, Markdown và JSON.
- **Chuyển:** Từ mô tả này, chúng em dùng abstraction để viết thành đặc tả hình thức.

### Slide 6 · ABSTRACTION of Problem Definition into Formal Specifications (1)
- **Nói:** Bảng này ghi kiểu và định dạng của từng loại file vào và ra. Điểm chính nằm ở khung bên phải: mọi đầu vào đều là ngôn ngữ tự nhiên. Chúng em giữ ý nghĩa, bỏ qua định dạng file, cú pháp và những chi tiết tương tự.
- **Giải thích thêm:** Abstraction là giữ lại thông tin cần cho bài toán và bỏ phần không cần.

### Slide 7 · ABSTRACTION of Problem Definition into Formal Specifications (2)
- **Nói:** Mỗi câu hỏi được mô tả thành các trường có kiểu rõ ràng: dạng câu, nội dung câu, nhóm câu, mã, phần, chủ đề, độ khó, điểm, hình và các lựa chọn.
- **Giải thích thêm:** "enum" là một giá trị chọn từ danh sách cố định. "array" là danh sách. "map" là bảng ghép khóa với giá trị. "pair" là cặp hai giá trị. "stem" là phần nội dung câu hỏi. "TikZ" xuất hiện ở trường hình, cạnh "asset" và "caption". "null" nghĩa là câu không có hình.

### Slide 8 · ABSTRACTION of Problem Definition into Formal Specifications (3)
- **Nói:** Đáp án cũng có cấu trúc, và kiểu của đáp án đúng phụ thuộc dạng câu: trắc nghiệm, đúng/sai hay trả lời ngắn. Ngoài lời giải còn có ba thông tin để kiểm tra: Blind Solver có đồng ý không, trích đoạn nguồn, và giáo viên đã phê duyệt chưa.
- **Giải thích thêm:** Blind Solver là vai AI giải lại đề mà không được xem đáp án. Phần 5 sẽ nói kỹ.

### Slide 9 · Problem scope
- **Nói:** Phạm vi gồm các môn THPT là Toán, Lý, Hóa, Sinh, Sử, Địa và Tiếng Anh, cùng với V-ACT 120 câu về tiếng Việt, tiếng Anh, toán, logic, phân tích số liệu và suy luận khoa học.

### Slide 10 · Problem scope
- **Nói:** Chúng em chọn hai loại đề này vì cả hai dùng định dạng chuẩn hóa, và nhu cầu đề luyện tập cao.

### Slide 11 · Problem scope
- **Nói:** Còn các môn khác thì sao? Ngữ văn dùng câu trả lời tự luận. Tin học, Công nghệ và Giáo dục Kinh tế & Pháp luật có ít tài liệu tham khảo và đề mẫu hơn.
- **Chuyển:** Phạm vi đã rõ, giờ đến cách chúng em giải bài toán.

---

## Phần 2. Luồng chính (slide 12–16)

### Slide 12 · Computational thinking: The core workflow
- **Nói:** Phần tiếp theo là luồng chính của ASTRA, nhìn theo computational thinking.

### Slide 13 · DECOMPOSITION
- **Nói:** Bắt đầu bằng một câu hỏi: làm một đề thi gồm những việc gì?

### Slide 14 · DECOMPOSITION
- **Nói:** Chúng em tách thành năm câu hỏi nhỏ: nhận yêu cầu thế nào, kiểm tra thông tin trong từng câu thế nào, soạn và kiểm chứng đề thế nào, sau khi soạn thì làm gì, và giáo viên tương tác với ASTRA ra sao.
- **Giải thích thêm:** Decomposition là chia một bài toán lớn thành các phần nhỏ giải được.

### Slide 15 · DECOMPOSITION
- **Nói:** Mỗi câu hỏi thành một thành phần hệ thống: input intake and exam modeling, knowledge retrieval, generation and verification, review and export, và workspace and chatbot. Với mỗi phần, chúng em lặp cùng một vòng: tìm pattern, abstract, thiết kế các bước, cần thì chia tiếp.

### Slide 16 · ALGORITHMIC DESIGN: The core workflow
- **Nói:** Ghép lại có bốn bước: một, gộp prompt, ma trận và tài liệu thành một ma trận đề duy nhất. Hai, lấy đoạn nguồn cho từng câu. Ba, tạo và kiểm chứng câu hỏi cùng hình. Bốn, cho giáo viên xem kết quả kiểm chứng để sửa, theo dõi phiên bản, duyệt và xuất cả đề lẫn đáp án. Chatbot hỗ trợ trong suốt quá trình.
- **Chuyển:** Chúng em đi vào thành phần đầu tiên.
- **Giải thích thêm:** "Parse" là đọc dữ liệu vào và chuyển nó thành cấu trúc mà chương trình dùng được.

---

## Phần 3. Input intake and exam modeling (slide 17–27)

### Slide 17 · Input intake and exam modeling
- **Nói:** Thành phần thứ nhất: nhận đầu vào và mô hình hóa đề thi.

### Slide 18 · Why not give everything to one LLM?
- **Nói:** Cách dễ nghĩ nhất là đưa cả ảnh ma trận, đề mẫu PDF và sách giáo khoa 200 trang cho một LLM trong một lần, rồi hỏi: đề cần có những gì?
- **Giải thích thêm:** LLM (large language model) là mô hình AI ngôn ngữ. "One LLM call" là một lượt: gửi một lần và nhận lại một câu trả lời.

### Slide 19 · One call hides four jobs
- **Nói:** Một lượt gọi đó thật ra phải làm bốn việc, và việc nào cũng có thể hỏng. Nó phải tìm đúng trang trong sách, đọc được file khó như bản scan bị mờ, giữ cấu trúc bảng của ma trận, và phân biệt vai trò từng file để không lấy chủ đề của đề mẫu làm yêu cầu.
- **Chuyển:** Muốn tách bốn việc này, chúng em xem file tải lên thực tế có gì lặp lại.

### Slide 20 · Same file type, different jobs
- **Nói:** Ma trận cần giữ vị trí và ý nghĩa của từng hàng. Đề mẫu chỉ được lấy hình thức, không lấy quy tắc. Sách giáo khoa thì chỉ giữ bài được yêu cầu, kèm số trang. Cả ba thường cùng là PDF, nên đuôi file không cho biết vai trò; chúng em dựa vào nhãn của giáo viên và dấu hiệu nhìn thấy được.
- **Giải thích thêm:** Pattern recognition là tìm điều lặp lại. Các bảng loại này đọc từ trái sang phải: điều thường gặp, hậu quả, cách giải.

### Slide 21 · Same file, different reading difficulty
- **Nói:** Biết vai trò rồi vẫn còn độ khó khi đọc. Bảng thì đọc trực tiếp, ảnh thì đọc bằng hình, và luôn thử trình đọc rẻ nhất mà đáng tin trước. Một số bản scan trông như đọc được chỉ vì footer lặp lại làm phần chữ tăng lên, nên phải xét từng trang. Sách quá dài thì thu hẹp về bài được yêu cầu.
- **Giải thích thêm:** Footer là dòng chữ cuối trang, lặp ở nhiều trang.

### Slide 22 · Whatever comes in, four things come out
- **Nói:** Dù đầu vào là gì, chúng em rút ra đúng bốn thứ: requirements, tức chủ đề, mức độ và số câu; style examples, chỉ dùng hình thức; knowledge excerpts, là kiến thức kèm nguồn và trang; và findings, ghi phần không đọc được, phần mâu thuẫn và phần phải đoán. Đuôi file, font và bố cục trang được bỏ qua.
- **Giải thích thêm:** Ví dụ trong phụ lục (minh họa, không phải output thật): mức độ của câu Q08 bị mờ trong ảnh ma trận. Ô đó được để trống, còn findings ghi "Medium" và đánh dấu là đoán. Phụ lục viết: không tự bịa ra điều ma trận không nói.

### Slide 23 · Cheapest reliable reader, step by step
- **Nói:** Mỗi file đi qua sáu bước: liệt kê, xác định vai trò, đọc, trích xuất, kiểm tra, rồi chuyển sang bước lập kế hoạch. Ở bước đọc, trước hết lấy chữ trực tiếp; chỗ nào không được mới đọc trang như ảnh; bước AI nhỏ chỉ thêm khi không tránh được. Giáo viên xác nhận ma trận, vì từng có lần một hàng thật biến mất mà không ai biết.
- **Chuyển:** Yêu cầu phải được điền vào một cái khung, đó là mô hình của đề thi.
- **Giải thích thêm:** Vì sao vai trò đứng trước bước đọc và trích xuất? Phụ lục trả lời: vai trò của file quyết định cần trích cái gì. Phụ lục cũng ghi các thất bại trước đó: gửi cả bản scan cho mô hình đọc ảnh thì tốn kém và khó theo dõi; đánh giá bản scan theo trung bình cả file thì footer làm nó trông như đọc được; giữ hàng đầu tiên trong hai hàng mâu thuẫn thì một nội dung đã bị bác có thể quay lại, nên giờ giữ mâu thuẫn lại và gắn cờ.

### Slide 24 · What is an exam, to a system?
- **Nói:** Với hệ thống, đề thi có bốn điều lặp lại. Cấu trúc thường cố định, nên mô tả một lần bằng template, form hoặc chat. Có nhiều dạng câu, nên mỗi câu phải có type. Có nhóm câu dùng chung đoạn văn hoặc hình, nên phải giữ nhóm đi cùng nhau. Phương án sai thường mô phỏng lỗi của học sinh, nên ghi lại lỗi đằng sau từng phương án.

### Slide 25 · Paper → Section → Group → Question
- **Nói:** Cấu trúc thì lặp lại còn câu chữ thì không, nên chúng em mô hình hóa cấu trúc thành bốn tầng. Paper đặt các phần và tổng điểm, còn Section sắp thứ tự câu và đặt điểm. Group giữ tài liệu dùng chung một lần và không bị tách. Question có một dạng, một nội dung hỏi và một đáp án. Ví dụ: một đoạn văn về ethanoic acid, hỏi nhóm chức nào làm nó là acid, đáp án là carboxyl.
- **Giải thích thêm:** Vì sao không dùng một danh sách câu phẳng? Phụ lục: danh sách phẳng làm mất đoạn văn dùng chung. Chia tầng thì một nhóm hay một phần có thể được di chuyển hoặc kiểm tra như một khối.

### Slide 26 · What repeats across question types?
- **Nói:** Các dạng câu cùng đi qua ba bước draft, key, check, và chỉ khác nhau bên trong các bước đó. Vì vậy thứ tự chung được viết một lần bằng Template Method, mỗi dạng chỉ viết lại phần khác. Dạng của từng câu thường do ma trận quy định trước, nên dùng Factory Method để tạo đúng author theo dạng.
- **Giải thích thêm:** Theo slide, OOP design pattern là một cách sắp xếp code đã biết cho một vấn đề hay gặp.
  - **Template Method:** thứ tự các bước viết một lần, từng loại viết lại (override) nội dung bước.
  - **Factory Method:** việc tạo đối tượng được giao cho một phương thức, ở đây tạo author theo dạng câu.
  - **Vì sao không phải Strategy?** Slide và phụ lục: các dạng chỉ khác bên trong từng bước; nếu mỗi dạng giữ trọn một quy trình riêng thì các bước chung bị lặp.

### Slide 27 · Dynamic by design
- **Nói:** Hai pattern chạy cùng nhau như sau. Mỗi slot, tức một câu cần viết, có dạng lấy từ ma trận. Factory Method tạo author phù hợp: trắc nghiệm, đúng/sai hoặc trả lời bằng số ngắn. Author nào cũng chạy draft, key, check, và check không đạt thì draft lại. Tóm lại: cấu trúc đề khai báo một lần, trình đọc chọn theo từng trang, author chọn theo từng slot.
- **Chuyển:** Mô hình đề cho biết cần hỏi gì. Còn kiến thức lấy ở đâu?
- **Giải thích thêm:** "Author" ở đây là đoạn code viết một dạng câu. Cách kiểm tra của từng dạng theo phụ lục: trắc nghiệm phải có đúng một phương án đúng; đúng/sai gồm bốn phát biểu, xét riêng từng phát biểu; câu trả lời số thì kiểm tra định dạng và làm tròn có khớp đề không.

---

## Phần 4. Knowledge retrieval and planning (slide 28–42)

### Slide 28 · Knowledge retrieval and planning
- **Nói:** Thành phần thứ hai: tìm kiến thức và lập kế hoạch cho từng câu.

### Slide 29 · Where does the knowledge come from?
- **Nói:** Kiến thức đến từ một corpus được chuẩn bị trước khi có bất kỳ đề nào: gom nguồn, chuyển thành chữ, cắt thành mảnh, gắn nhãn, lưu lại rồi tìm kiếm. Corpus có nội dung bài học từ sách giáo khoa và đề thi cũ đã chuyển thành chữ; mỗi mảnh có nhãn môn, chủ đề và nguồn. Đáp án và log làm việc của nhóm không nằm trong phạm vi tìm kiếm.
- **Giải thích thêm:** Corpus là kho tài liệu đã chuẩn bị sẵn. Log là bản ghi lại quá trình làm việc.

### Slide 30 · Naive: send it all in one call
- **Nói:** Sao không gửi cả corpus, nhiều đề mẫu và yêu cầu cho Composer trong một lượt? Vì tin nhắn trở nên rất dài, và không có bước nào chọn ra kiến thức mà từng câu cần.
- **Giải thích thêm:** Composer là LLM viết câu hỏi. "Naive" là cách làm đơn giản nhất, nghĩ đến đầu tiên.

### Slide 31 · Better: search by topic words
- **Nói:** Cách tốt hơn là tìm theo từ khóa chủ đề rồi đưa kết quả đầu cho Composer. Nhưng một câu hỏi cần bốn phần: kiến thức chương trình, mẫu câu hỏi, ví dụ và lỗi thường gặp, mà cách này chỉ đạt một trong bốn. Trong một thử nghiệm trên 40 câu toán, nó cũng không lần nào báo "không có trong chương trình", kể cả với yêu cầu nằm ngoài.
- **Giải thích thêm:** Ví dụ trong phụ lục: tìm "probability, putting back" thì ra lý thuyết và một ví dụ *không* bỏ bóng lại, nhưng thiếu lỗi "quên là bóng được bỏ lại".

### Slide 32 · Why plan? What repeats
- **Nói:** Hai cách tắt trên đều bỏ qua cách đề thi và nguồn được xây dựng. Cấu trúc đề biết trước, nên lập một plan row cho mỗi câu, mỗi row có type. Sách có ranh giới rõ giữa các đoạn và ví dụ, nên cắt theo ranh giới tự nhiên thay vì theo độ dài cố định. Đoạn khớp từ khóa vẫn hay thiếu điều kiện cần thiết, nên mỗi row được đóng gói đủ quy tắc, ví dụ và lỗi thường gặp.
- **Giải thích thêm:** Plan row là một dòng kế hoạch cho đúng một câu hỏi.

### Slide 33 · Each question becomes one plan row
- **Nói:** Mỗi plan row giữ bốn thứ: dạng câu, chủ đề, mức độ và điểm, và kiến thức nguồn. Ở ví dụ này: câu trắc nghiệm về xác suất có hoàn lại, mức vận dụng, 0,25 điểm, kèm quy tắc cần kiểm tra và lỗi thường gặp. Câu chữ cũ và bố cục file được bỏ qua.

### Slide 34 · Optimal: plan row + topic pack
- **Nói:** Luồng mới là: ma trận, plan row, tìm kiếm, đóng gói, đổi cách hỏi, rồi đến Composer. Kiến thức được lấy cho từng câu chứ không phải cho cả đề. Mỗi topic pack có quy tắc cần kiểm tra, một ví dụ giải mẫu và lỗi học sinh hay mắc. Số lượt tìm theo chủ đề có kết quả tăng từ 1 trên 31 lên 31 trên 31, và tỷ lệ phần cần thiết được cung cấp tăng từ 25% lên 100%.
- **Chuyển:** Đã có kiến thức, nhưng câu hỏi tạo ra có mới không?
- **Giải thích thêm:** Topic pack là gói tài liệu theo chủ đề đi kèm một plan row. Hai số trên slide đo việc tìm và cung cấp tài liệu. Chúng không phải độ chính xác của đề.

### Slide 35 · More samples, more copying
- **Nói:** Composer thường giữ nguyên các bước của đề mẫu và chỉ đổi số, ví dụ "4 đỏ, 1 xanh" thành "3 đỏ, 2 xanh". Đưa thêm chỉ dẫn thì nó còn bám mẫu sát hơn. Đề trông khác nhưng kiểm tra cùng một lối nghĩ. Vì vậy phải chọn cách hỏi trước khi viết, và thay đổi cả cách suy nghĩ chứ không chỉ con số.
- **Giải thích thêm:** Thêm đề mẫu còn tốn thêm token mà vẫn có thể lặp. Token được giải thích ở slide 54: lượng chữ AI đọc và viết. Phụ lục ghi hiện tượng sao chép này được quan sát trong lúc phát triển, không đếm số lần.

### Slide 36 · A question is three choices
- **Nói:** Khi chủ đề và mức độ đã khóa, một câu hỏi còn ba lựa chọn: reasoning là học sinh phải nghĩ thế nào, setting là bối cảnh, rule là quy tắc toán dùng để giải. Chỉ đổi số, tên hay câu chữ thì không tính. Hai câu khác nhau, ví dụ: tách dữ kiện, nhà máy, quy tắc nhân; hoặc nối nhiều phần, phòng thí nghiệm, quy tắc phần bù.
- **Giải thích thêm:** Hai câu dựng trong phụ lục:
  - Hộp có 5 linh kiện, 3 cái tốt, lấy một, bỏ lại, lấy tiếp; xác suất cả hai tốt là 9/25.
  - Giá có 5 lọ, 2 lọ dán nhãn sai, lấy một, bỏ lại, lấy tiếp; xác suất ít nhất một lọ sai nhãn là 16/25.

### Slide 37 · Lists multiply, samples only add
- **Nói:** Chúng em lưu mỗi lựa chọn thành một danh sách riêng. Thêm một mục vào danh sách tạo ra nhiều tổ hợp mới cùng lúc. Ví dụ 4 reasoning, 5 setting và 3 rule cho tối đa 60 brief chỉ từ 12 mục. Đó là giới hạn trên, vì có tổ hợp vô nghĩa với chủ đề, nên chỉ giữ brief hợp với plan row.
- **Giải thích thêm:** Brief là một bộ gồm một mục từ mỗi danh sách. Theo phụ lục, thêm một reasoning thì tối đa thành 75 brief, còn thêm một đề mẫu chỉ thêm một ví dụ. Phụ lục cũng liên hệ với "morphological box" của Fritz Zwicky: liệt kê các thành phần và giá trị của bài toán rồi tổ hợp lại.

### Slide 38 · The planner picks, not chance
- **Nói:** Việc chọn brief do planner làm, không để mô hình chọn ngẫu nhiên. Planner giữ các brief hợp chủ đề và mức độ, lấy brief được dùng ít nhất, nếu hòa thì dùng một seed đã lưu. Ngẫu nhiên chỉ quyết định giữa các lựa chọn ngang nhau, và nhờ lưu seed nên có thể chạy lại.
- **Giải thích thêm:** Planner là phần lập kế hoạch của hệ thống. Seed là một số ngẫu nhiên được lưu lại. Vì sao không để mô hình tự chọn? Phụ lục: khi đó lựa chọn bị ẩn, không có gì kéo nó tránh lặp. Planner chọn thì mỗi lựa chọn có tên và đếm được số lần dùng.

### Slide 39 · Short lists need more data
- **Nói:** Planner chỉ phong phú bằng chính các danh sách của nó, nên chúng em chuẩn bị dữ liệu trước. Đầu vào là vài câu hỏi thật, LLM chỉ được soạn bản nháp, rồi phép kiểm tra và một người lọc lại; bản được giữ sẽ bổ sung vào danh sách. Bước này không viết đề cho giáo viên.
- **Giải thích thêm:** Phụ lục gọi bước này là augmentation: tạo thêm dữ liệu đã kiểm tra khi mẫu thật còn ít.

### Slide 40 · How teachers make new questions
- **Nói:** Trước khi chọn phương pháp, chúng em xem con người tạo câu mới thế nào. Giáo viên hay đảo ngược câu hỏi, ví dụ từ "cho hai cạnh 2 m và 1,5 m, tìm đường chéo" thành "cho đường chéo, tìm một cạnh". Họ cũng giữ cấu trúc và đổi bối cảnh. Đề mẫu thật thì ít, viết tay mọi biến thể lại chậm, nên LLM soạn nháp còn phép kiểm tra và con người quyết định.
- **Giải thích thêm:** AIG (Automatic Item Generation) là lĩnh vực nghiên cứu việc tạo câu hỏi thi một cách có hệ thống. "Item" nghĩa là câu hỏi.

### Slide 41 · Many ways to make a new question
- **Nói:** Từ câu gốc 3 bóng đỏ, 2 bóng xanh, rút hai lần có hoàn lại, xác suất cả hai đỏ là 9/25, có bốn cách biến đổi. Đảo câu hỏi thì tìm số bóng đỏ, đáp án 3. Đổi bối cảnh thì bóng đỏ thành linh kiện tốt. Đổi điều được hỏi thành đúng một bóng đỏ thì đáp án là 12/25. Đổi điều kiện thành không hoàn lại thì xác suất hai bóng đỏ là 3/10.
- **Giải thích thêm:** Phụ lục liệt kê thêm vài cách biến đổi khác và ghi rõ đó là ví dụ, không phải tất cả đều đã được xây trong ASTRA.

### Slide 42 · The LLM drafts; others decide
- **Nói:** Mỗi bản nháp phải không sao chép nguồn, có đúng một đáp án, hợp với kế hoạch và được một người duyệt, sau đó nguồn gốc được lưu lại; bản bị loại thì quay lại soạn. Ví dụ phép đảo: giấu số bóng đỏ, hỏi r khi có r bóng đỏ và 2 bóng xanh. Kiểm tra r/(r+2) = 3/5 cho nghiệm duy nhất r = 3.
- **Chuyển:** Giờ mỗi câu đã có plan row, kiến thức và brief. Tiếp theo là ai viết và ai kiểm tra.

---

## Phần 5. Generation and verification (slide 43–67)

**Bảng quy đổi cho các slide bảng dày (45, 47, 53, 59, 61, 63, 66).** Các slide này dùng từ khác với slide chính:

| Trên bảng dày | Nghĩa tương ứng |
|---|---|
| Writer | Composer |
| Single AI, one shot, Baseline | One LLM call |
| 4-agent team / pipeline | Four roles |
| FP, False Alarms | Câu đúng nhưng bị flag nhầm |
| L0, Loop = 0 | Chưa sửa lỗi |
| L1, Loop = 1 | Có vòng sửa lỗi (xem v1 hay v2 theo slide) |
| Seq / Sequence | Từng phần lần lượt |
| Par / Parallel | Ba phần chạy song song |
| reg. (regression) | Câu đang đúng bị làm hỏng |

**Phân biệt v1 và v2.** "v1" và "v2" là hai phiên bản hệ thống (slide 46 ghi v1 là phiên bản đầu). "Loop v1" và "Loop v2" là hai thiết kế vòng sửa lỗi. Theo slide 63, v2 còn thêm "strict step-by-step exact math checks". Khi nêu số, luôn nói rõ phiên bản: 58/66 là v1, còn 55/66 và 63/66 là v2.

"Haiku" và "Opus" là các model Claude của Anthropic. Phụ lục nêu Claude Haiku 4.5, Claude Haiku 5.5 và Claude Opus 5.5.

### Slide 43 · Generation and verification
- **Nói:** Thành phần thứ ba: tạo câu hỏi và kiểm chứng.

### Slide 44 · What makes an exam usable?
- **Nói:** Để so sánh hai thiết kế, chúng em xét bốn tầng theo thứ tự. Một là hard gate: mọi đề phải đúng định dạng và xuất được PDF. Hai là chất lượng học thuật: đáp án đúng, và việc sửa không được làm hỏng câu đang đúng. Ba là trải nghiệm duyệt: câu sai được flag, ít báo nhầm. Tốc độ và chi phí xét cuối, để phân định khi các thiết kế ngang nhau.
- **Giải thích thêm:** Flag là cảnh báo gắn vào một câu để giáo viên xem. False alarm là cảnh báo nhầm trên câu đúng. Hard gate là điều kiện bắt buộc, không đạt thì loại.

### Slide 45 · First, agree on what makes an exam usable
- **Nói:** Đây là bản chi tiết của bốn tầng, gồm bảy tiêu chí. Mọi người chỉ cần nhìn hàng đầu, Tier 0: sai định dạng hoặc không xuất được PDF là bị loại. Tiếp theo là hàng số 2, Answer Key Accuracy, với mục tiêu từ 95% trở lên.
- **Chuyển:** Với bộ quy tắc này, chúng em thử cách đơn giản nhất trước.
- **Giải thích thêm:** Hàng số 3 yêu cầu bật vòng sửa thì không được làm hỏng câu đúng nào. Hàng 4 và 5: flag được càng nhiều câu sai càng tốt, báo nhầm càng gần 0 càng tốt. Bảng này đánh số tầng từ Tier 0 đến Tier 3.

### Slide 46 · Baseline: one LLM call writes it all
- **Nói:** Baseline là một lượt gọi LLM nhận plan row, kiến thức, brief và quy tắc viết, rồi trả ra cả đề lẫn đáp án mà không ai kiểm tra. Ở v1 với Claude Haiku 5.5, trong 66 câu có 16 câu sai và không câu nào được flag.
- **Giải thích thêm:** Baseline là mốc đơn giản nhất để so sánh. "Haiku" và "Opus" trong bài là model Claude của Anthropic.

### Slide 47 · One AI in one shot is fast—but misses errors silently
- **Nói:** Hãy nhìn hàng Haiku 5.5: định dạng đạt 3 trên 3, nhưng chỉ đúng 50 trên 66 câu, tức 75,8%. Cột Wrong Flagged ghi "no Solver": không có ai kiểm tra, nên lỗi đi thẳng đến giáo viên mà không có cảnh báo.
- **Chuyển:** Một lượt gọi không báo được lỗi nào. Ngoài đời người ta chặn việc này ra sao?
- **Giải thích thêm:** Bài đo gồm 3 đề toán THPT, mỗi đề 22 câu. Hàng Opus 5.5 medium chỉ đạt định dạng 1 trên 3, nên 18/22 chỉ tính trên một đề (n=1).

### Slide 48 · Who checks? Real exams use a committee
- **Nói:** Hội đồng ra đề thường có người viết câu hỏi và đáp án, một chuyên gia làm thử đề trước khi xem đáp án, và một người rà soát, phê duyệt cuối cùng. Chúng em chia việc theo đúng cách đó: một vai viết đề xuất đáp án, một vai giải chỉ nhìn đề, một vai reviewer phân xử, và ca khó thuộc về giáo viên.
- **Giải thích thêm:** Slide ghi rõ quy trình này được ghi nhận ở các hội đồng thi chính thức (Cambridge, OCR), không phải mọi bài kiểm tra trên lớp.

### Slide 49 · Four roles, each with its own view
- **Nói:** Có bốn vai AI, mỗi vai chỉ thấy phần công việc của mình cần. Composer viết câu và đề xuất đáp án. Illustrator vẽ hình và không được xem đáp án. Blind Solver giải đề in từ đầu mà không biết đáp án. Reviewer thấy cả hai câu trả lời, nếu khác nhau thì quyết định bên nào sai.

### Slide 50 · Why can't the Composer check itself?
- **Nói:** Người viết đọc câu của mình với ý định sẵn trong đầu, nên giả định ngầm vẫn bị che; thấy đáp án của mình thì dễ lặp lại cùng lập luận. Ví dụ đề "Giải x² = 9" có đáp án 3, vì ngầm hiểu x > 0 nhưng đề không in ra. Blind Solver tìm được cả 3 và −3, rồi báo "ambiguous".
- **Giải thích thêm:** "Ambiguous" nghĩa là câu mơ hồ, không có một đáp án duy nhất.

### Slide 51 · Same question, different view
- **Nói:** Blind Solver chỉ giữ những gì học sinh có: câu hỏi in, các phương án, đoạn văn dùng chung và hình cần để giải. Nó không thấy đáp án, lời giải và nguồn. Cần nhớ: khớp đáp án vẫn chưa phải là chứng minh đúng.

### Slide 52 · Roles flag what one LLM call missed
- **Nói:** Nhìn hàng "Wrong questions flagged": một lượt gọi flag được 0 trong 16 câu sai, còn bốn vai flag được 7 trong 8. Số câu đúng là 50 so với 58 trên 66, và bốn vai có 9 lần báo nhầm.
- **Giải thích thêm:** Đây là v1, Haiku 5.5, 3 đề toán 66 câu, từng phần một, chưa sửa lỗi. Slide ghi vai, prompt và phép kiểm tra thay đổi cùng lúc, vì vậy không nói rằng riêng việc chia vai tạo ra toàn bộ khác biệt.

### Slide 53 · Splitting roles fixes format and catches 85%–92% of mistakes
- **Nói:** Chỉ cần nhìn hàng Haiku 5.5 Sequence (L0): đúng 58 trên 66, flag được 7 trên 8 câu sai, 9 báo nhầm, thời gian trung bình 193,1 giây. So với hàng Baseline ngay trên, thời gian là cái giá phải trả.
- **Chuyển:** Cái giá đó thể hiện rõ ở slide sau.
- **Giải thích thêm:** Hàng Opus 5.5 med cho thấy định dạng tăng từ 1/3 lên 3/3. Cuối slide có câu hỏi "Pause & explain": vì sao tách Writer và Blind Solver lại bắt được tới 92% lỗi ngay lần kiểm tra đầu? Có thể trả lời bằng slide 50–51: Blind Solver chỉ đọc đề in, không thấy đáp án. Slide 52 lưu ý prompt và phép kiểm tra cũng thay đổi cùng lúc.

### Slide 54 · The price: the wait doubled
- **Nói:** Với v1 và Haiku 5.5, thời gian mỗi đề tăng từ 93 giây lên 193 giây vì các vai phải chờ nhau. Số token mỗi đề cũng tăng từ khoảng 9,8k lên 70,5k.
- **Giải thích thêm:** Token là đơn vị đo lượng chữ AI đọc và viết. "9,8k" là khoảng 9.800.

### Slide 55 · What does not need to wait?
- **Nói:** Việc không phụ thuộc nhau thì chạy song song được. Các phần của đề thường độc lập vì mỗi phần điền các plan row riêng, nên mỗi phần được một lane. Các bước trong một phần phụ thuộc bước trước, nên trong lane vẫn giữ thứ tự. Giống như ba giáo viên cùng lúc viết ba phần.
- **Chuyển:** CPU làm việc này thế nào?
- **Giải thích thêm:** Lane là một luồng việc riêng cho một phần của đề. Slide viết: các câu hỏi là slot có tham số, được tạo độc lập mà không ảnh hưởng độ chính xác.

### Slide 56 · How a CPU avoids waiting
- **Nói:** CPU chạy lệnh qua ba bước fetch, decode, execute. Pipeline cho các bước gối lên nhau, còn multi-core cho nhiều việc chạy cùng lúc. Chúng em mượn ý tưởng chứ không mượn phần cứng. Pipeline làm được nhiều việc hơn trong một phút, nhưng từng việc không nhanh hơn.
- **Giải thích thêm:** Fetch là lấy lệnh, decode là giải mã, execute là thực thi.

### Slide 57 · What ASTRA does: one lane per section
- **Nói:** Giống các core của CPU, mỗi phần độc lập có một lane. Trước đây chạy hết phần này mới đến phần kia; giờ ba phần chạy song song. Mỗi lane vẫn theo thứ tự compose, draw, solve, và cuối cùng có một lượt review. Độ dài các ô không phải thời gian thật.

### Slide 58 · Faster, without affecting accuracy
- **Nói:** Nhìn hàng "Wait per paper": ở v1 giảm từ 193 xuống 114 giây, ở v2 từ 182,6 xuống 148,4 giây. Cái được là tốc độ. Hàng số câu đúng đi từ 58 xuống 54 ở v1 và từ 55 lên 63 ở v2; chênh lệch độ chính xác giữa các lần chạy là nhiễu.
- **Giải thích thêm:** Cả hai lần đều là Haiku 5.5, mỗi cấu hình 66 câu, chưa sửa lỗi. Token mỗi đề ở v1 gần như không đổi; ở v2 từ ít nhất 126k thành 139k. "Nhiễu" là dao động giữa các lần chạy.

### Slide 59 · Running 3 exam sections in parallel cuts wait time by ~40%
- **Nói:** Hãy nhìn hàng Haiku 5.5 Parallel (L0), cột thời gian: 114,4 giây, giảm 40,8% so với 193,1 giây ở hàng Sequence ngay trên. Số câu đúng là 54 trên 66, và các câu bị flag vẫn chưa được sửa.
- **Chuyển:** Bước kế tiếp là thử một vòng sửa lỗi.
- **Giải thích thêm:** Mức giảm 39%–45% trên bảng là của ba model trong lần đo này. Với Haiku 5.5, đây là số v1 trên slide 58. Các hàng Opus ghi "Suite A · post-Comp." và "(fixed)"; slide và phụ lục không giải thích hai nhãn này.

### Slide 60 · Loop v1: checking again made it worse
- **Nói:** Nhanh hơn rồi nhưng câu bị flag vẫn sai. Kiểm tra lại có sửa được không? Không: lượt giải thứ hai thường làm giảm số câu đúng, và gộp cảnh báo của cả hai lượt làm báo nhầm tăng. Ở v1, Haiku 5.5, chạy từng phần, số câu đúng từ 58 xuống 52 trên 66, báo nhầm từ 9 lên 19. Loop v1 không tìm xem ai là bên sai.
- **Giải thích thêm:** Phụ lục ghi thêm: trên 4 cấu hình, số câu đúng giảm ở cả 4 và báo nhầm tăng ở 3.

### Slide 61 · A blind repair loop backfired—breaking 4 to 12 good items
- **Nói:** Chỉ vào hàng Haiku 5.5 Seq L0 → +L1: số câu đúng từ 58 xuống 52, báo nhầm từ 9 lên 19, thời gian từ 193,1 lên 237,9 giây. Tốn thêm thời gian mà đề kém đi.
- **Chuyển:** Vì vậy Loop v2 phải biết ai sai trước khi sửa.
- **Giải thích thêm:** "Loop Impact" là mức thay đổi số câu đúng sau khi bật vòng lặp. Hàng Opus ghi "Alert-only"; slide không định nghĩa nhãn này. Ở hàng Opus Par, ô số câu đúng và ô độ chính xác ghi "fixed". Cấu hình Opus Seq + L1 chỉ xong 2 trong 3 đề vì một đề quá hạn ở 240 giây.

### Slide 62 · Loop v2: find who erred, repair once
- **Nói:** Hai đáp án lệch nhau chưa cho biết ai sai, nên Reviewer quyết định trước. Nếu Solver sai thì Solver giải lại. Nếu Composer sai thì sửa câu rồi giải lại. Mỗi câu được sửa nhiều nhất một lần, các câu khác giữ nguyên. Trong v2, vòng sửa đưa số câu đúng từ 55 và 63 lên 65 trên 66 mà không làm hỏng câu nào.
- **Giải thích thêm:** 55 là điểm xuất phát của cấu hình chạy lần lượt, 63 là của cấu hình chạy song song (slide 63).

### Slide 63 · Checking who erred first (v2) hits 98.5% with 0 regressions
- **Nói:** Nhìn hàng cuối có dấu sao, Parallel + Loop = 1 (v2): đúng 65 trên 66, tức 98,5%; sửa thêm 2 câu và không làm hỏng câu nào; 0 báo nhầm; trung bình 186,2 giây. So với hàng Sequence + Loop = 1, thời gian ngắn hơn 16,8%.
- **Giải thích thêm:** Cột Flagged ghi 0/1: câu sai còn lại không được flag. Bảng chỉ gồm Haiku 5.5 v2 (Suite B), mỗi cấu hình 3 đề, 66 câu. Chú thích trên slide: với phép kiểm tra phân số chính xác của v2, baseline một lượt chỉ đạt 1 trong 3 lần chạy (seed 101: 17/22).

### Slide 64 · The final design
- **Nói:** Thiết kế cuối cho mỗi plan row: Composer viết, Illustrator vẽ, Blind Solver giải, Reviewer phân xử khi bất đồng, giáo viên phê duyệt. Có ba lựa chọn chính: mỗi phần một lane song song, mỗi câu sai được sửa có mục tiêu nhiều nhất một lần, và chạy trên Claude Haiku 5.5. Không bị flag chỉ có nghĩa hai đáp án trùng nhau, chưa phải chứng minh.

### Slide 65 · How good is the final design?
- **Nói:** Với v2, Haiku 5.5, ba đề giải tích 66 câu: 65 câu có đáp án đúng, tức 98,5%; không câu đúng nào bị flag nhầm; trung bình 186,2 giây một đề; và một câu sai không được flag.
- **Giải thích thêm:** Khi trích 98,5% phải kèm phạm vi: 3 đề giải tích, 66 câu.

### Slide 66 · Haiku 5.5 Parallel + Targeted Loop (v2) wins all 4 tiers
- **Nói:** Nhìn bốn thẻ phía trên, đúng bốn tầng đã đặt ra: định dạng đạt 3/3, độ chính xác 98,5%, 0 báo nhầm, và 186,2 giây một đề. Đó là lý do nhóm chọn Haiku 5.5, chạy song song, với Loop v2.
- **Chuyển:** Tuy vậy vẫn còn một câu lọt qua.
- **Giải thích thêm:** "Targeted Loop" là vòng sửa chỉ chạm vào bên gây lỗi, tức Loop v2. Mức nhanh hơn 16,8% là so với cấu hình chạy lần lượt có cùng vòng sửa. Bảng phía dưới so với Loop v1 và Opus 5.5 medium. Xem mục chốt cuối file trước khi trả lời câu hỏi về cột "Why Not Opus 5.5".

### Slide 67 · One wrong item still slipped through
- **Nói:** Thiết kế cuối vẫn chưa hoàn hảo: một trong 66 câu sai mà không được flag. Không có flag không phải là chứng minh, nên giáo viên vẫn phải xem lại.
- **Chuyển:** Vì thế bước tiếp theo thuộc về giáo viên.

---

## Phần 6. Review and export (slide 68–69)

### Slide 68 · So the teacher decides
- **Nói:** Hệ thống của chúng em đã loại bỏ lỗi máy móc, nhưng không thay được phán đoán sư phạm của giáo viên. Giáo viên cần cả file đề có và không có đáp án, nên có khung xem đề, đáp án, PDF và sửa từng câu. Câu đã sửa thì đáp án cũ thường không dùng được nữa, nên hệ thống theo dõi phiên bản và bỏ phê duyệt cho đến khi kiểm chứng lại. Chúng em giữ cảnh báo mà giáo viên xử lý được và việc xuất nhiều định dạng; bỏ log nội bộ, vết chạy của solver và chi tiết hiển thị.
- **Giải thích thêm:** "Solver traces" là bản ghi các bước solver đã chạy.

### Slide 69 · Edit, re-verify, approve, export
- **Nói:** Luồng là xem trước, sửa, kiểm chứng lại, phê duyệt, kiểm tra xong hết chưa, rồi mới xuất. Có ba lớp bảo vệ: giữ phiên bản cũ và cho hoàn tác, bản xem trước PDF báo lỗi gặp khi tạo file, và nút xuất bị khóa đến khi mọi chỉnh sửa được duyệt. Câu nào đã sửa đều phải được kiểm chứng và duyệt lại trước khi xuất.
- **Chuyển:** Cuối cùng là cách giáo viên làm việc với ASTRA qua chatbot.

---

## Phần 7. Workspace and chatbot (slide 70–78)

### Slide 70 · WORKSPACE AND CHATBOT
- **Nói:** Thành phần thứ năm: workspace và chatbot.

### Slide 71 · PATTERN RECOGNITION
- **Nói:** Vấn đề thường gặp là lệnh chat gây ra chỉnh sửa chưa được xác nhận hoặc đầu vào không khớp, làm workspace thay đổi bất ngờ hoặc mất đồng bộ. Cách giải là ánh xạ lệnh vào các hành động, đồng bộ trạng thái và tóm tắt kết quả.
- **Giải thích thêm:** Workspace là không gian làm việc với đề. State là trạng thái hiện tại của nó. Phụ lục mô tả chatbot giúp giáo viên dùng các chức năng bằng cách nói mục tiêu, thay vì tự dò giao diện.

### Slide 72 · ABSTRACTION
- **Nói:** Chúng em bỏ các cách diễn đạt khác nhau ở bề mặt và trạng thái giao diện tạm thời. Chúng em giữ các hành động đã ánh xạ, như tra cứu, sửa, đồng bộ, cùng trạng thái đề và ngữ cảnh workspace đã đồng bộ.
- **Giải thích thêm:** Ví dụ trong phụ lục cho thấy câu gần giống nhau cần xử lý khác nhau: "Show the answer to Q3" chỉ đọc đáp án đã lưu; "Check Q3's answer again" thì chạy kiểm tra; "How do I edit Q3?" chỉ hướng dẫn, không sửa.

### Slide 73 · ALGORITHMIC DESIGN
- **Nói:** Có bốn bước. Đọc và hiểu lệnh tiếng Việt của giáo viên. So cài đặt ma trận giữa khung chat và form chi tiết, nếu xung đột thì cảnh báo. Hỏi xác nhận trước mọi chỉnh sửa, và hủy hành động đang chờ nếu giáo viên tự sửa đề. Chạy hành động đã xác nhận rồi tóm tắt rõ điều đã xảy ra.
- **Giải thích thêm:** "Write edits" là thao tác làm thay đổi dữ liệu, khác với chỉ đọc.

### Slide 74 · CRITICAL QUESTION
- **Nói:** Chatbot có làm tăng chi phí không? Có. Vì vậy chúng em làm thêm cách hybrid: một cây quyết định chạy cục bộ với luật viết sẵn lọc các lệnh đơn giản, chỉ khi nó không xử lý được mới gọi LLM.
- **Giải thích thêm:** "Hardcoded rules" là luật viết cố định trong code. "Hybrid" là kết hợp luật cục bộ với LLM.

### Slide 75 · BENCHMARKS
- **Nói:** So với cách dùng LLM thuần, cách hybrid giảm tổng chi phí 16,88% và chi phí chatbot 30,69%. Trong bảng, cột Est. Chat cost của Structured intent (LLM-first) là 0,04557 USD, còn Local routing (hybrid) là 0,03788 USD, trên 38 tác vụ.
- **Giải thích thêm:** "Est." là ước tính. Phụ lục ghi chi phí tính theo quota, không phải hóa đơn thật. Hàng Direct operation selection (0,02051 USD) rẻ hơn cả hai; slide 77 cho thấy hàng này cũng có tỷ lệ thành công thấp nhất. Ba cấu hình theo phụ lục là so sánh kiến trúc dùng cùng bộ thực thi hiện tại và cùng Haiku; hai trường hợp quá hạn được loại khỏi mọi cột.

### Slide 76 · BENCHMARKS
- **Nói:** Chatbot có thật sự giúp người dùng không? Có. Kết quả của chúng em cho thấy chatbot giảm thời gian và tăng độ chính xác của tác vụ. Slide tiếp theo đo thêm cách hybrid.
- **Giải thích thêm:** Phụ lục có một so sánh giữa hai lối vào (giao diện và chatbot): cả hai hoàn thành 12/12 mục tiêu theo kịch bản, kèm con số "17 → 12 actions"; chatbot giúp rút gọn quy trình nhiều thao tác, giao diện trực tiếp vẫn dùng được.

### Slide 77 · BENCHMARKS
- **Nói:** Slide này nêu cách hybrid giảm tỷ lệ thất bại 36,97%, còn LLM thuần cắt 175,24%, và hybrid tiết kiệm thời gian nhất. Nhìn cột Task success: Direct operation selection đạt 27/38, Structured intent đạt 34/38, hybrid đạt 30/38. Sang cột Median task time, hybrid nhanh nhất với 5,016 giây.
- **Giải thích thêm:** Hai con số phần trăm ở đầu slide, xem mục chốt cuối file. "Median" là trung vị. "Chat calls" là số lần gọi model cho chat. "Structured intent" là bước chuyển câu nói thành ý định có cấu trúc (mục tiêu, đối tượng, ràng buộc) trước khi làm. Kết luận trong phụ lục: giữ structured intent, cải thiện phần fallback (xử lý khi luật cục bộ không làm được) trước khi mở rộng luật cục bộ.

### Slide 78 · BENCHMARKS
- **Nói:** Đây là một trường hợp: Agent cũ dùng hành động trực tiếp mất 9.816 mili giây và 1 lần gọi chat; bản semantic hybrid hiện tại mất 72 mili giây và không gọi lần nào.
- **Giải thích thêm:** Phụ lục: đây là một ca được ghi lại, lệnh "Mở bảng đáp án", cả hai bản đều đến đúng màn hình đáp án. Hai bản còn khác nhau về giao diện và ngữ cảnh, nên đây không phải phép đo tách riêng nguyên nhân. Đừng nói là hệ thống luôn nhanh như vậy.

---

## Phần 8. Khảo sát người dùng (slide 79–80)

### Slide 79 · BENCHMARKS (How ASTRA holds in practice)
- **Nói:** Chúng em mời 5 người đánh giá một đề V-ACT của hệ thống. Mỗi người chấm các khía cạnh theo thang 1 đến 5, từ rất không hài lòng đến rất hài lòng.
- **Giải thích thêm:** Đọc mục chốt cuối file về số đề được đánh giá trước khi nói slide này.

### Slide 80 · BENCHMARKS (Results for each criterion)
- **Nói:** Cao nhất là độ chính xác nội dung, 4,04 trên 5. Thấp nhất là độ phù hợp của phân bố độ khó, 3,20, và gần đó là mức bám sát định dạng đề chính thức, 3,24. Trung bình chung là 3,52 trên 5, với n = 125.
- **Giải thích thêm:** Hai tiêu chí còn lại: natural phrasing (ngôn từ tự nhiên) 3,64 và presentation quality (trình bày) 3,48. Phụ lục có điểm trung bình theo từng đề: VACT-01 3,44; 02 3,56; 03 3,40; 04 3,68; 05 3,52.

---

## Phần 9. Kết (slide 81–82)

### Slide 81 · The teacher stays in control
- **Nói:** Tóm lại: ASTRA đọc file thành kế hoạch đề và giáo viên xác nhận. Mỗi câu có kiến thức nguồn và brief riêng. Bốn vai tách việc viết với việc kiểm, các phần chạy song song, sửa lỗi có mục tiêu. Câu đã sửa được kiểm và duyệt lại trước khi xuất, còn chatbot hỏi xác nhận trước khi sửa. Cách làm của chúng em: bắt đầu từ thiết kế hiển nhiên, tìm chỗ nó hỏng, rồi sửa chỗ đó.

### Slide 82 · Thank you
- **Nói:** Cảm ơn thầy cô và các bạn đã lắng nghe. Chúng em sẵn sàng nhận câu hỏi.

---

## Chỗ nhóm cần chốt trước khi trình bày

Mục này chỉ ghi chỗ các câu hoặc số trông không khớp để nhóm quyết định cách nói. Lecture note không sửa số nào của nhóm. Câu trong ngoặc kép giữ nguyên văn tiếng Anh. "PL A…" là phụ lục.

### Nên chốt trước

1. **Slide 79 và slide 80, PL A11: đánh giá một đề hay năm đề?**
   - Slide 79: "We invited 5 people to review one of our VACT exams."
   - PL A11: "5 experts · 5 exams (VACT-01 → 05)", "125 ratings". Slide 80: "Overall survey average (n = 125)".
   - Slide 80 có 5 tiêu chí. PL A11 cũng gọi người đánh giá là "experts", slide 79 gọi là "people".

2. **Slide 77: hai phần trăm về fail rate.**
   - Slide 77: "The hybrid method decreases fail rate by 36.97%," / "while a pure LLM cuts it by 175.24%."
   - Slide 77, bảng: "27/38 (71.1%)", "34/38 (89.5%)", "30/38 (78.9%)". Fail rate suy ra là 28,9%, 10,5%, 21,1%. Hai phần trăm trên khớp với phép chia chênh lệch cho fail rate *mới*, ví dụ (28,9 − 21,1) / 21,1. Một mức "cắt giảm" trên 100% rất dễ bị hỏi.

3. **Slide 75: "total cost" và "chatbot cost".**
   - Slide 75: "our hybrid method cuts total costs by 16.88%, and chatbot costs by 30.69%."
   - Slide 75, bảng chỉ có cột "Est. Chat cost": "$0.04557" và "$0.03788". Chênh lệch giữa hai ô này đúng bằng 16,88%. Không thấy số liệu cho 30,69% hay cho tổng chi phí trên slide hoặc trong phụ lục.

4. **Slide 66 so với slide 47, 53, 59, 61: Opus nhanh hơn hay chậm hơn?**
   - Slide 66: "~33–52% more tokens and ~11–39% slower across Parts 1–5 at higher cost—unnecessary for v2."
   - Slide 59: Opus 5.5 med Parallel "84.1 ± 30.8s", Haiku 5.5 Parallel "114.4 ± 24.0s".
   - Ở các hàng cùng cấu hình trên slide 47, 53, 59, 61, thời gian của Opus đều ngắn hơn Haiku 5.5. Token cũng không phải lúc nào Opus cũng nhiều hơn, ví dụ slide 53 Sequence: Opus "68,455 ± 16,116", Haiku 5.5 "70,540 ± 1,770". Cần chốt câu này so với cái gì và theo chiều nào.

5. **Slide 66: "12/13 vs. 13/13".**
   - Slide 66: "showed no detection edge (12/13 vs. 13/13)."
   - Không thấy ô "13/13" trong các bảng slide 47, 53, 59, 61, 63. Slide 59 có "13/14 (92.9%)" cho Haiku 4.5 Parallel.

6. **Slide 76: "chatbot giúp người dùng" được so với gì?**
   - Slide 76: "Our results show that the chatbot both decrease time spent and increase task accuracy."
   - PL A9: "Both entry paths completed 12/12 scripted objectives."
   - Bảng slide 77 so ba cấu hình chatbot với nhau, không có cấu hình không dùng chatbot.
### Nên thống nhất cách trả lời

7. **Slide 31–32 và 34: bốn phần hay ba phần?**
   - Slide 31: "A question needs 4 parts: curriculum knowledge, question patterns, examples and common mistakes."
   - Slide 34: "Each row's “topic pack” includes:" rồi liệt kê ba mục (rule, worked example, typical mistake); cùng slide ghi "Needed parts supplied: 25% → 100%."

8. **Slide 31 và 34: hai mẫu đo khác nhau.**
   - Slide 31: "In a test on 40 math questions, it never said “not in the syllabus”, even for outside requests."
   - Slide 34: "Topic searches with a result: 1 of 31 → 31 of 31."
   - Phụ lục cũng có cả hai số nhưng không nói 40 và 31 liên hệ thế nào.

9. **Slide 5 và 6: định dạng xuất.**
   - Slide 5: "PDF, DOCX, LaTeX, Markdown and JSON."
   - Slide 6: Student papers ".pdf, .docx, .tex, .md"; Teacher answer-keys ".json, .pdf, .docx". Cần nói rõ không phải file nào cũng có đủ năm định dạng, nếu đúng là vậy.

10. **Slide 44 so với 45 và 66: đánh số tầng.**
    - Slide 44: "1 Hard gate" ... "4 Speed and cost".
    - Slide 45: "Tier 0 · Hard Gate" ... "Tier 3 · Speed & Cost (Tie-breaker)".

11. **Slide 47: "fails both format and math".**
    - Slide 47: "One AI writing and trusting itself fails both format and math"
    - Slide 47, cùng bảng: Haiku 5.5, Format + PDF "100% (3/3)".

12. **Slide 53: mức tăng độ chính xác.**
    - Slide 53: "Accuracy climbs +7.6% to +12.1%"
    - Slide 53, hàng Opus: Baseline "81.8%" (n=1), Sequence (L0) "80.3%".

13. **Slide 61: phạm vi "18–19 (Haiku)".**
    - Slide 61: "False alarms surged to 18–19 (Haiku) & 10 (Opus, 80.8k tokens)"
    - Slide 61, hàng Haiku 4.5 Par: "9 → 8". PL A8 viết: "Across 4 setups, correct answers fell in all 4 and false alarms rose in 3."

14. **Slide 67 và 68: lỗi máy móc.**
    - Slide 68: "Our system already eliminates mechanical errors, but cannot replace teacher pedagogical judgment."
    - Slide 67: "wrong, and not flagged". Slide không nói câu này thuộc loại lỗi nào. PL A10 viết "Our system already repairs many errors".

15. **Slide 64 và 69: giáo viên phải duyệt những câu nào?**
    - Slide 64: "Reviewer settles disagreements, Teacher approves."
    - Slide 69: "Export stays blocked until every edit is approved."
    - Cần trả lời được: câu không bị sửa có cần duyệt từng câu trước khi xuất không?

16. **PL A7 và slide 63: số 223,8 giây thuộc cấu hình nào?**
    - PL A7 (dưới "Design 1 (pipeline): one writer, steps overlap"): "With repair: 223.8 s per paper here, 186.2 s with Design 2; both 65/66 correct."
    - Slide 63: hàng "Sequence + Loop = 1 (v2)" ghi "223.8 ± 38.7s". Slide 57 mô tả bản trước là chạy lần lượt từng phần.

17. **PL A9 và slide 74–75: chọn cách nào?**
    - PL A9: "Decision: retain structured intent; improve fallback before expanding local coverage."
    - Slide 74: "we also developed a hybrid method". Cần trả lời được ASTRA hiện dùng cấu hình nào làm mặc định.

### Chi tiết trình bày

18. Các slide bảng dày giữ số trang và nhãn "PART" của bộ slide khác. Slide 53 là "PART 2" (trang 04), slide 59 là "PART 4" (trang 06); trong 82 slide không có "PART 3". Slide 66 lại nhắc "Parts 1–5".
19. Các nhãn "Suite A", "post-Comp.", "(fixed)", "Alert-only" (slide 59, 61, 66) không được giải thích trên slide hay trong phụ lục, và các bảng cũng không ghi "±" là đại lượng gì. Nên chuẩn bị sẵn câu trả lời.
20. Slide 14 hỏi "How do we check the information in each question?", slide 15 viết "How do we check the source material?" và gọi thành phần là "Knowledge retrieval", còn slide 28 gọi là "Knowledge retrieval and planning".
21. **Slide 66 so với slide 45 và 63: "wins all 4 tiers" ở tầng duyệt.**
    - Slide 66: "Haiku 5.5 Parallel + Targeted Loop (v2) wins all 4 tiers"; thẻ Tier 2 chỉ ghi "0 FP", "Zero false alarms".
    - Slide 45, hàng #4 Error Detection (cũng thuộc Tier 2): "As close to 100% as possible". Slide 63, hàng có dấu sao, cột Flagged: "0/1". Dễ bị hỏi.
