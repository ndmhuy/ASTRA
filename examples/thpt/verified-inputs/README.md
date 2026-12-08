# Verified THPT input examples

These synthetic Vietnamese inputs were exercised through the ASTRA chat UI. The
recorded runs reached the fixed MAS plan and produced draft exams. Question
quality and answer keys still require teacher review.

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
