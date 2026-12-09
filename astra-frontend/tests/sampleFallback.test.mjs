import assert from 'node:assert/strict';
import test from 'node:test';
import { buildSampleFallbackParams, sampleFallbackButtonLabel } from '../src/utils/sampleFallback.ts';

test('buildSampleFallbackParams falls back to thpt-math and clears MAS/uploaded files', () => {
  const params = buildSampleFallbackParams({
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

  assert.equal(params.formatId, 'thpt-math');
  assert.equal(params.subject, 'Toán Học');
  assert.equal(params.itemCount, 22);
  assert.equal(params.durationMinutes, 90);
  assert.deepEqual(params.uploadedFiles, []);
  assert.equal(params.prepareWithMas, false);
  assert.equal(params.sampleFallback, true);
  assert.equal(sampleFallbackButtonLabel(params), 'Mở đề mẫu có sẵn');
});

test('buildSampleFallbackParams preserves V-ACT format and button label', () => {
  const params = buildSampleFallbackParams(
    {
      subject: 'Tổng hợp',
      grade: 12,
      examType: 'DGNL_DHQG',
      durationMinutes: 150,
      itemCount: 120,
      prompt: '',
      uploadedFiles: ['doc-a'],
      formatId: 'vact',
      formatVersion: '1',
    },
    null,
    'vact'
  );

  assert.equal(params.formatId, 'vact');
  assert.equal(params.itemCount, 120);
  assert.equal(params.durationMinutes, 150);
  assert.deepEqual(params.uploadedFiles, []);
  assert.equal(params.sampleFallback, true);
  assert.equal(sampleFallbackButtonLabel(params, 'vact'), 'Mở đề mẫu V-ACT có sẵn');
});

test('buildSampleFallbackParams preserves adjacentTopicId without inputSpec/files', () => {
  const params = buildSampleFallbackParams({
    subject: 'Tiếng Anh',
    grade: 12,
    examType: 'CUSTOM',
    durationMinutes: 60,
    itemCount: 10,
    prompt: 'IELTS practice',
    uploadedFiles: ['doc-b'],
    adjacentTopicId: 'ielts',
    prepareWithMas: true,
  });

  assert.equal(params.adjacentTopicId, 'ielts');
  assert.deepEqual(params.uploadedFiles, []);
  assert.equal(params.inputSpec, undefined);
  assert.equal(params.prepareWithMas, false);
  assert.equal(params.sampleFallback, true);
});
