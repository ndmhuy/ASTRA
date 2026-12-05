# ASTRA CT: storyboard phần trình bày (chờ duyệt, chưa dựng)

**Cách đọc**
- **Dẫn** là câu in dưới tiêu đề. Nó nhận câu hỏi slide trước để lại và nói slide này làm gì. Đọc riêng cột này từ trên xuống phải thành một câu chuyện.
- **Hình** là cách biểu diễn. Mỗi slide một ý, chữ to (thân slide từ 18 pt, không quá khoảng 35 chữ ngoài hình). Quy tắc này áp dụng cho slide mới và slide vẽ lại. Phần mở đầu giữ như cũ.
- **Trụ:** D = Decomposition, P = Pattern recognition, Ab = Abstraction, Al = Algorithm design.
- **Nguồn:** `#n` là slide n trong deck mới (109 slide). `F n` là slide n trong FINALL.
- **★** nói đủ; **◦** lướt, khoảng 8–10 giây.
- Bốn nhịp (cách hiển nhiên → hỏng → quan sát → thiết kế) là **mạch kể** của mỗi quyết định, trải qua vài slide, không phải một bảng.
- Mọi số benchmark ghi v1 hoặc v2.

## 0. Bài toán (giữ như slide cũ) · 1:40

| S | Tiêu đề / ý | Dẫn | Hình | Nguồn |
|---|---|---|---|---|
| 1 ◦ | Title | | bìa | #1 |
| 2 ★ | Problem definition: human language | What do we build? | câu lớn | #2 |
| 3 ◦ | An example | Here is one teacher request. | ảnh chụp | #20 |
| 4 ◦ | Formal definition: inputs | To build it, we state it formally: first the inputs. | bảng | #21 |
| 5 ◦ | Formal definition: outputs | Then the outputs. | bảng | #22 |
| 6 ★ | Formal spec (1): files | Which parts of these files matter? | bảng + ngoặc gom | #3 |
| 7–8 ◦ | Formal spec (2), (3): question, answer key | Inside the outputs: a question, then its key. | bảng | #23, #24 |
| 9 ◦ | Problem scope | Which exams do we cover, and why these? | 1 slide, dùng bản đầy đủ | #27 (#25, #26 là bước dựng) |

## 1. Computational thinking: chia bài toán · 1:00

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 10 ◦ | The four pillars + vòng "split → patterns → abstract → design → split again" | The problem is stated. How do we solve it? | | vòng lặp 4 ô | #28 + vẽ vòng |
| 11 ★ | What does making an exam entail? | We start by asking questions. | D | các câu hỏi hiện dần | #29, #30 |
| 12 ★ | Five questions → five components | Each question becomes one component. | D | bảng nối | #4 |
| 13 ★ | Core workflow | In what order do they run? | Al | luồng 5 bước (vẽ lại từ chữ) | #31 |

## 2. Input intake và exam modeling · 2:15

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 14 ★ | Why not give everything to one LLM? | Step 1 receives the command. The obvious way: one model reads all. | D | 3 file → 1 LLM → "?" | #40 |
| 15 ★ | One call hides four jobs | What is that one LLM call really doing? | D | 4 thẻ, mỗi thẻ một cách hỏng | #41 |
| 16 ★ | Same file type, different jobs; difficulty differs by page | What repeats in real uploads? | P | 2 cột minh họa: vai trò, độ khó | #42–#44 (vẽ lại) |
| 17 ★ | Whatever comes in, four things come out | So what do we keep, and what do we ignore? | Ab | phễu: mọi input → 4 đầu ra | #45 |
| 18 ★ | Cheapest reliable reader, step by step | How do we produce those four? A person confirms the matrix. | Al | luồng 6 bước + nhánh chọn reader | #46 |
| 19 ★ | What is an exam, to a system? | The requirements must fill something. What repeats between exams? | P | 3–4 thẻ pattern | #33 (rút) |
| 20 ★ | Paper → Section → Group → Question | Structure repeats, wording does not. We keep the structure. | D, Ab | hộp lồng nhau, ví dụ Hóa | #35 (vẽ lại) |
| 21 ★ | Dynamic by design: one checklist, a different author per type | Types share the steps and differ inside them. | P, Al | sơ đồ: slot → Factory → author; khung Template | #37, #38 (vẽ lại) |

"Dynamic" gồm ba ý, in ở slide 21: cấu trúc đề khai một lần (template, form hoặc chat); reader chọn theo từng trang; author chọn theo loại câu của từng slot.

