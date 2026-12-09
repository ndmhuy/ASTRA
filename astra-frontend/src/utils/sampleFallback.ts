import type { ExamRequestParams } from '../types/exam';

/**
 * Build a clean THPT Math fallback payload used automatically when no AI
 * provider/key is configured (`provider_not_configured`).
 */
export function buildNoApiDemoParams(): ExamRequestParams {
  return {
    subject: 'Toán Học',
    grade: 12,
    examType: 'THPT_STANDARD',
    durationMinutes: 90,
    itemCount: 22,
    prompt: '',
    uploadedFiles: [],
    formatId: 'thpt-math',
    formatVersion: '1',
    prepareWithMas: false,
    sampleFallback: true,
  };
}
