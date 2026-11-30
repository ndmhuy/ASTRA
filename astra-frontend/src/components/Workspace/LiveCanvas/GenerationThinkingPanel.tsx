import React, { useState } from 'react';
import { Check, ChevronDown, ChevronUp, LoaderCircle, Sparkles } from 'lucide-react';
import type { GenerationThinkingStep } from '../../../types/exam';
import { resolveThinkingSteps } from '../../../utils/generationThinking';
import './GenerationThinkingPanel.css';

interface GenerationThinkingPanelProps {
  isGenerating: boolean;
  steps?: GenerationThinkingStep[];
  progressMessage?: string;
  stageName?: string;
}

export const GenerationThinkingPanel: React.FC<GenerationThinkingPanelProps> = ({
  isGenerating,
  steps,
  progressMessage,
  stageName,
}) => {
  const [expanded, setExpanded] = useState(true);
  const resolvedSteps = resolveThinkingSteps({
    isGenerating,
    steps,
    progressMessage,
    stageName,
  });

  if (!isGenerating || resolvedSteps.length === 0) {
    return null;
  }

  return (
    <section
      className="thinking-panel"
      aria-label="Quá trình suy nghĩ của hệ thống đa tác tử"
      aria-live="polite"
    >
      <div className="thinking-panel-header">
        <div className="thinking-panel-title-wrap">
          <Sparkles size={15} className="thinking-panel-spark" aria-hidden="true" />
          <strong className="thinking-panel-title">Đang suy nghĩ...</strong>
          <span className="thinking-panel-count">Bước {resolvedSteps.length}</span>
        </div>
        <button
          type="button"
          className="thinking-panel-toggle"
          aria-expanded={expanded}
          onClick={() => setExpanded(value => !value)}
        >
          <span>{expanded ? 'Thu gọn' : 'Mở rộng'}</span>
          {expanded ? <ChevronUp size={14} aria-hidden="true" /> : <ChevronDown size={14} aria-hidden="true" />}
        </button>
      </div>

      {expanded && (
        <ol className="thinking-panel-list">
          {resolvedSteps.map(step => (
            <li key={step.id} className={`thinking-step is-${step.status}`}>
              <span className="thinking-step-icon" aria-hidden="true">
                {step.status === 'done'
                  ? <Check size={13} strokeWidth={2.5} />
                  : <LoaderCircle size={13} className="exam-status-spinner" />}
              </span>
              <span className="thinking-step-label">{step.label}</span>
              <span className="thinking-step-detail">{step.detail}</span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
};
