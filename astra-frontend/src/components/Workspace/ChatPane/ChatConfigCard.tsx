import React from 'react';
import { AlertTriangle, CheckCircle2, HelpCircle, Play, Settings2, X } from 'lucide-react';
import type { ExamFormat } from '../../../types/exam';
import type { ChatConfigDraft } from '../../../agent/chatConfig';
import type { InputDocument } from '../../../services/inputDocuments';

interface PendingActionProps {
  label: string;
  confirmLabel?: string;
  review?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

interface ChatConfigCardProps {
  draft?: ChatConfigDraft | null;
  formats: ExamFormat[];
  documents?: InputDocument[];
  selectedIds?: string[];
  onSelectDocuments?: (ids: string[]) => void;
  pendingAction?: PendingActionProps | null;
  disabled?: boolean;
  onChange?: (patch: Partial<Pick<ChatConfigDraft, 'formatId' | 'topic' | 'scope' | 'difficulty' | 'extraNotes'>>) => void;
  onGenerate?: () => void;
  onOpenModal?: () => void;
  onDismiss?: () => void;
}

export const ChatConfigCard: React.FC<ChatConfigCardProps> = ({
  draft,
  formats,
  documents = [],
  selectedIds = [],
  onSelectDocuments,
  pendingAction,
  disabled = false,
  onChange,
  onGenerate,
  onOpenModal,
  onDismiss,
}) => {
  if (!draft && !pendingAction) return null;

  const thpt = draft?.family === 'thpt';
  const availableFormats = formats.filter(f => f.available && (!thpt || f.examType === 'THPT_STANDARD'));
  const selectedFormat = draft?.formatId ? availableFormats.find(f => f.id === draft.formatId) : undefined;
  const matrices = documents.filter(doc => doc.kind === 'matrix');
  const materials = documents.filter(doc => doc.kind !== 'matrix');
  const limited = draft?.hasMismatch || draft?.structureConflict;

  const cardTone = draft?.needsClarification.length
    ? 'is-missing'
    : limited
      ? 'is-limit'
      : 'is-ready';

  return (
    <section className={`chat-config-card ${cardTone}`} aria-label="Cấu hình đề thi từ yêu cầu">
      {pendingAction && (
        <div className="chat-config-pending">
          <div className="chat-config-pending-header">
            <span className="chat-config-badge is-ready">Chờ xác nhận</span>
            {pendingAction.label && <strong>{pendingAction.label}</strong>}
          </div>
          <div className="chat-config-actions">
            <button
              type="button"
              className="button-primary"
              disabled={disabled}
              onClick={pendingAction.onConfirm}
            >
              <Play size={14} aria-hidden="true" />
              <span>{pendingAction.confirmLabel || 'Xác nhận & thực hiện'}</span>
            </button>
            <button
              type="button"
              className="button-secondary"
              disabled={disabled}
              onClick={pendingAction.onCancel}
            >
              <X size={14} aria-hidden="true" />
              <span>{pendingAction.review ? 'Chỉnh sửa' : 'Huỷ'}</span>
            </button>
          </div>
        </div>
      )}

      {draft && !pendingAction?.review && (
        <div className="chat-config-body">
          <div className="chat-config-head">
            <div>
              <span className={`chat-config-badge ${cardTone}`}>
                {draft.needsClarification.length > 0
                  ? 'Cần chọn mẫu'
                  : limited
                    ? 'Mẫu có cấu trúc cố định'
                    : thpt ? 'Bản nháp' : 'Sẵn sàng tạo đề'}
              </span>
              <h4>{selectedFormat ? selectedFormat.displayName : 'Cấu hình đề từ trao đổi'}</h4>
            </div>
            {onDismiss && (
              <button
                type="button"
                className="chat-config-close"
                aria-label="Ẩn bảng cấu hình"
                title="Ẩn bảng cấu hình"
                onClick={onDismiss}
              >
                <X size={14} aria-hidden="true" />
              </button>
            )}
          </div>

          {draft.limitations.length > 0 && (
            <div className="chat-config-notice is-warning" role="status">
              <AlertTriangle size={14} aria-hidden="true" />
              <div>
                {draft.limitations.map((text, idx) => (
                  <p key={idx}>{text}</p>
                ))}
              </div>
            </div>
          )}

          {draft.needsClarification.length > 0 && (
            <div className="chat-config-notice is-info">
              <HelpCircle size={14} aria-hidden="true" />
              <div>
                {draft.needsClarification.map((text, idx) => (
                  <p key={idx}>{text}</p>
                ))}
              </div>
            </div>
          )}

          {!thpt && draft.applied.length > 0 && (
            <ul className="chat-config-applied" aria-label="Đã áp dụng">
              {draft.applied.map((item, idx) => (
                <li key={idx}>
                  <CheckCircle2 size={13} aria-hidden="true" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          )}

          <div className="chat-config-fields">
            <label className="chat-config-field">
              <span>Mẫu đề / Môn học</span>
              <select
                aria-label="Chọn mẫu đề"
                value={draft.formatId || ''}
                disabled={disabled || !availableFormats.length}
                onChange={e => onChange?.({ formatId: e.target.value || undefined })}
              >
                <option value="">-- Chọn mẫu đề --</option>
                {availableFormats.map(format => (
                  <option key={format.id} value={format.id}>
                    {format.displayName} ({format.totalQuestions} câu · {format.durationMinutes} phút)
                  </option>
                ))}
              </select>
            </label>

            {(!selectedFormat || selectedFormat.examType !== 'DGNL_DHQG') && (
              <>
                <label className="chat-config-field">
                  <span>Chủ đề trọng tâm</span>
                  <input
                    type="text"
                    value={draft.topic}
                    disabled={disabled}
                    placeholder="Ví dụ: Hàm số, Mũ - Logarit, Tích phân..."
                    onChange={e => onChange?.({ topic: e.target.value })}
                  />
                </label>

                {thpt && <label className="chat-config-field">
                  <span>Phạm vi kiến thức</span>
                  <input value={draft.scope ?? ''} disabled={disabled}
                    onChange={event => onChange?.({ scope: event.target.value })} />
                </label>}

                <label className="chat-config-field">
                  <span>Mức độ / phân bố câu hỏi</span>
                  <input
                    type="text"
                    value={draft.difficulty}
                    disabled={disabled}
                    placeholder="Ví dụ: Tăng câu vận dụng, giữ cấu trúc chuẩn..."
                    onChange={e => onChange?.({ difficulty: e.target.value })}
                  />
                </label>
              </>
            )}
          </div>

          <label className="chat-config-field">
            <span>Yêu cầu bổ sung</span>
            <textarea value={draft.extraNotes} disabled={disabled} onChange={event=>onChange?.({extraNotes:event.target.value})} />
          </label>

          {thpt && <div className="chat-config-fields">
            <label className="chat-config-field">
              <span>Ma trận cho lần tạo đề</span>
              <select disabled={disabled} value={matrices.find(doc => selectedIds.includes(doc.id))?.id ?? ''}
                onChange={event => onSelectDocuments?.([
                  ...selectedIds.filter(id => materials.some(doc => doc.id === id)),
                  ...(event.target.value ? [event.target.value] : []),
                ])}>
                <option value="">Không chọn ma trận</option>
                {matrices.map(doc => <option key={doc.id} value={doc.id}>{doc.filename}</option>)}
              </select>
            </label>
            <fieldset className="chat-config-field chat-config-sources" disabled={disabled}>
              <legend>Tài liệu tham khảo cho lần tạo đề</legend>
              {materials.length ? materials.map(doc => <label key={doc.id}>
                <input type="checkbox" checked={selectedIds.includes(doc.id)}
                  onChange={event => onSelectDocuments?.(event.target.checked ? [...selectedIds, doc.id] : selectedIds.filter(id => id !== doc.id))} />
                {' '}{doc.filename}
              </label>) : <span>Chưa có tài liệu đã tải lên</span>}
            </fieldset>
          </div>}

          <div className="chat-config-actions">
            {selectedFormat && onGenerate && (!thpt || !pendingAction) && (
              <button
                type="button"
                className="button-primary"
                disabled={disabled}
                onClick={onGenerate}
              >
                <Play size={14} aria-hidden="true" />
                <span>{thpt ? 'Xem lại yêu cầu' : draft.hasMismatch ? `Dùng mẫu này (${selectedFormat.totalQuestions} câu · ${selectedFormat.durationMinutes}p)` : 'Tạo đề ngay'}</span>
              </button>
            )}
            {onOpenModal && (
              <button
                type="button"
                className="button-secondary"
                disabled={disabled}
                onClick={onOpenModal}
              >
                <Settings2 size={14} aria-hidden="true" />
                <span>Mở cấu hình</span>
              </button>
            )}
          </div>
        </div>
      )}
    </section>
  );
};
