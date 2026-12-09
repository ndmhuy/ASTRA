import assert from 'node:assert/strict';
import test from 'node:test';
import { ApiError, ApiExamService } from '../src/services/examService.ts';
import { buildNoApiDemoParams } from '../src/utils/sampleFallback.ts';

test('buildNoApiDemoParams returns a clean THPT Math Demo fallback request', () => {
  const params = buildNoApiDemoParams();

  assert.equal(params.formatId, 'thpt-math');
  assert.equal(params.formatVersion, '1');
  assert.equal(params.subject, 'Toán Học');
  assert.equal(params.grade, 12);
  assert.equal(params.examType, 'THPT_STANDARD');
  assert.equal(params.itemCount, 22);
  assert.equal(params.durationMinutes, 90);
  assert.deepEqual(params.uploadedFiles, []);
  assert.equal(params.prepareWithMas, false);
  assert.equal(params.sampleFallback, true);
});

test('ApiExamService.startGeneration automatically falls back to Math Demo on provider_not_configured', async () => {
  const originalFetch = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (url, init) => {
    calls.push({ url: String(url), body: JSON.parse(String(init?.body ?? '{}')) });
    if (calls.length === 1) {
      return new Response(
        JSON.stringify({ error: { code: 'provider_not_configured', message: 'Missing API key' } }),
        { status: 503, headers: { 'Content-Type': 'application/json' } },
      );
    }
    return new Response(
      JSON.stringify({ jobId: 'demo-job-1', status: 'queued' }),
      { status: 202, headers: { 'Content-Type': 'application/json' } },
    );
  };

  try {
    const service = new ApiExamService('/api');
    const started = await service.startGeneration({
      subject: 'Vật Lý',
      grade: 12,
      examType: 'THPT_STANDARD',
      durationMinutes: 50,
      itemCount: 28,
      prompt: 'Tạo đề Vật lý',
      uploadedFiles: ['file-1'],
      formatId: 'thpt-physics',
      formatVersion: '1',
      prepareWithMas: true,
    });

    assert.equal(started.jobId, 'demo-job-1');
    assert.equal(calls.length, 2);
    assert.equal(calls[0].url, '/api/exams/generate?prepare_with_mas=true');
    assert.equal(calls[1].url, '/api/exams/generate?sample_fallback=true');
    assert.equal(calls[1].body.formatId, 'thpt-math');
    assert.deepEqual(calls[1].body.uploadedFiles, []);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('ApiExamService.startGeneration does not fall back on non-provider errors', async () => {
  const originalFetch = globalThis.fetch;
  let count = 0;
  globalThis.fetch = async () => {
    count += 1;
    return new Response(
      JSON.stringify({ error: { code: 'retrieval_gap', message: 'Thiếu tài liệu' } }),
      { status: 422, headers: { 'Content-Type': 'application/json' } },
    );
  };

  try {
    const service = new ApiExamService('/api');
    await assert.rejects(
      () => service.startGeneration({
        subject: 'Toán Học',
        grade: 12,
        examType: 'THPT_STANDARD',
        durationMinutes: 90,
        itemCount: 22,
        prompt: 'Đề Toán',
        uploadedFiles: [],
        formatId: 'thpt-math',
        formatVersion: '1',
      }),
      error => error instanceof ApiError && error.code === 'retrieval_gap',
    );
    assert.equal(count, 1);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
