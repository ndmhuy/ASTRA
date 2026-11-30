# Contract số học: chỉ làm tròn kết quả cuối

Cho người phát triển tool và agent ASTRA. Quy tắc có phiên bản nằm tại
[`numerical_precision_v1.json`](../../src/exam_baseline/resources/contracts/numerical_precision_v1.json).
Tool và các prompt dùng cùng nguồn này; không sửa `AGENTS.md` để cấu hình phép tính.

- Giữ phân số, biểu thức và dữ kiện thập phân chính xác trong mọi bước trung gian.
- Chỉ làm tròn đại lượng được hỏi sau khi hoàn tất phép tính, đổi đơn vị và đổi phần trăm.
- Dùng đúng hàng đề yêu cầu; không cắt số cho vừa ô đáp án. Đề yêu cầu chính xác thì không làm tròn.
- Đúng nửa bước dùng quy tắc ra xa 0. Quy tắc khác cần kiểm chứng riêng.
- Reviewer phải báo lỗi làm tròn sớm, kể cả Composer và Solver đồng ý.

Ví dụ: `A = B = 1.0004`. Tính chính xác `A+B = 2.0008`, rồi làm tròn ba
chữ số thập phân thành `2.001`. Làm tròn mỗi số thành `1.000` rồi cộng thành `2.000` là sai.

`calculation` là chứng cứ riêng của người soạn hoặc Solver: `schema_version`,
`inputs` chứa chuỗi số chính xác, `steps` theo thứ tự, và `expression` cuối.
Mỗi bước có `name`, `expression`, `claimed_exact` tùy chọn. Máy chủ thực thi
phép tính bằng `Fraction`, kiểm tra giá trị trung gian được khai báo, rồi đối chiếu
đáp án với kết quả chỉ làm tròn một lần. Không có hàm `round` trong biểu thức.
Ví dụ: `{"schema_version":"1.0","inputs":{"A":"1.0004","B":"1.0004"},"expression":"A+B"}`.

Native THPT Math P3 thiếu chứng cứ của một trong hai bên sẽ được đưa vào lượt sửa.
Sau lượt sửa, nếu vẫn thiếu thì giữ cảnh báo cần giáo viên xem, kể cả hai đáp án khớp.
Chứng cứ không được gửi cho Blind Solver hoặc xuất trong đề học sinh.

Tool hỗ trợ số hữu tỉ, `+ - * /`, lũy thừa nguyên có giới hạn và `abs(x)`.
`sqrt(x)` hoặc `x**(1/2)` chỉ được chấp nhận khi tử và mẫu là số chính phương,
được kiểm tra bằng căn số nguyên: √9 = 3; √(9/16) = 3/4. Căn vô tỉ, lượng giác,
hằng số siêu việt chưa được kiểm chứng bằng tool này: agent trả `calculation=null`
và giữ yêu cầu xem lại. Chứng cứ kiểm tra phép tính được cung cấp, không chứng minh
biểu thức đó mô hình hóa đúng đề bài. Reviewer và giáo viên vẫn kiểm tra dữ kiện
và lập luận; một biểu thức cuối đúng không chứng minh toàn bộ lời giải tự do không làm tròn sớm.

Biểu thức nhận cả `**` và `^` cho lũy thừa, kết hợp từ phải sang trái.
`^` không phải XOR. Ví dụ `2*2^4/4 = 8`, còn `2*2*2*2/4 = 4`.
Khi giá trị trung gian khai báo sai, phản hồi chỉ rõ bước, biểu thức, giá trị tính chính xác
và giá trị đã khai báo. Agent phải tính lại từ dữ kiện, giữ đủ hệ số/lũy thừa và cập nhật
mọi bước phụ thuộc; không xóa chứng cứ hay sửa riêng giá trị khai báo để vượt kiểm tra.

## Kết luận P2 và nhánh sửa

Native Math P2 Solver trả `statement_solutions` theo a, b, c, d, có phiên bản 1.0.
Mỗi ý chứa `method` mô tả cách quy về phép đối chiếu, `checks` với hai biểu thức
chính xác và quan hệ `eq/ne/lt/le/gt/ge`, cùng `conclusion`. Không đặt một kết luận
Đúng/Sai tự do khác trong `method`. Tool kiểm tra kết luận bằng hội của các phép
đối chiếu; server tạo chuỗi đáp án và kết luận hiển thị từ cùng dữ liệu này. Nếu
model vẫn gửi chuỗi tổng mâu thuẫn, contract từ chối và yêu cầu hiệu chỉnh có giới hạn.
Đây là kiểm tra chứng cứ số học được cung cấp, không chứng minh mọi lập luận toán
tự do. Phép chứng minh chưa hỗ trợ phải để `conclusion=null`, `checks=[]`, trạng thái
`ambiguous`, giữ cờ cho giáo viên; không dùng xấp xỉ làm chứng cứ.

Reviewer ghi `target=solver/composer/unknown` cho từng lỗi. Chỉ khi có lỗi Writer
được quy rõ mới sửa Writer; lỗi Solver hoặc chưa quy được nguồn được giải lại
trên đúng nội dung học sinh. Nhánh Solver chỉ nhận bài và kết quả trước của chính
nó, không nhận key/lời giải Writer hoặc văn bản Reviewer có thể chứa đáp án.
Báo cáo lưu `repair_target` và trước/sau của Solver; sửa Solver không đổi câu hỏi.