## 3. Knowledge retrieval và planning · 2:50

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 22 ★ | Where does the knowledge come from? | The exam model says what to ask. Facts come from a prepared corpus. | D | luồng sách + đề cũ → corpus | #50 |
| 23 ★ | Naive: send it all in one call | Why not send the corpus to the writer? | D | thẻ: làm gì / hỏng gì (Q1) | #51 |
| 24 ★ | Better: search by topic words. Still 1 of 4 | So search first. Is the top result enough? | D | số lớn "1/4", "never says no" | #52 |
| 25 ★ | Why plan: one row per question | What do sources and matrices have in common? | P, Ab | một dòng plan phóng to | #53, #54 |
| 26 ★ | Optimal: plan row + topic pack | What does planning change? | Al | luồng + 2 số: 1/31 → 31/31; 25% → 100% | #55 |

### Subproblem 1: Diversity

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 27 ★ | More samples, more copying | Facts are ready. Will the questions be new? | P | "4 red, 1 blue" → "3 red, 2 blue" | #56 |
| 28 ★ | A question is three choices | Instead of more samples, what can actually vary? | D, Ab | Q1-A và Q1-B cạnh nhau | #57–#59 (rút) |
| 29 ★ | Lists multiply, samples only add | Why store choices instead of samples? | P | 4 × 5 × 3 = up to 60, từ 12 mục | #60 |
| 30 ★ | The planner picks, not chance | Up to 60 briefs. Who picks one? | Al | luồng: fits → least used → seed | #61, #62 |

### Subproblem 2: Data preparation và augmentation

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 31 ★ | Short lists need more data, before any exam | The planner is only as rich as its lists. | D | luồng chuẩn bị dữ liệu | #63 |
| 32 ◦ | Many ways to make a new question (AIG) | How do teachers make new questions from old ones? | P | lưới thẻ | #67 |
| 33 ★ | The LLM drafts; checks and a person decide | Which step can an LLM do safely? | Al | ví dụ "reverse" + 5 kiểm tra | #68 |

## 4. Generation pipeline và verification · 4:15

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 34 ◦ | What makes an exam usable? | Each question has a row, facts and a brief. Before writing, what counts as good? | Ab | 4 tier thành 4 bậc | #72 (vẽ lại, ảnh quá nhỏ) |
| 35 ★ | Baseline: one model writes everything | The obvious design: one LLM call. | | **số lớn: 16/66 wrong, 0 flagged** (v1, Haiku 5.5); ghi tên model Claude | #73, #74 |
| 36 ★ | Real exams use a committee | Who would check it? | P, D | hình hội đồng: author, test-taker, reviewer | #75 |
| 37 ★ | Four roles, each with its own view | We split the jobs the same way. | D, Ab | sơ đồ 4 vai: vào gì / không được thấy gì | #76–#80 (gộp, vẽ mới) |

### Subproblem 1: Composer và Blind Solver

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 38 ★ | Why can't the Composer check itself? | It already knows its answer. | P | 2 nhân vật, x² = 9 | #83, hoặc hình robot F37 (đổi ví dụ) |
| 39 ★ | Same question, different view | How exactly do they differ? | Ab | bảng 2 cột: thấy / không thấy; agreement is not a proof | #80 |
| 40 ★ | Benchmark: roles flag what one call missed | Does the split work? | | cột: flagged 0/16 → 7/8, 9 false alarms (v1; roles, prompts, checks cùng đổi) | #82 |

### Subproblem 2: Thời gian

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 41 ★ | The price: the wait doubled | Better flags cost time. | | 2 cột: 93 s → 193 s (v1) | #82 |
| 42 ★ | Borrow from CPUs | Who else cuts waiting? | P | pipeline cạnh multi-core, hình khối to | #84 |
| 43 ★ | Two designs, we take one lane per section | What do the two patterns become here? | Al | 2 timeline vẽ lại | #85, #86 |
| 44 ★ | Benchmark: faster; accuracy moved both ways | What did we gain? | | v1: 193 → 114 s, 58 → 54/66. v2: 182.6 → 148.4 s, 55 → 63/66 | #87 |

### Từ trung gian đến thiết kế cuối

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 45 ★ | Loop v1: check again, made it worse | Faster, but flagged questions stay wrong. | P | cột đỏ: correct 58 → 52, false alarms 9 → 19 (v1, tuần tự) | #88, #89 |
| 46 ★ | Loop v2: find who erred, repair once | A mismatch does not say who is wrong. | Al | sơ đồ rẽ nhánh Solver / Composer | #81, #91 |
| 47 ★ | Final design | All the pieces together. | Al | sơ đồ toàn pipeline | vẽ mới |
| 48 ★ | Benchmark of the final design | How good is it? | | số lớn: 65/66, 0 false alarms, 186.2 s (v2, 3 đề giải tích) | #91 |

