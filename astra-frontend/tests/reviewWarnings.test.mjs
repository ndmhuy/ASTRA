import assert from 'node:assert/strict';
import test from 'node:test';
import {
  MAX_VISIBLE_REVIEW_WARNINGS,
  humanizeWarningText,
  summarizeWarningsForTeacher,
} from '../src/utils/reviewWarnings.ts';

const SAMPLE_QUESTIONS = [
  { id: 1, stableId: 'P1-1' },
  { id: 3, stableId: 'P1-3' },
  { id: 5, stableId: 'P1-5' },
  { id: 22, stableId: 'P2-4' },
  { id: 23, stableId: 'P3-1' },
];

test('humanizeWarningText translates internal LLM jargon into plain Vietnamese', () => {
  const questionMap = new Map(SAMPLE_QUESTIONS.map(q => [q.stableId, q]));
  const raw =
    "P2-4 (b): Solver reasoning ghi '327 K là 54 °C... không đúng' là sai về nội dung; cần sửa lại P1-1.";
  const cleaned = humanizeWarningText(raw, questionMap);

  assert.equal(cleaned.startsWith('P2-4'), false);
  assert.doesNotMatch(cleaned, /\bSolver reasoning\b/i);
  assert.doesNotMatch(cleaned, /\bP1-1\b/);
  assert.match(cleaned, /phần giải thích kiểm tra/i);
  assert.match(cleaned, /Câu 1/);
});

test('summarizeWarningsForTeacher strictly caps output to at most 4 items and filters noise', () => {
  const warnings = [
    { message: 'Cần giáo viên thẩm định kiến thức, đáp án và độ khó theo chương trình.' },
    { message: "P1-5: Phương án D 'Nhiệt độ bất kỳ' là sai; ok. Không có lỗi." },
    { message: 'P3-1 (Đề): Đáp án 1,2 dm³ đúng: 2-3/5 = 1,2. Calculation ổn.' },
    { message: 'P1-3: Đáp án B đúng nhưng phương án D còn gây nhiễu; cần viết lại phương án D.' },
    { message: 'P1-9: Nội dung gần như trùng với P1-1; cần thay bằng câu hỏi khác.' },
    { message: 'P2-4 (b): Solver reasoning mâu thuẫn với đáp án; cần sửa lại.' },
    { message: 'P2-1 vs P2-4 statement level: Cần điều chỉnh mức độ để khớp ma trận.' },
    { message: 'P1-14: Lời giải ghi không rõ ràng; cần ghi rõ lí do loại trừ.' },
    { message: 'P1-16: Quy ước dấu trong lời giải mâu thuẫn; cần thống nhất.' },
  ];

  const summary = summarizeWarningsForTeacher(warnings, SAMPLE_QUESTIONS);

  assert.equal(MAX_VISIBLE_REVIEW_WARNINGS, 4);
  assert.equal(summary.visible.length, 4);
  assert.equal(summary.hiddenCount, warnings.length - 4);
  for (const item of summary.visible) {
    assert.doesNotMatch(item.message, /Không có lỗi/i);
    assert.doesNotMatch(item.label, /^P[123]-/);
  }
});

test('summarizeWarningsForTeacher resolves stableId and friendly labels for jumps', () => {
  const summary = summarizeWarningsForTeacher(
    [
      { message: 'P1-3: Phương án D gây nhiễu; cần viết lại.' },
      { message: 'Lưu ý chung về đơn vị chuẩn.' },
    ],
    SAMPLE_QUESTIONS
  );

  assert.equal(summary.visible.length, 2);
  assert.equal(summary.visible[0].label, 'Câu 3');
  assert.equal(summary.visible[0].stableId, 'P1-3');
  assert.equal(summary.visible[1].label, 'Lưu ý chung');
  assert.equal(summary.visible[1].stableId, undefined);
});

test('summarizeWarningsForTeacher keeps 1 general note if every raw warning is benign filler', () => {
  const summary = summarizeWarningsForTeacher(
    [
      { message: 'P1-5: Ok. Không có lỗi.' },
      { message: 'P3-4: Tính toán ổn. Không có lỗi.' },
    ],
    SAMPLE_QUESTIONS
  );

  assert.equal(summary.visible.length, 1);
  assert.equal(summary.hiddenCount, 1);
});
