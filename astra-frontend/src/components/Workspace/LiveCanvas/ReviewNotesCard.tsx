import React from 'react';
import { Info } from 'lucide-react';
import type { QuestionItem } from '../../../types/exam';
import {
  MAX_VISIBLE_REVIEW_WARNINGS,
  summarizeWarningsForTeacher,
  type RawWarning,
} from '../../../utils/reviewWarnings.ts';

interface ReviewNotesCardProps {
  warnings: readonly RawWarning[];
  questions: readonly QuestionItem[];
  onJumpToQuestion?: (stableId: string) => void;
}

export const ReviewNotesCard: React.FC<ReviewNotesCardProps> = ({
  warnings,
  questions,
  onJumpToQuestion,
}) => {
  const { visible } = summarizeWarningsForTeacher(
    warnings,
    questions,
    MAX_VISIBLE_REVIEW_WARNINGS
  );

  if (!visible.length) return null;

  return (
    <details className="canvas-review-notes">
      <summary>
        <Info size={14} aria-hidden="true" />
        <span>Gợi ý rà soát nhanh ({visible.length} điểm đáng chú ý)</span>
      </summary>
      <div className="canvas-review-notes-body">
        <p className="canvas-review-notes-intro">
          Một vài điểm nổi bật thầy cô nên xem qua trước khi duyệt đề:
        </p>
        <ul className="canvas-review-notes-list">
          {visible.map(item => (
            <li key={item.id} className="canvas-review-note-item">
              {item.stableId && onJumpToQuestion ? (
                <button
                  type="button"
                  className="canvas-review-note-badge is-link"
                  onClick={() => onJumpToQuestion(item.stableId!)}
                  title={`Đi tới ${item.label}`}
                >
                  {item.label}
                </button>
              ) : (
                <span className="canvas-review-note-badge">{item.label}</span>
              )}
              <span className="canvas-review-note-text">{item.message}</span>
            </li>
          ))}
        </ul>
      </div>
    </details>
  );
};
