import { Play, X } from 'lucide-react';

interface Props {
  label: string;
  confirmLabel?: string;
  disabled: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export function PendingChatAction({label, confirmLabel, disabled, onConfirm, onCancel}: Props) {
  return (
    <section className="chat-config-card is-ready" aria-label="Thao tác chờ xác nhận">
      <div className="chat-config-pending">
        <div className="chat-config-pending-header">
          <span className="chat-config-badge is-ready">Chờ xác nhận</span>
          <strong>{label}</strong>
        </div>
        <div className="chat-config-actions">
          <button type="button" className="button-primary" disabled={disabled} onClick={onConfirm}>
            <Play size={14} aria-hidden="true" />
            <span>{confirmLabel || 'Xác nhận & thực hiện'}</span>
          </button>
          <button type="button" className="button-secondary" disabled={disabled} onClick={onCancel}>
            <X size={14} aria-hidden="true" />
            <span>Huỷ</span>
          </button>
        </div>
      </div>
    </section>
  );
}