Kiểm tra `numeric` dùng các biểu thức hữu tỉ chính xác. Kiểm tra `polynomial`
so sánh toàn bộ hệ số hữu tỉ theo bậc tăng, bổ sung hệ số 0 ở cuối khi cần;
không lấy một điểm mẫu để chứng minh đồng nhất thức. Phép đối chiếu phải mô tả
chính mệnh đề trong đề: một đẳng thức không thỏa vẫn dùng `eq` và kết luận false,
không đổi thành `ne` để chứng minh phủ định rồi trả kết luận khác kết quả tool.

## Phản hồi sửa chứng cứ và trạng thái Solver

Tool tiếp tục từ các giá trị tính chính xác để chẩn đoán mọi bước phụ thuộc và
kết quả cuối trước làm tròn, rồi vẫn từ chối toàn bộ chứng cứ có giá trị khai báo sai.
Phản hồi lệch đáp án ghi giá trị chính xác, đáp án theo hàng đề yêu cầu và đáp án đã gửi.
Agent phải sửa đồng thời các bước phụ thuộc, trường đáp án và lời giải, giữ nguyên dữ kiện;
tool không tự thay đáp án hoặc chấp nhận một chứng cứ còn sai.

Solver phải trả `status` riêng trong từng `entries[i]`, không ở gốc phản hồi.
Lượt hiệu chỉnh nhận schema trạng thái và danh sách ID yêu cầu; không tự điền `solved`
cho trường bị thiếu. Sau giới hạn hiệu chỉnh, phản hồi vẫn sai không được coi là
kết quả đã kiểm chứng. Chính sách phục hồi P2 được mô tả bên dưới.

Schema Solver P1/P3 không quảng bá các trường/định nghĩa P2. Trường `label` và
`method` chỉ thuộc từng ý trong `statement_solutions` của P2. Biểu thức nguyên hàm
còn biến nằm trong lời giải; chứng cứ số phải thay các cận số chính xác. Biến chưa
được gán bị báo tên cụ thể và bị từ chối, không tự thay giá trị giả để vượt kiểm tra.

Reviewer có thể báo lỗi tổng trong `issues` hoặc lỗi gắn ID trong `question_issues`.
`needs_revision` cần ít nhất một lỗi ở một trong hai nơi; không bắt buộc lặp lại lỗi.
`approved` vẫn phải không có lỗi, và mọi ID phải thuộc các câu đã kiểm tra.
Thay đổi validator không làm Reviewer chạy thêm lần nào.

## Phục hồi P2 có giới hạn

Không cấm riêng từ “đúng/sai” trong diễn đạt toán, ví dụ “thu được đúng biểu thức”.
Vẫn yêu cầu kết luận có cấu trúc khớp phép đối chiếu chính xác và chặn dạng kết luận
riêng như “mệnh đề đúng”. Kiểm tra ngôn ngữ chỉ bắt các dạng rõ ràng, không thay thế
Reviewer/giáo viên kiểm tra ngữ nghĩa hoặc chứng minh biểu thức mô hình hóa đúng bài.

Sau lượt hiệu chỉnh schema của Solver P2 ban đầu, hệ thống chỉ phục hồi khi JSON,
ID câu và thứ tự a–d vẫn gắn chắc chắn với yêu cầu. Giữ nguyên các ý kiểm chứng được;
ý lỗi thành `checks=[]`, `conclusion=null` kèm chẩn đoán, cả câu `ambiguous` và giữ cờ.
Tóm tắt mâu thuẫn dù mọi phép đối chiếu hợp lệ khiến cả câu cần xem lại. Không thay
bằng kết luận đoán hoặc key Writer. Bằng chứng bị loại vẫn lưu nguyên trong log phản hồi;
`invalid_contract` không bị đổi thành `validated`, có nhãn phục hồi riêng để thống kê.

Lượt sửa nội dung tiếp theo vẫn theo giới hạn hiện có. Nếu lượt sửa Solver thất bại,
giữ kết quả trước và cờ lỗi. JSON hỏng, ID sai, lỗi xác thực/kết nối, hoặc lỗi giai đoạn
khác vẫn dừng đúng chỗ và báo tên bước; không coi một đề chưa hợp lệ là thành công.
Đây là phục hồi an toàn cho lỗi đã xác định, không cam kết dịch vụ AI không bao giờ lỗi.
Quy tắc không làm tròn trung gian và yêu cầu giáo viên duyệt trước xuất đề không đổi.

## Đơn vị trong đề, đáp án chỉ chứa số

Đề P3 phải nêu đơn vị và thang đo của đại lượng được hỏi, kể cả phần trăm,
hoặc nói rõ đại lượng không có đơn vị. Composer, Solver và Reviewer dùng cùng
quy tắc này từ contract số học. “Làm tròn đến hàng phần trăm” chỉ là yêu cầu
độ chính xác, không xác định đơn vị phần trăm.

Đáp án Composer và Solver chỉ lưu số. Hậu tố đơn vị như `m²`, `km/h`, `triệu đồng`
hay `%` được tách trước kiểm tra định dạng và số học, kể cả khi thiếu receipt.
Không tự đổi đơn vị, nhân/chia 100 hay làm tròn khi tách hậu tố. Receipt phải tính
đúng đại lượng trong đơn vị đề yêu cầu và vẫn vượt kiểm tra làm tròn cuối.
Thiếu receipt vẫn giữ cờ theo chính sách hiện có; thiếu đơn vị trong đề là lỗi
nội dung để Reviewer báo lại. Parser không diễn giải biểu thức hoặc nhiều đáp án.