### Subproblem 3: Human in the loop · 0:45

| S | Tiêu đề / ý | Dẫn | Trụ | Hình | Nguồn |
|---|---|---|---|---|---|
| 49 ★ | One wrong item still slipped through | Even the final design is not perfect. | | số lớn "1/66, not flagged" | #91, #101 |
| 50 ★ | Edit → re-verify → approve → export | So the teacher decides. An edit removes approval. | P, Al | vòng lặp có người | #102–#104 (vẽ lại) |

## 5. Chatbot wrapper · 1:35 (bản đề xuất, chờ người phụ trách)

| S | Tiêu đề / ý | Dẫn | Trụ | Nguồn |
|---|---|---|---|---|
| 51 ◦ | What the chatbot wraps | The teacher can click through all this. Or just ask. | D | #93 |
| 52 ★ | Obvious: let the LLM find its way. Better: a library of actions | Should the model rediscover the app every time? | D, Ab | #94 |
| 53 ★ | A supported action can still be wrong | Actions are bounded. Is the intent right? | Ab | #95 |
| 54 ◦ | Patterns P1–P5 → least computation that is sufficient | What repeats, and when is a local rule enough? | P, Al | #96, #97 |
| 55 ★ | Benchmark and decision | Which design wins? 27, 34, 30 of 38. | | #99 |

## 6. Kết · 0:40

| S | Ý | Dẫn | Nguồn |
|---|---|---|---|
| 56 ◦ | Users: 3.52 / 5 | Does it hold in practice? | #17 (chốt số người và số đề trước) |
| 57 ★ | Conclusion cho cả hệ thống | | #18 |

**Tổng giờ:** 1:40 + 1:00 + 2:15 + 2:50 + 4:15 + 0:45 + 1:35 + 0:40 = **15:00**.

## Đọc thử mạch nối

What do we build → state it formally → how to solve it → ask what making an exam entails → five components, in order → why not one LLM for the inputs → it hides four jobs → what repeats in uploads → keep four outputs → how to read → what they fill → what repeats in exams → four levels → dynamic design → where facts come from → why not send all → search is not enough → plan per question → what planning gives → but are questions new → three choices → they multiply → who picks → lists need data → how teachers make questions → what the LLM may do → what is a usable exam → one model fails → who checks → four roles → why two solvers of one question → how they differ → does it work → it is slow → CPUs → two designs → what we gained → still wrong, check again fails → find who erred → final design → how good → not perfect → the teacher decides → or just ask the chatbot → … → conclusion.

## Cần bạn quyết

1. **Thời lượng.** Khoảng 57 slide trong 15 phút là trung bình gần 16 giây một slide, và có khoảng 45 slide ★. **Tôi nghĩ nói đủ như vậy sẽ quá giờ.** Phương án giữ nguyên nội dung nhưng bớt lời: chỉ nói đủ ở slide có quyết định hoặc benchmark, còn lại lướt qua. Phương án cắt: chuyển #7–8, #32, #34, #39, #43, #54 xuống appendix, còn khoảng 50 slide. Chỉ tập thử mới biết có vừa giờ không.
2. **Thứ tự trong Component 1.** Bản này đi từ input sang exam model, vì câu "sao không dùng LLM" mở mạch tự nhiên hơn. Slide cũ đi theo thứ tự ngược lại.
3. **Chatbot.** Bạn để trống phần này, nên mục 5 chỉ là đề xuất dựng từ slide của người phụ trách.
4. **Hình robot của FINALL (F37)** đã bị xóa khỏi deck mới. Nếu muốn dùng, bạn import lại slide đó.

## Sau khi duyệt

Dựng khối Input intake (slide 14–21) trước để bạn xem phong cách chữ và hình, rồi mới làm các khối còn lại. 18 slide chính hiện tại và appendix được giữ nguyên cho đến lúc đó. Sau khi dựng, appendix chỉ giữ phần tiến hóa không nằm trong talk, và Decision log được đánh số lại.

## Chưa kiểm

Chưa dựng slide nào theo bản này. Hình có sẵn được đánh giá từ ảnh thu nhỏ (Haiku kiểm kê): phần lớn slide của FINALL là chữ và bảng, còn sơ đồ về tốc độ, review của con người và Blind Solver trong appendix quá nhỏ nên phải vẽ lại. Các claim còn chờ chốt trong sổ sự thật (loop v1, số Opus, khảo sát) vẫn như cũ.
