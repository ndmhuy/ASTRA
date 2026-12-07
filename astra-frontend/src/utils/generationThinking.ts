import type { GenerationThinkingStep } from '../types/exam';

const ROLE_LABELS: Record<string, string> = {
  rag: 'Phân tích & Tài liệu',
  planning: 'Lập kế hoạch MAS',
  composer: 'Soạn đề',
  illustrator: 'Minh họa',
  solver: 'Giải độc lập',
  reviewer: 'Rà soát',
};

export interface ResolveThinkingOptions {
  isGenerating: boolean;
  steps?: GenerationThinkingStep[];
  progressMessage?: string;
  stageName?: string;
}

/** Resolve active agent thinking steps strictly for live exam generation. */
export function resolveThinkingSteps({
  isGenerating,
  steps,
  progressMessage,
  stageName,
}: ResolveThinkingOptions): GenerationThinkingStep[] {
  if (!isGenerating) {
    return [];
  }

  const normalized = (steps ?? [])
    .filter(step => step && typeof step.detail === 'string' && step.detail.trim())
    .map((step): GenerationThinkingStep => {
      const cleanRole = (step.role || '').trim();
      const label = (step.label || ROLE_LABELS[cleanRole] || 'Xử lý đề').trim();
      return {
        id: step.id || `${cleanRole || 'stage'}-${label}`,
        role: cleanRole || 'stage',
        label,
        detail: step.detail.trim(),
        status: step.status === 'done' ? 'done' : 'active',
        ...(step.timestamp ? { timestamp: step.timestamp } : {}),
      };
    });

  if (normalized.length > 0) {
    return normalized;
  }

  const fallbackDetail = (progressMessage || '').trim() || 'Đang xử lý yêu cầu tạo đề…';
  const cleanStage = (stageName || '').trim();
  const fallbackLabel = ROLE_LABELS[cleanStage] || 'Đang xử lý';
  return [
    {
      id: `fallback:${cleanStage || 'stage'}`,
      role: cleanStage || 'stage',
      label: fallbackLabel,
      detail: fallbackDetail,
      status: 'active',
    },
  ];
}
