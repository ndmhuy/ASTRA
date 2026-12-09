import type { ExamRequestParams } from '../types/exam';

function isVactFormat(
  lastParams?: Partial<ExamRequestParams>,
  meta?: { totalCount?: number } | null,
  intakeFormatId?: string
): boolean {
  return (
    lastParams?.formatId === 'vact' ||
    lastParams?.examType === 'DGNL_DHQG' ||
    intakeFormatId === 'vact' ||
    meta?.totalCount === 120
  );
}

/**
 * Build a clean request payload for opening a bundled local sample exam when
 * live generation fails (e.g. retrieval gaps, missing attachments, or offline AI).
 */
export function buildSampleFallbackParams(
  lastParams?: ExamRequestParams,
  meta?: { subject?: string; durationMinutes?: number; totalCount?: number } | null,
  intakeFormatId?: string
): ExamRequestParams {
  if (isVactFormat(lastParams, meta ?? undefined, intakeFormatId)) {
    return {
      subject: 'Tổng hợp',
      grade: 12,
      examType: 'DGNL_DHQG',
      durationMinutes: 150,
      itemCount: 120,
      prompt: '',
      uploadedFiles: [],
      formatId: 'vact',
      formatVersion: '1',
      prepareWithMas: false,
      sampleFallback: true,
    };
  }

  if (lastParams?.adjacentTopicId) {
    return {
      ...lastParams,
      uploadedFiles: [],
      inputSpec: undefined,
      prepareWithMas: false,
      sampleFallback: true,
    };
  }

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

export function sampleFallbackButtonLabel(
  lastParams?: ExamRequestParams,
  intakeFormatId?: string,
  meta?: { totalCount?: number } | null
): string {
  return isVactFormat(lastParams, meta ?? undefined, intakeFormatId)
    ? 'Mở đề mẫu V-ACT có sẵn'
    : 'Mở đề mẫu có sẵn';
}
