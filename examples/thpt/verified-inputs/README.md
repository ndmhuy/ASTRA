# Verified THPT input examples

The folder contains **16 synthetic matrices and one paired reference file** for
all seven fixed THPT presets supported by ASTRA. See [published school matrices
and format references](published-sources.md) for real documents on their original sites.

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
