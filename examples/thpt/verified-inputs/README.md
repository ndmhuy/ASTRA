# Verified THPT input examples

This folder contains synthetic inputs for all seven fixed THPT presets.
See [published school matrices and format references](published-sources.md) for
real documents on their original sites.

## Ready-to-upload scan examples for Toán 12

Choose **Toán THPT** in chat, upload one matrix as **Ma trận**, then confirm
generation. Use **Tài liệu thêm** for the optional reference.

| File | Upload as | How to use it |
| --- | --- | --- |
| [Scanned PDF matrix](ma-tran-toan-12-khao-sat-ham-so-scan.pdf) | Ma trận | Use on its own. Both pages are images. |
| [Mixed PDF matrix](ma-tran-toan-12-khao-sat-ham-so-hon-hop.pdf) | Ma trận | Use on its own. The cover has selectable text and the two table pages are images. |
| [Matching CSV matrix](ma-tran-toan-12-khao-sat-ham-so-doi-chieu.csv) | Ma trận | Use instead of either PDF to compare the same 34 addresses. |
| [Mixed PDF reference](ngu-lieu-toan-12-bang-xet-dau-hon-hop.pdf) | Tài liệu thêm | Pair with the scanned PDF matrix. Page 2 is an image with derivative signs and the values at the extrema. |

Suggested chat request: “Tạo đề Toán THPT theo ma trận đính kèm. Giữ nguyên cấu trúc
và mức độ từng câu. Dùng tài liệu thêm nếu có.”

Both PDF matrices passed a live Claude Haiku image-reading call. All 34 addresses
matched the CSV topic, level and objective. In a separate live image-reading call,
the reference transcription preserved the derivative signs and both extrema values.
The generation API completed 22-question drafts with test providers for the stages
after image reading. The CSV and the PDF paths are also covered by offline tests.
The scan cases require the PDF visual-intake change and a vision-capable provider.

## Examples tested through the chat UI

These four combinations reached MAS and produced draft exams. Question quality
and answer keys still require teacher review.

| Preset | Attachments | Observed result |
| --- | --- | --- |
| Physics 12 | [Text PDF matrix](ma-tran-ly-12.pdf) as **Ma trận** | 18 multiple choice, 4 true/false groups and 6 short answers on macOS and Windows |
| History 12 | [CSV matrix](ma-tran-lich-su-12.csv) as **Ma trận** | 24 multiple choice and 4 true/false groups. All 40 Planner addresses matched the CSV topic, level and objective. |
| Geography 12 | [CSV matrix](ma-tran-dia-li-12.csv) as **Ma trận** and [reference text](ngu-lieu-dia-li-12.txt) as **Tài liệu thêm** | 18 multiple choice, 4 true/false groups and 6 short answers. The combined input completed through the UI after the authoring context fix. |
| Geography 12 | [CSV with numerical givens](ma-tran-dia-li-kem-so-lieu.csv) as **Ma trận** | The same fixed count. All 40 Planner addresses matched the CSV, and all 6 short-answer results agreed with the supplied numbers in the test run. |

In chat, name the preset and ask to generate from the attached matrix. Confirm
with **Xác nhận tạo đề** when prompted. Attach the geography reference text with
its matching matrix to reproduce the verified two-file path. The figures and
places in it are hypothetical. For true/false questions, the Planner represents
each of the four statements separately.

## Additional matrices tested through MAS Planner

All 12 matrices passed ASTRA input admission and the bundled Planner with an
offline callback. The Planner preserved all **468 file-backed addresses** and
matched each preset's structure. The explicit CSV and DOCX rows were checked
against the Planner's topic, level and objective. The grouped PDF was checked
against its section counts and topics. All 12 also completed the generation API
with test providers and a Math retrieval fixture. These offline runs check that
the pipeline accepts the inputs and preserves the format.

| Preset | Matrix | Main topics |
| --- | --- | --- |
| Math 12 | [CSV](ma-tran-toan-12-khao-sat-ham-so.csv) | Derivatives and graph analysis |
| Math 12 | [CSV](ma-tran-toan-12-tich-phan-va-thong-ke.csv) | Integrals and grouped statistics |
| Physics 12 | [CSV](ma-tran-ly-12-tu-truong-va-cam-ung.csv) | Magnetic fields and induction |
| Chemistry 12 | [DOCX](ma-tran-hoa-12-ester-va-polymer.docx) | Esters, lipids and polymers |
| Chemistry 12 | [CSV](ma-tran-hoa-12-pin-dien-va-kim-loai.csv) | Electrochemistry and metals |
| Biology 12 | [CSV](ma-tran-sinh-12-sinh-thai-hoc.csv) | Populations and ecosystems |
| Biology 12 | [CSV](ma-tran-sinh-12-di-truyen-co-ban.csv) | Inheritance and allele frequency |
| History 12 | [CSV](ma-tran-lich-su-12-cach-mang-va-doi-moi.csv) | The August Revolution and Đổi mới |
| Geography 12 | [CSV](ma-tran-dia-li-12-co-cau-kinh-te.csv) | Economic structure and production |
| Geography 12 | [Text PDF](ma-tran-dia-li-12-tu-nhien-va-bien-dao.pdf) | Physical geography and maritime geography |
| English 12 | [CSV](ma-tran-anh-12-hoc-tap-va-cong-dong.csv) | Learning and community |
| English 12 | [CSV](ma-tran-anh-12-moi-truong-va-cong-nghe.csv) | The environment and technology |

Upload one matrix as **Ma trận** and choose its matching preset. The English
CSV cases follow ASTRA's six groups for 40 ordered questions. The Geography
PDF specifies four true/false groups at question level. ASTRA expands each group
into four statement addresses for planning.
