import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ExamSessions } from '../src/state/examSessions.ts';
import { resolveThinkingSteps } from '../src/utils/generationThinking.ts';

test('resolveThinkingSteps hides thinking completely whenever not generating', () => {
  const sample = [
    { id: 'rag::1', role: 'rag', label: 'Phân tích & Tài liệu', detail: 'Đọc ma trận.', status: 'done' },
    { id: 'solver::1', role: 'solver', label: 'Giải độc lập', detail: 'Đang đối chiếu.', status: 'active' },
  ];
  assert.deepEqual(
    resolveThinkingSteps({
      isGenerating: false,
      steps: sample,
      progressMessage: 'Đang giải kiểm tra đáp án',
      stageName: 'solver',
    }),
    [],
  );
});

test('resolveThinkingSteps preserves backend steps while generating', () => {
  const steps = resolveThinkingSteps({
    isGenerating: true,
    steps: [
      { id: 'rag::1', role: 'rag', label: '  Phân tích & Tài liệu ', detail: ' Đọc yêu cầu 22 câu. ', status: 'done' },
      { id: 'composer:P1:1', role: 'composer', label: '', detail: 'Đang soạn Phần I.', status: 'active' },
    ],
  });
  assert.equal(steps.length, 2);
  assert.deepEqual(steps[0], {
    id: 'rag::1',
    role: 'rag',
    label: 'Phân tích & Tài liệu',
    detail: 'Đọc yêu cầu 22 câu.',
    status: 'done',
  });
  assert.deepEqual(steps[1], {
    id: 'composer:P1:1',
    role: 'composer',
    label: 'Soạn đề',
    detail: 'Đang soạn Phần I.',
    status: 'active',
  });
});

test('resolveThinkingSteps builds fallback step from stageName and progressMessage when steps are absent', () => {
  const steps = resolveThinkingSteps({
    isGenerating: true,
    progressMessage: 'Đang giải kiểm tra đáp án · Phần II',
    stageName: 'solver',
  });
  assert.equal(steps.length, 1);
  assert.equal(steps[0].label, 'Giải độc lập');
  assert.equal(steps[0].detail, 'Đang giải kiểm tra đáp án · Phần II');
  assert.equal(steps[0].status, 'active');
});

test('ExamPaperView and GenerationThinkingPanel gate rendering strictly on isGenerating', () => {
  const examPaper = readFileSync(new URL('../src/components/Workspace/LiveCanvas/ExamPaperView.tsx', import.meta.url), 'utf8');
  const panel = readFileSync(new URL('../src/components/Workspace/LiveCanvas/GenerationThinkingPanel.tsx', import.meta.url), 'utf8');
  assert.match(examPaper, /\{isGenerating\s*&&\s*\(\s*<GenerationThinkingPanel/);
  assert.match(examPaper, /pdf-preview-loading[\s\S]*?<GenerationThinkingPanel/);
  assert.match(panel, /aria-live="polite"/);
  assert.match(panel, /if\s*\(\s*!isGenerating\s*\|\|\s*resolvedSteps\.length\s*===\s*0\s*\)\s*\{\s*return null;\s*\}/s);
});

test('ExamSessions preserves thinking steps across partial progress updates', async () => {
  let listener;
  const service = {
    async startGeneration() { return { jobId: 'job-1', executionVersion: 1 }; },
    onProgress(_jobId, callback) { listener = callback; return () => {}; },
  };
  const store = new ExamSessions(service);
  const id = store.create('custom');
  await store.startGeneration(id, {
    subject: 'Toán Học', grade: 12, examType: 'THPT_STANDARD',
    durationMinutes: 90, itemCount: 22, prompt: 'Đề mẫu', uploadedFiles: [],
  });
  const step = { id: 'composer:P1:1', role: 'composer', label: 'Soạn đề', detail: 'Đang soạn Phần I.', status: 'active' };
  listener({
    stage: 2, stageName: 'composer', percent: 20, estimatedSecondsLeft: 60,
    completedItems: 0, totalItems: 22, statusMessage: 'Đang soạn câu hỏi', thinking: [step],
  });
  listener({
    stage: 3, stageName: 'illustrator', percent: 50, estimatedSecondsLeft: 30,
    completedItems: 0, totalItems: 22, statusMessage: 'Đang vẽ hình minh họa',
  });
  const activeSession = store.getSnapshot().find(item => item.id === id);
  assert.deepEqual(activeSession?.progress?.thinking, [step]);
  store.dispose();
});
