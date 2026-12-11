import { useEffect, useId, useRef, useState } from 'react';
import { HelpCircle, Paperclip, X } from 'lucide-react';
import { documentKinds, getDocumentPolicy, inferDocumentKind, updateDocumentKind, uploadDocument, validateDocument } from '../services/inputDocuments';
import type { DocumentKind, DocumentPolicy, InputDocument, InputDocumentsUpdate } from '../services/inputDocuments';
import './DocumentAttachments.css';

interface Props {
  documents: InputDocument[];
  onChange: (documents: InputDocumentsUpdate) => void;
  disabled?: boolean;
  onBusyChange?: (busy: boolean) => void;
  compact?: boolean;
  toolsOpen?: boolean;
}

export function DocumentAttachments({ documents, onChange, disabled, onBusyChange, compact = false, toolsOpen = true }: Props) {
  const [policy, setPolicy] = useState<DocumentPolicy>();
  const [kind, setKind] = useState<DocumentKind>('supplementary');
  const [busy, setBusy] = useState(false);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [helpOpen, setHelpOpen] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const helpId = useId();
  const helpTrigger = useRef<HTMLButtonElement>(null);
  const helpPopover = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const uploading = useRef(false);
  const mounted = useRef(true);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      abortRef.current?.abort();
      abortRef.current = null;
    };
  }, []);

  useEffect(() => {
    let active = true;
    void getDocumentPolicy().then(value => { if (active) { setPolicy(value); setError(''); } })
      .catch(() => { if (active) setError('Chưa lấy được giới hạn tải tài liệu.'); });
    return () => { active = false; };
  }, [attempt]);

  useEffect(() => {
    if (!helpOpen) return;
    function handleOutside(event: PointerEvent) {
      const target = event.target as Node;
      if (!helpTrigger.current?.contains(target) && !helpPopover.current?.contains(target)) setHelpOpen(false);
    }
    function handleEscape(event: KeyboardEvent) {
      if (event.key !== 'Escape') return;
      setHelpOpen(false);
      helpTrigger.current?.focus();
    }
    document.addEventListener('pointerdown', handleOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('pointerdown', handleOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, [helpOpen]);

  const upload = async (files: File[]) => {
    if (!policy || uploading.current || disabled) return;
    const controller = new AbortController();
    abortRef.current = controller;
    uploading.current = true; setBusy(true); onBusyChange?.(true); setError('');
    const uploaded = [...documents];
    const errors: string[] = [];
    try {
      for (const file of files) {
        if (!mounted.current || controller.signal.aborted) return;
        const invalid = validateDocument(file, uploaded.length, policy);
        if (invalid) { errors.push(`${file.name}: ${invalid}`); continue; }
        try {
          const targetKind = inferDocumentKind(file.name, kind);
          const saved = await uploadDocument(file, targetKind, controller.signal);
          if (!mounted.current || controller.signal.aborted) return;
          uploaded.push(saved);
          onChange(current => current.some(item => item.id === saved.id) || current.length >= policy.max_files
            ? current : [...current, saved]);
        } catch (failure) {
          if (!mounted.current || controller.signal.aborted) return;
          errors.push(`${file.name}: ${failure instanceof Error ? failure.message : 'Không tải được tệp.'}`);
        }
      }
      if (mounted.current && !controller.signal.aborted) setError(errors.join('\n'));
    } finally {
      if (abortRef.current === controller) abortRef.current = null;
      uploading.current = false;
      if (mounted.current) { setBusy(false); onBusyChange?.(false); }
    }
  };

  const changeKind = async (document: InputDocument, nextKind: DocumentKind) => {
    if (disabled || busy || updatingId === document.id || document.kind === nextKind) return;
    setUpdatingId(document.id);
    setError('');
    try {
      const updated = await updateDocumentKind(document.id, nextKind);
      if (!mounted.current) return;
      onChange(current => current.map(item => (item.id === updated.id ? { ...item, ...updated } : item)));
    } catch (failure) {
      if (!mounted.current) return;
      setError(`${document.filename}: ${failure instanceof Error ? failure.message : 'Không đổi được loại tài liệu.'}`);
    } finally {
      if (mounted.current) setUpdatingId(current => (current === document.id ? null : current));
    }
  };

  if (compact && !toolsOpen && !documents.length && !busy && !error) {
    return null;
  }

  return (
    <section className={`input-documents ${compact ? 'is-compact' : ''}`} aria-label="Tài liệu đầu vào">
      {(!compact || toolsOpen) && (
        <div className="input-document-tools">
          <label>Loại tài liệu{' '}
            <select aria-label="Loại tài liệu tải lên" value={kind} disabled={disabled || busy} onChange={e => setKind(e.target.value as DocumentKind)}>
              {Object.entries(documentKinds).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <button type="button" className="composer-tool-btn" disabled={disabled || busy || !policy || documents.length >= policy.max_files}
            onClick={() => input.current?.click()}><Paperclip size={15} aria-hidden="true" />Đính kèm tài liệu</button>
          <div className="input-document-help-wrap">
            <button
              ref={helpTrigger}
              type="button"
              className={`input-document-help-btn ${helpOpen ? 'is-open' : ''}`}
              aria-label="Hướng dẫn định dạng và giới hạn tài liệu"
              title="Định dạng hỗ trợ và lưu ý tài liệu"
              aria-expanded={helpOpen}
              aria-controls={helpOpen ? helpId : undefined}
              onClick={() => setHelpOpen(value => !value)}
            >
              <HelpCircle size={15} aria-hidden="true" />
            </button>
            {helpOpen && (
              <div ref={helpPopover} id={helpId} className="input-document-help-popover" role="region" aria-label="Trợ giúp đính kèm tài liệu">
                <p>Hỗ trợ: PDF, DOCX, TXT, MD, CSV, JSON{policy ? ` · Tối đa ${policy.max_files} tệp · ${policy.max_bytes / 1048576} MiB/tệp · ${policy.max_characters.toLocaleString('vi-VN')} ký tự/tệp.` : '.'}</p>
                <p>Luồng lập kế hoạch THPT có thể đọc trang scan sau khi bạn xác nhận tạo đề.</p>
              </div>
            )}
          </div>
          <input ref={input} className="composer-file-input" type="file" multiple accept={policy?.extensions.join(',')}
            aria-label="Chọn tài liệu đầu vào" disabled={disabled || busy || !policy}
            onChange={event => { const selected = Array.from(event.target.files ?? []); event.target.value = ''; void upload(selected); }} />
        </div>
      )}
      {busy && <p className="input-document-status" role="status">Đang tải và đọc tài liệu…</p>}
      {error && <p role="alert" className="input-document-error">{error}{!policy && <button type="button" onClick={() => setAttempt(value => value + 1)}>Thử lại</button>}</p>}
      {documents.length > 0 && (
        <div className="input-document-list">
          {documents.map(document => {
            const visualReadPending = document.warnings?.includes('pdf_needs_visual_read');
            const lowQualityPdf = document.warnings?.includes('pdf_low_text_quality');
            return (
              <div className={`input-document ${visualReadPending || lowQualityPdf ? 'has-warning' : ''}`} key={document.id}>
                <div className="input-document-row">
                  <details>
                    <summary>{documentKinds[document.kind]} · {document.filename}</summary>
                    {document.preview && <pre>{document.preview}</pre>}
                  </details>
                  <select
                    className="input-document-kind-select"
                    aria-label={`Đổi loại tài liệu ${document.filename}`}
                    value={document.kind}
                    disabled={disabled || busy || updatingId === document.id}
                    onChange={event => { void changeKind(document, event.target.value as DocumentKind); }}
                  >
                    {Object.entries(documentKinds).map(([value, label]) => (
                      <option key={value} value={value}>{label}</option>
                    ))}
                  </select>
                  <button type="button" className="composer-file-remove" aria-label={`Bỏ đính kèm ${document.filename}`} disabled={disabled || busy || updatingId === document.id}
                    onClick={() => onChange(documents.filter(item => item.id !== document.id))}><X size={14} aria-hidden="true" /></button>
                </div>
                {visualReadPending && (
                  <p className="input-document-warning" role="status">
                    Đã lưu PDF. Trang scan chờ đọc ảnh khi lập kế hoạch THPT.
                  </p>
                )}
                {lowQualityPdf && (
                  <p className="input-document-warning" role="status">
                    PDF có thể chứa công thức dạng ảnh hoặc lỗi font — nên kiểm tra xem trước hoặc dùng DOCX/TXT.
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
